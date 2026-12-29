"""Typed decisions and safe shell generation for SteamOS AMDGPU support."""

from __future__ import annotations

import re
import shlex
from contextlib import suppress
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

from bc250cc.infrastructure.gpu.governors.governor_toml import (
    STEAMOS_TOOLKIT_GFXCLK_MAX_MHZ,
    STEAMOS_TOOLKIT_GFXCLK_REASON,
    GovernorTomlEditor,
    GovernorTomlError,
    OberonYamlEditor,
    OberonYamlError,
)

MODULE_MARKER = "installed, metrics and compute aware"
INSTALLED_MARKER = "[bc250-amdgpu] state: installed"
# ``patch-driver.sh status`` in the reviewed SteamOS toolkit uses
# ``not-installed`` for an absent override.  Older revisions and a few
# compatibility wrappers used ``missing`` instead.  Both mean that a
# boot-policy-only repair is unsafe: there is no verified module to retain.
ABSENT_MODULE_SUMMARY_STATES = frozenset({"missing", "not-installed"})
POLICY_ACTIVE_MARKER = "scheduler policy: configured and active (amdgpu.sched_policy=2)"
POLICY_REBOOT_MARKER = "scheduler policy: configured; reboot needed (amdgpu.sched_policy=2)"
#: The reviewed installer (since v0.30, unchanged in v0.40) removes the policy on purpose: RADV setup enables
#: ``amdgpu.sched_policy=2`` together with the patched RADV, "preventing either half
#: from being activated alone" (bc250-audio-fix/README.md). A verified module with
#: this line is complete for its step, not a policy to repair.
POLICY_DEFERRED_MARKER = "scheduler policy: deferred until Mesa / RADV setup"
#: Kernel bases the reviewed upstream backend has a patch variant for
#: (bc250-audio-fix/build.sh). v0.41.0 covers 6.16, 6.18, 7.2 and 7.3.
SUPPORTED_KERNEL_BASES = ("6.16", "6.18", "7.2", "7.3")
OC_TELEMETRY_MARKER_NAME = ".bc250-control-center-telemetry-oc-2400"


class AmdgpuDecision(StrEnum):
    READY = "ready"
    REPAIR_POLICY = "repair-policy"
    INSTALL = "install"
    PRIVILEGED_CHECK = "privileged-check"
    REBOOT_PENDING = "reboot-pending"
    KERNEL_STATUS_REQUIRED = "kernel-status-required"
    LIVE_STATUS_REQUIRED = "live-status-required"


@dataclass(frozen=True)
class AmdgpuCompatibilityState:
    decision: AmdgpuDecision
    module_verified: bool
    policy_verified: bool
    policy_active: bool
    runtime_policy_conflict: bool
    privileged: bool
    reboot_required_after_action: bool
    mutating_action: str


@dataclass(frozen=True)
class AmdgpuStatusEvidence:
    """Normalized, non-executable evidence emitted by the SteamOS toolkit.

    The upstream script is intentionally treated as an untrusted text
    producer here: callers first parse its report, then make a separate
    decision.  Keeping the two steps distinct prevents a success-looking
    summary line from promoting an ambiguous kernel or boot-policy state.
    """

    module_states: tuple[str, ...]
    summary_states: tuple[str, ...]
    module_verified: bool
    policy_active_reported: bool
    policy_reboot_reported: bool
    summary_conflict: bool
    policy_conflict: bool


def parse_amdgpu_status(
    output: str, *, running_release: str = ""
) -> AmdgpuStatusEvidence:
    """Parse the reviewed toolkit's status text without making a decision."""
    text = str(output or "")
    # A toolkit report is meaningful only for a named running kernel.  A
    # caller that has not independently read ``uname -r`` must not promote a
    # status line from an arbitrary older kernel to module evidence.
    release = str(running_release or "").strip()
    release_pattern = re.escape(release) if release else r"(?!)"
    module_line = re.compile(
        rf"^\[bc250-amdgpu\]\s+(?P<release>{release_pattern}):\s+(?P<status>[^\n]+)$",
        re.MULTILINE,
    )
    module_states = tuple(
        match.group("status").strip()
        for match in module_line.finditer(text)
        # ``state: installed`` is the upstream summary line, not a kernel
        # module assertion. It must never be treated as module evidence.
        if match.group("release") != "state"
    )
    summary_states = tuple(
        state.strip()
        for state in re.findall(
            r"^\[bc250-amdgpu\]\s+state:\s*([^\n]+)$", text, re.MULTILINE
        )
    )
    module_verified = bool(module_states) and all(
        state == MODULE_MARKER or state.startswith(f"{MODULE_MARKER} (")
        for state in module_states
    ) and not (set(summary_states) & ABSENT_MODULE_SUMMARY_STATES)
    policy_active_reported = bool(re.search(
        rf"^\[bc250-amdgpu\]\s+{re.escape(POLICY_ACTIVE_MARKER)}\s*$",
        text,
        re.MULTILINE,
    ))
    policy_reboot_reported = bool(re.search(
        rf"^\[bc250-amdgpu\]\s+{re.escape(POLICY_REBOOT_MARKER)}\s*$",
        text,
        re.MULTILINE,
    ))
    summary_values = set(summary_states)
    summary_conflict = len(summary_values) > 1
    # The reviewed status producer reports ``state: installed`` whenever the
    # kernel override and persistent policy are valid. That same summary is
    # therefore paired with either an active policy or a persisted policy that
    # needs a reboot. Missing or unknown summary text is not sufficient
    # evidence; a concatenated retry must not combine it with opposite policy
    # markers.
    policy_conflict = (
        (policy_active_reported and policy_reboot_reported)
        or summary_conflict
        or (policy_active_reported and summary_values != {"installed"})
        or (policy_reboot_reported and summary_values != {"installed"})
    )
    return AmdgpuStatusEvidence(
        module_states=module_states,
        summary_states=summary_states,
        module_verified=module_verified,
        policy_active_reported=policy_active_reported,
        policy_reboot_reported=policy_reboot_reported,
        summary_conflict=summary_conflict,
        policy_conflict=policy_conflict,
    )


def gpu_points_above_module_limit(*, cyan_config: Path, oberon_config: Path) -> str:
    """Why the toolkit's AMDGPU module cannot be installed yet; "" when it can.

    The module discards every GPU clock reading above 2230 MHz. Installed
    while a governor may still run higher, the GPU telemetry would go blank
    after the reboot, so those points are turned off first, by the person.
    A configuration this process cannot read is left to the root-owned editor,
    which keeps enabled points within the limit once the module is installed.
    """
    limit = STEAMOS_TOOLKIT_GFXCLK_MAX_MHZ
    steps = []
    with suppress(GovernorTomlError, OSError, TypeError, ValueError):
        state = GovernorTomlEditor(cyan_config).high_frequency_state()
        above = sorted(int(f) for f in state.get("enabled_frequencies") or () if int(f) > limit)
        if above:
            listed = ", ".join(str(frequency) for frequency in above)
            steps.append(
                f"turn off the Cyan safe-points above {limit} MHz ({listed} MHz) "
                "with Disable +2000 MHz TOML points"
            )
    with suppress(OberonYamlError, OSError, KeyError, TypeError, ValueError):
        if int(OberonYamlEditor(oberon_config).state()["frequency_max"]) > limit:
            steps.append(f"lower the Oberon maximum to {limit} MHz")
    if not steps:
        return ""
    return (
        f"{STEAMOS_TOOLKIT_GFXCLK_REASON} Before installing it, {' and '.join(steps)}. "
        f"Enabling the points again afterwards stops at {limit} MHz."
    )


def _join(commands: list[str]) -> str:
    return "; ".join(command.strip().rstrip(";") for command in commands if command.strip())


#: What Control Center generated next to the toolkit's build scripts up to the
#: v0.30 pin: adapted copies and their dependency cache (``deps-bc250cc-3.9``).
LEGACY_BUILD_ADAPTER_FILES = (
    "fetch-sources-bc250cc.sh", "build-env-bc250cc.sh", "build-bc250cc.sh",
)
#: fetch-build-deps.sh's refusal when freshly downloaded, checksum-verified
#: dependencies fail its runtime check (tools, Python extensions such as
#: ``math`` needing GLIBC_2.44, Perl, C headers). Its other failures (network,
#: repository layout) do not print it.
UPSTREAM_DEPENDENCY_RUNTIME_FAILURE = "Downloaded dependencies do not run on this host"


def retire_build_adapter_command(audio_root: Path) -> str:
    """Remove the adapted build copies of earlier releases from the user checkout.

    They are untracked files, so they would keep the checkout "modified", and
    the copied cache can hold hundreds of MiB. Runs as the desktop user; a
    symbolic link is removed as a link, never followed.
    """
    qaudio = shlex.quote(str(audio_root))
    candidates = " ".join(
        [f"{qaudio}/{name}" for name in LEGACY_BUILD_ADAPTER_FILES] + [f"{qaudio}/deps-bc250cc-*"]
    )
    # A previous attempt may already have removed deps-bc250cc-* while Kbuild
    # still includes its generated dependency files. Run this scan even when
    # no adapter remains, and never follow links out of the source checkout.
    cleanup = r'''import os, pathlib, sys
tree = pathlib.Path(sys.argv[1]) / "valve-kernel"
if tree.is_dir() and not tree.is_symlink():
    for root, dirs, files in os.walk(tree, followlinks=False):
        parent = pathlib.Path(root)
        dirs[:] = [d for d in dirs if not (parent / d).is_symlink() and d != ".git"]
        for name in files:
            if not name.startswith(".") or not name.endswith((".cmd", ".d")):
                continue
            path = parent / name
            if path.is_symlink() or path.stat().st_size > 2 * 1024 * 1024:
                continue
            if b"/deps-bc250cc-" not in path.read_bytes():
                continue
            target = parent / name[1:].rsplit(".", 1)[0]
            if target.suffix in ("", ".o", ".a", ".ko") and target.is_file() and not target.is_symlink():
                target.unlink()
            path.unlink()
'''
    return (
        "bc250_adapter_found=0; "
        f"for bc250_adapter in {candidates}; do "
        'if [ -e "$bc250_adapter" ] || [ -L "$bc250_adapter" ]; then '
        'rm -rf -- "$bc250_adapter"; bc250_adapter_found=1; fi; done; '
        'if [ "$bc250_adapter_found" = 1 ]; then '
        'echo "[INFO] Removed the build adapter of an earlier Control Center release; '
        'the toolkit now selects the installed SteamOS channel itself."; fi; '
        + shlex.join(("/usr/bin/python3", "-I", "-c", cleanup, str(audio_root)))
    )


def build_dependencies_command(audio_root: Path) -> str:
    """Run the toolkit's own dependency step first, so a mismatch fails early.

    ``fetch-sources.sh`` runs ``fetch-build-deps.sh`` again later; with the
    cache already matching it only re-reads the two package databases. Before
    the Valve kernel download, a glibc mismatch costs seconds instead of the
    whole download, and its failure gets the SteamOS build diagnostic.
    """
    qaudio = shlex.quote(str(audio_root))
    failure = shlex.quote(UPSTREAM_DEPENDENCY_RUNTIME_FAILURE)
    return (
        'bc250_deps_log="$(mktemp "${XDG_RUNTIME_DIR:-/tmp}/bc250-build-deps.XXXXXX")"; '
        # The script's own status, with or without pipefail; errexit is off
        # inside a list on the left of ||.
        'bc250_deps_rc=0; '
        f'{{ /usr/bin/bash {qaudio}/fetch-build-deps.sh 2>&1 | tee "$bc250_deps_log"; '
        'bc250_deps_rc=${PIPESTATUS[0]}; } || true; '
        'if [ "$bc250_deps_rc" != 0 ]; then '
        f'if grep -qF {failure} "$bc250_deps_log"; then '
        'echo "[ERROR] STEAMOS_BUILD_RUNTIME_INCOMPATIBLE: the build dependencies of this SteamOS '
        'channel do not run on its system libraries. System libraries were not changed and the '
        'previous dependency cache was kept."; fi; '
        'rm -f -- "$bc250_deps_log"; exit "$bc250_deps_rc"; fi; '
        'rm -f -- "$bc250_deps_log"'
    )


def _module_verified_guard(status_file: str) -> str:
    """Shell predicate matching the conservative Python module contract.

    It deliberately evaluates every matching line for the running kernel, so
    a mixed status report cannot select a boot-policy-only repair.
    """
    marker = shlex.quote(MODULE_MARKER)
    return (
        "awk -v release=\"$running_release\" -v marker=" + marker + " "
        "'BEGIN { prefix=\"[bc250-amdgpu] \" release \": \"; state_prefix=\"[bc250-amdgpu] state: \"; seen=0; bad=0 } "
        'index($0, prefix) == 1 { seen=1; value=substr($0, length(prefix)+1); '
        'if (value != marker && index(value, marker " (") != 1) bad=1 } '
        'index($0, state_prefix) == 1 { value=substr($0, length(state_prefix)+1); '
        'if (value == "missing" || value == "not-installed") bad=1 } '
        "END { exit !(seen && !bad) }' " + status_file
    )


def _policy_active_guard(status_file: str) -> str:
    """Match active-policy evidence and reject conflicting summary lines."""
    marker = shlex.quote(POLICY_ACTIVE_MARKER.removeprefix("scheduler policy: "))
    reboot = shlex.quote(POLICY_REBOOT_MARKER.removeprefix("scheduler policy: "))
    return (
        "awk -v active=" + marker + " -v reboot=" + reboot + " "
        "'BEGIN { prefix=\"[bc250-amdgpu] scheduler policy: \"; state_prefix=\"[bc250-amdgpu] state: \"; "
        "seen_active=0; seen_reboot=0; summary_bad=0; summary_seen=\"\"; conflict=0 } "
        'index($0, prefix) == 1 { value=substr($0, length(prefix)+1); if (value == active) seen_active=1; if (value == reboot) seen_reboot=1 } '
        'index($0, state_prefix) == 1 { value=substr($0, length(state_prefix)+1); if (summary_seen != "" && summary_seen != value) conflict=1; summary_seen=value; if (value != "installed") summary_bad=1 } '
        "END { exit !(seen_active && !seen_reboot && summary_seen == \"installed\" && !summary_bad && !conflict) }' " + status_file
    )


def _policy_reboot_guard(status_file: str) -> str:
    """Match persisted-but-not-active policy evidence without mixed summaries."""
    marker = shlex.quote(POLICY_ACTIVE_MARKER.removeprefix("scheduler policy: "))
    reboot = shlex.quote(POLICY_REBOOT_MARKER.removeprefix("scheduler policy: "))
    return (
        "awk -v active=" + marker + " -v reboot=" + reboot + " "
        "'BEGIN { prefix=\"[bc250-amdgpu] scheduler policy: \"; state_prefix=\"[bc250-amdgpu] state: \"; "
        "seen_active=0; seen_reboot=0; summary_bad=0; summary_seen=\"\"; conflict=0 } "
        'index($0, prefix) == 1 { value=substr($0, length(prefix)+1); if (value == active) seen_active=1; if (value == reboot) seen_reboot=1 } '
        'index($0, state_prefix) == 1 { value=substr($0, length(state_prefix)+1); if (summary_seen != "" && summary_seen != value) conflict=1; summary_seen=value; if (value != "installed") summary_bad=1 } '
        "END { exit !(seen_reboot && !seen_active && summary_seen == \"installed\" && !summary_bad && !conflict) }' " + status_file
    )


def _policy_deferred_guard(status_file: str) -> str:
    """Match upstream's "policy waits for RADV" step: no policy line, one installed summary."""
    deferred = shlex.quote(POLICY_DEFERRED_MARKER.removeprefix("scheduler policy: "))
    return (
        "awk -v deferred=" + deferred + " "
        "'BEGIN { prefix=\"[bc250-amdgpu] scheduler policy: \"; state_prefix=\"[bc250-amdgpu] state: \"; "
        "seen_deferred=0; other_policy=0; summary_bad=0; summary_seen=\"\"; conflict=0 } "
        'index($0, prefix) == 1 { value=substr($0, length(prefix)+1); if (value == deferred) seen_deferred=1; else other_policy=1 } '
        'index($0, state_prefix) == 1 { value=substr($0, length(state_prefix)+1); if (summary_seen != "" && summary_seen != value) conflict=1; summary_seen=value; if (value != "installed") summary_bad=1 } '
        "END { exit !(seen_deferred && !other_policy && summary_seen == \"installed\" && !summary_bad && !conflict) }' " + status_file
    )


def _runtime_policy_active_guard(cmdline_file: str) -> str:
    """Require the live kernel to have exactly one scheduler-policy token.

    The toolkit's status report is persistent-policy evidence.  A fresh
    `/proc/cmdline` read is separate evidence for *this boot*, and should not
    be silently overridden by a stale or concatenated status payload.
    """
    return (
        "awk 'BEGIN { seen=0; bad=0 } "
        "{ for (i=1; i<=NF; i++) if (index($i, \"amdgpu.sched_policy=\") == 1) "
        "{ seen++; if ($i != \"amdgpu.sched_policy=2\") bad=1 } } "
        "END { exit !(seen == 1 && !bad) }' " + cmdline_file
    )


def _runtime_policy_not_active_guard(cmdline_file: str) -> str:
    """Accept reboot-pending evidence only when this boot is not exactly `=2`."""
    return "! " + _runtime_policy_active_guard(cmdline_file)


def _policy_runtime_coherent_guard(status_file: str, cmdline_file: str) -> str:
    """Pair persistent status with the independently observed live boot."""
    active = _policy_active_guard(status_file)
    reboot = _policy_reboot_guard(status_file)
    runtime_active = _runtime_policy_active_guard(cmdline_file)
    runtime_not_active = _runtime_policy_not_active_guard(cmdline_file)
    return f'{{ {{ {active} && {runtime_active}; }} || {{ {reboot} && {runtime_not_active}; }}; }}'


def build_steamos_amdgpu_diagnostic_command(
    *, script: Path, cmdline_path: Path = Path("/proc/cmdline"), backend_guard: str = ""
) -> str:
    """Build a read-only privileged status probe with explicit reboot semantics."""
    qscript = shlex.quote(str(script))
    qcmdline = shlex.quote(str(cmdline_path))
    backend_ready = str(backend_guard or f"test -f {qscript}").strip()
    module_verified_only = _module_verified_guard('"$amdgpu_status_file"')
    policy_active_only = _policy_active_guard('"$amdgpu_status_file"')
    policy_reboot_only = _policy_reboot_guard('"$amdgpu_status_file"')
    policy_deferred_only = _policy_deferred_guard('"$amdgpu_status_file"')
    runtime_active_only = _runtime_policy_active_guard(qcmdline)
    runtime_not_active = _runtime_policy_not_active_guard(qcmdline)
    return _join([
        'echo "== AMDGPU backend validation =="',
        'running_release="$(uname -r)"',
        f'{backend_ready} || {{ echo "ERROR: protected SteamOS AMDGPU backend is unavailable or untrusted; use Prepare SteamOS compatibility from Desktop Mode."; exit 39; }}',
        f'test -r {qcmdline} || {{ echo "ERROR: the live kernel command line is not readable"; exit 39; }}',
        'amdgpu_status_file="$(mktemp "${XDG_RUNTIME_DIR:-/tmp}/bc250-amdgpu-diagnostic.XXXXXX")"',
        'chmod 0600 "$amdgpu_status_file"',
        "trap 'rm -f -- \"$amdgpu_status_file\"' EXIT",
        f'sudo /usr/bin/bash {qscript} status >"$amdgpu_status_file" 2>&1 || true',
        'cat "$amdgpu_status_file"',
        f'{module_verified_only} || '
        '{ echo "ERROR: the reviewed AMDGPU override is not verified for the running kernel"; exit 39; }',
        f'if {policy_active_only} && {runtime_active_only}; then '
        'echo "[OK] AMDGPU module and scheduler policy are active for this boot."; '
        f'elif {policy_reboot_only} && {runtime_not_active}; then '
        'echo "[WARN] AMDGPU module and persistent scheduler policy are verified; reboot is pending to activate amdgpu.sched_policy=2."; '
        f'elif {policy_deferred_only}; then '
        'echo "[OK] AMDGPU module verified. amdgpu.sched_policy=2 is enabled together with Mesa / RADV, which is not installed yet."; '
        'else echo "ERROR: the AMDGPU module is verified, but scheduler policy persistence is incomplete"; exit 39; fi',
        'rm -f -- "$amdgpu_status_file"',
        'trap - EXIT',
    ])


def build_steamos_compatibility_command(
    *,
    script: Path,
    boot_config: Path,
    checkout_command: str,
    install: bool,
    telemetry_oc_overlay_command: str = "",
    module_install_command: str = "",
    cmdline_path: Path = Path("/proc/cmdline"),
    module_root: Path = Path("/usr/lib/modules"),
    backend_guard: str = "",
) -> str:
    """Build the audited decision workflow; generated code performs no action here."""
    qscript = shlex.quote(str(script))
    qboot = shlex.quote(str(boot_config))
    qcmdline = shlex.quote(str(cmdline_path))
    qmodule_root = shlex.quote(str(module_root))
    backend_ready = str(backend_guard or f"test -f {qscript} && test -f {qboot}").strip()
    overlay = str(telemetry_oc_overlay_command or "").strip().rstrip(";")
    install_module_command = str(module_install_command or "").strip().rstrip(";")
    if not install_module_command:
        install_module_command = "; ".join(part for part in (
            overlay,
            "export BC250_CONTROL_CENTER_OC_TELEMETRY=1",
            f"/usr/bin/bash {qscript}",
        ) if part)
    module_verified_only = _module_verified_guard('"$status_file"')
    policy_active_only = _policy_active_guard('"$status_file"')
    policy_reboot_only = _policy_reboot_guard('"$status_file"')
    policy_deferred_only = _policy_deferred_guard('"$status_file"')
    runtime_active_only = _runtime_policy_active_guard(qcmdline)
    runtime_not_active = _runtime_policy_not_active_guard(qcmdline)
    policy_runtime_coherent = _policy_runtime_coherent_guard('"$status_file"', qcmdline)
    oc_marker = f'{qmodule_root}/$running_release/updates/{OC_TELEMETRY_MARKER_NAME}'
    # The marker contains the SHA-256 of the exact override installed by this
    # application. A stale marker after rollback cannot validate another module.
    oc_telemetry_guard = (
        f'oc_marker={oc_marker}; '
        'oc_module="$(modinfo -k "$running_release" -F filename amdgpu 2>/dev/null || true)"; '
        '[ -f "$oc_marker" ] && [ ! -L "$oc_marker" ] && '
        '[ -f "$oc_module" ] && [ ! -L "$oc_module" ] && '
        'oc_expected="$(tr -d "\\n" < "$oc_marker")" && '
        'oc_actual="$(sha256sum "$oc_module" | awk \'{print $1}\')" && '
        '[ "$oc_expected" = "$oc_actual" ]'
    )
    oc_marker_write_command = (
        f'oc_marker={oc_marker}; '
        'oc_module="$(modinfo -k "$running_release" -F filename amdgpu 2>/dev/null || true)"; '
        '[ -f "$oc_module" ] && [ ! -L "$oc_module" ] || '
        '{ echo "ERROR: patched AMDGPU module is not a safe regular file for telemetry attestation."; exit 38; }; '
        'sudo install -d -m 0755 "$(dirname "$oc_marker")"; '
        'sha256sum "$oc_module" | awk \'{print $1}\' | sudo tee "$oc_marker" >/dev/null; '
        'sudo chmod 0644 "$oc_marker"; '
        'echo "[OK] BC250 high-OC telemetry attestation installed."'
    )
    # Unit-level callers that do not request the Control Center overlay retain
    # the generic upstream decision contract. The application always supplies
    # the overlay for the explicit SteamOS compatibility action.
    oc_telemetry_verified = oc_telemetry_guard if overlay else 'true'
    oc_marker_write = oc_marker_write_command if overlay else ':'
    commands = [
        'echo "== SteamOS compatibility: source validation =="',
        'echo "[INFO] Scope: patched AMDGPU telemetry/compute support and scheduler boot policy."',
        'echo "[INFO] This workflow does not install the optional Mesa/RADV performance patch."',
    ]
    if install:
        # R-f901e064 / R-ec163c9d: reject a new unsupported kernel before
        # cloning/staging the protected backend or asking for sudo.
        kernel_patterns = "|".join(
            f"{base}.*{marker}*"
            for base in SUPPORTED_KERNEL_BASES
            for marker in ("valve", "neptune")
        )
        kernel_bases = ", ".join(SUPPORTED_KERNEL_BASES)
        commands.extend([
            'running_release="$(uname -r)"',
            'printf "Kernel: %s\\n" "$running_release"',
            f'case "$running_release" in {kernel_patterns}) ;; *) echo "ERROR: the reviewed SteamOS kernel backend supports kernel bases {kernel_bases} on Valve or Neptune kernels; running: $running_release"; '
            'echo "An updated, reviewed backend is required for this kernel. No system changes were made."; exit 38 ;; esac',
            'case "$running_release" in 7.3.*) echo "[INFO] Kernel 7.3 (SteamOS 3.10 Preview) detected: building against exact Valve Kbuild headers. SteamOS 3.9 systems using kernel 7.2 follow a separate compatibility path." ;; esac',
        ])
    if install:
        backend_check = (
            f'{backend_ready} || {{ echo "ERROR: protected SteamOS AMDGPU backend is unavailable or untrusted; '
            'use Prepare SteamOS compatibility from Desktop Mode."; exit 38; }'
        )
    else:
        backend_check = (
            f'if ! {{ {backend_ready}; }}; then '
            'echo "== SteamOS compatibility: read-only preflight =="; '
            'echo "[INFO] No system setting will be changed by this check."; '
            'running_release="$(uname -r)"; printf "Kernel: %s\\n" "$running_release"; '
            'echo "== Decision =="; '
            'echo "INSTALL AVAILABLE: compatibility is not installed for this running kernel."; '
            'echo "[INFO] Use Install AMDGPU or Prepare SteamOS compatibility when ready."; '
            'exit 0; fi'
        )
    commands.extend([
        checkout_command,
        backend_check,
        f'test -r {qcmdline} || {{ echo "ERROR: the live kernel command line is not readable"; exit 38; }}',
        'status_file="$(mktemp "${XDG_RUNTIME_DIR:-/tmp}/bc250-amdgpu-status.XXXXXX")"',
        'chmod 0600 "$status_file"',
        "trap 'rm -f -- \"$status_file\"' EXIT",
    ])
    if not install:
        commands.append(
            'echo "== SteamOS compatibility: read-only preflight =="; '
            'echo "[INFO] No system setting will be changed by this check."; '
            'running_release="$(uname -r)"; printf "Kernel: %s\\n" "$running_release"; '
            f'/usr/bin/bash {qscript} status >"$status_file" 2>&1 || true; '
            f'if {module_verified_only} && {policy_active_only} && {runtime_active_only} && {{ {oc_telemetry_verified}; }}; then '
            'cat "$status_file"; echo "== Decision =="; echo "READY: module and scheduler policy are installed for the running kernel."; '
            f'elif {module_verified_only} && {policy_reboot_only} && {runtime_not_active} && {{ {oc_telemetry_verified}; }}; then '
            'cat "$status_file"; echo "== Decision =="; echo "REBOOT PENDING: module and persistent scheduler policy are verified; reboot to activate amdgpu.sched_policy=2."; '
            f'elif {module_verified_only} && {policy_deferred_only} && {{ {oc_telemetry_verified}; }}; then '
            'cat "$status_file"; echo "== Decision =="; echo "READY FOR MESA / RADV: the module is verified for the running kernel; amdgpu.sched_policy=2 is enabled together with Mesa / RADV."; '
            f'elif {module_verified_only} && {{ {oc_telemetry_verified}; }}; then cat "$status_file"; '
            'if [ ! -r /efi/EFI/steamos/grub.cfg ]; then echo "== Decision =="; echo "PRIVILEGED CHECK REQUIRED: the AMDGPU module is verified, but EFI policy is root-readable."; '
            'echo "[INFO] Use Prepare SteamOS compatibility to validate or repair it without rebuilding amdgpu."; '
            'else echo "== Decision =="; echo "REPAIR AVAILABLE: the AMDGPU module is verified, but the scheduler boot policy is incomplete."; '
            'echo "[INFO] Use Prepare SteamOS compatibility; Control Center will repair the boot policy without rebuilding amdgpu."; fi; '
            'else cat "$status_file" 2>/dev/null || true; echo "== Decision =="; echo "INSTALL AVAILABLE: compatibility is not installed for this running kernel."; '
            'echo "[INFO] Use the explicit Prepare SteamOS compatibility action when you are ready to modify amdgpu/initramfs and reboot."; fi'
        )
    else:
        commands.extend(
            [
                'echo "== SteamOS compatibility: privileged preflight =="',
                'running_release="$(uname -r)"',
                'printf "Kernel: %s\\n" "$running_release"',
                'lspci -Dnnd 1002:13fe 2>/dev/null | grep -q . || { echo "ERROR: AMD BC-250 PCI device 1002:13fe was not detected"; exit 38; }',
                'echo "Hardware: AMD BC-250 [1002:13fe] detected"',
                (
                'running_release="$(uname -r)"; '
                f'sudo /usr/bin/bash {qscript} status >"$status_file" 2>&1 || true; '
                f'if {module_verified_only} && {policy_active_only} && {runtime_active_only} && {{ {oc_telemetry_verified}; }}; then '
                'cat "$status_file"; echo "== Decision =="; echo "READY: no changes are necessary."; '
                'echo "== Result =="; echo "[OK] SteamOS compatibility is active for the running kernel."; '
                f'elif {module_verified_only} && {policy_reboot_only} && {runtime_not_active} && {{ {oc_telemetry_verified}; }}; then '
                'cat "$status_file"; echo "== Decision =="; echo "REBOOT PENDING: no additional changes are necessary."; '
                'BC250_REBOOT_REQUIRED=1; echo "== Result =="; echo "[OK] Module and persistent boot policy are verified. REBOOT REQUIRED to activate amdgpu.sched_policy=2."; '
                f'elif {module_verified_only} && {policy_deferred_only} && {{ {oc_telemetry_verified}; }}; then '
                'cat "$status_file"; echo "== Decision =="; echo "READY FOR MESA / RADV: no kernel changes are necessary."; '
                'echo "== Result =="; echo "[OK] The AMDGPU module is verified for the running kernel. Install Mesa / RADV next; it enables amdgpu.sched_policy=2 together with the patched driver."; '
                f'elif {module_verified_only} && {{ {oc_telemetry_verified}; }}; then cat "$status_file"; '
                'echo "== Decision =="; echo "REPAIR POLICY ONLY: repairing only the SteamOS scheduler boot policy; the kernel module will not be rebuilt."; '
                'echo "== Action =="; echo "Installing and validating amdgpu.sched_policy=2..."; '
                f'sudo /usr/bin/bash {qboot} install; sudo /usr/bin/bash {qboot} configured || '
                '{ echo "ERROR: SteamOS scheduler boot-policy repair did not validate."; exit 38; }; '
                f'sudo /usr/bin/bash {qscript} status >"$status_file" 2>&1 || true; cat "$status_file"; '
                f'{module_verified_only} && {policy_runtime_coherent} || '
                '{ echo "ERROR: SteamOS scheduler boot-policy repair did not produce verified final toolkit evidence."; exit 38; }; '
                'BC250_REBOOT_REQUIRED=1; echo "== Result =="; echo "[OK] SteamOS scheduler boot policy repaired. REBOOT REQUIRED to activate amdgpu.sched_policy=2."; '
                'else cat "$status_file" 2>/dev/null || true; echo "== Decision =="; echo "INSTALL MODULE AND POLICY: compatibility is absent for this kernel."; '
                'echo "== Action =="; echo "Building and installing the validated SteamOS fixes..."; '
                'echo "[INFO] This changes amdgpu/initramfs and requires a reboot. If exact headers are unavailable, upstream may need a long build and about 40 GiB of temporary space."; '
                f'{install_module_command}; {oc_marker_write}; '
                f'sudo /usr/bin/bash {qscript} status >"$status_file" 2>&1 || true; '
                # The reviewed installer leaves the policy off until RADV setup;
                # turning it back on here activated one half alone.
                f'if {module_verified_only} && {policy_deferred_only} && {{ {oc_telemetry_verified}; }}; then cat "$status_file"; '
                'BC250_REBOOT_REQUIRED=1; echo "== Result =="; echo "[OK] Module verified. REBOOT REQUIRED to load the patched AMDGPU module; then install Mesa / RADV, which enables amdgpu.sched_policy=2 together with the patched driver."; '
                f'else sudo /usr/bin/bash {qboot} install; sudo /usr/bin/bash {qboot} configured || '
                '{ echo "ERROR: SteamOS scheduler boot policy was not persisted after installation."; exit 38; }; '
                f'sudo /usr/bin/bash {qscript} status >"$status_file" 2>&1 || true; cat "$status_file"; '
                f'{module_verified_only} && {policy_runtime_coherent} && {{ {oc_telemetry_verified}; }} || '
                '{ echo "ERROR: SteamOS fixes did not validate after installation."; exit 38; }; '
                'BC250_REBOOT_REQUIRED=1; echo "== Result =="; echo "[OK] Module and boot policy verified. REBOOT REQUIRED to load the patched AMDGPU module."; fi; fi'
                ),
            ]
        )
    commands.extend(['rm -f -- "$status_file"', "trap - EXIT"])
    return _join(commands)
