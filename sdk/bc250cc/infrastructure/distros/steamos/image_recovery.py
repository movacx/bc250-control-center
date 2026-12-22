"""SteamOS's own A/B boot selection."""
from __future__ import annotations

import re
import platform
import shlex
import subprocess
from pathlib import Path

BOOTCONF = "/usr/bin/steamos-bootconf"


def _read(*args: str) -> str:
    try:
        result = subprocess.run((BOOTCONF, *args), capture_output=True, text=True, timeout=3)
        return result.stdout.strip() if result.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        return ""


def _build(image: str) -> str:
    if image not in {"A", "B"}:
        return ""
    comment = _read("config", "--image", image, "--get", "comment").removeprefix("comment:").strip()
    # The bootloader may replace the installation's build label with a
    # boot-mode note. Only report an actual build identifier from this field.
    return comment if re.fullmatch(r"[0-9]{4,}(?:[.0-9-]*[0-9])?|[0-9]+\.[0-9]+(?:\.[0-9]+)?", comment) else ""


def inventory(family: str) -> dict:
    if family != "steamos" or not Path(BOOTCONF).is_file():
        return {}
    active = _read("this-image")
    selected = _read("selected-image")
    alternate = {"A": "B", "B": "A"}.get(active, "")
    # Valve's list has one line per slot, with bootability before the letter.
    # The command itself decides whether to accept a switch.
    slots = _read("list-images")
    bootable = [fields[1] for line in slots.splitlines() if len(fields := line.split()) >= 2 and fields[0] == "+"]
    known = re.fullmatch(r"[AB]", selected) and sorted(bootable) == ["A", "B"]
    try:
        detected = platform.freedesktop_os_release()
        running_version = detected.get("VERSION_ID", "") if detected.get("ID") == "steamos" else ""
    except OSError:
        running_version = ""
    return {
        "available": True, "active": active if active in {"A", "B"} else "",
        "selected": selected if selected in {"A", "B"} else "",
        "alternate": alternate, "can_stage": bool(known and selected == active),
        "active_build": running_version or _build(active), "alternate_build": _build(alternate) if known else "",
    }


def command(family: str, action: str) -> str:
    state = inventory(family)
    if not state:
        raise ValueError("SteamOS image recovery is unavailable.")
    if action == "status":
        return f'''set -euo pipefail
sudo -v
sudo {BOOTCONF} list-images
printf "Running image: "
sudo {BOOTCONF} this-image
printf "Selected image: "
sudo {BOOTCONF} selected-image
grep -E '^(VERSION_ID|BUILD_ID)=' /usr/lib/os-release || true
other_root=/dev/disk/by-partsets/other/rootfs
if [[ -b "$other_root" ]] && command -v debugfs >/dev/null; then
    echo "Alternate SteamOS image:"
    sudo debugfs -R 'cat /usr/lib/os-release' "$other_root" 2>/dev/null |
        grep -E '^(VERSION_ID|BUILD_ID)=' || echo "Version metadata unavailable."
else
    echo "Alternate image version metadata unavailable."
fi
'''
    if action not in {"stage", "reboot"}:
        raise ValueError("Unsupported SteamOS image recovery action.")
    if not state["can_stage"]:
        raise ValueError("Could not confirm the running and alternate SteamOS images.")
    active = shlex.quote(state["active"])
    other = shlex.quote(state["alternate"])
    restart = "sudo systemctl reboot" if action == "reboot" else ""
    return f'''set -euo pipefail
sudo -v
[[ "$(sudo {BOOTCONF} this-image)" == {active} ]]
[[ "$(sudo {BOOTCONF} selected-image)" == {active} ]]
sudo {BOOTCONF} list-images | awk -v other={other} '$1 == "+" {{ count++; if ($2 == other) found=1 }} END {{ exit !(found && count == 2) }}'
if systemctl is-active --quiet steamos-update-os.service || systemctl is-active --quiet steamos-update-os.target; then
    echo "A SteamOS update is running. Wait until it finishes." >&2
    exit 1
fi
sudo {BOOTCONF} set-mode reboot-other
sudo {BOOTCONF} config --image {active} --get boot-other | grep -Eq '(^|[[:space:]])1([[:space:]]|$)'
echo "The other SteamOS image is scheduled for the next restart."
{restart}
'''
