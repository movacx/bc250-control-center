"""Dolby Digital 5.1 over HDMI/DisplayPort: AC-3 encoded in real time.

HDMI audio carries 5.1 as plain PCM only when the receiver accepts
multichannel PCM; many soundbars and older receivers only take a compressed
stream. ALSA's ``a52`` plugin (alsa-plugins, encoding with FFmpeg's
libavcodec) turns six channels into an AC-3 stream, and PipeWire ships the
profile set that routes the HDMI ports through it (``hdmi-ac3.conf``, from
PulseAudio). What no system does on its own is pick that profile set for the
BC-250's audio function (PCI 1002:13ff).

This follows keyboardspecialist/bc250-steamos's hdmi-ac3 (public domain),
itself based on rpf16rj/bc250-steamos-real-toolkit's guide: a udev property
and a WirePlumber rule select the profile set, the HDMI sink stays open
between sounds (a receiver relocks on every new stream) and the encoder
buffers one 1536-sample AC-3 frame before playback starts. On top of it:
its own file names, every distribution with PipeWire and WirePlumber 0.5,
the distribution's packages for the encoder, and the start delay matched by
node name: through the a52 plugin a node reports an empty ``alsa.name``, so
the ``alsa.name`` match both toolkits used never fired (rpf16rj's later
guide; the sink then fails with EPIPE whenever a sound starts).

The encoder's ALSA definition (60-a52-encoder.conf) is linked into
/etc/alsa/conf.d by every distribution's package that was checked (Arch,
Manjaro, Fedora 42 to 44, Debian 12 and 13, Ubuntu 24.04 to 26.04); it is
only linked here when nothing defines ``pcm.a52`` and the path is free.
"""

from __future__ import annotations

import os
import re
import shlex
import shutil
from pathlib import Path

from bc250cc.infrastructure.distros.steamos.steamos_readonly import (
    STEAMOS_PASSWORD_GUARD,
)

from ._shared import command_output, shell_header

REFERENCE = "https://github.com/keyboardspecialist/bc250-steamos/tree/main/hdmi-ac3"
MARKER_PREFIX = "# Managed by BC250 Control Center"
MARKER = f"{MARKER_PREFIX}: HDMI AC-3 audio"
UDEV_RULE = Path("/etc/udev/rules.d/91-bc250-control-center-hdmi-ac3.rules")
WIREPLUMBER_NAME = "90-bc250-control-center-hdmi-ac3.conf"
KEEP_FILE = Path("/etc/atomic-update.conf.d/bc250-control-center-ac3.conf")
PROFILE_SET = Path("/usr/share/alsa-card-profile/mixer/profile-sets/hdmi-ac3.conf")
A52_SOURCE = Path("/usr/share/alsa/alsa.conf.d/60-a52-encoder.conf")
A52_LINK = Path("/etc/alsa/conf.d/60-a52-encoder.conf")
#: Written next to the link Control Center made, so removing takes back only
#: what it added (a distribution package may own the same path).
A52_LINK_RECORD = Path("/etc/bc250-control-center/hdmi-ac3-a52-link")
A52_PLUGIN_DIRS = ("/usr/lib/alsa-lib", "/usr/lib64/alsa-lib", "/usr/lib/x86_64-linux-gnu/alsa-lib")
A52_PLUGIN = "libasound_module_pcm_a52.so"
AUDIO_VENDOR, AUDIO_DEVICE = "0x1002", "0x13ff"
#: keyboardspecialist's toolkit switches the same profile on; never both.
FOREIGN_SYSTEM = (
    Path("/etc/udev/rules.d/91-bc250-hdmi-ac3.rules"),
    # MastaG's bc250-dual-audio package: its own permanent 5.1 output.
    Path("/usr/share/bc250-dual-audio"),
    # The SteamOS Real Toolkit (rpf16rj): its AC-3 udev rule and profile set,
    # and its dual-output audio, which encodes AC-3 the same way.
    Path("/etc/udev/rules.d/91-ac3-audio.rules"),
    Path("/usr/share/alsa-card-profile/mixer/profile-sets/bc250-hdmi-ac3.conf"),
    Path("/etc/alsa/conf.d/61-bc250-a52.conf"),
)
FOREIGN_USER_NAME = "90-bc250-hdmi-ac3.conf"
#: The encoder and the FFmpeg library it encodes with, per distribution.
#: Fedora ships the plugin on its own; Debian folds it into the plugins
#: package and older Ubuntu releases kept it apart as -extra.
PACKAGES = {
    "arch": ("alsa-plugins", "ffmpeg"),
    "manjaro": ("alsa-plugins", "ffmpeg"),
    "cachyos": ("alsa-plugins", "ffmpeg"),
    "fedora": ("alsa-plugins-a52",),
    "bazzite": ("alsa-plugins-a52",),
    "debian": ("libasound2-plugins",),
    "ubuntu": ("libasound2-plugins", "libasound2-plugins-extra"),
}
#: SteamOS ships the encoder, FFmpeg and the profile set in its image.
FAMILIES = frozenset(PACKAGES) | {"steamos"}
MIN_WIREPLUMBER = (0, 5)

UDEV_TEXT = f"""{MARKER}
# The BC-250's HDMI/DisplayPort audio function; card numbers change between boots.
SUBSYSTEM=="sound", KERNEL=="card*", ATTRS{{vendor}}=="{AUDIO_VENDOR}", ATTRS{{device}}=="{AUDIO_DEVICE}", ENV{{ACP_PROFILE_SET}}="hdmi-ac3.conf"
"""

WIREPLUMBER_TEXT = f"""{MARKER}
monitor.alsa.rules = [
  {{
    matches = [
      {{
        device.name = "~alsa_card.pci-.*"
        device.vendor.id = "{AUDIO_VENDOR}"
        device.product.id = "{AUDIO_DEVICE}"
      }}
    ]
    actions = {{
      update-props = {{
        device.description = "HDMI / DisplayPort"
        api.acp.disable-pro-audio = true
        device.profile-set = "hdmi-ac3.conf"
      }}
    }}
  }}
  {{
    # A receiver relocks on every new stream; keep the HDMI sink open for an hour.
    matches = [ {{ node.name = "~alsa_output.pci-.*hdmi.*" }} ]
    actions = {{ update-props = {{ session.suspend-timeout-seconds = 3600 }} }}
  }}
  {{
    # One AC-3 frame (1536 samples) buffered before playback starts. Matched
    # by node name: through the a52 plugin alsa.name is empty.
    matches = [ {{ node.name = "~alsa_output.pci-.*hdmi-ac3-surround.*" }} ]
    actions = {{ update-props = {{ api.alsa.start-delay = 1536 }} }}
  }}
]
"""

#: Finds the BC-250's card and switches it between its stereo and AC-3
#: profiles. ``bc250_select <ac3|stereo>``: the AC-3 profile of the port the
#: stereo profile was on (hdmi-stereo-extra1 -> hdmi-ac3-surround-extra1), so
#: the sound stays on the same output.
_SELECT = r"""bc250_cards=""
# pactl's output is read whole first: under pipefail, an awk that stops early
# would kill pactl with SIGPIPE and the whole selection with it.
bc250_read_cards() { bc250_cards="$(pactl list cards 2>/dev/null || true)"; }
bc250_card() {
  local detected=""
  detected="$(awk '
    /^Card #/ { name = "" }
    /^[[:space:]]+Name:/ { name = $2 }
    (tolower($0) ~ /device\.product\.id = "(0x)?13ff"/ || tolower($0) ~ /alsa\.components = "hda:1002aa01/) && name != "" && found == "" { found = name }
    END { if (found != "") print found }' <<<"$bc250_cards")"
  if [ -n "$detected" ]; then
    printf '%s\n' "$detected"
    return 0
  fi
  # Fallback via sysfs PCI IDs (1002:13ff) matched against alsa_card.pci-<bdf>
  local pci bdf
  for pci in /sys/bus/pci/devices/*; do
    if [ "$(cat "$pci/vendor" 2>/dev/null || true)" = "0x1002" ] && \
       [ "$(cat "$pci/device" 2>/dev/null || true)" = "0x13ff" ]; then
      bdf="$(basename "$pci" | tr ':.' '_')"
      detected="$(awk -v want="alsa_card.pci-$bdf" '/^[[:space:]]+Name:/ && $2 == want { print $2; exit }' <<<"$bc250_cards")"
      if [ -n "$detected" ]; then
        printf '%s\n' "$detected"
        return 0
      fi
    fi
  done
}
bc250_active_profile() {
  awk -v target="$1" '
    /^Card #/ { selected = 0 }
    /^[[:space:]]+Name:/ { selected = ($2 == target) }
    selected && /^[[:space:]]+Active Profile:/ && found == "" { sub(/^[^:]+:[[:space:]]*/, ""); found = $0 }
    END { if (found != "") print found }' <<<"$bc250_cards"
}
# "<profile> <yes|no|unknown>" for each output profile of one kind.
bc250_profiles() {
  awk -v target="$1" -v kind="$2" '
    /^Card #/ { selected = 0 }
    /^[[:space:]]+Name:/ { selected = ($2 == target) }
    selected && $1 ~ ("^output:" kind "(-extra[0-9]+)?:$") {
      state = "unknown"
      if ($0 ~ /available: yes/) state = "yes"
      else if ($0 ~ /available: no/) state = "no"
      sub(/:$/, "", $1); print $1, state
    }' <<<"$bc250_cards"
}
# The profile of that kind on the port with this suffix, unless it is "no".
bc250_usable() { bc250_profiles "$1" "$2" | awk -v want="output:$2$3" '$1 == want && $2 != "no" { print $1 }'; }
bc250_output_profile() {
  local card="$1" kind="$2" active suffix target="" name state
  active="$(bc250_active_profile "$card")"
  suffix="$(printf '%s\n' "$active" | sed -n 's/^output:hdmi-[a-z0-9-]*\(-extra[0-9]\+\)$/\1/p')"
  # PipeWire reports the AC-3 profiles' availability as "unknown": the port
  # the sound is on now decides, then any port whose stereo profile is
  # connected, then any profile of the kind that is not unavailable.
  case "$active" in output:hdmi-*) target="$(bc250_usable "$card" "$kind" "$suffix")" ;; esac
  if [ -z "$target" ]; then
    while read -r name state; do
      [ "$state" = yes ] || continue
      target="$(bc250_usable "$card" "$kind" "$(printf '%s\n' "$name" | sed -n 's/^output:hdmi-stereo\(-extra[0-9]\+\)$/\1/p')")"
      [ -n "$target" ] && break
    done <<<"$(bc250_profiles "$card" hdmi-stereo)"
  fi
  if [ -z "$target" ]; then
    target="$(bc250_profiles "$card" "$kind" | awk '$2 != "no" && found == "" { found = $1 } END { if (found != "") print found }')"
  fi
  printf '%s\n' "$target"
}
bc250_select() {
  local -x LC_ALL=C
  local want="$1" card="" target="" kind sink sinks attempt
  if ! pactl info >/dev/null 2>&1; then
    echo "ERROR: cannot connect to the session audio server. Check pipewire-pulse or PulseAudio and the user session; HDMI card detection was not attempted."
    return 1
  fi
  if [ "$want" = ac3 ]; then kind="hdmi-ac3-surround"; else kind="hdmi-stereo"; fi
  # WirePlumber can expose the card before its HDMI profiles are ready.
  for ((attempt=0; attempt<15; attempt++)); do
    bc250_read_cards
    card="$(bc250_card)"
    if [ -n "$card" ]; then
      target="$(bc250_output_profile "$card" "$kind")"
      [ -n "$target" ] && break
    fi
    sleep 1
  done
  [ -n "$card" ] || { echo "ERROR: the BC-250 HDMI/DisplayPort audio card was not found."; return 1; }
  if [ -z "$target" ]; then
    echo "ERROR: no connected HDMI/DisplayPort output offers the requested $kind profile."
    if [ "$want" = ac3 ]; then
      echo "ERROR: Turn on the AC-3 receiver and retry after reconnecting HDMI, or select Remove to restore stereo."
    fi
    return 1
  fi
  if ! pactl set-card-profile "$card" "$target"; then
    echo "ERROR: the audio server rejected the $target profile."
    return 1
  fi
  sink="alsa_output.${card#alsa_card.}.${target#output:}"
  for ((attempt=0; attempt<5; attempt++)); do
    sinks="$(pactl list sinks short 2>/dev/null || true)"
    if awk -v sink="$sink" '$2 == sink { found=1 } END { exit !found }' <<<"$sinks"; then
      if pactl set-default-sink "$sink"; then
        echo "[INFO] Default output: $sink"
        echo "[INFO] Profile: $target"
        return 0
      fi
    fi
    sleep 1
  done
  echo "ERROR: the profile was selected, but its HDMI output could not be made the default."
  return 1
}"""


def _read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def wireplumber_path() -> Path:
    config = os.environ.get("XDG_CONFIG_HOME") or str(Path.home() / ".config")
    return Path(config) / "wireplumber" / "wireplumber.conf.d" / WIREPLUMBER_NAME


def _foreign_user_path() -> Path:
    return wireplumber_path().with_name(FOREIGN_USER_NAME)


def audio_function_present(root: Path = Path("/sys/bus/pci/devices")) -> bool:
    for device in root.glob("*"):
        if _read(device / "vendor").strip() == AUDIO_VENDOR and _read(device / "device").strip() == AUDIO_DEVICE:
            return True
    return False


def a52_plugin_present(dirs: tuple[str, ...] = A52_PLUGIN_DIRS) -> bool:
    return any((Path(directory) / A52_PLUGIN).is_file() for directory in dirs)


def receiver_takes_ac3(root: Path = Path("/proc/asound")) -> bool:
    """A connected sink whose EDID (ELD) lists AC-3 among its audio formats."""
    for eld in root.glob("card*/eld#*"):
        text = _read(eld)
        if re.search(r"^monitor_present\s+1", text, re.M) and re.search(r"coding_type\s+\S+\s+AC-3", text):
            return True
    return False


def wireplumber_version(output: str | None = None) -> tuple[int, int] | None:
    text = command_output(["wireplumber", "--version"]) if output is None else output
    match = re.search(r"libwireplumber (\d+)\.(\d+)", text)
    return (int(match[1]), int(match[2])) if match else None


def supported(family: str, *, version: tuple[int, int] | None = None,
              audio: bool | None = None) -> tuple[bool, str]:
    family = str(family or "").strip().lower()
    if not (audio if audio is not None else audio_function_present()):
        return False, "The BC-250 HDMI/DisplayPort audio function was not detected."
    if family not in FAMILIES:
        return False, "Offered on SteamOS, Bazzite, Arch, CachyOS, Manjaro, Fedora, Debian and Ubuntu."
    if version is None and not shutil.which("wireplumber"):
        return False, "PipeWire with WirePlumber is required; this system uses another sound server."
    version = version if version is not None else wireplumber_version()
    if version is not None and version < MIN_WIREPLUMBER:
        return False, "WirePlumber 0.5 or newer is required; this release ships an older one."
    if not PROFILE_SET.is_file():
        return False, "PipeWire's AC-3 profile set (hdmi-ac3.conf) is missing on this system."
    return True, ""


def inventory(family: str) -> dict:
    ok, reason = supported(family)
    base = {"supported": ok, "reason": reason, "device": receiver_takes_ac3(), "encoder": a52_plugin_present()}
    if not ok:
        return {**base, "state": "unsupported"}
    ours = UDEV_RULE.is_file() and MARKER_PREFIX in _read(UDEV_RULE) and wireplumber_path().is_file()
    foreign = any(path.exists() for path in FOREIGN_SYSTEM) or _foreign_user_path().is_file()
    if not ours:
        state = "managed-elsewhere" if foreign else "not-installed"
    elif not base["encoder"]:
        # Bazzite layered the encoder into the next deployment.
        state = "reboot-required"
    elif "hdmi-ac3" in command_output(["pactl", "get-default-sink"]):
        state = "active"
    else:
        state = "installed"
    return {**base, "state": state}


def _package_lines(family: str, required: tuple[str, ...] | None = None) -> list[str]:
    packages = " ".join(shlex.quote(item) for item in (
        PACKAGES.get(family, ()) if required is None else required
    ))
    if family in {"arch", "manjaro", "cachyos"}:
        return [f"sudo pacman -S --needed --noconfirm {packages}"]
    if family == "fedora":
        return [f"sudo dnf install -y {packages}"]
    if family in {"debian", "ubuntu"}:
        if required is not None:
            return [
                "sudo apt-get update",
                f"sudo apt-get -o DPkg::Lock::Timeout=120 install -y --no-install-recommends {packages}",
            ]
        # Install what this release offers: -extra only exists on older Ubuntu.
        # No pipe into grep: under pipefail an early grep exit is a SIGPIPE.
        return [
            "sudo apt-get update",
            f"for bc250_package in {packages}; do",
            '  bc250_policy="$(apt-cache policy "$bc250_package" 2>/dev/null || true)"',
            '  case "$bc250_policy" in',
            '    *"Candidate: (none)"*|"") ;;',
            '    *Candidate:*) sudo apt-get -o DPkg::Lock::Timeout=120 install -y --no-install-recommends "$bc250_package" ;;',
            "  esac",
            "done",
        ]
    if family == "bazzite":
        return [
            f"sudo rpm-ostree install --idempotent {packages}",
            "echo 'BC250_REBOOT_REQUIRED=1'",
        ]
    return ["echo 'ERROR: the AC-3 encoder is not part of this SteamOS image.'; exit 69"]


def _prepare_pactl(family: str) -> list[str]:
    """Prepare the audio client before probing the session (R-44eb28f4)."""
    if family == "steamos":
        return [
            "command -v pactl >/dev/null 2>&1 || { echo 'ERROR: pactl is missing from this SteamOS image. Update or repair SteamOS, then retry. No AC-3 configuration was changed.'; exit 69; }",
        ]
    package = "libpulse" if family in {"arch", "manjaro", "cachyos"} else "pulseaudio-utils"
    lines = [
        "if ! command -v pactl >/dev/null 2>&1; then",
        f"  echo '== Installing the audio client (pactl): {package} =='",
        *("  " + line for line in _package_lines(family, required=(package,))),
    ]
    if family == "bazzite":
        lines += [
            "  if ! command -v pactl >/dev/null 2>&1; then",
            "    echo 'OK: the audio client is in the next deployment. Restart, then press Install again. No AC-3 configuration was changed.'",
            "    exit 0",
            "  fi",
        ]
    lines += [
        f"  command -v pactl >/dev/null 2>&1 || {{ echo 'ERROR: pactl is still unavailable after installing {package}. Check the package installation and retry. No AC-3 configuration was changed.'; exit 69; }}",
        "fi",
    ]
    return lines


def _encoder_check() -> str:
    dirs = " ".join(shlex.quote(item) for item in A52_PLUGIN_DIRS)
    return (
        f"bc250_encoder=0; for bc250_dir in {dirs}; do "
        f'[ -f "$bc250_dir/{A52_PLUGIN}" ] && bc250_encoder=1; done'
    )


def _root_script(steamos: bool) -> str:
    """The system half, run once under sudo with the two texts as arguments."""
    record_dir = shlex.quote(str(A52_LINK_RECORD.parent))
    keep = shlex.quote(str(KEEP_FILE))
    rule = shlex.quote(str(UDEV_RULE))
    lines = [
        "set -eu",
        "umask 022",
        f"if [ -e {rule} ] && ! grep -qF {shlex.quote(MARKER_PREFIX)} {rule}; then",
        f"  echo 'ERROR: {UDEV_RULE} belongs to another tool; it was left untouched.'; exit 65",
        "fi",
        f"mkdir -p {shlex.quote(str(UDEV_RULE.parent))}",
        f"printf '%s' \"$1\" > {rule}",
        f"chmod 0644 {rule}",
        # The encoder's ALSA definition, only where nothing defines pcm.a52
        # and the path is free: a file a package owns is never replaced.
        f"if ! grep -qs '^pcm.a52' /etc/alsa/conf.d/*.conf && [ -f {shlex.quote(str(A52_SOURCE))} ] "
        f"&& [ ! -e {shlex.quote(str(A52_LINK))} ] && [ ! -L {shlex.quote(str(A52_LINK))} ]; then",
        f"  install -d -m 0755 /etc/alsa/conf.d {record_dir}",
        f"  ln -s {shlex.quote(str(A52_SOURCE))} {shlex.quote(str(A52_LINK))}",
        f"  printf '%s\\n' {shlex.quote(MARKER)} > {shlex.quote(str(A52_LINK_RECORD))}",
        "fi",
    ]
    if steamos:
        # SteamOS carries the listed /etc files over to the next image.
        lines += [
            f"mkdir -p {shlex.quote(str(KEEP_FILE.parent))}",
            f"printf '%s\\n' {shlex.quote(MARKER)} {shlex.quote(str(UDEV_RULE))} > {keep}",
            # The encoder link only when this application made it.
            f"if [ -f {shlex.quote(str(A52_LINK_RECORD))} ]; then printf '%s\\n' "
            f"{shlex.quote(str(A52_LINK))} {shlex.quote(str(A52_LINK_RECORD))} >> {keep}; fi",
        ]
    lines += [
        "udevadm control --reload-rules",
        "udevadm trigger --subsystem-match=sound || true",
    ]
    return "\n".join(lines)


def _foreign_guard() -> list[str]:
    system = " ".join(shlex.quote(str(path)) for path in FOREIGN_SYSTEM)
    rule = shlex.quote(str(UDEV_RULE))
    return [
        'bc250_wp_dir="${XDG_CONFIG_HOME:-$HOME/.config}/wireplumber/wireplumber.conf.d"',
        f'for bc250_file in {system} "$bc250_wp_dir/{FOREIGN_USER_NAME}"; do',
        '  if [ -e "$bc250_file" ]; then',
        '    echo "ERROR: $bc250_file already switches the AC-3 profile on (another toolkit). Remove that installation first."',
        "    exit 65",
        "  fi",
        "done",
        f"if [ -r {rule} ] && ! grep -qF {shlex.quote(MARKER_PREFIX)} {rule}; then",
        f"  echo 'ERROR: {UDEV_RULE} belongs to another tool; it was left untouched.'; exit 65",
        "fi",
    ]


# OpenRC user services are distinct from system services: audio must stay in
# the logged-in user's session. A desktop-managed instance is reloaded by
# logging in again rather than killing an unknown supervisor's process.
_RESTART_WIREPLUMBER = """bc250_audio_session_restart=0
if [ -d /run/systemd/system ] && command -v systemctl >/dev/null 2>&1; then
  systemctl --user restart wireplumber
elif command -v rc-service >/dev/null 2>&1 && rc-service --user --exists wireplumber >/dev/null 2>&1 \
     && rc-service --user wireplumber status >/dev/null 2>&1; then
  rc-service --user wireplumber restart
else
  bc250_audio_session_restart=1
  echo '[INFO] Audio is managed by the desktop. Log out and back in to reload the saved WirePlumber configuration.'
fi"""


def install_command(family: str) -> str:
    family = str(family or "").strip().lower()
    ok, reason = supported(family)
    if not ok:
        raise RuntimeError(reason)
    steamos = family == "steamos"
    commands = shell_header("HDMI audio · Dolby Digital 5.1 (AC-3)")
    if not receiver_takes_ac3():
        # Not a refusal: a receiver behind a TV or a switch may not report
        # its formats. But a display alone plays an AC-3 stream as silence.
        commands.append(
            "echo '[WARN] The connected display does not list Dolby Digital (AC-3). A monitor or TV "
            "without a decoder plays it as silence; Remove brings stereo back.'"
        )
    commands += [
        "for bc250_command in sudo udevadm awk; do",
        '  command -v "$bc250_command" >/dev/null 2>&1 || { echo "ERROR: $bc250_command is required."; exit 69; }',
        "done",
        *_foreign_guard(),
        *((STEAMOS_PASSWORD_GUARD, "bc250_require_password") if steamos else ()),
        *_prepare_pactl(family),
        "if ! pactl info >/dev/null 2>&1; then",
        "  echo 'ERROR: cannot connect to the session audio server. Start or repair pipewire-pulse (or PulseAudio) in your desktop session, then retry. No AC-3 configuration was changed.'; exit 69",
        "fi",
        _encoder_check(),
        'if [ "$bc250_encoder" = 0 ]; then',
        "  echo '== Installing the AC-3 encoder (ALSA a52 plugin and FFmpeg) =='",
        *("  " + line for line in _package_lines(family)),
        "fi",
        _encoder_check(),
        'echo "== Selecting the AC-3 profile for the BC-250 audio function =="',
        (
            f"sudo sh -c {shlex.quote(_root_script(steamos))} bc250-hdmi-ac3 "
            f"{shlex.quote(UDEV_TEXT)}"
        ),
        'bc250_wp_dir="${XDG_CONFIG_HOME:-$HOME/.config}/wireplumber/wireplumber.conf.d"',
        'mkdir -p "$bc250_wp_dir"',
        f"printf '%s' {shlex.quote(WIREPLUMBER_TEXT)} > \"$bc250_wp_dir/{WIREPLUMBER_NAME}\"",
        'if [ "$bc250_encoder" = 0 ]; then',
        "  echo 'OK: the encoder is in the next deployment. Restart, then press Install again to switch the output to 5.1.'",
        "  exit 0",
        "fi",
        _RESTART_WIREPLUMBER,
        _SELECT,
        'if ! bc250_select ac3; then',
        '  if [ "$bc250_audio_session_restart" = 1 ]; then',
        "    echo 'OK: configuration saved; log out and back in, then run Install again to select AC-3.'; exit 0",
        '  fi',
        '  exit 1',
        'fi',
        "echo 'OK: Dolby Digital 5.1 (AC-3) is the HDMI output. Stereo sources still play as 5.1 from the front speakers.'",
    ]
    return "\n".join(commands)


def _root_remove_script() -> str:
    """The system half of removing: only what carries this application's mark."""
    rule = shlex.quote(str(UDEV_RULE))
    record = shlex.quote(str(A52_LINK_RECORD))
    link = shlex.quote(str(A52_LINK))
    keep = shlex.quote(str(KEEP_FILE))
    return "\n".join((
        "set -eu",
        f"if [ -e {rule} ] && grep -qF {shlex.quote(MARKER_PREFIX)} {rule}; then rm -f {rule}; fi",
        # The encoder link only when this application made it.
        f"if [ -f {record} ] && [ -L {link} ]; then rm -f {link}; fi",
        f"rm -f {record}",
        f"if [ -e {keep} ] && grep -qF {shlex.quote(MARKER_PREFIX)} {keep}; then rm -f {keep}; fi",
        "udevadm control --reload-rules",
        "udevadm trigger --subsystem-match=sound || true",
    ))


def remove_command(family: str) -> str:
    family = str(family or "").strip().lower()
    root = _root_remove_script()
    commands = shell_header("HDMI audio · back to stereo")
    commands += [
        *((STEAMOS_PASSWORD_GUARD, "bc250_require_password") if family == "steamos" else ()),
        'bc250_wp="${XDG_CONFIG_HOME:-$HOME/.config}/wireplumber/wireplumber.conf.d/' + WIREPLUMBER_NAME + '"',
        f'if [ -e "$bc250_wp" ] && ! grep -qF {shlex.quote(MARKER_PREFIX)} "$bc250_wp"; then',
        "  echo 'ERROR: the WirePlumber rule was changed by hand; it was left untouched.'; exit 65",
        "fi",
        f"sudo sh -c {shlex.quote(root)}",
        'rm -f "$bc250_wp"',
        _RESTART_WIREPLUMBER,
        _SELECT,
        "if bc250_select stereo; then",
        "  echo 'OK: HDMI audio is back to stereo.'",
        "else",
        "  echo 'OK: AC-3 configuration removed. Reconnect the display or choose stereo in the system audio settings.'",
        "fi",
    ]
    return "\n".join(commands)
