"""User-owned file operations shared by the desktop and Decky preset flows."""
from __future__ import annotations

import base64
import contextlib
import fcntl
import json
import os
import re
from pathlib import Path
import stat
import tempfile
import xml.etree.ElementTree as ET

_STATE = "community_game_state.json"
_RULE_PREFIX = "BC250 Control Center: "
_BEGIN = b"<!-- BC250 Control Center managed RADV begin -->"
_END = b"<!-- BC250 Control Center managed RADV end -->"
_MANAGED = re.compile(rb"\n" + _BEGIN + rb"\n.*?\n" + _END + rb"\n", re.DOTALL)


def state_path(home=None):
    base = Path(home) / ".config" if home is not None else Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    return base / "bc250-control-center" / _STATE


def read_file(path):
    try:
        return path.read_bytes()
    except FileNotFoundError:
        return None


def read_state(path):
    data = read_file(path)
    if data is None:
        return {"version": 1, "games": {}}
    state = json.loads(data)
    if not isinstance(state, dict) or not isinstance(state.get("games"), dict):
        raise ValueError("The game preset backup is invalid.")
    return state


@contextlib.contextmanager
def locked_state(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.with_suffix(".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield read_state(path)


def state_bytes(state):
    return (json.dumps(state, indent=2, ensure_ascii=False) + "\n").encode()


def _stage(path, data):
    if data is None:
        return None
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=f".{path.name}.bc250-", delete=False) as stream:
        temporary = Path(stream.name)
        try:
            if path.exists():
                os.fchmod(stream.fileno(), stat.S_IMODE(path.stat().st_mode))
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        except BaseException:
            temporary.unlink(missing_ok=True)
            raise
    return temporary


def commit_files(changes, check=None):
    """Stage originals and replacements before writing. Undo completed steps on error."""
    staged = []
    committed = []
    recovery = set()
    try:
        for path, before, after in changes:
            if before != after:
                original = _stage(path, before)
                staged.append((path, before, after, original, None))
                staged[-1] = (path, before, after, original, _stage(path, after))
        for item in staged:
            path, before, after, original, replacement = item
            if check is not None:
                check(path)
            if read_file(path) != before:
                raise RuntimeError(f"Settings changed while preparing the preset: {path.name}")
            if replacement is None:
                path.unlink()
            else:
                replacement.replace(path)
            committed.append(item)
    except BaseException as error:
        for path, _, after, original, _ in reversed(committed):
            try:
                if read_file(path) != after:
                    raise OSError("Settings were edited during rollback.")
                if original is None:
                    path.unlink(missing_ok=True)
                else:
                    original.replace(path)
            except OSError:
                if original is not None:
                    recovery.add(original)
                else:
                    recovery.add(path)
        if recovery:
            locations = ", ".join(map(str, sorted(recovery)))
            raise RuntimeError(f"Could not roll back the entire preset. Recovery files: {locations}") from error
        raise
    finally:
        for _, _, _, original, replacement in staged:
            for temporary in (original, replacement):
                if temporary is not None and temporary not in recovery:
                    temporary.unlink(missing_ok=True)


def recovery_path(path):
    return path.with_suffix(".recovery.json")


def recover_files(path, allowed, check=None):
    journal = recovery_path(path)
    saved = read_file(journal)
    if saved is None:
        return False
    changes = []
    for name, original, applied in json.loads(saved):
        target = Path(name)
        if target not in allowed:
            raise RuntimeError(f"Preset recovery needs a file from the original Steam installation: {target.name}")
        before = base64.b64decode(original) if original is not None else None
        after = base64.b64decode(applied) if applied is not None else None
        current = read_file(target)
        if current not in (before, after):
            raise RuntimeError(f"Preset recovery stopped because {target.name} was edited separately.")
        changes.append((target, current, before, after))
    if not all(current == after for _, current, _, after in changes):
        commit_files([(target, current, before) for target, current, before, _ in reversed(changes)], check)
    journal.unlink()
    return True


def commit_recoverable(path, changes, check=None):
    changes = [(target, before, after) for target, before, after in changes if before != after]
    if not changes:
        return
    journal = recovery_path(path)
    if journal.exists():
        raise RuntimeError("Recover the previous preset transaction first.")
    def encode(data):
        return base64.b64encode(data).decode("ascii") if data is not None else None
    payload = [[str(target), encode(before), encode(after)] for target, before, after in changes]
    commit_files([(journal, None, json.dumps(payload).encode())])
    try:
        commit_files(changes, check)
    except BaseException:
        if all(read_file(target) == before for target, before, _ in changes):
            journal.unlink(missing_ok=True)
        raise
    journal.unlink()

def _managed_rules(state):
    games = []
    for group in ("desktop_accounts", "decky_accounts"):
        games.extend(state.get(group, {}).values())
    rules = {}
    for group_games in games:
        for record in group_games.values():
            rule = record.get("radv") if isinstance(record, dict) else None
            if rule:
                name, options = rule["match"], rule["options"]
                if name in rules and rules[name] != options:
                    raise ValueError(f"Another preset already uses different RADV options for {name}.")
                rules[name] = options
    return rules


def drirc_change(home, before_state, after_state):
    """Only replace application entries explicitly owned by BC250 Control Center."""
    path = (Path(home or Path.home()) / ".drirc").resolve()
    original = read_file(path)
    old_rules, rules = _managed_rules(before_state), _managed_rules(after_state)
    if old_rules == rules:
        return path, original, original
    document = original if original is not None else b"<driconf></driconf>\n"
    try:
        root = ET.fromstring(document)
        if root.tag != "driconf":
            raise ValueError("Unexpected Mesa configuration root.")
    except ET.ParseError as error:
        raise ValueError("The existing .drirc is invalid. Fix it before changing RADV presets.") from error
    if _BEGIN in document or _END in document:
        if not old_rules or document.count(_BEGIN) != 1 or document.count(_END) != 1 or not _MANAGED.search(document):
            raise ValueError("The managed RADV section in .drirc could not be identified safely.")
        document = _MANAGED.sub(b"", document, count=1)
    if rules:
        device = ET.Element("device")
        for executable, options in sorted(rules.items()):
            app = ET.SubElement(device, "application", {"name": _RULE_PREFIX + executable, "executable": executable})
            for name, value in sorted(options.items()):
                text = str(value).lower() if isinstance(value, bool) else str(value)
                ET.SubElement(app, "option", {"name": name, "value": text})
        ET.indent(device, space="  ")
        block = b"\n" + _BEGIN + b"\n" + ET.tostring(device, encoding="us-ascii").split(b"?>", 1)[-1].lstrip()
        block += b"\n" + _END + b"\n"
        # Preserve the original bytes around the appended device. Locate the
        # root close before any trailing comment or processing instruction.
        closing = re.search(rb"</driconf\s*>(?=(?:\s|<!--.*?-->|<\?.*?\?>)*$)", document, re.DOTALL)
        if closing is None:
            empty = re.search(rb"<driconf\s*/>(?=(?:\s|<!--.*?-->|<\?.*?\?>)*$)", document, re.DOTALL)
            if empty is None:
                raise ValueError("The existing .drirc could not be updated safely.")
            document = document[:empty.start()] + b"<driconf>" + block + b"</driconf>" + document[empty.end():]
        else:
            document = document[:closing.start()] + block + document[closing.start():]
    ET.fromstring(document)
    return path, original, document


def _decky_transaction(home, request):
    """Journal the live Steam updates before sending them through the client API."""
    from copy import deepcopy
    import re
    from uuid import uuid4

    action, account, appid = (request[key] for key in ("action", "account", "appid"))
    if any(not isinstance(key, str) or not re.fullmatch(r"[1-9][0-9]{0,9}", key) for key in (account, appid)):
        raise ValueError("Invalid Steam account or app ID.")
    path = state_path(home)
    with locked_state(path) as original:
        if recover_files(path, {path, (Path(home) / ".drirc").resolve()}):
            original = read_state(path)
        state = deepcopy(original)
        games = state.setdefault("decky_accounts", {}).setdefault(account, {})
        pending = state.setdefault("decky_pending", {}).setdefault(account, {})
        record = games.get(appid, {})
        operation = pending.get(appid)
        if action == "status":
            return {"current": record, "pending": operation}
        if action == "begin":
            if operation:
                raise ValueError("An earlier Steam update must be recovered first.")
            # Respect ownership of desktop backups, including a shared Proton
            # mapping held by a different account in the same installation.
            for profile, entries in state.get("desktop_accounts", {}).items():
                other = entries.get(appid, {})
                if other and (Path(profile).parents[1].name == account or
                              "compat_tool" in request.get("after", {}) and "proton" in other.get("backup", {})):
                    raise ValueError("Restore the existing preset in Desktop Mode first.")
            before = request["before"]
            backup = record.get("backup", {})
            if request.get("restore"):
                if not record:
                    raise ValueError("No preset backup was found for this Steam account.")
                after = {key: value["original"] for key, value in backup.items()}
                new_record = None
            else:
                after = request["after"]
                new_record = deepcopy(record)
                new_record.update(request.get("choice", {}))
            fields = {"launch_options", "compat_tool"}
            for values in (before, after):
                if not isinstance(values, dict) or any(key not in fields or not isinstance(value, str) or len(value) > 16384
                                                      for key, value in values.items()):
                    raise ValueError("Invalid Steam setting.")
            for key in after:
                if key not in before or key in backup and before[key] != backup[key]["applied"]:
                    raise ValueError("Steam settings changed since the preset was saved.")
            if "compat_tool" in after:
                for group in ("decky_accounts", "decky_pending"):
                    for other_account, entries in state.get(group, {}).items():
                        other_record = entries.get(appid) or {}
                        if other_account != account and ("compat_tool" in other_record.get("backup", {}) or
                                                         "compat_tool" in other_record.get("after", {})):
                            raise ValueError("Restore this game's Proton preset in the Steam account that applied it first.")
            if new_record is not None:
                new_backup = new_record.setdefault("backup", {})
                for key, target in after.items():
                    if before[key] != target:
                        first = backup[key]["original"] if key in backup else before[key]
                        new_backup[key] = {"original": first, "applied": target}
            operation = {"id": uuid4().hex, "before": {key: before[key] for key in after},
                         "after": after, "record": new_record}
            # Preflight Mesa before writing any Steam settings.
            preview = deepcopy(state)
            preview_games = preview["decky_accounts"][account]
            if new_record is None:
                preview_games.pop(appid, None)
            else:
                preview_games[appid] = new_record
            drirc_change(home, original, preview)
            pending[appid] = operation
            commit_files([(path, read_file(path), state_bytes(state))])
            return {"pending": operation}
        if not operation or request.get("id") != operation["id"]:
            raise ValueError("The pending Steam transaction could not be identified.")
        if action == "commit":
            if operation["record"] is None:
                games.pop(appid, None)
            else:
                games[appid] = operation["record"]
            changes = [drirc_change(home, original, state)]
        elif action == "abort":
            changes = []
        else:
            raise ValueError("Unsupported Steam transaction step.")
        del pending[appid]
        changes.append((path, read_file(path), state_bytes(state)))
        commit_recoverable(path, changes)
        return {"current": games.get(appid, {})}


if __name__ == "__main__":
    import sys

    try:
        print(json.dumps({"ok": True, **_decky_transaction(sys.argv[1], json.load(sys.stdin))}))
    except (OSError, RuntimeError, ValueError, KeyError, TypeError) as error:
        print(json.dumps({"ok": False, "error": str(error)}))
