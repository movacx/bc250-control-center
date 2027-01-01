"""Guards that keep failure reporting diagnosable.

These tests exist because the interface used to print bare numbers such as
"code 43": the privileged helpers exited with statuses 20-57 while the terminal
explained only 13 unrelated ones. Nothing failed when the two drifted apart, so
the drift stayed invisible until a user hit it.
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

import pytest
from bc250cc.infrastructure.terminal.terminal_plan import workflow_wrapper
from bc250cc.shared import error_catalog

HELPERS = Path("platform/provisioners/legacy")
QUICK_ACCESS_HELPER = HELPERS / "bc250-quick-access-helper"

# Every fail(..., <status>) call, whatever shape its message takes. Matching
# only the literal "PREFIX: ..." form missed status 10, whose message arrives
# through a variable — exactly the kind of gap this test exists to catch.
_FAIL_WITH_STATUS = re.compile(r"fail\(.*?,\s*(\d+)\s*\)", re.S)
# `int(value, 10)` and friends also end in ", 10)"; only count real fail calls.
_FAIL_CALL = re.compile(r"\bfail\(")


def _statuses_in(source: str) -> set[int]:
    statuses: set[int] = set()
    lines = source.splitlines()
    for line_number, line in enumerate(lines):
        if not _FAIL_CALL.search(line):
            continue
        # A fail() call may span lines; join the next few to find its status.
        window = "\n".join(lines[line_number:line_number + 8])
        match = _FAIL_WITH_STATUS.search(window)
        if match:
            statuses.add(int(match.group(1)))
    return statuses


def _helper_files() -> list[Path]:
    return sorted(path for path in HELPERS.glob("bc250-*") if path.is_file())


def test_every_status_a_helper_emits_is_explained() -> None:
    """No helper may exit with a status the catalog cannot explain.

    Checking only the Quick Access helper once hid 27 unmapped statuses in the
    SteamOS game helper — including 43, the number that started this work.
    """
    known = error_catalog.known_exit_statuses()
    unexplained = {
        path.name: sorted(_statuses_in(path.read_text(encoding="utf-8", errors="replace")) - known)
        for path in _helper_files()
    }
    offenders = {name: codes for name, codes in unexplained.items() if codes}
    assert not offenders, (
        "these helper exit statuses have no catalog entry, so the interface "
        f"would print the bare number: {offenders}"
    )


def test_success_never_reports_an_exit_code(tmp_path: Path) -> None:
    """A successful run is not a diagnosis; it must not print a status."""
    wrapped = workflow_wrapper("true", tmp_path / "status", tmp_path / "log")
    result = subprocess.run(
        ["/usr/bin/bash", "-c", wrapped],
        input="\n", capture_output=True, text=True, check=False,
    )
    assert result.returncode == 0
    assert "Completed" in result.stdout
    assert "exit code" not in result.stdout.lower()
    assert "Diagnostic code" not in result.stdout


@pytest.mark.parametrize(
    ("status", "code"),
    (
        # Defined by bash and coreutils, the same for every program.
        (127, "BC250-CMD-001"),
        (124, "BC250-TIMEOUT-001"),
        # A helper's numbers (22 is Cyan D-Bus, 51 CPU, 43 range) are read by
        # the helper's caller, not by the terminal: a workflow's status is the
        # status of whatever ran last. ``make`` exits 2 and ``curl --fail``
        # 22, and the terminal once called an Oberon build failure a helper
        # version mismatch (R-bb33f44b) and an HTTP 504 "Cyan is stopped"
        # (R-530bd5f6). With no words to read, the code is the neutral one.
        (22, "BC250-GENERAL-001"),
        (51, "BC250-GENERAL-001"),
        (43, "BC250-GENERAL-001"),
        (2, "BC250-GENERAL-001"),
        (3, "BC250-GENERAL-001"),
    ),
)
def test_a_silent_status_is_explained_only_when_the_shell_defines_it(
    tmp_path: Path, status: int, code: str
) -> None:
    wrapped = workflow_wrapper(f"exit {status}", tmp_path / "s", tmp_path / "l")
    result = subprocess.run(
        ["/usr/bin/bash", "-c", wrapped],
        input="\n", capture_output=True, text=True, check=False,
    )
    assert result.returncode == status
    assert f"Diagnostic code: {code}" in result.stdout
    assert "What happened:" in result.stdout
    assert "How to fix it:" in result.stdout
    for borrowed in ("BC250-DBUS-001", "BC250-CPU-001", "BC250-RANGE-001", "BC250-PROTOCOL-001"):
        assert borrowed not in result.stdout


def test_helper_statuses_still_resolve_for_the_helpers_callers() -> None:
    """The table stays for ``describe_failure``; only the terminal stopped reading it."""
    assert error_catalog.for_exit_status(22).code == "BC250-DBUS-001"
    assert error_catalog.for_exit_status(43).code == "BC250-RANGE-001"
    assert error_catalog.for_exit_status(51).code == "BC250-CPU-001"


def test_catalog_identifiers_are_unique_and_well_formed() -> None:
    codes = [entry.code for entry in error_catalog.all_codes()]
    assert len(codes) == len(set(codes)), "duplicate diagnostic identifier"
    pattern = re.compile(r"^BC250-[A-Z]+-\d{3}$")
    assert [code for code in codes if not pattern.match(code)] == []


def test_no_two_entries_claim_the_same_exit_status() -> None:
    """One status must map to one diagnosis, or the mapping is ambiguous."""
    seen: dict[int, str] = {}
    for entry in error_catalog.all_codes():
        for status in entry.exit_statuses:
            assert status not in seen, (
                f"status {status} claimed by both {seen[status]} and {entry.code}"
            )
            seen[status] = entry.code


def test_every_entry_offers_a_next_step() -> None:
    """A diagnosis without an action leaves the user stuck."""
    for entry in error_catalog.all_codes():
        assert entry.summary.strip(), f"{entry.code} has no summary"
        assert entry.cause.strip(), f"{entry.code} has no cause"
        assert entry.action.strip(), f"{entry.code} has no action"


DECKY_PLUGIN = Path("apps/decky/src/index.tsx")


def test_quick_access_panel_uses_the_same_identifiers() -> None:
    """Game Mode and the Desktop must not invent separate ids.

    The panel used its own BC250-QAM-* scheme, so one fault was reported under
    two different codes depending on where the user hit it.
    """
    source = DECKY_PLUGIN.read_text(encoding="utf-8")
    assert "BC250-QAM-" not in source, "the panel reintroduced a private id scheme"
    used = set(re.findall(r'"(BC250-[A-Z]+-\d{3})"', source))
    unknown = sorted(used - set(error_catalog.BY_CODE))
    assert not unknown, f"panel reports ids the catalog does not define: {unknown}"


def _run_workflow(tmp_path: Path, script: str) -> str:
    wrapped = workflow_wrapper(script, tmp_path / "s", tmp_path / "l")
    return subprocess.run(
        ["/usr/bin/bash", "-c", wrapped],
        input="\n", capture_output=True, text=True, check=False,
    ).stdout


def test_a_workflows_own_error_wins_over_a_status_guess(tmp_path: Path) -> None:
    """Our scripts name the exact kernel or package; a rule cannot.

    Status 43 maps to BC250-RANGE-001, which once answered a "kernel headers
    do not match" failure with "the requested value is outside the supported
    range" — contradicting the script the user had just read.
    """
    output = _run_workflow(tmp_path, (
        "echo '[ERROR] PWM installation stopped because kernel and headers do not match.'; "
        "echo '[ERROR] Install headers for exactly: 7.2.3-1.87-cachyos-bc250'; "
        "exit 43"
    ))
    assert "kernel and headers do not match" in output
    assert "Install headers for exactly: 7.2.3-1.87-cachyos-bc250" in output
    # Matched from the script's own words, not from the status.
    assert "BC250-KERNEL-001" in output
    # The misleading rule must not appear at all.
    assert "BC250-RANGE-001" not in output
    assert "outside the supported range" not in output


def test_third_party_output_still_uses_the_catalog(tmp_path: Path) -> None:
    """Only our own bracketed [ERROR] lines count as a self-explanation.

    pacman writes lowercase "error:"; treating that as an explanation would
    throw away a rule that says something more useful than the raw line.
    """
    output = _run_workflow(tmp_path, (
        "echo \"error: failed retrieving file 'x.db' from github.com : "
        "The requested URL returned error: 404\"; exit 1"
    ))
    assert "BC250-UPSTREAM-404" in output
    assert "BC250-WORKFLOW-001" not in output


def test_a_scripts_exit_status_never_lends_its_cause(tmp_path: Path) -> None:
    """Scripts reuse numbers that mean something else for a helper.

    The SteamOS fan script exits 22, which a helper uses for a Cyan D-Bus
    fault; the terminal once explained a fan driver failure with "Cyan is
    stopped". The script's own words pick the rule.
    """
    output = _run_workflow(tmp_path, (
        "echo '[INFO] Reloading the system D-Bus policy for Cyan'; "
        "echo '[ERROR] nct6687 load verification failed or the fan/PWM hwmon is not ready'; "
        "echo '-- No entries --'; exit 22"
    ))
    assert "BC250-FAN-001" in output
    assert "BC250-DBUS-001" not in output
    assert error_catalog.BY_CODE["BC250-DBUS-001"].cause not in output


def test_an_unrecognised_script_error_keeps_a_neutral_code_and_no_borrowed_cause(tmp_path: Path) -> None:
    output = _run_workflow(tmp_path, "echo '[ERROR] Something odd happened'; exit 22")
    assert "Something odd happened" in output
    assert "BC250-WORKFLOW-001" in output
    assert error_catalog.BY_CODE["BC250-DBUS-001"].cause not in output
    assert error_catalog.BY_CODE["BC250-WORKFLOW-001"].action in output


@pytest.mark.parametrize(("line", "code"), [
    ("SteamOS repair failed safely: only headers for another kernel were found or the exact Neptune headers are unavailable.", "BC250-KERNEL-001"),
    ("Module/kernel mismatch: nct6687 was built for 6.1 but the running kernel is 6.18", "BC250-KERNEL-001"),
    ("No usable nct6687 module is available for 6.18", "BC250-FAN-001"),
    ("UMR still does not start after rebuilding it:", "BC250-UMR-001"),
    ("/var has only 40 MB free and this needs about 300 MB.", "BC250-STORAGE-001"),
    ("SteamOS reports a writable root, but /usr is still read-only.", "BC250-IMMUTABLE-001"),
    ("Unable to download the pinned cyan-skillfish-governor-smu release v0.4.14", "BC250-NET-001"),
])
def test_our_scripts_errors_get_their_areas_code(tmp_path: Path, line: str, code: str) -> None:
    output = _run_workflow(tmp_path, f"echo '[ERROR] {line}'; exit 1")
    assert f": {code}" in output


# Found by the October 2026 error-code audit: each message used to land on a
# different code in the terminal and in the desktop, or on a misleading one.
_AUDITED = {
    "QUICK_ACCESS_GPU_ALLOWED: requested Oberon range is unsupported": "BC250-RANGE-001",
    "QUICK_ACCESS_CU_MODE: target must be an even value from 24 through 40.": "BC250-RANGE-001",
    "QUICK_ACCESS_GPU_SAFE_POINT: invalid TOML ceiling.": "BC250-CONFIG-001",
    "SMU_IN_USE: another tool holds the SMU": "BC250-BUSY-001",
    "smu returned status 0x00 for queue 3 msg 0x01": "BC250-BUSY-001",
    "smu timed out after 5s for msg 0x3B (last status 0x00)": "BC250-BUSY-001",
    "QUICK_ACCESS_VRAM: unsupported size": "BC250-VRAM-001",
    "QUICK_ACCESS_GDDR6: the GDDR6 patch did not finish in time.": "BC250-TIMEOUT-001",
    "[ERROR] kernel-devel mismatch: a belongs to b but the running kernel is c": "BC250-KERNEL-001",
    "[ERROR] nct6687.ko was not produced": "BC250-KERNEL-001",
    "[ERROR] nct6687 is not available for 6.12.0": "BC250-KERNEL-001",
    "[ERROR] rebuilt nct6687 has vermagic 6.1, expected 6.2; refusing to install it": "BC250-KERNEL-001",
    "[ERROR] nct6687 could not be loaded for 6.12.0": "BC250-FAN-001",
    "[ERROR] /var has only 120 MB free and this needs 900 MB": "BC250-STORAGE-001",
    "ERROR: not enough free space on /var: the 16 GiB swapfile needs 11 GiB kept free after it, 27 GiB in all, and /var has 9 GiB": "BC250-STORAGE-001",
    "Insufficient disk space: a 16 GiB swapfile must still leave 2 GiB free on /var": "BC250-STORAGE-001",
    "ERROR: another BC250 system preparation is already running": "BC250-BUSY-001",
    "Unable to download https://example.invalid/cyan.tar.gz": "BC250-NET-001",
    "[ERROR] SteamOS reports a writable root": "BC250-IMMUTABLE-001",
    "[ERROR] protected BC250 OpenRC service helper is missing; reinstall Control Center.": "BC250-HELPER-001",
    "[ERROR] the reviewed root-owned SteamOS graphics backend is unavailable or changed": "BC250-HELPER-001",
    "[ERROR] umr is installed but does not start: a library it needs is missing.": "BC250-UMR-001",
    "GPU load or live clock telemetry is unavailable. The Oberon profile was not changed; close 3D applications and refresh before retrying.": "BC250-GPU-001",
    "Oberon profile changes require an idle GPU (observed 45% load, 1850 MHz). Wait for the GPU to return to 1000 MHz, then retry.": "BC250-BUSY-001",
    "ERROR: BC250_SENSOR_LOCKDOWN_INTEGRITY: nct6687": "BC250-KERNEL-003",
    "[ERROR] Kernel lockdown is active (none [confidentiality]), so Linux rejected loading nct6687.ko": "BC250-KERNEL-001",
    "Error! DKMS tree already contains: bc250-memory/1.0.0": "BC250-KERNEL-001",
}


@pytest.mark.parametrize(("message", "code"), _AUDITED.items())
def test_audited_messages_get_the_same_right_code_everywhere(message, code):
    from bc250cc.shared import error_catalog

    from apps.desktop.core.error_diagnostics import diagnose_error

    assert (error_catalog.for_marker(message) or error_catalog.GENERAL_FAILURE).code == code
    assert diagnose_error(message, context="GPU governor").code == code


def test_preparation_terminal_explains_integrity_in_spanish(tmp_path):
    from apps.desktop.i18n import tr

    script = "echo 'ERROR: BC250_SENSOR_LOCKDOWN_INTEGRITY: nct6687'; exit 62"
    wrapped = workflow_wrapper(script, tmp_path / "s", tmp_path / "l", translate=lambda text: tr(text, "es"))
    output = subprocess.run(["bash", "-c", wrapped], input="\n", capture_output=True, text=True).stdout
    assert "BC250-KERNEL-003" in output
    assert "Ajustes adicionales > Parámetros de arranque" in output
    assert "Desactivar bloqueo" in output
    assert "BC250-KERNEL-001" not in output


@pytest.mark.parametrize("outer", ["QUICK_ACCESS_CPU", "QUICK_ACCESS_FAN", "HELPER_RANGE"])
def test_a_wrapped_helper_error_is_explained_by_its_inner_cause(outer):
    from apps.desktop.core.error_diagnostics import diagnose_error

    message = f"{outer}: SMU_IN_USE: another tool holds the SMU"
    assert error_catalog.for_marker(message).code == "BC250-BUSY-001"
    assert diagnose_error(message).code == "BC250-BUSY-001"


def test_an_unusable_cyan_config_is_not_blamed_on_dbus_by_an_earlier_log_line(tmp_path: Path) -> None:
    """R-df49405e: "Installing the missing official Cyan D-Bus policy" is an INFO line, not the cause."""
    output = _run_workflow(tmp_path, (
        "echo '[INFO] Installing the missing official Cyan D-Bus policy'; "
        "echo '[INFO] Reloading the system D-Bus policy for Cyan'; "
        "echo '[ERROR] Cyan configuration is not usable: Cyan config requires [gpu-usage] and [gpu] sections'; exit 1"
    ))
    assert "BC250-CONFIG-001" in output
    assert "BC250-DBUS-001" not in output


def test_the_generic_failure_line_does_not_replace_the_scripts_own_explanation(tmp_path: Path) -> None:
    """R-bc2d99b9: common.sh closes every failure with "Operation failed at line N".

    As the last [ERROR] line it was taken for the failure, the real cause was
    dropped and the storage rule never matched.
    """
    output = _run_workflow(tmp_path, (
        "echo '[ERROR] /var has only 78 MB free and this needs about 100 MB.'; "
        "echo '[ERROR] SteamOS keeps /var small, and a full /var breaks package installs half way.'; "
        "echo '[ERROR]   136M /var'; "
        "echo '[ERROR] Free some space (journalctl --vacuum-size=50M, pacman -Sc) and try again.'; "
        "echo 'BC250_RESULT status=error component=stress code=75 message=apply\\ failed'; "
        "echo '[ERROR] Operation failed at line 26 with exit code 75'; exit 75"
    ))
    assert "BC250-STORAGE-001" in output
    assert "What happened: /var has only 78 MB free" in output
    assert "What happened: Operation failed at line" not in output


def test_a_failure_with_only_the_generic_line_keeps_the_neutral_code(tmp_path: Path) -> None:
    output = _run_workflow(tmp_path, "echo '[ERROR] Operation failed at line 9 with exit code 1'; exit 1")
    assert "BC250-STORAGE-001" not in output


def test_the_var_space_report_is_one_error_block(tmp_path: Path) -> None:
    script = Path(__file__).resolve().parents[2] / "platform/distros/common/steamos-root.sh"
    result = subprocess.run(
        ["bash", "-c", f'source "{script}"; BC250_STEAMOS_MIN_VAR_MB=999999999 bc250_steamos_require_var_space'],
        capture_output=True, text=True, check=False,
    )
    assert result.returncode == 75
    lines = [line for line in result.stderr.splitlines() if line.strip()]
    assert lines and all(line.startswith("[ERROR]") for line in lines), result.stderr


def test_diagnostics_printed_after_the_error_do_not_hide_it(tmp_path: Path) -> None:
    """The SteamOS fan script prints modules, hwmon and dmesg after its error.

    With only the last 12 lines read, the [ERROR] line fell out, exit status
    22 took over and a fan driver failure read "Cyan is stopped" (DBUS-001).
    """
    diagnostics = "; ".join(f"echo '[ {170 + n}.0] nct6687: diagnostic line {n}'" for n in range(30))
    output = _run_workflow(tmp_path, (
        "echo '[ERROR] nct6687 load verification failed or the fan/PWM hwmon is not ready'; "
        f"{diagnostics}; echo '-- No entries --'; exit 22"
    ))
    assert "BC250-FAN-001" in output
    assert "BC250-DBUS-001" not in output
    assert "Cyan" not in output


def test_pacman_removal_dependency_conflict_has_actionable_diagnosis():
    """R-c7bda5fa was a dependent package, not a missing repository."""
    from bc250cc.shared.error_catalog import for_marker
    text = ("error: failed to prepare transaction (could not satisfy dependencies)\n"
            ":: removing bc250-dual-audio breaks dependency 'bc250-dual-audio' "
            "required by linux-cachyos-bc250-meta")
    entry = for_marker(text)
    assert entry.code == 'BC250-PKG-004'
    assert 'remov' in entry.action.lower() and 'depend' in entry.action.lower()


@pytest.mark.parametrize(("phase", "code"), [
    ("AI_DOWNLOAD", "BC250-AI-003"),
    ("AI_BUILD", "BC250-AI-004"),
    ("AI_RUN", "BC250-AI-007"),
    ("DIRECTMESH", "BC250-MESH-001"),
    ("DYNAMIC_UMA", "BC250-UMA-001"),
    ("BATOCERA", "BC250-BATOCERA-001"),
])
def test_tool_context_survives_long_terminal_output(tmp_path, phase, code):
    output = _run_workflow(tmp_path, (
        f"echo 'BC250_TOOL_CONTEXT: BC250_TOOL_{phase}'; "
        "for i in {1..700}; do echo 'Compiling source'; done; "
        "echo '[ERROR] The last operation failed'; exit 2"
    ))
    assert f"Diagnostic code: {code}" in output
    assert "What happened: The last operation failed" not in output


def test_tool_failure_beats_an_earlier_phase_and_cancellation_has_no_code(tmp_path):
    prefix = (
        "echo 'BC250_TOOL_CONTEXT: BC250_TOOL_AI_RUN'; "
        "echo 'BC250_TOOL_FAILURE: BC250_TOOL_AI_SMU'; "
    )
    assert "Diagnostic code: BC250-AI-002" in _run_workflow(tmp_path, prefix + "exit 69")
    assert "Diagnostic code:" not in _run_workflow(tmp_path, prefix + "exit 130")


def test_tool_phase_preserves_a_more_specific_network_diagnosis(tmp_path):
    output = _run_workflow(tmp_path, (
        "echo 'BC250_TOOL_CONTEXT: BC250_TOOL_AI_DOWNLOAD'; "
        "echo 'curl: (6) Could not resolve host: github.com'; exit 6"
    ))
    assert "Diagnostic code: BC250-NET-001" in output


def test_fatal_colon_lines_from_toolkits_report_their_own_explanation(tmp_path: Path) -> None:
    """R-b0f0a7fb: Real Toolkit prints 'FATAL: ...' without brackets."""
    output = _run_workflow(tmp_path, (
        "echo 'FATAL: module failed guard checks — NOT replacing amdgpu.ko.zst'; "
        "echo 'SteamOS Real Toolkit combined-install failed.'; exit 1"
    ))
    assert "Diagnostic code: BC250-WORKFLOW-001" in output
    assert "What happened: module failed guard checks" in output


@pytest.mark.parametrize(("message", "code"), [
    ("BC250_TOOL_CONTEXT: BC250_TOOL_AI_RUN\nq36: required metadata key is missing: tokenizer.ggml.pre", "BC250-AI-005"),
    ("couch250: conflicting configuration found, resolve it first:\n  /etc/sysctl.d/99-swap.conf", "BC250-COUCH-001"),
    ("ERROR: Remove the external telemetry service before installing the driver.", "BC250-VRM-001"),
    ("ERROR: Cannot verify apu-telemetry.service. Inspect its unit and overrides.", "BC250-VRM-001"),
    ("ERROR: Kernel lockdown (integrity/EAC) blocks Cyan SMU access.", "BC250-CYAN-001"),
    ("[ 6485.324316] bc250_memory bc250_memory: SMU debug access is locked (0xFD)", "BC250-VRAM-002"),
])
def test_reported_workflows_identify_the_actual_failure(tmp_path, message, code):
    import shlex

    output = _run_workflow(tmp_path, f"printf '%s\\n' {shlex.quote(message)}; exit 1")
    assert code in output
