"""Real Toolkit entrypoint contract, tracking the upstream's latest revision.

The upstream is a root TUI, not a sourceable library. Insert an allowlisted
dispatch immediately before its main loop, keeping the upstream component
functions and their interactive choices. Guard overlapping component functions
to preserve native Control Center ownership. Preparation never executes upstream.

No revision or digest is pinned: each run resolves the newest commit of the
tracked branch, so an upstream fix reaches users without a release of this
application. Trust is structural instead of by hash. The entrypoint must still
have the one main loop and startup boundary the adapter patches, every action
function we dispatch to, and every function we guard exactly once; otherwise
nothing is prepared or run and the cache is discarded.
"""
from __future__ import annotations

import hashlib
import io
import json
import os
import re
import shlex
import shutil
import stat
import subprocess
import tarfile
import tempfile
from collections import Counter
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

from .steamos_graphics_ownership import (
    graphics_prefix_present,
    vulkan_driver_selections,
)
from .steamos_readonly import STEAMOS_PASSWORD_GUARD

REPOSITORY = "https://github.com/rpf16rj/bc250-steamos-real-toolkit"
# The tracked branch, not a commit: the commit is resolved on every run and
# recorded in the workspace metadata (see steamos_real_toolkit_runtime).
BRANCH = "main"
REVISION = BRANCH
VERSION = "latest"
CHANGELOG_URL = f"{REPOSITORY}/blob/{BRANCH}/CHANGELOG.md"
REVISION_API = "https://api.github.com/repos/rpf16rj/bc250-steamos-real-toolkit/commits/" + BRANCH
ARCHIVE_URL_TEMPLATE = "https://codeload.github.com/rpf16rj/bc250-steamos-real-toolkit/tar.gz/{revision}"
_REVISION_PATTERN = re.compile(r"[0-9a-f]{40}")
# SteamOS /var can be only a few hundred MiB. Keep archive, verified source
# and build caches on the large /home filesystem, outside every user's home.
STATE_ROOT = Path('/home/.bc250-control-center/real-toolkit')
SOURCE_SPACE_MIB = 768
WORKSPACE = STATE_ROOT / 'workspace'
INSTALLED_RUNTIME_ROOT = Path('/usr/libexec/bc250-control-center')
PERSISTENT_RUNTIME_ROOT = STATE_ROOT / 'runtime'
_MAIN_LOOP = "while true; do\n    show_menu\n"
_GUARD_BOUNDARY = 'ensure_desktop_shortcut || true\n'
_GUARD_REPLACEMENT = ': # the desktop shortcut is not created for this copy\n'
# A tree without .git and without external/bc250_smu_oc counts upstream as a
# lone start.sh: it clones main from GitHub and execs *that* copy, which has no
# dispatch and no guards, as root. Never let the prepared entrypoint hand over
# to an unprepared one; refuse instead.
_STANDALONE_HANDOFF = 'exec bash "$TOOLKIT_REPO_DIR/start.sh" "$@"'
_STANDALONE_REFUSAL = ('echo "ERROR: the prepared toolkit tree is incomplete; Control Center does not run an '
                       'unprepared copy. Try the action again." >&2; exit 70')
_STANDALONE_MARKER = Path('external/bc250_smu_oc')
_FOREIGN_HANDOFF = re.compile(r'exec\s+(?:sudo\s+)?(?:/usr/bin/)?bash\s+"?\$TOOLKIT_REPO_DIR')
#: What the ownership checker exits with when it refuses (check-steamos-toolkit-conflicts.py).
CONFLICT_STATUS = 79
CONFLICT_CHECK_COMMAND = (
    '/usr/bin/python3', '-I',
    str(PERSISTENT_RUNTIME_ROOT / 'bc250-steamos-toolkit-check'),
)
# Wrapping the component functions also covers calls from bulk/nested menus.
GUARDED_FUNCTIONS = {
    'run_install_all': 'all', 'run_revert_all': 'all',
    'run_cpu_governor': 'cpu', 'cpu_governor_setup': 'cpu',
    'run_revert_cpu_governor': 'cpu', 'install_cpu': 'cpu',
    'oc_edit_cpu_config_nano': 'cpu', 'oc_run_bc250_detect': 'cpu',
    'run_gpu_governor': 'gpu', 'gpu_governor_setup': 'gpu',
    'run_revert_gpu_governor': 'gpu', 'run_revert_gpu_governor_files': 'gpu',
    'install_gpu': 'gpu', 'oc_edit_gpu_config_nano': 'gpu',
    'run_overclock_menu': 'performance', 'run_cu_live_manager': 'cu',
    'install_core_unlock': 'cores', 'run_revert_core_unlock': 'cores',
    'install_combined_fix': 'graphics', 'run_revert_gfx1013_fix': 'graphics',
    'install_vaapi_driver': 'video', 'run_revert_vaapi_driver': 'video',
    'install_sensors_readonly': 'fans', 'install_sensors_pwm': 'fans',
    'ensure_sensors_pwm_installed': 'fans', 'run_revert_sensors': 'fans',
    'install_acpi_fix': 'acpi', 'run_revert_acpi_fix': 'acpi',
    'install_ac3_surround': 'audio', 'run_revert_ac3_surround': 'audio',
    'install_dual_audio': 'audio', 'run_revert_dual_audio': 'audio',
    'run_cec_menu': 'cec', 'install_cec_retrain': 'cec', 'revert_cec_retrain': 'cec',
    # Its revert removes only its own AUR package, so only the install is guarded.
    'install_openlinkhub': 'openlinkhub',
}
#: Keep legacy cleanup guarded because it shares state with native sleep.
#: Any nested upstream action that tries to install the legacy provider is refused.
OPTIONAL_GUARDED_FUNCTIONS = {
    'install_bc250_sleep': '',
    'revert_bc250_sleep': 'acpi',
    'run_sleep_menu': 'acpi',
}


def _guard_shell(extra_guarded: Mapping[str, str] | None = None) -> str:
    merged = {**GUARDED_FUNCTIONS, **(extra_guarded or {})}
    wrappers = []
    for function, component in merged.items():
        if not component:
            wrappers.append(f'{function}() {{ echo "Use bc250-native-sleep in Control Center." >&2; return 79; }}')
        else:
            wrappers.append(
                f'{function}() {{ {shlex.join(CONFLICT_CHECK_COMMAND)} {component} || return $?; '
                f'bc250cc_original_{function} "$@"; }}'
            )
    return '\n'.join(wrappers) + '\n'


@dataclass(frozen=True)
class ToolkitAction:
    key: str
    function: str
    category: str


# Keep upstream menus for choices requiring interaction; never feed canned
# answers or set AUTO=1. Individual install/revert routes support native UI.
_GROUPS = {
    # Only what Control Center does not already do natively. GPU/CPU governors,
    # CU, core unlock, profiles, memory/swap, fans/sensors, CoolerControl,
    # mitigations (Kernel boot options) and the upstream extras are deliberately not exposed.
    "toolkit": {"verify": "run_status"},
    "system": {"acpi-install": "install_acpi_fix", "acpi-revert": "run_revert_acpi_fix",
               "recovery": "run_recovery_menu", "keyring": "run_repair_pacman_keyring"},
    "graphics": {"combined-install": "install_combined_fix", "combined-revert": "run_revert_gfx1013_fix",
                 "proton-install": "install_fsr4_proton", "proton-revert": "revert_fsr4_proton",
                 "video-install": "install_vaapi_driver", "video-revert": "run_revert_vaapi_driver"},
    "audio": {"ac3-install": "install_ac3_surround", "ac3-revert": "run_revert_ac3_surround",
              "dual-install": "install_dual_audio", "dual-revert": "run_revert_dual_audio", "cec": "run_cec_menu"},
    "drivers": {"aic8800": "run_aic8800_menu", "be200": "run_be200_menu",
                "dualsense": "run_ds5_bridge_menu", "xbox-adapter": "run_xbox_adapter_menu",
                "openlinkhub-install": "install_openlinkhub", "openlinkhub-revert": "run_revert_openlinkhub"},
}
ACTIONS = tuple(ToolkitAction(key, function, category)
                for category, entries in _GROUPS.items() for key, function in entries.items())

# The existing frontend keys keep their menu routes until the rows can replace them.
DIRECT_ACTIONS = (
    ToolkitAction('aic8800-install', 'install_aic8800_wifi', 'drivers'),
    ToolkitAction('aic8800-legacy-install', 'install_aic8800_legacy_mcu1', 'drivers'),
    ToolkitAction('aic8800-remove', 'run_revert_aic8800_wifi', 'drivers'),
    ToolkitAction('aic8800-status', 'aic8800_installed', 'drivers'),
    ToolkitAction('be200-install', 'install_be200_firmware', 'drivers'),
    ToolkitAction('be200-remove', 'run_revert_be200_firmware', 'drivers'),
    ToolkitAction('be200-status', 'be200_firmware_installed', 'drivers'),
    ToolkitAction('dualsense-install', 'install_ds5_bridge_fix', 'drivers'),
    ToolkitAction('dualsense-remove', 'run_revert_ds5_bridge_fix', 'drivers'),
    ToolkitAction('dualsense-status', 'ds5_bridge_fix_installed', 'drivers'),
    ToolkitAction('dualsense-chords-install', 'run_install_ds5_chord_vdf', 'drivers'),
    ToolkitAction('dualsense-chords-remove', 'run_revert_ds5_chord_vdf', 'drivers'),
    ToolkitAction('dualsense-chords-status', 'ds5_chord_vdf_patched', 'drivers'),
    ToolkitAction('xbox-adapter-install', 'install_xbox_adapter', 'drivers'),
    ToolkitAction('xbox-adapter-remove', 'run_revert_xbox_adapter', 'drivers'),
    ToolkitAction('xbox-adapter-status', 'xbox_adapter_status_label', 'drivers'),
    ToolkitAction('recovery-install', 'install_recovery_entries', 'system'),
    ToolkitAction('recovery-remove', 'uninstall_recovery_entries', 'system'),
    ToolkitAction('recovery-status', 'recovery_entries_installed', 'system'),
    ToolkitAction('recovery-toggle', 'recovery_menu_toggle', 'system'),
    ToolkitAction('recovery-timeout', 'recovery_menu_set_timeout', 'system'),
    ToolkitAction('cec-install', 'install_cec_retrain', 'audio'),
    ToolkitAction('cec-remove', 'revert_cec_retrain', 'audio'),
    ToolkitAction('cec-retrain-status', 'cec_retrain_installed', 'audio'),
)
_STATUS_PREDICATES = frozenset(
    action.key for action in DIRECT_ACTIONS if action.key.endswith('-status') and action.key != 'xbox-adapter-status'
)

COMBINED_OVERRIDE = 'combined-try-anyway'
PUT_BACK = 'put-back'
PUT_BACK_OVERRIDE = 'put-back-try-anyway'
OVERRIDE_STATUS = 78
COMBINED_GLIBC_REASON = "The Combined Fix's downloaded Python needs glibc 2.44 on this kernel."
COMBINED_NATIVE_ROUTE = "Use keyboardspecialist's Kernel compatibility row, then its Mesa / RADV row."


def kernel_series(release: str) -> tuple[int, int] | None:
    match = re.match(r'(\d+)\.(\d+)(?:\.|-|$)', release)
    return (int(match[1]), int(match[2])) if match else None


def old_glibc() -> bool:
    try:
        parts = (os.confstr('CS_GNU_LIBC_VERSION') or '').split()[1].split('.')
        return tuple(int(part) for part in parts[:2]) < (2, 44)
    except (IndexError, OSError, ValueError):
        return False


def known_combined_failure(kernel: str) -> bool:
    # The downloaded Python can be incompatible, but the snapshot adapter now
    # substitutes the isolated system interpreter after checking its modules.
    # Do not require a terminal override for a failure we can recover from.
    if kernel_series(kernel) != (7, 2) or not old_glibc():
        return False
    try:
        return subprocess.run(
            ['/usr/bin/python3', '-I', '-c', 'import math, subprocess, sysconfig'],
            env={'PATH': '/usr/bin:/bin'}, capture_output=True, timeout=5,
        ).returncode != 0
    except (OSError, subprocess.TimeoutExpired):
        return True


def adapt_build_python(source: str) -> str:
    """Keep downloaded build tools, replacing only an unusable Python runtime."""
    boundary = 'export PATH="$DEPS/usr/bin:$PATH"'
    if source.count(boundary) != 1:
        raise ValueError('Real Toolkit build environment contract changed')
    recovery = r'''
if ! LD_LIBRARY_PATH="$DEPS/usr/lib" "$DEPS/usr/bin/python3" -I -c 'import math, subprocess, sysconfig' >/dev/null 2>&1; then
    /usr/bin/env -u LD_LIBRARY_PATH -u PYTHONHOME -u PYTHONPATH /usr/bin/python3 -I -c 'import math, subprocess, sysconfig' || return 1
    bc250_python_dir="$DEPS/.bc250cc-host-python"
    mkdir -p "$bc250_python_dir" || return 1
    printf '%s\n' '#!/bin/sh' 'exec /usr/bin/env -u LD_LIBRARY_PATH -u PYTHONHOME -u PYTHONPATH /usr/bin/python3 -I "$@"' > "$bc250_python_dir/python3" || return 1
    chmod 0755 "$bc250_python_dir/python3" || return 1
    export PATH="$bc250_python_dir:$PATH"
fi
'''
    return source.replace(boundary, boundary + '\n' + recovery, 1)


def adapt_audio_build_gitdir(source: str) -> str:
    """Keep Git pointed at the metadata after the upstream build parks it."""
    boundary = '    mv "$TREE/.git" "$PARKED"\n    echo "parked $TREE/.git -> $PARKED"'
    if source.count(boundary) > 1:
        raise ValueError('Real Toolkit audio build parking contract is ambiguous')
    if boundary not in source:
        return source  # A different upstream version must retain its own logic.
    return source.replace(boundary, boundary.replace('\n', '\n    GITDIR=$PARKED\n', 1), 1)


def adapt_whiptail_checklist(source: str) -> str:
    """Fix the reviewed toolkit's overflowing checklist without preselecting answers."""
    old = '''    local menu_h=$(( count + 7 ))
    (( menu_h > 20 )) && menu_h=20
    local box_h=$(( count + 6 ))
    (( box_h > 18 )) && box_h=18'''
    fallback = '    if ! command -v whiptail >/dev/null 2>&1; then'
    if source.count(old) > 1 or source.count(fallback) > 1 or (old in source and source.count(fallback) != 1):
        raise ValueError('Real Toolkit checklist layout contract is ambiguous')
    size = '''    local bc250_rows bc250_cols
    read -r bc250_rows bc250_cols < <(stty size 2>/dev/null || echo '24 80')
    [[ "$bc250_rows" =~ ^[0-9]+$ ]] || bc250_rows=24
    [[ "$bc250_cols" =~ ^[0-9]+$ ]] || bc250_cols=80
    if [[ "${BC250_TOOLKIT_LINE_INPUT:-0}" == 1 ]] || ! command -v whiptail >/dev/null 2>&1 || (( bc250_rows < 11 || bc250_cols < 78 )); then'''
    corrected = '''    local box_h=$(( count + 8 ))
    (( box_h > 22 )) && box_h=22
    (( box_h > bc250_rows - 2 )) && box_h=$(( bc250_rows - 2 ))
    local menu_h=$(( box_h - 8 ))'''
    if fallback in source:
        source = source.replace(fallback, size, 1)
    if old in source:
        source = source.replace(old, corrected, 1)
    prompt = '            read -rp "  → " ans'
    # This substitution is limited to the checklist: the web terminal needs a
    # clear line prompt and a way to cancel without accepting the defaults.
    start = source.find('pick_items() {')
    end = source.find('\n}', start) if start >= 0 else -1
    has_checklist = 'result=$(whiptail --title "$title" --checklist' in source
    if has_checklist and (start < 0 or end < 0 or prompt not in source[start:end]
                          or '                done|d|"") break ;;' not in source[start:end]):
        raise ValueError('Real Toolkit line-input checklist contract changed')
    if start >= 0 and end >= 0:
        part = source[start:end]
        part = part.replace(prompt, (
            '            echo "Numbers toggle patches (e.g. 1,2). all / none · done to continue · cancel to stop."\n'
            '            read -rp "Selection (numbers, all, none, done, cancel): " ans || return 1'
        ), 1)
        part = part.replace('                done|d|"") break ;;',
                            '                done|d|"") break ;;\n                cancel|cancelar|q|salir) PICK_SELECTED=(); echo "Selection cancelled; the patch installation was not started."; return 1 ;;', 1)
        part = part.replace('                done|d|"") break ;;',
                            '                done|d|listo|"") break ;;', 1)
        part = part.replace('                all) ', '                all|todos) ', 1)
        part = part.replace('                none) ', '                none|ninguno) ', 1)
        # A comma is a separator, not part of the number ("1,2" is not 12).
        part = part.replace('                    for tok in $ans; do',
                            '                    ans="${ans//,/ }"\n                    for tok in $ans; do', 1)
        part = part.replace('                        tok="${tok//,/}"',
                            '                        [[ "$tok" =~ ^[0-9]+$ ]] || continue\n'
                            '                        tok=$((10#$tok))', 1)
        source = source[:start] + part + source[end:]
    toggle = '(( sel[tok-1] ^= 1 )); valid=1'
    if toggle in source:
        source = source.replace(toggle, 'sel[tok-1]=$(( 1 - sel[tok-1] )); valid=1', 1)
    command = '''    result=$(whiptail --title "$title" --checklist \\
        "Use ↑↓ to navigate, Space to toggle, Enter to confirm" \\
        "$box_h" 76 "$menu_h" "${wt_args[@]}" 3>&1 1>&2 2>&3)
    rc=$?'''
    if not has_checklist:
        return source
    if 'BC250_TOOLKIT_LINE_INPUT' not in source:
        raise ValueError('Real Toolkit checklist does not expose a line-input fallback')
    cancelled = '''    if [[ $rc -ne 0 ]]; then
        PICK_SELECTED=()
        for ((i=0; i<count; i++)); do
            [[ "${states[$i]}" == "ON" ]] && PICK_SELECTED+=("${items[$i]}")
        done
        return 0
    fi'''
    split = '''    done < <(printf '%s\\n' "$result" | tr -d '"' | tr ' ' '\\n' | grep -v '^$')'''
    calls = (
        '    pick_items "Select kernel patches to include:" "${checklist_items[@]}"',
        '    pick_items "Select patches to include:" "${checklist_items[@]}"',
    )
    if any(source.count(part) != 1 for part in (command, cancelled, split, *calls)):
        raise ValueError('Real Toolkit checklist selection contract changed')
    fixed_command = command.replace('--checklist', '--separate-output --checklist', 1)
    fixed_command = fixed_command.replace('    result=$(', '    rc=0\n    result=$(', 1)
    fixed_command = fixed_command.replace(')\n    rc=$?', ') || rc=$?', 1)
    source = source.replace(command, fixed_command, 1)
    source = source.replace(cancelled, '    if [[ $rc -ne 0 ]]; then\n        echo "Selection cancelled; the patch installation was not started."\n        return 1\n    fi', 1)
    source = source.replace(split, '    done <<< "$result"\n    return 0', 1)
    for call in calls:
        source = source.replace(call, call + ' || return 130', 1)
    return source


def launch_command(action: str, *, line_input: bool = False) -> str:
    """Use installed code under sudo, never import the desktop user's checkout."""
    action_for(action)
    # The deck account has no password until its owner sets one, and sudo then
    # fails without saying why: say so first, as every other SteamOS workflow does.
    argument = shlex.quote(action)
    archive = INSTALLED_RUNTIME_ROOT / 'lib/bc250_steamos_toolkit_runtime.zip'
    code = ('import sys\n'
            'sys.path.insert(0, sys.argv[1])\n'
            'try:\n'
            '    from bc250cc.infrastructure.distros.steamos.steamos_real_toolkit_runtime import show_preflight\n'
            'except ImportError:\n'
            '    sys.exit("Toolkit preflight is unavailable. Reinstall Control Center helpers.")\n'
            'sys.exit(show_preflight(sys.argv[2]))')
    preflight = shlex.join(('/usr/bin/python3', '-I', '-c', code, str(archive), action))
    helper = 'sudo /usr/bin/python3 -I /usr/libexec/bc250-control-center/bc250-steamos-toolkit '
    mode = ' --line-input' if line_input else ''
    command = f'bc250_preflight_status=0\n{preflight} || bc250_preflight_status=$?\n'
    password = STEAMOS_PASSWORD_GUARD + '\nbc250_require_password\n'
    if action in {'combined-install', PUT_BACK}:
        override = COMBINED_OVERRIDE if action == 'combined-install' else PUT_BACK_OVERRIDE
        return (command + 'case "$bc250_preflight_status" in\n'
                f'  0) bc250_action={argument} ;;\n  {OVERRIDE_STATUS}) bc250_action={override} ;;\n'
                '  *) exit "$bc250_preflight_status" ;;\nesac\n'
                + password + helper + '"$bc250_action"' + mode)
    return (command + '[[ "$bc250_preflight_status" == 0 ]] || exit "$bc250_preflight_status"\n'
            + password + helper + argument + mode)


def action_for(key: str) -> ToolkitAction:
    if key == PUT_BACK:
        return ToolkitAction(PUT_BACK, '', 'toolkit')
    for action in ACTIONS + DIRECT_ACTIONS:
        if action.key == key:
            return action
    raise ValueError("Unknown SteamOS Real Toolkit action")


CEC_ACTIONS = {
    'cec-setup': ('setup',), 'cec-status': ('status',),
    'cec-wake-install': ('boot-wake', 'install'), 'cec-wake-remove': ('boot-wake', 'remove'),
    'cec-poweroff-install': ('shutdown-standby', 'install'), 'cec-poweroff-remove': ('shutdown-standby', 'remove'),
    'cec-clear-overrides': ('clear-overrides',),
}
ACTIONS += tuple(ToolkitAction(key, 'bc250cc_' + key.replace('-', '_'), 'audio') for key in CEC_ACTIONS)


def guarded_component(key: str) -> str | None:
    action = action_for(key)
    if key in CEC_ACTIONS and key != 'cec-status':
        return 'cec'
    return GUARDED_FUNCTIONS.get(action.function)


def _cec_dispatch():
    helper = '''bc250cc_cec() {
  local uid
  if [[ "${1:-}" != status ]]; then
    ''' + shlex.join(CONFLICT_CHECK_COMMAND) + ''' cec || return $?
  fi
  uid="$(id -u "$REAL_USER")"
  runuser --pty -u "$REAL_USER" -- env HOME="$REAL_HOME" XDG_RUNTIME_DIR="/run/user/$uid" DBUS_SESSION_BUS_ADDRESS="unix:path=/run/user/$uid/bus" /usr/bin/bash "$SCRIPT_DIR/external/bc250-steamos/bc250-cec.sh" "$@"
}
'''
    return helper + '\n'.join('bc250cc_' + key.replace('-', '_') + '() { bc250cc_cec '
                              + shlex.join(arguments) + '; }' for key, arguments in CEC_ACTIONS.items()) + '\n'


def dispatch_shell() -> str:
    """Dispatch a validated symbolic action, preserving the function's status."""
    cases = []
    for action in ACTIONS + DIRECT_ACTIONS:
        call = action.function
        if action.key in _STATUS_PREDICATES:
            call = f'if {call}; then echo "Installed"; else echo "Not installed"; fi'
        cases.append(f"    {shlex.quote(action.key)}) {call} ;;")
    return _cec_dispatch() + ('bc250cc_install_launch_coach() {\n'
            '  sudo -u "$REAL_USER" -H /usr/bin/bash "$SCRIPT_DIR/extras/bc250-launch-coach/install.sh"\n'
            '}\n'
            'bc250cc_decky_plugin_only() {\n'
            '  [[ -d "$REAL_HOME/homebrew/plugins" ]] || { echo "ERROR: Decky must already be installed" >&2; return 69; }\n'
            '  install_toolkit_steamos_control_plugin\n'
            '}\n'
            'if [[ "${1:-}" == "--bc250cc-action" ]]; then\n'
            '  [[ $# == 2 ]] || { echo "ERROR: expected exactly one toolkit action" >&2; exit 64; }\n'
            '  AUTO=0\n'
            '  case "$2" in\n' + '\n'.join(cases) + '\n'
            '    *) echo "ERROR: unknown toolkit action" >&2; exit 64 ;;\n'
            '  esac\n  exit $?\nfi\n\n')


def valid_revision(value: str) -> bool:
    return bool(_REVISION_PATTERN.fullmatch(value or ""))


def archive_url(revision: str) -> str:
    if not valid_revision(revision):
        raise ValueError("Real Toolkit revision must be a full commit hash")
    return ARCHIVE_URL_TEMPLATE.format(revision=revision)


def prepare_entrypoint(source: bytes) -> bytes:
    """Check the structural contract, then add dispatch and component guards."""
    text = source.decode("utf-8")
    text = adapt_whiptail_checklist(text)
    if text.count(_MAIN_LOOP) != 1:
        raise ValueError("Real Toolkit main-loop contract changed")
    if text.count(_GUARD_BOUNDARY) != 1:
        raise ValueError('Real Toolkit startup/recovery contract changed')
    if text.count(_STANDALONE_HANDOFF) > 1:
        raise ValueError('Real Toolkit standalone re-launch contract changed')
    text = text.replace(_STANDALONE_HANDOFF, _STANDALONE_REFUSAL, 1)
    if _FOREIGN_HANDOFF.search(text):
        raise ValueError('Real Toolkit standalone re-launch contract changed')
    functions = Counter(re.findall(r"^([A-Za-z_][A-Za-z_0-9]*)\(\)\s*\{", text, re.MULTILINE))
    generated = {'bc250cc_' + key.replace('-', '_') for key in CEC_ACTIONS}
    required = {action.function for action in ACTIONS + DIRECT_ACTIONS} - generated
    invalid = sorted(function for function in required if functions[function] != 1)
    if invalid:
        raise ValueError("Real Toolkit action function contract changed: " + ", ".join(invalid))
    from .steamos_real_toolkit_recovery import (
        adapt_recovery_ctl,
        adapt_recovery_flag,
        adapt_revert_all,
        refuse_unsafe_install,
    )
    text = adapt_revert_all(text)
    text = adapt_recovery_flag(text)
    if 'recovery_write_ctl' in functions:
        text = adapt_recovery_ctl(text, CONFLICT_CHECK_COMMAND)
    text = refuse_unsafe_install(text)
    for function in GUARDED_FUNCTIONS:
        pattern = rf'^{function}\(\)(\s*\{{)'
        text, count = re.subn(pattern, rf'bc250cc_original_{function}()\1', text, flags=re.MULTILINE)
        if count != 1:
            raise ValueError('Real Toolkit guarded function contract changed: ' + function)
    extra_guarded: dict[str, str] = {}
    for function, component in OPTIONAL_GUARDED_FUNCTIONS.items():
        pattern = rf'^{function}\(\)(\s*\{{)'
        text, count = re.subn(pattern, rf'bc250cc_original_{function}()\1', text, flags=re.MULTILINE)
        if count > 1:
            raise ValueError('Real Toolkit optional guarded function appeared more than once: ' + function)
        if count == 1:
            extra_guarded[function] = component
    # Recovery flags are handled before the main loop. Define the wrappers
    # before those top-level calls, too, or a renamed function is unavailable
    # to --revert-all and a recovery launch bypasses the ownership checks.
    # Its desktop shortcut would start this workspace without the lock, the
    # session note and the root restore; only Control Center starts this copy.
    text = text.replace(_GUARD_BOUNDARY, _guard_shell(extra_guarded) + _GUARD_REPLACEMENT, 1)
    return text.replace(_MAIN_LOOP, dispatch_shell() + _MAIN_LOOP, 1).encode("utf-8")


def prepare_snapshot(archive: Path, destination: Path, revision: str) -> Path:
    """Prepare a fresh tree atomically, without running toolkit code.

    The caller chooses the staging parent/ownership boundary. Never merge into
    an existing installation: build caches and live provider state need their
    own lifecycle rather than being overwritten by an archive operation.
    """
    archive, destination = Path(archive), Path(destination)
    if not valid_revision(revision):
        raise ValueError("Real Toolkit revision must be a full commit hash")
    if destination.exists() or destination.is_symlink():
        raise ValueError("Real Toolkit snapshot destination already exists")
    with archive.open("rb") as source:
        payload = source.read(512 * 1024**2 + 1)
    if len(payload) > 512 * 1024**2:
        raise ValueError("Real Toolkit source archive exceeds the download size limit")
    archive_digest = hashlib.sha256(payload).hexdigest()
    prefix = f"bc250-steamos-real-toolkit-{revision}"
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = Path(tempfile.mkdtemp(prefix=".real-toolkit-stage-", dir=destination.parent))
    try:
        with tarfile.open(fileobj=io.BytesIO(payload), mode="r:gz") as bundle:
            members = bundle.getmembers()
            if sum(member.size for member in members) > 2 * 1024**3:
                raise ValueError("Real Toolkit source archive expands beyond the size limit")
            seen = set()
            for member in members:
                path = PurePosixPath(member.name)
                if (path.is_absolute() or ".." in path.parts or not path.parts
                        or path.parts[0] != prefix or "\\" in member.name
                        or not (member.isdir() or member.isfile())):
                    raise ValueError("Unexpected Real Toolkit archive member")
                relative = Path(*path.parts[1:])
                if relative in seen:
                    raise ValueError("Duplicate Real Toolkit archive member")
                seen.add(relative)
            for member in members:
                relative = Path(*PurePosixPath(member.name).parts[1:])
                target = temporary / relative
                if member.isdir():
                    target.mkdir(parents=True, exist_ok=True)
                else:
                    target.parent.mkdir(parents=True, exist_ok=True)
                    with bundle.extractfile(member) as source, target.open("xb") as output:
                        shutil.copyfileobj(source, output)
                    target.chmod(0o755 if member.mode & 0o111 else 0o644)
        entrypoint = temporary / "start.sh"
        if not (temporary / _STANDALONE_MARKER).is_dir():
            # Without it start.sh treats itself as a lone script and fetches
            # another copy; the adapter above refuses that hand-over, so the
            # action could only fail. Say why now, before anything runs.
            raise ValueError("Real Toolkit archive layout changed: " + str(_STANDALONE_MARKER) + " is missing")
        original = entrypoint.read_bytes()
        entrypoint.write_bytes(prepare_entrypoint(original))
        audio_build = temporary / 'external/bc250-steamos/bc250-audio-fix/build.sh'
        if audio_build.is_file():
            audio_build.write_text(adapt_audio_build_gitdir(audio_build.read_text(encoding='utf-8')), encoding='utf-8')
        build_env = temporary / 'external/bc250-steamos/bc250-audio-fix/build-env.sh'
        if build_env.is_file():
            build_env.write_text(adapt_build_python(build_env.read_text(encoding='utf-8')), encoding='utf-8')
        syntax = subprocess.run(["/usr/bin/bash", "-n", str(entrypoint)], capture_output=True, timeout=15)
        if syntax.returncode:
            raise ValueError("Adapted Real Toolkit entrypoint failed Bash syntax validation")
        (temporary / ".bc250cc-provider.json").write_text(json.dumps({
            "repository": REPOSITORY, "branch": BRANCH, "revision": revision,
            "archive_sha256": archive_digest,
            "entrypoint_sha256": hashlib.sha256(original).hexdigest(),
        }) + "\n", encoding="utf-8")
        # mkdtemp's 0700 permission protects an unfinished snapshot. Published
        # code needs traversal for upstream's explicitly unprivileged builders.
        temporary.chmod(0o755)
        os.rename(temporary, destination)
        return destination
    except BaseException:
        shutil.rmtree(temporary)
        raise


def read_toolkit_text(path: Path) -> str:
    try:
        if not path.is_file():
            return ''
        with path.open(encoding='utf-8') as stream:
            return stream.read(131072)
    except (OSError, UnicodeError):
        return ''


def _icd_valid(path: Path, prefix: Path, root: Path) -> bool:
    try:
        content = json.loads(read_toolkit_text(path))
        library = Path(content['ICD']['library_path'])
        library = (root / str(library).lstrip('/') if library.is_absolute() else path.parent / library).resolve()
        if not library.is_relative_to(prefix.resolve()):
            return False
        with library.open('rb') as stream:
            return stream.read(4) == b'\x7fELF'
    except (OSError, ValueError, KeyError, TypeError):
        return False


def graphics_evidence(root: Path, kernel: str) -> dict:
    prefix = root / 'opt/bc250-gfx1013'
    descriptors = list(prefix.glob('*/share/vulkan/icd.d/radeon_icd.x86_64.json'))
    valid = [path for path in descriptors if _icd_valid(path, prefix, root)]
    selections = vulkan_driver_selections(read_toolkit_text(root / 'etc/environment'))
    activation = (selections[-1].paths or ()) if selections else ()
    activated = [path for path in valid if '/' + str(path.relative_to(root)) in activation]
    try:
        prefix_present = graphics_prefix_present(prefix)
    except OSError:
        prefix_present = None
    selection_present = any('/opt/bc250-gfx1013/' in selection.raw for selection in selections)
    graphics_state = ('configured' if activated else
                      'incomplete' if descriptors or prefix_present or selection_present else
                      'unknown' if prefix_present is None else 'not-installed')
    module_root = root / 'usr/lib/modules' / kernel / 'updates'
    modules = [str(p) for p in module_root.glob('amdgpu.ko*') if p.is_file()]
    marker = module_root / '.bc250-audio-fix'
    return {'state': graphics_state, 'icds': [str(p) for p in valid],
            'activation_configured': bool(activated), 'active': None,
            'kernel_toolkit_marker': bool(not marker.is_symlink()
                                          and re.fullmatch('[0-9a-f]{64}', read_toolkit_text(marker).strip())),
            'kernel_override_installed': bool(modules), 'kernel_modules': modules}


def component_evidence(root: Path, home: Path, kernel: str) -> dict[str, bool]:
    updates = root / 'usr/lib/modules' / kernel / 'updates'
    return {
        'cpu': (root / 'etc/bc250-smu-oc.conf').is_file(),
        'gpu': (root / 'etc/cyan-skillfish-governor-smu/config.toml').is_file(),
        'core-unlock': (root / 'etc/systemd/system/bc250-core-unlock.service').is_file(),
        # Its removal keeps the archive as a cache; the service goes with it.
        'acpi': ((root / 'var/lib/bc250-acpi-fix/acpi_override.cpio').is_file()
                 and (root / 'etc/systemd/system/bc250-acpi-heal.service').is_file()),
        'video': ((root / 'var/lib/bc250/dri/bc250_drv_video.so').is_file()
                  and (root / 'etc/environment.d/99-bc250-vaapi.conf').is_file()),
        'dual-audio': ((home / '.config/wireplumber/wireplumber.conf.d/50-bc250-audio.conf').is_file()
                       and (home / '.config/pipewire/pipewire.conf.d/60-bc250-ac3-output.conf').is_file()
                       # The two in the system go with a SteamOS update.
                       and (root / 'etc/alsa/conf.d/61-bc250-a52.conf').is_file()
                       and (root / 'usr/local/share/wireplumber/tools/90-bc250-audio-mode.lua').is_file()),
        'ac3': ((root / 'etc/udev/rules.d/91-ac3-audio.rules').is_file()
                and (home / '.config/wireplumber/wireplumber.conf.d/ac3-profile.conf').is_file()),
        'aic8800': (root / 'etc/modprobe.d/aic8800.conf').is_file(),
        'be200': any((root / 'usr/lib/firmware' / ('iwlwifi-gl-c0-fm-c0-100.ucode' + suffix)).is_file()
                     for suffix in ('', '.zst')),
        'dualsense': ((updates / '.bc250-ds5-bridge-fix').is_file()
                      and (updates / 'hid-playstation.ko.zst').is_file()),
        'xbox-adapter': ((root / 'etc/modprobe.d/xone-blacklist.conf').is_file()
                         and any((root / 'var/lib/pacman/local').glob('xone-dkms-*'))),
        'cec': (home / '.config/cecd/config.d/50-bc250.toml').is_file(),
        'cec-retrain': ((root / 'etc/systemd/system/bc250-cec.service').is_file()
                        and (root / 'etc/udev/rules.d/71-bc250-cec-keys.rules').is_file()),
        'recovery': (root / 'etc/grub.d/42_bc250-recovery').is_file(),
    }


RESTORE_ACTIONS = {
    'amdgpu': 'combined-install',
    'radv': 'combined-install',
    'acpi': 'acpi-install',
    'video': 'video-install',
    'ac3': 'ac3-install',
    'dual-audio': 'dual-install',
    'aic8800': 'aic8800-install',
    'be200': 'be200-install',
    'dualsense': 'dualsense-install',
    'xbox-adapter': 'xbox-adapter-install',
    'cec-retrain': 'cec-install',
}
USER_COMPONENTS = frozenset({'ac3', 'dual-audio'})
INSTALL_RECORD = 'installed-builds.json'


def build_id(root: Path) -> str:
    for relative in ('etc/os-release', 'usr/lib/os-release'):
        path = root / relative
        if not path.is_file():
            continue
        for line in read_toolkit_text(path).splitlines():
            if line.startswith('BUILD_ID='):
                try:
                    value, = shlex.split(line[len('BUILD_ID='):])
                except ValueError:
                    return ''
                return value
        break
    return ''


def read_install_record(state_root: Path) -> dict:
    path = state_root / INSTALL_RECORD
    try:
        info = path.lstat()
        if not stat.S_ISREG(info.st_mode) or info.st_uid != 0 or info.st_mode & 0o022:
            return {}
        data = json.loads(read_toolkit_text(path))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def tracked_evidence(components: dict, graphics: dict) -> dict[str, bool | None]:
    return {**components, 'amdgpu': graphics.get('kernel_override_installed'),
            'radv': None if graphics.get('state') == 'unknown' else graphics.get('state') == 'configured'}


def record_scope(component: str, uid: int) -> str:
    return f'{uid}/{component}' if component in USER_COMPONENTS else component


def lost_after_update(record: dict, current: str, evidence: dict, uid: int) -> list[dict[str, str]]:
    if not current:
        return []
    lost = []
    for component, default_action in RESTORE_ACTIONS.items():
        installed = record.get(record_scope(component, uid))
        if not isinstance(installed, dict) or evidence.get(component) is not False:
            continue
        old = installed.get('build')
        action = installed.get('action')
        allowed = {default_action, 'aic8800-legacy-install'} if component == 'aic8800' else {default_action}
        if isinstance(old, str) and old and old != current and isinstance(action, str) and action in allowed:
            lost.append({'component': component, 'installed_build': old, 'action': action})
    return lost


def toolkit_restore_actions(losses: list[dict[str, str]]) -> tuple[str, ...]:
    """Keep dependency order and use an existing install action once."""
    candidates = {item.get("component"): item.get("action") for item in losses}
    actions = []
    for component, default in RESTORE_ACTIONS.items():
        action = candidates.get(component)
        if action == default or component == "aic8800" and action == "aic8800-legacy-install":
            actions.append(action)
    return tuple(dict.fromkeys(actions))
