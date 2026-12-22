"""Read and set a Steam game's launch options, the way Steam stores them.

OptiScaler Client copies OptiScaler into a game as ``dxgi.dll``. Under Proton
that file only loads when Steam passes ``WINEDLLOVERRIDES="dxgi=n,b"`` to the
game, and the client leaves that one step to the user. A newcomer who missed
it saw nothing happen when pressing Insert, with no hint why.

Steam keeps launch options per user in
``userdata/<account>/config/localconfig.vdf``, under
``UserLocalConfigStore/Software/Valve/Steam/apps/<appid>/LaunchOptions``.
Steam rewrites that file when it exits, so it is only edited while Steam is
closed. The edit touches that one value -- or inserts it -- and leaves every
other byte of the file as it was; the previous file is kept beside it.
"""

from __future__ import annotations

import os
import re
import shutil
import time
from pathlib import Path

from bc250cc.shared.errors import ActionNeeded

APPS_PATH = ("userlocalconfigstore", "software", "valve", "steam", "apps")
STEAM_PROCESSES = frozenset({"steam", "steamwebhelper"})
BACKUP_SUFFIX = ".bc250-backup-"


class SteamConfigError(RuntimeError):
    """The file is not in a shape this module edits safely."""


def steam_roots(home: Path | None = None) -> list[Path]:
    """Steam installations of this user: native, Flatpak and Snap (Ubuntu)."""
    home = home or Path.home()
    candidates = (
        home / ".local/share/Steam",
        home / ".steam/steam",
        home / ".steam/root",
        home / ".var/app/com.valvesoftware.Steam/.local/share/Steam",
        home / "snap/steam/common/.local/share/Steam",
    )
    roots: list[Path] = []
    for candidate in candidates:
        try:
            resolved = candidate.resolve()
        except OSError:
            continue
        if (resolved / "userdata").is_dir() and resolved not in roots:
            roots.append(resolved)
    return roots


def localconfig_files(home: Path | None = None) -> list[Path]:
    files = []
    for root in steam_roots(home):
        files.extend(sorted((root / "userdata").glob("*/config/localconfig.vdf")))
    return files


def steam_running(proc: Path = Path("/proc")) -> bool:
    try:
        entries = list(proc.iterdir())
    except OSError:
        return False
    for entry in entries:
        if not entry.name.isdigit():
            continue
        try:
            name = (entry / "comm").read_text(encoding="utf-8", errors="replace").strip()
        except OSError:
            continue
        if name in STEAM_PROCESSES:
            return True
    return False


# ------------------------------------------------------------------ the format

def _unescape(raw: str) -> str:
    return re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t"}.get(m.group(1), m.group(1)), raw)


def _quote(value: str) -> str:
    return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'


def _tokens(text: str):
    """(kind, start, end, value) for braces and quoted strings."""
    index, length = 0, len(text)
    while index < length:
        char = text[index]
        if char in " \t\r\n":
            index += 1
        elif text.startswith("//", index):
            newline = text.find("\n", index)
            index = length if newline == -1 else newline + 1
        elif char in "{}":
            yield char, index, index + 1, char
            index += 1
        elif char == '"':
            end = index + 1
            while end < length and text[end] != '"':
                end += 2 if text[end] == "\\" else 1
            if end >= length:
                raise SteamConfigError("Steam configuration is malformed: unterminated string")
            yield "str", index, end + 1, _unescape(text[index + 1:end])
            index = end + 1
        else:
            # Unquoted tokens and [$CONDITION] tags exist in some Valve files;
            # localconfig.vdf has none, and nothing here guesses at them.
            raise SteamConfigError(f"Steam configuration is malformed: unexpected {char!r} at offset {index}")


def _locate(text: str, appid: str) -> dict:
    """Where the app's LaunchOptions value, app block and apps block are."""
    app_path = (*APPS_PATH, str(appid).lower())
    found: dict = {}
    stack: list[str] = []
    key: str | None = None
    for kind, start, end, value in _tokens(text):
        if kind == "str":
            if key is None:
                key = value
                continue
            if tuple(stack) == app_path and key.lower() == "launchoptions":
                found["value"] = (start, end, value)
            key = None
        elif kind == "{":
            if key is None:
                raise SteamConfigError("Steam configuration is malformed: a block without a name")
            stack.append(key.lower())
            key = None
            if tuple(stack) == APPS_PATH:
                found["apps_open"] = end
            elif tuple(stack) == app_path:
                found["app_open"] = end
        else:
            if not stack:
                raise SteamConfigError("Steam configuration is malformed: unbalanced braces")
            if tuple(stack) == app_path:
                found["app_close"] = start
            elif tuple(stack) == APPS_PATH:
                found["apps_close"] = start
            stack.pop()
    if stack:
        raise SteamConfigError("Steam configuration is malformed: unbalanced braces")
    return found


def _indent_before(text: str, offset: int) -> str:
    line_start = text.rfind("\n", 0, offset) + 1
    prefix = text[line_start:offset]
    return prefix if not prefix.strip() else ""


def read_all_launch_options(text: str) -> dict[str, str]:
    """Every app's LaunchOptions in one pass: ``{appid: options}``."""
    options: dict[str, str] = {}
    stack: list[str] = []
    key: str | None = None
    depth = len(APPS_PATH)
    for kind, _start, _end, value in _tokens(text):
        if kind == "str":
            if key is None:
                key = value
                continue
            if (len(stack) == depth + 1 and tuple(stack[:depth]) == APPS_PATH
                    and key.lower() == "launchoptions"):
                options[stack[depth]] = value
            key = None
        elif kind == "{":
            if key is None:
                raise SteamConfigError("Steam configuration is malformed: a block without a name")
            stack.append(key.lower())
            key = None
        else:
            if not stack:
                raise SteamConfigError("Steam configuration is malformed: unbalanced braces")
            stack.pop()
    if stack:
        raise SteamConfigError("Steam configuration is malformed: unbalanced braces")
    return options


def read_launch_options(text: str, appid: str) -> str:
    value = _locate(text, appid).get("value")
    return value[2] if value else ""


def set_launch_options(text: str, appid: str, options: str) -> str:
    """The same file with only this app's LaunchOptions changed or added."""
    found = _locate(text, appid)
    if "value" in found:
        start, end, _old = found["value"]
        return text[:start] + _quote(options) + text[end:]
    if "app_open" in found:
        inner = _indent_before(text, found["app_close"]) + "\t"
        line = f"\n{inner}\"LaunchOptions\"\t\t{_quote(options)}"
        return text[:found["app_open"]] + line + text[found["app_open"]:]
    if "apps_open" in found:
        inner = _indent_before(text, found["apps_close"]) + "\t"
        block = (
            f"\n{inner}{_quote(str(appid))}\n{inner}{{\n"
            f"{inner}\t\"LaunchOptions\"\t\t{_quote(options)}\n{inner}}}"
        )
        return text[:found["apps_open"]] + block + text[found["apps_open"]:]
    raise SteamConfigError("this Steam profile has no apps section yet; start the game once from Steam")


# --------------------------------------------------------------- the override

_OVERRIDES = re.compile(r"""WINEDLLOVERRIDES=("([^"]*)"|'([^']*)'|(\S*))""")


def _override_entries(options: str) -> tuple[re.Match | None, list[str]]:
    match = _OVERRIDES.search(options)
    if not match:
        return None, []
    value = next(group for group in match.groups()[1:] if group is not None)
    return match, [part for part in value.split(";") if part.strip()]


def has_dll_override(options: str, dll: str) -> bool:
    """True when the options already load ``dll`` natively (``n`` or ``n,b``)."""
    _match, entries = _override_entries(options)
    for entry in entries:
        names, _, mode = entry.partition("=")
        if dll.lower() in {name.strip().lower() for name in names.split(",")}:
            return mode.strip().lower().startswith("n")
    return False


def merge_dll_override(options: str, dll: str) -> str:
    """Add ``dll=n,b`` and keep everything the user already had.

    ``mangohud %command%`` becomes ``WINEDLLOVERRIDES="dxgi=n,b" mangohud
    %command%``; an existing WINEDLLOVERRIDES gains the entry; game arguments
    without ``%command%`` stay after it.
    """
    options = options.strip()
    if has_dll_override(options, dll):
        return options
    entry = f"{dll}=n,b"
    match, entries = _override_entries(options)
    if match:
        kept = [
            part for part in entries
            if dll.lower() not in {name.strip().lower() for name in part.partition("=")[0].split(",")}
        ]
        merged = f'WINEDLLOVERRIDES="{";".join([*kept, entry])}"'
        return options[:match.start()] + merged + options[match.end():]
    if "%command%" in options:
        return f'WINEDLLOVERRIDES="{entry}" {options}'
    return f'WINEDLLOVERRIDES="{entry}" %command%' + (f" {options}" if options else "")


# ------------------------------------------------------------------ the files

def add_dll_override(appid: str, dll: str, *, home: Path | None = None,
                     proc: Path = Path("/proc")) -> dict:
    """Write the override into every Steam profile that knows this game."""
    appid = str(appid).strip()
    if not appid.isdigit():
        raise ValueError("Invalid Steam app id.")
    if not re.fullmatch(r"[A-Za-z0-9_.-]+", dll):
        raise ValueError("Invalid DLL name.")
    result = edit_game_launch_options(appid, lambda options: merge_dll_override(options, dll), home=home, proc=proc)
    return {**result, "dll": dll}


def edit_game_launch_options(appid, edit, *, home: Path | None = None,
                             proc: Path = Path("/proc")) -> dict:
    """Use the existing Steam profile lookup, backup and atomic replacement for one game."""
    if not re.fullmatch(r"[0-9]+", appid):
        raise ValueError("Invalid Steam app id.")
    if steam_running(proc):
        raise ActionNeeded("Close Steam completely first (Steam > Exit), then try again: Steam rewrites its settings when it closes.")
    files = localconfig_files(home)
    if not files:
        raise RuntimeError("No Steam profile was found in this home folder.")
    known = []
    for path in files:
        try:
            text = path.read_text(encoding="utf-8")
            if "value" in _locate(text, appid) or "app_open" in _locate(text, appid):
                known.append(path)
        except (OSError, UnicodeDecodeError, SteamConfigError):
            continue
    # A game never started has no entry yet: use the profile used last.
    targets = known or [max(files, key=lambda item: item.stat().st_mtime)]
    pending = []
    for path in targets:
        text = path.read_text(encoding="utf-8")
        try:
            before = read_launch_options(text, appid)
            after = edit(before)
            if after == before:
                continue
            updated = set_launch_options(text, appid, after)
            if read_launch_options(updated, appid) != after:
                raise SteamConfigError("The launch option could not be read back.")
            pending.append((path, text, updated, before, after))
        except SteamConfigError as error:
            raise SteamConfigError(f"{path}: {error}") from error
    changed = []
    for path, text, updated, before, after in pending:
        if steam_running(proc) or path.read_text(encoding="utf-8") != text:
            raise ActionNeeded("Steam settings changed while preparing this action. Close Steam and try again.")
        backup = path.with_name(path.name + BACKUP_SUFFIX + time.strftime("%Y%m%d-%H%M%S") + f"-{time.time_ns()}")
        shutil.copy2(path, backup)
        temporary = path.with_name(path.name + ".bc250-tmp")
        temporary.write_text(updated, encoding="utf-8")
        os.replace(temporary, path)
        changed.append({"profile": path.parent.parent.name, "before": before,
                        "after": after, "backup": str(backup)})
    return {"appid": appid, "changed": changed}


# ------------------------------------------------------------ the whole library
#
# Asked for on Reddit (VRRanger): one launch option for every game, so the
# OptiScaler Client only has to copy files into a new game. dxgi=n,b is safe
# where OptiScaler is absent: Proton loads the game's own dxgi.dll when there
# is one and its built-in one otherwise.

#: Steam's own tools also have manifests; launch options mean nothing to them.
_TOOL_PREFIXES = ("proton", "steam linux runtime", "steamworks common")


def _manifest_value(text: str, key: str) -> str:
    match = re.search(rf'"{key}"\s+"([^"]*)"', text, re.IGNORECASE)
    return match.group(1) if match else ""


def steam_libraries(home: Path | None = None) -> list[Path]:
    """Every Steam library of every installation: the root, then the extra
    folders libraryfolders.vdf names (a second drive, /mnt/games, ...)."""
    libraries: list[Path] = []
    for root in steam_roots(home):
        found = [root]
        try:
            folders = (root / "steamapps/libraryfolders.vdf").read_text(encoding="utf-8", errors="replace")
            found += [Path(_unescape(path)) for path in re.findall(r'"path"\s+"([^"]+)"', folders)]
        except OSError:
            pass
        for library in found:
            try:
                real = library.resolve()
            except OSError:
                continue
            if real not in libraries:
                libraries.append(real)
    return libraries


def _game_manifests(home: Path | None = None):
    """(library, manifest text) for every app manifest of every Steam library."""
    for library in steam_libraries(home):
        for manifest in sorted((library / "steamapps").glob("appmanifest_*.acf")):
            try:
                text = manifest.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            appid, name = _manifest_value(text, "appid"), _manifest_value(text, "name")
            if appid.isdigit() and not name.lower().startswith(_TOOL_PREFIXES):
                yield library, appid, name, text


def installed_steam_games(home: Path | None = None) -> list[dict]:
    """Every installed Steam game, from each library's app manifests."""
    games: dict[str, dict] = {}
    for _library, appid, name, _text in _game_manifests(home):
        games.setdefault(appid, {"appid": appid, "name": name})
    return sorted(games.values(), key=lambda game: game["name"].lower())


def installed_steam_game_folders(home: Path | None = None) -> list[dict]:
    """``installed_steam_games`` plus each game's folder under steamapps/common."""
    games: dict[str, dict] = {}
    for library, appid, name, text in _game_manifests(home):
        folder = _unescape(_manifest_value(text, "installdir"))
        if not folder or "/" in folder or folder in {".", ".."}:
            continue
        path = library / "steamapps" / "common" / folder
        if path.is_dir():
            games.setdefault(appid, {"appid": appid, "name": name, "path": path})
    return sorted(games.values(), key=lambda game: game["name"].lower())


# ------------------------------------------------------------ non-Steam games
#
# A game from GOG, Epic or a folder copied by hand is often added to Steam as
# a non-Steam game, to start it with Proton from Steam. Steam keeps those in
# userdata/<account>/config/shortcuts.vdf, in its binary KeyValues format.

#: The binary format's types: a nested map, a string, a 32-bit integer and
#: the end of a map. 64-bit and float values are skipped by size.
_BIN_MAP, _BIN_STRING, _BIN_INT32, _BIN_FLOAT, _BIN_UINT64, _BIN_END = 0, 1, 2, 3, 7, 8
_BIN_SIZES = {_BIN_INT32: 4, _BIN_FLOAT: 4, _BIN_UINT64: 8}
#: Folders a Windows game keeps its executable in, under its own folder.
_EXE_FOLDERS = frozenset({"bin", "binaries", "x64", "x86", "win64", "win32", "x86_64"})


def _binary_vdf(data: bytes) -> dict:
    """Steam's binary KeyValues as nested dicts; ValueError when malformed."""
    position = 0

    def cstring() -> str:
        nonlocal position
        end = data.index(b"\0", position)
        text = data[position:end].decode("utf-8", errors="replace")
        position = end + 1
        return text

    def read_map(depth: int) -> dict:
        nonlocal position
        if depth > 16:
            raise ValueError("nested too deep")
        result: dict = {}
        while position < len(data):
            kind = data[position]
            position += 1
            if kind == _BIN_END:
                return result
            key = cstring()
            if kind == _BIN_MAP:
                result[key] = read_map(depth + 1)
            elif kind == _BIN_STRING:
                result[key] = cstring()
            elif kind in _BIN_SIZES:
                size = _BIN_SIZES[kind]
                if position + size > len(data):
                    raise ValueError("truncated value")
                result[key] = int.from_bytes(data[position:position + size], "little")
                position += size
            else:
                raise ValueError(f"unknown type {kind}")
        return result

    return read_map(0)


def _shortcut_folder(exe: str, start: str, home: Path) -> Path | None:
    """The game's own folder for a shortcut to a Windows executable.

    The executable's folder, or the game folder above it when that is one of
    the usual bin/x64 folders (Cyberpunk 2077 keeps its .exe in bin/x64).
    None for anything that is not a Windows game in a folder of its own.
    """
    exe = exe.strip().strip('"')
    if not exe.lower().endswith(".exe"):
        return None
    folder = Path(start.strip().strip('"') or os.path.dirname(exe))
    if not folder.is_absolute():
        folder = Path(os.path.dirname(exe))
    try:
        folder = folder.resolve()
    except OSError:
        return None
    while folder.name.lower() in _EXE_FOLDERS and folder.parent != folder:
        folder = folder.parent
    home = home.resolve()
    # Never a whole drive, the home folder or a system folder.
    if folder in {Path(folder.anchor), home} or not folder.is_dir():
        return None
    if folder.parts[1:2] and folder.parts[1] in {"usr", "bin", "etc", "opt", "var", "snap", "proc", "sys"}:
        return None
    return folder


def steam_shortcut_game_folders(home: Path | None = None) -> list[dict]:
    """Non-Steam games added to Steam, with the folder each one lives in.

    ``appid`` is ``shortcut-`` and Steam's id for the shortcut, so it never
    collides with a Steam app id. ``stamp`` changes whenever Steam rewrites
    shortcuts.vdf, which adding or removing a shortcut does.
    """
    home = home or Path.home()
    games: dict[str, dict] = {}
    for root in steam_roots(home):
        for path in sorted((root / "userdata").glob("*/config/shortcuts.vdf")):
            try:
                data = path.read_bytes()
                stamp = str(path.stat().st_mtime_ns)
                shortcuts = _binary_vdf(data).get("shortcuts", {})
            except (OSError, ValueError):
                continue
            if not isinstance(shortcuts, dict):
                continue
            for entry in shortcuts.values():
                if not isinstance(entry, dict):
                    continue
                # Steam has written both spellings over the years.
                values = {str(key).lower(): value for key, value in entry.items()}
                folder = _shortcut_folder(str(values.get("exe") or ""), str(values.get("startdir") or ""), home)
                appid = values.get("appid")
                if folder is None or not isinstance(appid, int):
                    continue
                name = str(values.get("appname") or "").strip()
                if not name or name.lower().endswith(".exe"):
                    # Steam names a shortcut after its .exe; the folder reads better.
                    name = folder.name
                games.setdefault(f"shortcut-{appid}", {
                    "appid": f"shortcut-{appid}", "name": name, "path": folder, "stamp": stamp,
                })
    return sorted(games.values(), key=lambda game: game["name"].lower())


def steam_shortcut_names(home: Path | None = None) -> dict[int, str]:
    """Every non-Steam shortcut's name, by Steam's 32-bit id for it.

    A running shortcut carries that id in ``SteamLaunch AppId=`` and, shifted
    up 32 bits, in its 64-bit ``SteamGameId``.
    """
    home = home or Path.home()
    names: dict[int, str] = {}
    for root in steam_roots(home):
        for path in sorted((root / "userdata").glob("*/config/shortcuts.vdf")):
            try:
                shortcuts = _binary_vdf(path.read_bytes()).get("shortcuts", {})
            except (OSError, ValueError):
                continue
            if not isinstance(shortcuts, dict):
                continue
            for entry in shortcuts.values():
                if not isinstance(entry, dict):
                    continue
                values = {str(key).lower(): value for key, value in entry.items()}
                appid = values.get("appid")
                if not isinstance(appid, int):
                    continue
                name = str(values.get("appname") or "").strip()
                if not name:
                    exe = str(values.get("exe") or "").strip().strip('"')
                    name = os.path.basename(exe).rsplit(".", 1)[0]
                if name:
                    names.setdefault(appid & 0xFFFFFFFF, name)
    return names


def _locate_apps(text: str) -> tuple[dict, dict[str, dict]]:
    """``_locate`` for every app at once: one pass over the file."""
    depth = len(APPS_PATH)
    apps: dict = {}
    per_app: dict[str, dict] = {}
    stack: list[str] = []
    key: str | None = None
    for kind, start, end, value in _tokens(text):
        if kind == "str":
            if key is None:
                key = value
                continue
            if len(stack) == depth + 1 and tuple(stack[:depth]) == APPS_PATH and key.lower() == "launchoptions":
                per_app.setdefault(stack[-1], {})["value"] = (start, end, value)
            key = None
        elif kind == "{":
            if key is None:
                raise SteamConfigError("Steam configuration is malformed: a block without a name")
            stack.append(key.lower())
            key = None
            if tuple(stack) == APPS_PATH:
                apps["open"] = end
            elif len(stack) == depth + 1 and tuple(stack[:depth]) == APPS_PATH:
                per_app.setdefault(stack[-1], {})["open"] = end
        else:
            if not stack:
                raise SteamConfigError("Steam configuration is malformed: unbalanced braces")
            if len(stack) == depth + 1 and tuple(stack[:depth]) == APPS_PATH:
                per_app.setdefault(stack[-1], {})["close"] = start
            elif tuple(stack) == APPS_PATH:
                apps["close"] = start
            stack.pop()
    if stack:
        raise SteamConfigError("Steam configuration is malformed: unbalanced braces")
    return apps, per_app


def _set_many(text: str, wanted: dict[str, str]) -> str:
    """Set several apps' LaunchOptions in one pass, edits applied back to front."""
    apps, per_app = _locate_apps(text)
    if "open" not in apps:
        raise SteamConfigError("this Steam profile has no apps section yet")
    edits: list[tuple[int, int, str]] = []
    new_blocks = []
    inner = _indent_before(text, apps["close"]) + "\t"
    for appid, options in wanted.items():
        found = per_app.get(appid.lower(), {})
        if "value" in found:
            start, end, _old = found["value"]
            edits.append((start, end, _quote(options)))
        elif "open" in found:
            app_inner = _indent_before(text, found["close"]) + "\t"
            edits.append((found["open"], found["open"], f"\n{app_inner}\"LaunchOptions\"\t\t{_quote(options)}"))
        else:
            new_blocks.append(
                f"\n{inner}{_quote(appid)}\n{inner}{{\n"
                f"{inner}\t\"LaunchOptions\"\t\t{_quote(options)}\n{inner}}}"
            )
    if new_blocks:
        edits.append((apps["open"], apps["open"], "".join(new_blocks)))
    for start, end, replacement in sorted(edits, key=lambda edit: edit[0], reverse=True):
        text = text[:start] + replacement + text[end:]
    return text


def add_dll_override_to_library(dll: str = "dxgi", *, home: Path | None = None,
                                proc: Path = Path("/proc")) -> dict:
    """Write ``dll=n,b`` into every installed game of every Steam profile.

    Each profile's file is read once, changed in one pass, read back to check
    every game got exactly what was meant, backed up once and replaced in one
    step: a failure leaves it as it was.
    """
    if not re.fullmatch(r"[A-Za-z0-9_.-]+", dll):
        raise ValueError("Invalid DLL name.")
    if steam_running(proc):
        raise ActionNeeded("Close Steam completely first (Steam > Exit), then try again: Steam rewrites its settings when it closes.")
    games = installed_steam_games(home)
    if not games:
        raise RuntimeError("No installed Steam game was found.")
    files = localconfig_files(home)
    if not files:
        raise RuntimeError("No Steam profile was found in this home folder.")
    changed_games: set[str] = set()
    already: set[str] = set()
    backups = []
    for path in files:
        try:
            original = path.read_text(encoding="utf-8")
            apps, per_app = _locate_apps(original)
        except (OSError, UnicodeDecodeError, SteamConfigError):
            continue  # a profile this module cannot read is left alone
        if "open" not in apps:
            continue  # a profile that never ran a game
        wanted = {}
        for game in games:
            before = per_app.get(game["appid"], {}).get("value", (0, 0, ""))[2]
            after = merge_dll_override(before, dll)
            if after == before and "value" in per_app.get(game["appid"], {}):
                already.add(game["appid"])
            else:
                wanted[game["appid"]] = after
        if not wanted:
            continue
        updated = _set_many(original, wanted)
        _apps, check = _locate_apps(updated)
        if any(check.get(appid, {}).get("value", (0, 0, None))[2] != options for appid, options in wanted.items()):
            raise SteamConfigError(f"{path}: the change could not be read back; nothing was written")
        backup = path.with_name(path.name + BACKUP_SUFFIX + time.strftime("%Y%m%d-%H%M%S"))
        shutil.copy2(path, backup)
        temporary = path.with_name(path.name + ".bc250-tmp")
        temporary.write_text(updated, encoding="utf-8")
        os.replace(temporary, path)
        backups.append(str(backup))
        changed_games.update(wanted)
    return {
        "dll": dll,
        "games": len(games),
        "changed": len(changed_games),
        "already": len(already - changed_games),
        "backups": backups,
    }


# ----------------------------------------------------------- CompatToolMapping

COMPAT_PATH = ("installconfigstore", "software", "valve", "steam", "compattoolmapping")
_STEAM_PATH = COMPAT_PATH[:-1]
_BUILTIN_PROTON_TOOLS = frozenset({
    "proton_experimental",
    "proton_hotfix",
    "proton_9",
    "proton_8",
    "proton_7",
    "steamlinuxruntime_sniper",
})


def steam_config_files(home: Path | None = None) -> list[Path]:
    """Global ``config/config.vdf`` files for each Steam root of this user."""
    files: list[Path] = []
    for root in steam_roots(home):
        path = root / "config" / "config.vdf"
        if path.is_file() and path not in files:
            files.append(path)
    return files


def installed_compat_tools(home: Path | None = None) -> set[str]:
    """Internal names of custom compatibility tools installed for Steam."""
    base_home = home or Path.home()
    folders = [
        base_home / ".local/share/Steam/compatibilitytools.d",
        base_home / ".steam/root/compatibilitytools.d",
        base_home / ".steam/steam/compatibilitytools.d",
        base_home / ".var/app/com.valvesoftware.Steam/data/Steam/compatibilitytools.d",
        Path("/usr/share/steam/compatibilitytools.d"),
    ]
    for root in steam_roots(home):
        folders.append(root / "compatibilitytools.d")
    names = set(_BUILTIN_PROTON_TOOLS)
    seen: set[Path] = set()
    for folder in folders:
        try:
            resolved = folder.resolve()
        except OSError:
            continue
        if resolved in seen or not resolved.is_dir():
            continue
        seen.add(resolved)
        for child in resolved.iterdir():
            if not child.is_dir():
                continue
            names.add(child.name)
            manifest = child / "compatibilitytool.vdf"
            if manifest.is_file():
                try:
                    raw = manifest.read_text(encoding="utf-8", errors="replace")
                    for match in re.finditer(r'"compat_tools"\s*\{\s*"([^"]+)"', raw):
                        names.add(match.group(1))
                except OSError:
                    continue
    return names


def _locate_compat_tool(text: str, appid: str) -> dict:
    """Locate ``CompatToolMapping/<appid>/name`` and its enclosing blocks."""
    app_path = (*COMPAT_PATH, str(appid).lower())
    found: dict = {}
    stack: list[str] = []
    key: str | None = None
    last_key_span: tuple[int, int] | None = None
    block_key_spans: list[tuple[int, int] | None] = []
    for kind, start, end, value in _tokens(text):
        if kind == "str":
            if key is None:
                key = value
                last_key_span = (start, end)
                continue
            if tuple(stack) == app_path and key.lower() == "name":
                found["name"] = (start, end, value)
            key = None
            last_key_span = None
        elif kind == "{":
            if key is None:
                raise SteamConfigError("Steam configuration is malformed: a block without a name")
            stack.append(key.lower())
            block_key_spans.append(last_key_span)
            key = None
            last_key_span = None
            if tuple(stack) == _STEAM_PATH:
                found["steam_open"] = end
            elif tuple(stack) == COMPAT_PATH:
                found["mapping_open"] = end
            elif tuple(stack) == app_path:
                found["app_open"] = end
                if block_key_spans[-1] is not None:
                    found["app_key_start"] = block_key_spans[-1][0]
        else:
            if not stack:
                raise SteamConfigError("Steam configuration is malformed: unbalanced braces")
            if tuple(stack) == app_path:
                found["app_close"] = start
                found["app_block_end"] = end
            elif tuple(stack) == COMPAT_PATH:
                found["mapping_close"] = start
            elif tuple(stack) == _STEAM_PATH:
                found["steam_close"] = start
            stack.pop()
            block_key_spans.pop()
    if stack:
        raise SteamConfigError("Steam configuration is malformed: unbalanced braces")
    return found


def read_all_compat_tools(text: str) -> dict[str, str]:
    """Every app's assigned Proton tool from ``config.vdf``: ``{appid: name}``."""
    tools: dict[str, str] = {}
    stack: list[str] = []
    key: str | None = None
    depth = len(COMPAT_PATH)
    for kind, _start, _end, value in _tokens(text):
        if kind == "str":
            if key is None:
                key = value
                continue
            if (len(stack) == depth + 1 and tuple(stack[:depth]) == COMPAT_PATH
                    and key.lower() == "name" and value):
                tools[stack[depth]] = value
            key = None
        elif kind == "{":
            if key is None:
                raise SteamConfigError("Steam configuration is malformed: a block without a name")
            stack.append(key.lower())
            key = None
        else:
            if not stack:
                raise SteamConfigError("Steam configuration is malformed: unbalanced braces")
            stack.pop()
    if stack:
        raise SteamConfigError("Steam configuration is malformed: unbalanced braces")
    return tools


def read_compat_tool(text: str, appid: str) -> str:
    value = _locate_compat_tool(text, appid).get("name")
    return value[2] if value else ""


def set_compat_tool(text: str, appid: str, tool_name: str) -> str:
    """Update, insert or clear ``CompatToolMapping/<appid>`` in ``config.vdf``."""
    tool_name = str(tool_name or "").strip()
    found = _locate_compat_tool(text, appid)
    if not tool_name:
        if "app_key_start" in found and "app_block_end" in found:
            start = found["app_key_start"]
            line_start = text.rfind("\n", 0, start)
            if line_start != -1 and not text[line_start + 1:start].strip():
                start = line_start
            return text[:start] + text[found["app_block_end"]:]
        if "name" in found:
            start, end, _old = found["name"]
            return text[:start] + _quote("") + text[end:]
        return text
    if "name" in found:
        start, end, _old = found["name"]
        return text[:start] + _quote(tool_name) + text[end:]
    if "app_open" in found:
        inner = _indent_before(text, found["app_close"]) + "\t"
        lines = (
            f'\n{inner}"name"\t\t{_quote(tool_name)}'
            f'\n{inner}"config"\t\t""'
            f'\n{inner}"priority"\t\t"250"'
        )
        return text[:found["app_open"]] + lines + text[found["app_open"]:]
    if "mapping_open" in found:
        inner = _indent_before(text, found["mapping_close"]) + "\t"
        block = (
            f"\n{inner}{_quote(str(appid))}\n{inner}{{\n"
            f'{inner}\t"name"\t\t{_quote(tool_name)}\n'
            f'{inner}\t"config"\t\t""\n'
            f'{inner}\t"priority"\t\t"250"\n'
            f"{inner}}}"
        )
        return text[:found["mapping_open"]] + block + text[found["mapping_open"]:]
    if "steam_open" in found:
        inner = _indent_before(text, found["steam_close"]) + "\t"
        block = (
            f'\n{inner}"CompatToolMapping"\n{inner}{{\n'
            f"{inner}\t{_quote(str(appid))}\n{inner}\t{{\n"
            f'{inner}\t\t"name"\t\t{_quote(tool_name)}\n'
            f'{inner}\t\t"config"\t\t""\n'
            f'{inner}\t\t"priority"\t\t"250"\n'
            f"{inner}\t}}\n{inner}}}"
        )
        return text[:found["steam_open"]] + block + text[found["steam_open"]:]
    raise SteamConfigError("Steam config.vdf has no Valve/Steam section.")


def edit_game_compat_tool(
    appid: str,
    tool_name: str,
    *,
    home: Path | None = None,
    proc: Path = Path("/proc"),
) -> dict:
    """Atomically set or clear a game's Proton tool in ``config/config.vdf``."""
    appid = str(appid).strip()
    if not re.fullmatch(r"[0-9]+", appid):
        raise ValueError("Invalid Steam app id.")
    cleaned = str(tool_name or "").strip()
    if cleaned and (len(cleaned) > 128 or not re.fullmatch(r"[A-Za-z0-9_. +-]+", cleaned)):
        raise ValueError("Invalid Proton compatibility tool name.")
    if steam_running(proc):
        raise ActionNeeded(
            "Close Steam completely first (Steam > Exit), then try again: Steam rewrites its configuration when it closes."
        )
    files = steam_config_files(home)
    if not files:
        raise RuntimeError("No Steam config.vdf was found in this home folder.")
    pending = []
    for path in files:
        text = path.read_text(encoding="utf-8")
        try:
            before = read_compat_tool(text, appid)
            if before == cleaned:
                continue
            updated = set_compat_tool(text, appid, cleaned)
            if read_compat_tool(updated, appid) != cleaned:
                raise SteamConfigError("The Proton compatibility tool could not be read back.")
            pending.append((path, text, updated, before, cleaned))
        except SteamConfigError as error:
            raise SteamConfigError(f"{path}: {error}") from error
    changed = []
    for path, text, updated, before, after in pending:
        if steam_running(proc) or path.read_text(encoding="utf-8") != text:
            raise ActionNeeded("Steam settings changed while preparing this action. Close Steam and try again.")
        backup = path.with_name(path.name + BACKUP_SUFFIX + time.strftime("%Y%m%d-%H%M%S") + f"-{time.time_ns()}")
        shutil.copy2(path, backup)
        temporary = path.with_name(path.name + ".bc250-tmp")
        temporary.write_text(updated, encoding="utf-8")
        os.replace(temporary, path)
        changed.append({"config": str(path), "before": before, "after": after, "backup": str(backup)})
    return {"appid": appid, "compat_tool": cleaned, "changed": changed}


def read_current_steam_game_settings(home: Path | None = None) -> dict[str, dict[str, str]]:
    """Read current LaunchOptions and CompatToolMapping for all configured apps."""
    merged: dict[str, dict[str, str]] = {}
    files = sorted(localconfig_files(home), key=lambda item: item.stat().st_mtime if item.exists() else 0)
    for path in files:
        try:
            options_map = read_all_launch_options(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, SteamConfigError):
            continue
        for appid, opts in options_map.items():
            merged.setdefault(appid, {"launch_options": "", "compat_tool": ""})["launch_options"] = opts
    for path in steam_config_files(home):
        try:
            compat_map = read_all_compat_tools(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, SteamConfigError):
            continue
        for appid, tool in compat_map.items():
            merged.setdefault(appid, {"launch_options": "", "compat_tool": ""})["compat_tool"] = tool
    return merged
