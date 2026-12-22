"""Control Center's memory panel uses Couch 250's backed-up profile workflow."""

from __future__ import annotations

import json
import platform
import re
import shlex
import subprocess
import tomllib
from pathlib import Path

from bc250cc.infrastructure.accessories._shared import download_and_verify, shell_header
from bc250cc.shared.errors import ActionNeeded

SOURCE = "https://github.com/zoonosis/couch250"
VERSION = "0.3.0"
PACKAGE = f"couch250-{VERSION}-1-x86_64.pkg.tar.zst"
PACKAGE_DIGEST = "b0461f2a0f3862ba9c8a19ad8aa6b03df2df8d7b164df0dea9e066ce6014109a"
MEMCFG_SOURCE = (
    "https://raw.githubusercontent.com/fanoush/bc250_memcfg/222420fbaeedadb7894fb0a782bdb61fa7b084af/main.cpp"
)
MEMCFG_DIGEST = "6a3814ba14ede8c442d68b53dfc90a6fe1c9fa9a8e92905115496536fdac9679"
CLI = Path("/usr/bin/couch250-ctl")
MEMCFG = (Path("/usr/bin/bc250memcfg"), Path("/usr/local/bin/bc250memcfg"))
PROFILE_ID = re.compile(r"[a-z0-9][a-z0-9_-]{0,31}")
PROFILE_FIELDS = (
    "id", "label", "description", "uma_mb", "swappiness", "compaction_proactiveness",
    "watermark_scale_factor", "kernel_params", "zram", "zswap", "disk_swap",
)


def _read(path: str) -> str:
    try:
        return Path(path).read_text(encoding="utf-8").strip()
    except OSError:
        return ""


def availability(distro_id: str) -> dict:
    supported = distro_id in {"cachyos", "cachy"} and platform.machine() == "x86_64"
    grub = Path("/boot/grub/grub.cfg").is_file() and any(
        token.startswith("BOOT_IMAGE=") for token in _read("/proc/cmdline").split()
    )
    return {
        "supported": supported, "grub": grub,
        "board": _read("/sys/class/dmi/id/board_name") == "AMD BC-250",
        "installed": CLI.is_file(), "memcfg": any(path.is_file() for path in MEMCFG),
    }


def _require_supported(distro_id: str) -> dict:
    info = availability(distro_id)
    if not (info["supported"] and info["grub"] and info["board"]):
        raise ActionNeeded("Couch 250 memory profiles require a BC-250 running CachyOS through GRUB.")
    return info


def inventory(distro_id: str) -> dict:
    info = _require_supported(distro_id)
    if not info["installed"]:
        return {**info, "profiles": [], "status": {}}
    profiles = _query("list-profiles")
    status = _query("status")
    if not isinstance(profiles, list) or not isinstance(status, dict):
        raise RuntimeError("Couch 250 returned an unsupported profile format.")
    return {
        **info,
        "profiles": [profile for profile in profiles if isinstance(profile, dict)
                     and PROFILE_ID.fullmatch(str(profile.get("id", "")))],
        "status": status,
    }


def _query(action: str):
    result = subprocess.run(
        [str(CLI), action, "--json"], capture_output=True, text=True, timeout=8, check=False,
    )
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or "Couch 250 could not read its profile state.")
    return json.loads(result.stdout)


def _install_command(info: dict) -> str:
    lines = shell_header(f"Couch 250 {VERSION} · memory profiles")
    lines.append('export PATH=/usr/bin:/bin:/usr/sbin:/sbin')
    if not info["installed"]:
        lines += download_and_verify(f"{SOURCE}/releases/download/v{VERSION}/{PACKAGE}", PACKAGE, PACKAGE_DIGEST)
        lines += [
            # The upstream rename script also matches Control Center's own
            # bc250-memory names. Install the verified package without that migration.
            'if pacman -Qq bc250-memory >/dev/null 2>&1; then'
            " echo 'ERROR: an older standalone bc250-memory package needs the upstream migration first.'; exit 65; fi",
            f'sudo pacman -U --needed --noscriptlet "$bc250_stage/{PACKAGE}"',
            'sudo install -d -m 0755 /var/lib/couch250/backups',
            'rm -rf -- "$bc250_stage"',
            'trap - EXIT',
        ]
    if not info["memcfg"]:
        lines += [
            "command -v gcc >/dev/null 2>&1 || sudo pacman -S --needed gcc",
            *download_and_verify(MEMCFG_SOURCE, "main.cpp", MEMCFG_DIGEST),
            'gcc -Os "$bc250_stage/main.cpp" -o "$bc250_stage/bc250memcfg"',
            'if [ ! -e /usr/bin/bc250memcfg ] && [ ! -e /usr/local/bin/bc250memcfg ]; then',
            '  sudo install -o root -g root -m 0755 "$bc250_stage/bc250memcfg" /usr/local/bin/bc250memcfg',
            'fi',
        ]
    lines.append(f"{CLI} selftest")
    return "\n".join(lines)


def command(distro_id: str, action: str, *, profile_id: str = "", document: str = "") -> str:
    info = _require_supported(distro_id)
    if action == "install":
        return _install_command(info)
    if not info["installed"] or not info["memcfg"]:
        raise ActionNeeded("Prepare Couch 250 and bc250memcfg first.")
    header = shell_header("Couch 250 · memory profiles")
    header.append("export PATH=/usr/bin:/bin:/usr/sbin:/sbin")
    if action == "launch":
        return "\n".join([*header, "/usr/bin/couch250 --show --page=launch"])
    if action == "apply" and PROFILE_ID.fullmatch(profile_id):
        return "\n".join([*header, f"{CLI} apply {shlex.quote(profile_id)}"])
    if action == "delete" and PROFILE_ID.fullmatch(profile_id):
        return "\n".join([*header, f"{CLI} delete-profile {shlex.quote(profile_id)}"])
    if action == "restore":
        return "\n".join([*header, f"{CLI} restore"])
    if action == "save":
        if len(document.encode()) > 65536 or any(ord(c) < 32 and c not in "\n\r\t" for c in document):
            raise ValueError("Invalid Couch 250 profile text.")
        data = tomllib.loads(document)
        if not PROFILE_ID.fullmatch(str(data.get("id", ""))):
            raise ValueError("Use a profile ID with 1 to 32 lowercase letters, digits, hyphens or underscores.")
        # The upstream helper validates each allowed field before writing it.
        # Pass no positional argument so couch250-ctl reads the TOML from stdin
        # (its CLI rejects "-" as an unknown option flag).
        return "\n".join([*header, f"printf '%s' {shlex.quote(document)} | {CLI} install-profile"])
    raise ValueError("Unsupported Couch 250 memory action.")


def profile_template(profile: dict) -> str:
    """Create a custom profile from the selected one using Couch 250's schema."""
    parts, tables = [], []
    for key in PROFILE_FIELDS:
        if key not in profile:
            continue
        value = profile[key]
        if key == "id":
            value = f"{value[:25]}-custom"
        if isinstance(value, dict):
            lines = [f"{json.dumps(name, ensure_ascii=False)} = {json.dumps(setting, ensure_ascii=False)}"
                     for name, setting in value.items() if type(setting) in {int, str, bool}]
            tables.append(f"[{key}]\n" + "\n".join(lines))
        elif type(value) in {str, int, bool}:
            parts.append(f"{key} = {json.dumps(value, ensure_ascii=False)}")
    return "\n".join(parts) + "\n\n" + "\n\n".join(tables) + "\n"
