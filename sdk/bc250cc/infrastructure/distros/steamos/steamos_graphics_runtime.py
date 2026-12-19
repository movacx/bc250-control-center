"""Evidence and protected commands for the SteamOS RADV/FSR4 runtime.

The keyboardspecialist SteamOS toolkit deliberately keeps its build state in
the logged-in user's home directory. Control Center validates those manifests
without executing the mutable checkout. Explicit lifecycle actions execute
only the exact root-owned toolkit staged by ``steamos_amdgpu_backend``.
"""

from __future__ import annotations

import hashlib
import json
import re
import shlex
from pathlib import Path

from .steamos_amdgpu_backend import STEAMOS_GRAPHICS_BACKEND
from .steamos_shell import wrap_steamos_writable_command

CURRENT_UPSTREAM_COMMIT = "d3e6dc062c34d2523db0abe5741d1f5b0dea00d9"
LEGACY_UPSTREAM_COMMIT = "b66203e012594204e5e3049856b28a2681112985"
CURRENT_FSR4_PATCH_SHA256 = (
    "7fde37fad572b4ba4dcac6052792d10d8d3df65982b01236c63a3eff0a25d225"
)
STEAMOS_FSR4_LAUNCH_OPTION = (
    '"$HOME/.local/share/bc250-mesh-shader/fsr4/bc250-fsr4-run" %command%'
)
#: What ``bc250-mesh-shader.sh setup`` of the reviewed revision (v0.40.1) builds.
CURRENT_MESA_TAG = "mesa-26.3.0"
CURRENT_DIRECTMESH_RELEASE = "directmesh-v1.4"
#: The global RADV manifest gained two optional fields in toolkit v0.29: the
#: build profile and the SHA-256 of the session generator that enables it.
#: The toolkit itself still reads manifests without them.
CURRENT_RADV_PROFILE_REVISION = "directmesh-1.4-mesa-26.3-fsr4-v7"
#: Every profile a toolkit release has written: v0.29-v0.34 (v4), v0.35-v0.37
#: (DirectMesh 1.3.1, v5), v0.38-v0.39 (DirectMesh 1.4, v6) and v0.40 (v7). An
#: intact older install is shown as installed but not current; reinstalling
#: replaces it. (v0.40's own reader does not list v6, so its setup refuses to
#: replace a v6 install unless it is run by hand with ``--replace-unmanaged``.)
_RADV_PROFILE_REVISIONS = frozenset({
    "", "compute-only-v2", "production-fsr4-v4", "directmesh-1.3.1-fsr4-v5",
    "directmesh-1.4-fsr4-v6", CURRENT_RADV_PROFILE_REVISION,
})
RADV_GENERATOR = Path("/usr/lib/systemd/user-environment-generators/60-bc250-gfx1013")
RADV_DRIVER = Path("/usr/lib/libvulkan_radeon_driconf.so")
#: The per-game FSR4 V3 profile was retired upstream in v0.29; a profile built
#: before that keeps the Mesa it was built with.
FSR4_MESA_TAG = "mesa-26.2.0"
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_MESA_TAG = re.compile(r"^mesa-[0-9][0-9A-Za-z._-]*$")

STEAMOS_GRAPHICS_ACTIONS = frozenset({
    "status", "install", "install-fsr4", "uninstall", "uninstall-fsr4",
})
STEAMOS_SYSTEM_STATUS_HELPER = Path(
    "/usr/libexec/bc250-control-center/bc250-quick-access-helper"
)


def _graphics_status_report_command(
    script: Path,
    *,
    system_helper: Path | None = STEAMOS_SYSTEM_STATUS_HELPER,
) -> str:
    """Render graphics JSON plus optional read-only BC250 telemetry."""
    qscript = shlex.quote(str(script))
    qhelper = shlex.quote(str(system_helper)) if system_helper is not None else ""
    # What an intact install by an earlier toolkit release looks like, so the
    # report does not repeat a newer toolkit's "invalid" for it.
    known = json.dumps({
        "commits": sorted({CURRENT_UPSTREAM_COMMIT, LEGACY_UPSTREAM_COMMIT}),
        "profiles": sorted(_RADV_PROFILE_REVISIONS),
        "current_profile": CURRENT_RADV_PROFILE_REVISION,
        "current_mesa": CURRENT_MESA_TAG,
        "driver": str(RADV_DRIVER),
        "generator": str(RADV_GENERATOR),
    }, sort_keys=True)
    formatter = r'''import hashlib, json, os, sys
from pathlib import Path
chunks = sys.stdin.buffer.read().split(b"\0", 1)
state = json.loads(chunks[0] or b"{}")
system = json.loads(chunks[1] or b"{}") if len(chunks) == 2 else {}
def flag(value, yes="Yes", no="No"):
    return yes if value is True else no if value is False else "Unknown"
def label(value):
    return str(value or "Unknown").replace("-", " ").title()
def reading(value, suffix=""):
    return f"{value}{suffix}" if isinstance(value, (int, float)) and not isinstance(value, bool) else "Unavailable"
def runtime_parameter_enabled(path):
    try:
        value = Path(path).read_text(encoding="ascii", errors="strict").strip().lower()
    except (OSError, UnicodeError):
        return None
    if value in {"1", "y", "yes", "true", "on"}:
        return True
    if value in {"0", "n", "no", "false", "off"}:
        return False
    return None
def section(title, rows):
    print(f"\n== {title} ==")
    for name, value in rows:
        print(f"{name:<22} {value}")
def attested_module_marker(name):
    release = os.uname().release
    module = Path(f"/usr/lib/modules/{release}/updates/amdgpu.ko.zst")
    marker = module.parent / name
    try:
        expected = marker.read_text(encoding="ascii", errors="strict").strip()
        digest = hashlib.sha256(module.read_bytes()).hexdigest()
    except (OSError, UnicodeError):
        return False
    return len(expected) == 64 and expected == digest
known = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {}
def file_sha256(path):
    path = Path(path)
    try:
        if path.is_symlink() or not path.is_file():
            return None
        return hashlib.sha256(path.read_bytes()).hexdigest()
    except OSError:
        return None
def earlier_release():
    # Newer toolkits call an install by an earlier release "invalid" because it
    # is not their current build. Its recorded files may still be intact.
    if state.get("runtimeState") != "invalid" or not known:
        return None
    manifest = Path.home() / ".local/share/bc250-mesh-shader/install.conf"
    try:
        if manifest.is_symlink():
            return None
        lines = manifest.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeError):
        return None
    fields = lines[0].split() if len(lines) == 1 else []
    if not 4 <= len(fields) <= 6:
        return None
    driver_sha, icd_sha, mesa_tag, commit, *extra = fields
    profile = extra[0] if extra else ""
    generator_sha = extra[1] if len(extra) > 1 else ""
    if (commit not in known["commits"] or profile not in known["profiles"]
            or profile == known["current_profile"]):
        return None
    icd_path = state.get("icdPath") or str(Path.home() / "radeon_driconf_icd.x86_64.json")
    if file_sha256(known["driver"]) != driver_sha or file_sha256(icd_path) != icd_sha:
        return None
    if generator_sha and file_sha256(known["generator"]) != generator_sha:
        return None
    return mesa_tag, profile or "pre-v0.29"
earlier = earlier_release()
games = state.get("games")
rows = [
    ("Backend script", flag(state.get("scriptAvailable"), "Available", "Missing")),
    ("Graphics runtime", "Installed (earlier release)" if earlier else label(state.get("runtimeState"))),
    ("Mesa version", str(state.get("mesaVersion") or "Not detected")),
    ("DirectMesh", str(state.get("directMeshVersion") or "Not active")),
    ("ICD configuration", flag(state.get("configValid"), "Valid", "Invalid")),
    ("Kernel compatibility", flag(state.get("kernelReady"), "Ready", "Not ready")),
    ("Scheduler configured", flag(state.get("schedulerConfigured"))),
    ("Scheduler active", flag(state.get("schedulerActive"), "Active", "Inactive")),
    ("Global override", flag(state.get("globalEnabled"), "Enabled", "Disabled")),
    ("Restart required", flag(state.get("restartRequired"))),
    ("FSR4", label(state.get("fsr4State"))),
    ("Configured games", str(len(games)) if isinstance(games, list) else "Unknown"),
]
print("== Graphics stack ==")
for name, value in rows:
    print(f"{name:<22} {value}")
icd = state.get("icdPath")
if icd:
    print(f"\nICD manifest\n  {icd}")
if isinstance(games, list) and games:
    print("\nConfigured games")
    for game in games:
        if isinstance(game, dict):
            game_name = game.get("name") or game.get("executable") or "Unknown game"
            executable = game.get("executable")
            suffix = f" ({executable})" if executable and executable != game_name else ""
            print(f"  - {game_name}{suffix}")
        else:
            print(f"  - {game}")
extended = system.get("ok") is True and system.get("protocol") == 13
if extended:
    active_cus = system.get("cu_active_cus")
    total_cus = system.get("cu_total_cus")
    cu_value = f"{active_cus} / {total_cus}" if isinstance(active_cus, int) and isinstance(total_cus, int) else "Unavailable"
    cu_masks = system.get("cu_masks")
    mask_value = " ".join(f"0x{item:02x}" for item in cu_masks) if isinstance(cu_masks, list) and all(isinstance(item, int) for item in cu_masks) else "Unavailable"
    section("Compute units", [
        ("Active CUs", cu_value),
        ("WGP topology", flag(isinstance(system.get("cu_masks"), list), "Available", "Unavailable")),
        ("Active WGP masks", mask_value),
        ("Boot service", flag(system.get("cu_service_enabled"), "Enabled", "Disabled")),
    ])
    gpu_range = system.get("gpu_range")
    range_value = f"{gpu_range[0]}-{gpu_range[1]} MHz" if isinstance(gpu_range, list) and len(gpu_range) == 2 else "Unavailable"
    section("GPU governor and sensors", [
        ("Governor", str(system.get("gpu_governor_label") or "Not active")),
        ("Governor active", flag(system.get("gpu_governor_active"), "Active", "Inactive")),
        ("Performance mode", flag(system.get("gpu_performance_enabled"), "Enabled", "Disabled")),
        ("Configured range", range_value),
        ("Core clock", reading(system.get("gpu_core_mhz"), " MHz")),
        ("Voltage", reading(system.get("gpu_voltage_mv"), " mV")),
        ("Memory clock", reading(system.get("gpu_memory_clock_mhz"), " MHz")),
        ("VRAM usage", (
            f"{system['gpu_vram_used_mib']} / {system['gpu_vram_total_mib']} MiB"
            if isinstance(system.get("gpu_vram_used_mib"), int) and isinstance(system.get("gpu_vram_total_mib"), int)
            else "Unavailable"
        )),
        ("GPU load", reading(system.get("gpu_busy_percent"), "%")),
        ("GPU temperature", reading(system.get("gpu_temperature_c"), " C")),
    ])
    profile = system.get("cpu_active_profile")
    profile = profile if isinstance(profile, dict) else {}
    profile_mode = label(profile.get("mode")) if profile else "Not active"
    section("CPU overclock and sensors", [
        ("Live clock", reading(system.get("cpu_frequency_mhz"), " MHz")),
        ("CPU temperature", reading(system.get("cpu_temperature_c"), " C")),
        ("CPU OC active", flag(bool(profile), "Active", "Inactive")),
        ("OC profile", profile_mode),
        ("Target clock", reading(profile.get("frequency"), " MHz")),
        ("Estimated VID", reading(profile.get("estimated_vid"), " mV")),
        ("Scale", reading(profile.get("scale"))),
        ("Thermal limit", reading(profile.get("temperature"), " C")),
        ("Boot service", flag(system.get("cpu_service_enabled"), "Enabled", "Disabled")),
    ])
    raw_duty = system.get("system_fan_duty")
    duty = f"{round(raw_duty * 100 / 255)}% (PWM {raw_duty})" if isinstance(raw_duty, int) else "Unavailable"
    channels = system.get("system_fan_channels")
    channel_value = ", ".join(f"PWM {item}" for item in channels) if isinstance(channels, list) and channels else "Unavailable"
    fan_options = system.get("fan_channel_options")
    rpm_values = []
    if isinstance(fan_options, list):
        for option in fan_options:
            if isinstance(option, dict) and isinstance(option.get("channel"), int) and isinstance(option.get("rpm"), int):
                rpm_values.append(f"PWM {option['channel']}: {option['rpm']} RPM")
    section("Cooling", [
        ("Fan preset", label(system.get("system_fan_preset"))),
        ("Fan output", duty),
        ("Detected channels", channel_value),
        ("Fan speeds", ", ".join(rpm_values) if rpm_values else "Unavailable"),
    ])
else:
    print("\n[WARN] Extended BC250 telemetry is unavailable; reinstall Control Center or prepare its dependencies.")
fixes = []
if state.get("kernelReady") is True:
    fixes.extend([
        ("ACTIVE", "AMDGPU DP audio compatibility quirk"),
        ("ACTIVE", "Cyan Skillfish GPU activity metrics"),
        ("ACTIVE", "Cyan Skillfish live GFX clock query"),
        ("ACTIVE", "Cyan Skillfish 350-2230 MHz control range"),
        ("ACTIVE", "AMDGPU TTM NULL-page cleanup guard"),
        ("ACTIVE", "GFX1013 MMIO PASID routing"),
        ("ACTIVE", "GFX1013 compute GFXOFF guard"),
        ("ACTIVE", "GFX1013 scoped PASID type-0 handling"),
        ("ACTIVE", "GFX1013 loaded-module attestation"),
    ])
    runlist_enabled = runtime_parameter_enabled(
        "/sys/module/amdgpu/parameters/bc250_flush_by_runlist"
    )
    if runlist_enabled is True:
        fixes.append(("ACTIVE", "KFD runlist TLB-flush workaround"))
    elif runlist_enabled is False:
        fixes.append(("AVAILABLE", "KFD runlist TLB-flush workaround (disabled)"))
    else:
        fixes.append(("COMPILED", "KFD runlist TLB-flush support"))
    if os.uname().release.startswith("6.16."):
        fixes.insert(0, ("ACTIVE", "DCN 2.01 display clock selection"))
if attested_module_marker(".bc250-control-center-telemetry-oc-2400"):
    fixes.append(("ACTIVE", "BC250 500-2400 MHz read-only telemetry range"))
if state.get("schedulerActive") is True:
    fixes.append(("ACTIVE", "AMDGPU scheduler policy 2"))
elif state.get("schedulerConfigured") is True:
    fixes.append(("CONFIGURED", "AMDGPU scheduler policy 2 (restart required)"))
if state.get("runtimeState") == "ready" or earlier:
    radv_status = "ACTIVE" if state.get("globalEnabled") is True else "INSTALLED"
    radv_suffix = "" if radv_status == "ACTIVE" else " (restart required)" if state.get("restartRequired") is True else ""
    radv_suffix += " (earlier release)" if earlier else ""
    directmesh = state.get("directMeshVersion")
    fixes.extend([
        (radv_status, "RADV GFX1013 compute-queue fix" + radv_suffix),
        (radv_status, "RADV GFX1013 mesh/task shaders" + (f" ({directmesh})" if directmesh else "") + radv_suffix),
        (radv_status, "RADV GFX1013 task-mesh queries" + radv_suffix),
    ])
if state.get("fsr4State") == "ready":
    fixes.append(("INSTALLED", "BC250 FSR4 V3 per-game profile"))
print("\n== Verified fixes ==")
if fixes:
    for status, name in fixes:
        print(f"[{status:<10}] {name}")
else:
    print("No verified BC250 patch markers were detected.")
if earlier:
    print(f"\n[INFO] Mesa / RADV {earlier[0]} ({earlier[1]}) was installed by an earlier keyboardspecialist "
          f"release and its recorded files are intact. Install / update replaces it with {known['current_mesa']}; "
          "Remove takes it out as before.")
error = state.get("error")
if error:
    print(f"\nERROR: {error}")
elif state.get("restartRequired") is True:
    print("\n[WARN] Restart is required to activate all graphics changes.")
else:
    print("\n[OK] SteamOS graphics status was read successfully.")'''
    helper_probe = "system_status_json='{}'; "
    if system_helper is not None:
        helper_probe += (
            f'if sudo test -f {qhelper} && sudo test ! -L {qhelper} && '
            f'[ "$(sudo stat -c %u:%a {qhelper})" = "0:755" ]; then '
            f'if system_status_json="$(sudo {qhelper} status)"; then :; '
            'else system_status_json=\'{}\'; fi; fi; '
        )
    return (
        f'if graphics_status_json="$(/usr/bin/bash {qscript} status-json)"; '
        'then graphics_status_rc=0; else graphics_status_rc=$?; fi; '
        f'{helper_probe}'
        f'printf "%s\\0%s" "$graphics_status_json" "$system_status_json" | '
        f'/usr/bin/python3 -c {shlex.quote(formatter)} {shlex.quote(known)} && '
        '[ "$graphics_status_rc" -eq 0 ]'
    )


#: What the toolkit's uninstall says when it has removed the scheduler policy
#: from the boot configuration but the running kernel still has it. It dies on
#: purpose so the runtime is not removed under an active policy: reboot, then
#: run uninstall again. That is a step of the removal, not a failure.
UNINSTALL_REBOOT_MARKER = "Reboot to deactivate it, then rerun uninstall"


def _until_reboot_is_allowed(command: str) -> str:
    """Run an uninstall and report its "reboot, then run it again" stop as such.

    R-7191a2f0: the stop was shown as BC250-GENERAL-001, "The operation could
    not be completed", to a user whose removal was working as designed. Any other
    failure of the toolkit keeps its status.
    """
    marker = shlex.quote(UNINSTALL_REBOOT_MARKER)
    return (
        'bc250_uninstall_log=$(mktemp); '
        f'if {command} 2>&1 | tee "$bc250_uninstall_log"; then bc250_uninstall_status=0; '
        'else bc250_uninstall_status=${PIPESTATUS[0]}; '
        '[ "$bc250_uninstall_status" -ne 0 ] || bc250_uninstall_status=1; fi; '
        'if [ "$bc250_uninstall_status" -ne 0 ] && '
        f'grep -qF {marker} "$bc250_uninstall_log"; then '
        'rm -f "$bc250_uninstall_log"; '
        'echo "[WARN] The removal is half done: reboot, then run Uninstall again to finish it. This is expected, not a failure."; '
        "echo 'BC250_REBOOT_REQUIRED=1'; "
        'else rm -f "$bc250_uninstall_log"; '
        '[ "$bc250_uninstall_status" -eq 0 ] || exit "$bc250_uninstall_status"; fi'
    )


def build_steamos_graphics_command(
    action: str,
    *,
    checkout_command: str = ":",
    backend_guard: str,
    script: Path = STEAMOS_GRAPHICS_BACKEND,
) -> str:
    """Build one finite lifecycle command against the protected toolkit.

    The mutable ResourceTools checkout may only be used by ``checkout_command``
    to stage an exact reviewed Git tree. It is never invoked directly.
    """
    action = str(action or "").strip().lower()
    if action not in STEAMOS_GRAPHICS_ACTIONS:
        raise ValueError(f"Unsupported SteamOS graphics action: {action}")
    qscript = shlex.quote(str(script))
    guard = str(backend_guard or "").strip()
    if not guard:
        raise ValueError("SteamOS graphics commands require a protected backend guard.")
    status_report = _graphics_status_report_command(script)
    command = {
        "status": status_report,
        "install": (
            f'echo "[INFO] This builds RADV {CURRENT_MESA_TAG} with the GFX1013 async-compute fix, '
            f'FSR4 and DirectMesh {CURRENT_DIRECTMESH_RELEASE.removeprefix("directmesh-")}. '
            'Upstream enables DirectMesh for every game on this driver; to turn it off for one game, '
            'add RADV_DIRECTMESH=0 %command% to its launch options."; '
            + _require_active_amdgpu_for_graphics(script)
            + "; "
            + _install_inside_writable_root(qscript)
        ),
        "install-fsr4": (
            'echo "ERROR: the toolkit retired the per-game FSR4 V3 profile; only removing it is supported."; '
            "exit 2"
        ),
        "uninstall": _until_reboot_is_allowed(f"/usr/bin/bash {qscript} uninstall"),
        "uninstall-fsr4": _until_reboot_is_allowed(f"/usr/bin/bash {qscript} uninstall --fsr4-legacy"),
    }[action]
    mutation = action != "status"
    # The protected toolkit is deliberately staged only by the explicit
    # compatibility preparation.  A package installation is therefore a
    # normal, useful "not prepared yet" state, not a corrupted helper.  Once
    # its directory exists, however, every missing or altered member remains
    # a fail-closed HELPER-001 error.
    unstaged_status = (
        f'if ! test -d {shlex.quote(str(script.parent))}; then '
        'echo "[WARN] SteamOS graphics backend is not staged yet; prepare SteamOS compatibility before checking it."; '
        'exit 0; fi'
    )
    steps = [
        "set -eo pipefail",
        'echo "== SteamOS BC-250 graphics stack =="',
        'grep -Eiq "steamos|steamdeck|holo" /etc/os-release || { echo "ERROR: this workflow is available only on SteamOS"; exit 39; }',
    ]
    if mutation:
        steps.append(str(checkout_command or ":").strip())
    else:
        steps.append(unstaged_status)
    steps.extend((
        f'{guard} || {{ echo "[ERROR] the reviewed root-owned SteamOS graphics backend is unavailable or changed"; exit 38; }}',
        f'if read -r revision 2>/dev/null < {shlex.quote(str(script.parent / ".bc250-control-center-reviewed-revision"))}; then echo "BC250_UPSTREAM SteamOS-toolkit $revision"; fi',
        command,
    ))
    if mutation:
        steps.extend((
            'echo "== Verified post-action state =="',
            f'{status_report} || true',
        ))
    return "; ".join(steps)


#: Where pacman writes on SteamOS; R-fc1cfbe2 failed there with the root
#: reported writable.
_PACMAN_DB = "/usr/lib/holo/pacmandb"


def _setup_with_keyring_repair(qscript: str) -> str:
    # The reviewed setup owns the pacman invocation. ``script`` records the run
    # while it keeps the terminal, so the setup's own questions (replacing an
    # unmanaged RADV) still reach the user; without ``script`` it runs as
    # before, with nothing to repair from. Only pacman's own PGP verdict for a
    # direct cache file is acted on.
    return rf'''(
        bc250_setup={shlex.quote('LC_ALL=C /usr/bin/bash ' + qscript + ' setup')}
        if ! command -v script >/dev/null 2>&1; then
            eval "$bc250_setup"; exit $?
        fi
        log=$(mktemp) || exit 1
        trap 'rm -f -- "$log"' EXIT
        if script -qefc "$bc250_setup" "$log"; then
            exit 0
        else
            status=$?
        fi
        mapfile -t damaged < <(tr -d '\r' < "$log" | sed -nE '
            s/^.*Do you want to delete it\? \[Y\/n\][[:space:]]*//
            s!^:: File (/var/cache/pacman/pkg/[A-Za-z0-9_+@:.%-]+\.pkg\.tar\.(zst|xz|gz)) is corrupted \(invalid or corrupted package \(PGP signature\)\)\.$!\1!p
        ' | sort -u)
        (( ${{#damaged[@]}} )) || exit "$status"
        echo "[INFO] Refreshing the Arch Linux and Valve package keys and downloading the rejected packages again."
        sudo pacman-key --init && sudo pacman-key --populate archlinux holo || {{
            echo "[ERROR] The SteamOS package keyring could not be refreshed. See the pacman-key error above."
            exit "$status"
        }}
        sudo rm -f -- "${{damaged[@]}}" || exit $?
        script -qefc "$bc250_setup" /dev/null
    )'''


def _require_active_amdgpu_for_graphics(script: Path) -> str:
    """Fail fast before bc250-mesh-shader.sh invokes the root-owned patch-driver.sh.

    Upstream's setup invokes ``bc250-audio-fix/patch-driver.sh`` when the
    patched AMDGPU module is not yet active; inside the root-owned backend
    stage that creates ``.prepare-kernel.lock`` with Permission denied.
    """
    amdgpu_script = shlex.quote(str(script.parent / "bc250-audio-fix" / "patch-driver.sh"))
    read_state = shlex.quote('import json, sys; print(json.load(sys.stdin)["state"])')
    return (
        f'bc250_amdgpu_state="$(set -o pipefail; /usr/bin/bash {amdgpu_script} status-json 2>/dev/null | '
        f'/usr/bin/python3 -c {read_state} 2>/dev/null)" || bc250_amdgpu_state=; '
        'case "$bc250_amdgpu_state" in '
        'ready) ;; '
        'reboot-required) '
        'echo "CHECKPOINT: Reboot to activate the patched AMDGPU kernel module, then run Mesa / RADV setup again."; '
        'exit 1 ;; '
        '*) '
        'echo "ERROR: Install and activate BC250 SteamOS compatibility first (Prepare BC250 SteamOS compatibility), reboot, and then install Mesa / RADV."; '
        'exit 1 ;; '
        'esac'
    )


def _install_inside_writable_root(qscript: str) -> str:
    """The toolkit's setup inside Control Center's writable-root window.

    R-fc1cfbe2: the toolkit's own unlock/relock left pacman's database
    read-only. Inside the app's guard the root is already writable, so the
    toolkit's toggles are no-ops and the guard restores read-only on exit,
    failure included. Before anything is downloaded or built, the pacman
    database itself is probed; on failure the mounts and read-only state are
    printed so the next report carries the cause.
    """
    db = shlex.quote(_PACMAN_DB)
    inner = "; ".join((
        f"if test -d {db}; then sudo sh -c 't=\"$1/.bc250-rw.$$\"; : > \"$t\" && rm -f -- \"$t\"' sh {db} || {{ "
        'echo "[ERROR] SteamOS reports a writable root, but the pacman database is still read-only: '
        'Read-only file system"; exit 71; }; fi',
        f"{_setup_with_keyring_repair(qscript)} || {{ bc250_status=$?; "
        'echo "[INFO] Mounts at the failure:"; '
        f"findmnt -no TARGET,FSTYPE,OPTIONS / /usr {db} 2>/dev/null | sed 's/^/[INFO]   /' || true; "
        'echo "[INFO] steamos-readonly: $(steamos-readonly status 2>&1 || true)"; '
        "exit $bc250_status; }",
    ))
    return wrap_steamos_writable_command(inner, family="steamos")


def _regular_file(path: Path) -> bool:
    try:
        return path.is_file() and not path.is_symlink()
    except OSError:
        return False


def _regular_directory(path: Path) -> bool:
    try:
        return path.is_dir() and not path.is_symlink()
    except OSError:
        return False


def _sha256(path: Path) -> str:
    if not _regular_file(path):
        return ""
    digest = hashlib.sha256()
    try:
        with path.open("rb") as source:
            for block in iter(lambda: source.read(1024 * 1024), b""):
                digest.update(block)
    except OSError:
        return ""
    return digest.hexdigest()


def _line_tokens(path: Path) -> tuple[str, ...] | None:
    if not _regular_file(path):
        return None
    try:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return None
    return tuple(lines[0].split()) if len(lines) == 1 else None


def _tokens(path: Path, count: int) -> tuple[str, ...] | None:
    values = _line_tokens(path)
    return values if values is not None and len(values) == count else None


def _global_runtime_state(
    *, state_dir: Path, driver_path: Path, icd_path: Path, generator_path: Path
) -> dict[str, object]:
    manifest = state_dir / "install.conf"
    artifacts_present = any(
        path.exists() or path.is_symlink()
        for path in (manifest, driver_path, icd_path, state_dir / "install-transaction")
    )
    values = _line_tokens(manifest)
    if values is None or not 4 <= len(values) <= 6:
        return {
            "state": "invalid" if artifacts_present else "not-installed",
            "present": artifacts_present,
            "ready": False,
            "current": False,
            "legacy": False,
            "mesa_tag": "",
            "upstream_commit": "",
        }
    driver_sha, icd_sha, mesa_tag, upstream_commit, *extra = values
    profile_revision = extra[0] if extra else ""
    generator_sha = extra[1] if len(extra) > 1 else ""
    manifest_valid = bool(
        _SHA256.fullmatch(driver_sha)
        and _SHA256.fullmatch(icd_sha)
        and _MESA_TAG.fullmatch(mesa_tag)
        and upstream_commit in {CURRENT_UPSTREAM_COMMIT, LEGACY_UPSTREAM_COMMIT}
        and profile_revision in _RADV_PROFILE_REVISIONS
        and (not generator_sha or _SHA256.fullmatch(generator_sha))
    )
    intact = bool(
        manifest_valid
        and _regular_directory(state_dir)
        and _sha256(driver_path) == driver_sha
        and _sha256(icd_path) == icd_sha
        and (not generator_sha or _sha256(generator_path) == generator_sha)
    )
    current = bool(
        intact
        and upstream_commit == CURRENT_UPSTREAM_COMMIT
        and mesa_tag == CURRENT_MESA_TAG
        and profile_revision == CURRENT_RADV_PROFILE_REVISION
        and generator_sha
    )
    return {
        "state": "ready" if intact else "invalid",
        "present": True,
        "ready": intact,
        "current": current,
        "legacy": bool(intact and upstream_commit == LEGACY_UPSTREAM_COMMIT),
        "mesa_tag": mesa_tag if manifest_valid else "",
        "upstream_commit": upstream_commit if manifest_valid else "",
    }


def _fsr4_runtime_state(*, state_dir: Path) -> dict[str, object]:
    profile = state_dir / "fsr4"
    manifest = profile / "install.conf"
    driver = profile / "libvulkan_radeon.so"
    icd = profile / "radeon_fsr4_icd.x86_64.json"
    runner = profile / "bc250-fsr4-run"
    artifacts_present = any(
        path.exists() or path.is_symlink()
        for path in (profile, state_dir / "fsr4-install-transaction")
    )
    values = _tokens(manifest, 5)
    if values is None:
        return {
            "state": "invalid" if artifacts_present else "not-installed",
            "present": artifacts_present,
            "ready": False,
            "current": False,
            "mesa_tag": "",
            "runner_path": "",
            "steam_launch_option": "",
        }
    driver_sha, icd_sha, runner_sha, mesa_tag, patch_sha = values
    manifest_valid = bool(
        all(_SHA256.fullmatch(item) for item in (driver_sha, icd_sha, runner_sha, patch_sha))
        and _MESA_TAG.fullmatch(mesa_tag)
    )
    try:
        runner_executable = bool(runner.stat().st_mode & 0o111)
    except OSError:
        runner_executable = False
    intact = bool(
        manifest_valid
        and _regular_directory(profile)
        and _sha256(driver) == driver_sha
        and _sha256(icd) == icd_sha
        and _sha256(runner) == runner_sha
        and runner_executable
    )
    current = bool(
        intact
        and mesa_tag == FSR4_MESA_TAG
        and patch_sha == CURRENT_FSR4_PATCH_SHA256
    )
    return {
        "state": "ready" if intact else "invalid",
        "present": True,
        "ready": intact,
        "current": current,
        "mesa_tag": mesa_tag if manifest_valid else "",
        "runner_path": str(runner) if current else "",
        "steam_launch_option": STEAMOS_FSR4_LAUNCH_OPTION if current else "",
    }


#: Lines every generator template keyboardspecialist has written carries; the
#: generator only ever exports the driver while all three files agree.
_GENERATOR_SIGNATURE = (
    "DRIVER='/usr/lib/libvulkan_radeon_driconf.so'",
    'ICD="$HOME/radeon_driconf_icd.x86_64.json"',
    'MANIFEST="$HOME/.local/share/bc250-mesh-shader/install.conf"',
)


def orphaned_runtime(home: Path | None = None, *, driver_path: Path = RADV_DRIVER,
                     generator_path: Path = RADV_GENERATOR) -> tuple[str, ...]:
    """keyboardspecialist's system files whose install record in /home is gone.

    SteamOS' factory reset erases /home and keeps the system partition, so the
    driver and generator outlive ``install.conf``. The provider's own uninstall
    then refuses (it proves ownership with that record) and the Real Toolkit
    refuses to install over them: nothing could remove them.
    """
    home = Path.home() if home is None else Path(home)
    manifest = home / ".local" / "share" / "bc250-mesh-shader" / "install.conf"
    if manifest.exists() or manifest.is_symlink():
        return ()
    return tuple(str(path) for path in (driver_path, generator_path)
                 if path.exists() or path.is_symlink())


def orphan_cleanup_command(*, driver_path: Path = RADV_DRIVER,
                           generator_path: Path = RADV_GENERATOR) -> str:
    """Remove those leftovers, after proving each one is the provider's.

    A file is removed only when it is a root-owned regular file nobody else can
    write, no package owns it, the driver is an ELF library and the generator
    carries the provider's template lines. Any doubt removes nothing.
    """
    driver, generator = shlex.quote(str(driver_path)), shlex.quote(str(generator_path))
    manifest = '"$HOME/.local/share/bc250-mesh-shader/install.conf"'
    icd = '"$HOME/radeon_driconf_icd.x86_64.json"'
    signature = " && ".join(f"grep -qxF {shlex.quote(line)} {generator}" for line in _GENERATOR_SIGNATURE)
    steps = (
        f'if [ -e {manifest} ] || [ -L {manifest} ]; then '
        'echo "ERROR: the keyboardspecialist install record exists; use its own Remove instead."; exit 3; fi',
        'echo "[INFO] keyboardspecialist left its Mesa / RADV files in the system partition, but its install '
        'record in /home is gone (a SteamOS factory reset erases /home only). Each file is checked before it is removed."',
        f'for bc250_path in {driver} {generator}; do '
        '[ -e "$bc250_path" ] || [ -L "$bc250_path" ] || continue; '
        '{ [ -f "$bc250_path" ] && [ ! -L "$bc250_path" ] && [ "$(stat -c %u "$bc250_path")" = 0 ] '
        '&& (( (8#$(stat -c %a "$bc250_path") & 8#022) == 0 )); } '
        '|| { echo "ERROR: $bc250_path is not a root-owned regular file; nothing was removed."; exit 3; }; '
        'if bc250_owner=$(pacman -Qoq "$bc250_path" 2>/dev/null); then '
        'echo "ERROR: $bc250_path belongs to the package $bc250_owner; nothing was removed."; exit 3; fi; '
        'done',
        f'if [ -e {driver} ]; then '
        f'[ "$(head -c 4 {driver} | od -An -tx1 | tr -d " \\n")" = 7f454c46 ] '
        f'|| {{ echo "ERROR: {driver_path} is not a library; nothing was removed."; exit 3; }}; fi',
        f'if [ -e {generator} ]; then {{ {signature}; }} '
        f'|| {{ echo "ERROR: {generator_path} is not the keyboardspecialist generator; nothing was removed."; exit 3; }}; fi',
        wrap_steamos_writable_command(f"sudo rm -f -- {driver} {generator}", family="steamos"),
        f'if [ -f {icd} ] && [ ! -L {icd} ]; then rm -f -- {icd}; fi',
        'systemctl --user daemon-reload >/dev/null 2>&1 || true',
        f'if [ -e {driver} ] || [ -e {generator} ]; then '
        'echo "ERROR: the files are still there; see the messages above."; exit 1; fi',
        f'echo "[OK] Removed {driver_path} and {generator_path}. Games already used the stock RADV; '
        'sign out and back in to clear the old Vulkan environment."',
    )
    return "; ".join(steps)


def probe_steamos_graphics_runtime(
    *,
    home: Path | None = None,
    driver_path: Path | None = None,
    icd_path: Path | None = None,
    generator_path: Path | None = None,
) -> dict[str, object]:
    """Return non-invasive evidence for the reviewed SteamOS graphics stack.

    ``driver_path``, ``icd_path`` and ``generator_path`` are injectable only
    for tests.  Production uses the fixed paths declared by the reviewed
    external runtime.
    """
    home = Path.home() if home is None else Path(home)
    state_dir = home / ".local" / "share" / "bc250-mesh-shader"
    global_runtime = _global_runtime_state(
        state_dir=state_dir,
        driver_path=driver_path or RADV_DRIVER,
        icd_path=icd_path or home / "radeon_driconf_icd.x86_64.json",
        generator_path=generator_path or RADV_GENERATOR,
    )
    fsr4 = _fsr4_runtime_state(state_dir=state_dir)
    return {
        "upstream": "https://github.com/keyboardspecialist/bc250-steamos",
        "state_dir": str(state_dir),
        "radv": global_runtime,
        "fsr4": fsr4,
        "legacy_radv_detected": bool(global_runtime["legacy"]),
        # Only the real paths: test doubles for the driver would not match them.
        "orphaned": list(orphaned_runtime(home)) if driver_path is None and generator_path is None else [],
        "incomplete": bool(
            global_runtime["state"] == "invalid" or fsr4["state"] == "invalid"
        ),
    }
