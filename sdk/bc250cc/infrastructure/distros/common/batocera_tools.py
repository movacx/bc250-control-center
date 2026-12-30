"""Explicit Batocera community installer actions and reversible service ownership."""
from __future__ import annotations

import shlex
import shutil
from pathlib import Path

from bc250cc.infrastructure.accessories._shared import (
    download_and_verify,
    shell_header,
    tool_context,
)

REPOSITORY = "tmghd272/bc250-batocera-tools"
REVISION = "0321f77aa4a9bc5d1b1356f7932b5b8e89b50e57"
SOURCE = f"https://raw.githubusercontent.com/{REPOSITORY}/{REVISION}"
TOOLS = {
    "governor": ("governor_smu", "cyan_skillfish_governor_smu", "cyan-skillfish-governor",
                 "291baad95e8a65722a309bdcd85ce86dd030e4c88417632a3623efcb9c050f1a", ()),
    "cu": ("cu-manager", "bc250_cu_manager", "bc250-cu-manager",
           "70475e70147a2bb41fde956482b85abeaa785a54dcc623cdba681170fa5527f6",
           ("/etc/bc250-cu-live-manager.conf", "/usr/bin/cu-menu",
            "/userdata/system/services/bc250-cu-live-manager", "/userdata/system/services/bc250-cu-manager")),
    "smu": ("smu-oc", "bc250_smu_oc", "bc250-smu-oc",
            "31d51d6f2337a033f8c704433a3d3cef28e27076288d9d4ab6f6d10570d401cb",
            ("/etc/bc250-smu-oc.conf", "/usr/bin/stress", "/usr/bin/bc250-apply", "/usr/bin/bc250-reset",
             "/usr/bin/bc250-detect")),
    "cores": ("8core", "bc250_8core", "bc250-8core",
              "c7e76ee364ba763c936c0530892d0c642383fbe60aa3e79eabdc0fd72a88ad3b", ("/usr/bin/bc250-8core",)),
}
ROOT = Path("/userdata/system")


def inventory(distro_id: str) -> dict:
    if distro_id != "batocera":
        return {}
    return {
        "available": shutil.which("batocera-services") is not None and ROOT.is_dir(),
        "tools": {
            key: {"installed": (ROOT / "services" / service).is_file(),
                  "managed": (ROOT / "bc250-control-center" / f"{key}.managed").is_file(),
                  "interrupted": (ROOT / "bc250-control-center" / f"{key}.managed.in-progress").is_dir()}
            for key, (_, service, _, _, _) in TOOLS.items()
        },
    }


def _reviewed_sources(tool: str, installer: str) -> list[str]:
    """Freeze the auxiliary source URLs in the verified upstream scripts."""
    edits = {
        "cu": (
            ("WinnieLV/bc250-cu-live-manager/main/", "WinnieLV/bc250-cu-live-manager/a929085d791f126ce76a60eb609610820fb08066/"),
            (f"{REPOSITORY}/raw/main/", f"{REPOSITORY}/raw/{REVISION}/"),
        ),
        "smu": (
            ("bc250-collective/bc250_smu_oc/tarball/main", "bc250-collective/bc250_smu_oc/tarball/17294cb495cf80bbd27254c711af4742c979d951"),
            (f"{REPOSITORY}/raw/main/", f"{REPOSITORY}/raw/{REVISION}/"),
        ),
    }
    return [
        f'sed -i {shlex.quote(f"s|{old}|{new}|g")} "$bc250_stage/{installer}"'
        for old, new in edits.get(tool, ())
    ]


def command(distro_id: str, tool: str, action: str) -> str:
    if distro_id != "batocera" or tool not in TOOLS or action not in {"install", "remove"}:
        raise ValueError("Unsupported Batocera operation.")
    source, service, directory, digest, links = TOOLS[tool]
    installer = f"batocera-install-{source}.sh"
    aliases = list(links)
    if tool == "governor":
        aliases.append("/userdata/system/services/cyan-skillfish-governor")
    args = " ".join(shlex.quote(path) for path in aliases)
    lines = shell_header("BC250 · Batocera")
    lines += [
        tool_context("BC250_TOOL_BATOCERA"),
        'test "$(id -u)" = 0 || { echo "Run this workflow from the Batocera administrator session."; exit 1; }',
        'command -v batocera-services >/dev/null',
        'mountpoint -q /userdata || { echo "The Batocera userdata partition is not mounted."; exit 1; }',
        'install -d /userdata/system/services',
        'test "$(cat /sys/class/dmi/id/board_name)" = "AMD BC-250"',
        f'service={service}', f'payload=/userdata/system/{directory}', f'marker=/userdata/system/bc250-control-center/{tool}.managed',
        'svc=/userdata/system/services/$service',
        'install -d -m 0700 /userdata/system/bc250-control-center',
        'exec 9>/userdata/system/bc250-control-center/services.lock',
        'flock -x 9',
    ]
    cleanup = f'''
for link in {args}; do
    if [[ -L "$link" ]]; then
        target=$(readlink "$link")
        case "$target" in "$payload"/*) rm -- "$link";; esac
    fi
done
''' if args else ""
    if action == "remove":
        return "\n".join([*lines, '''test ! -L "$marker"
[[ -f "$marker" || ( -d "$marker.in-progress" && ! -L "$marker.in-progress" ) ]]
if [[ -f "$svc" ]]; then
    batocera-services stop "$service"
    batocera-services disable "$service"
fi
backup=$(mktemp -d /userdata/system/bc250-control-center/removed.XXXXXX)
[[ ! -e "$svc" ]] || mv -- "$svc" "$backup/service"
[[ ! -e "$payload" ]] || mv -- "$payload" "$backup/payload"
''', cleanup, 'rm -f -- "$marker"', 'if [[ -d "$marker.in-progress" ]]; then rmdir "$marker.in-progress"; fi', 'echo "Service removed. Previous files: $backup. Power off and back on to clear boot-time hardware settings."'])
    return "\n".join([
        *lines, f'''for file in "$svc" "$payload" "$marker" "$marker.in-progress" {args}; do
    if [[ -e "$file" || -L "$file" ]]; then
        echo "Existing installation found at $file. Remove it with the tool that installed it first."
        exit 1
    fi
done''',
        *download_and_verify(f"{SOURCE}/{installer}", installer, digest),
        *_reviewed_sources(tool, installer),
        'mkdir "$marker.in-progress"',
        f'''rollback_batocera() {{
    status=$?
    if (( status != 0 )); then
        if [[ -f "$svc" ]]; then
            batocera-services stop "$service" || true
            batocera-services disable "$service" || true
        fi
        backup=$(mktemp -d /userdata/system/bc250-control-center/failed.XXXXXX) || return "$status"
        [[ ! -e "$svc" ]] || mv -- "$svc" "$backup/service" || return "$status"
        [[ ! -e "$payload" ]] || mv -- "$payload" "$backup/payload" || return "$status"
        {cleanup}
    fi
    rmdir "$marker.in-progress"
    rm -rf -- "$bc250_stage"
}}
trap rollback_batocera EXIT''',
        f'bash "$bc250_stage/{installer}"',
        *(['rm -f -- "$payload/autoreboot"'] if tool == "cores" else []),
        'test -x "$svc"',
        'touch "$marker"',
    ])
