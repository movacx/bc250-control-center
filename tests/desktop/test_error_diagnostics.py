from __future__ import annotations

import pytest
from PyQt6.QtWidgets import QLabel

from apps.desktop.components.widgets import InfoDialog
from apps.desktop.core.error_diagnostics import (
    diagnose_error,
    format_error_for_user,
    umr_repair_command,
)
from apps.desktop.i18n import tr


@pytest.mark.parametrize(
    ("message", "context", "code"),
    (
        ("Error opening current controlling terminal (/dev/tty): No such device or address", "GPU", "BC250-AUTH-001"),
        ("The BC-250 repository is already configured outside Control Center", "setup", "BC250-PKG-003"),
        ("Cyan D-Bus is not ready", "GPU", "BC250-DBUS-001"),
        ("QUICK_ACCESS_FAN: PWM 4 read-back failed", "Decky", "BC250-FAN-001"),
        ("UMR WGP verification failed", "Compute Units", "BC250-CU-001"),
        ("bc250-detect stress dependency is missing", "CPU", "BC250-CPU-001"),
        ("Process finished with exit code 65", "setup", "BC250-DATA-001"),
        ("operation timed out", "setup", "BC250-TIMEOUT-001"),
        ("bc250-system-setup-helper: error: Untrusted helper dependency: /\nProcess finished with exit code 2", "setup", "BC250-PERM-002"),
        ("ERROR: Governor configuration is not protected by root: /", "GPU", "BC250-PERM-002"),
        ("CU executor is missing or untrusted", "Compute Units", "BC250-PERM-002"),
        ("unclassified failure", "GPU GOVERNOR", "BC250-GPU-900"),
        ("System fan control needs the installed, root-owned BC250 fan helper. Reinstall BC250 Control Center.", "fans", "BC250-HELPER-001"),
        ("GDDR6_FIRMWARE_UNSUPPORTED: the reviewed SMU payload targets board firmware P3.0", "GDDR6", "BC250-PLATFORM-001"),
        ("unclassified failure", "", "BC250-GENERAL-001"),
    ),
)
def test_low_level_failures_have_stable_specific_diagnostics(message, context, code):
    assert diagnose_error(message, context=context).code == code


def test_mirror_timeout_is_not_misclassified_as_keyring_failure():
    message = ("Checking keyring and package integrity\n"
               "error: failed retrieving file 'package.pkg.tar.zst' from mirror: "
               "Connection timed out after 10000 milliseconds")
    assert diagnose_error(message, context="Power delivery readings").code == "BC250-NET-001"


def test_mirror_404_is_not_misclassified_as_keyring_failure():
    message = ("Checking keyring and package integrity\n"
               "error: failed retrieving file 'package.pkg.tar.zst' from mirror: "
               "The requested URL returned error: 404\n"
               "error: failed to commit transaction (failed to retrieve some files)")
    assert diagnose_error(message).code == "BC250-PKG-005"


def test_steamos_readonly_package_database_is_identified():
    message = "error: failed to init transaction (unable to lock database)\nerror: could not lock database: Read-only file system"
    assert diagnose_error(message, context="Prepare BC250 SteamOS compatibility").code == "BC250-IMMUTABLE-002"


@pytest.mark.parametrize(
    ("message", "code"),
    (
        ("error: failed to lock database (pacman is already running)", "BC250-PKG-001"),
        ("zypper: System management is locked by the application with pid 421", "BC250-PKG-001"),
        ("rpmdb: BDB0113 Thread/process failed: database is locked", "BC250-PKG-001"),
        ("apt-get: Could not get lock /var/lib/dpkg/lock-frontend", "BC250-PKG-001"),
        ("dnf: Another app is currently holding the dnf lock", "BC250-PKG-001"),
        ("rpm-ostree: Transaction in progress; waiting for the lock", "BC250-PKG-001"),
        ("apk: database is locked", "BC250-PKG-001"),
        ("emerge: waiting for another emerge process to finish", "BC250-PKG-001"),
        ("xbps-install: database is locked", "BC250-PKG-001"),
        ("gpg: BAD signature; public key is unknown", "BC250-PKG-002"),
        ("foomatic-db-ppds.rpm:: DIGESTS: SIGNATURES: NOT OK", "BC250-PKG-002"),
        ("package foomatic-db-ppds cannot be verified and repo fedora is GPG enabled", "BC250-PKG-002"),
        ("pacman: failed retrieving file from mirror: connection refused", "BC250-NET-001"),
        ("sudo: a terminal is required to read the password", "BC250-AUTH-001"),
        ("git: fatal: unable to access repository: Could not resolve host", "BC250-NET-001"),
        ("curl: (60) SSL certificate problem: unable to get local issuer certificate", "BC250-NET-001"),
        # A build that stopped is a build failure, not a missing program (R-bb33f44b).
        ("make: *** [dkms/install] Error 2", "BC250-BUILD-003"),
        ("fatal error: linux/module.h: No such file or directory", "BC250-BUILD-003"),
        ("journalctl: failed to read the unit journal", "BC250-SERVICE-003"),
        ("Traceback (most recent call last):\n  File '/usr/libexec/bc250-helper', line 42", "BC250-HELPER-001"),
    ),
)
def test_terminal_captures_use_specific_existing_diagnostics(message, code):
    diagnosis = diagnose_error(message, context="dependency preparation")
    assert diagnosis.code == code
    assert diagnosis.cause
    assert diagnosis.action


def test_formatted_error_keeps_evidence_and_explains_each_section_in_spanish():
    result = format_error_for_user(
        "ERR QUICK_ACCESS_FAN: PWM 3 is unavailable",
        context="FAN CONTROL",
        translate=lambda value: tr(value, "es"),
    )
    assert "Qué ocurrió" in result
    assert "Causa probable" in result
    assert "Cómo corregirlo" in result
    assert "Detalle técnico" in result
    assert "QUICK_ACCESS_FAN: PWM 3 is unavailable" in result
    assert "BC250-FAN-001" in result


def test_diagnostic_strips_terminal_color_and_bounds_untrusted_output():
    result = format_error_for_user("\x1b[31mpermission denied\x1b[0m " + "x" * 3000)
    assert "\x1b" not in result
    assert len(result) < 3000
    assert result.endswith("BC250-PERM-001")


def test_long_steamos_aic8800_log_uses_the_compiler_failure_not_its_preflight():
    """The actual error is at the end of Real Toolkit's long build log."""
    detail = (
        "Warning | Kernel headers | Not installed. Download availability is unknown.\n"
        + ("build output that does not identify the failure\n" * 80)
        + "aic8800_fdrv/rwnx_main.c:3893:16: error: too few arguments to function "
        "'cfg80211_probe_status'; expected 8, have 7\n"
        + "make: *** [Makefile:86: modules] Error 2\n"
        + "Failed to build AIC8800 modules."
    )

    assert diagnose_error(detail, context="SteamOS Real Toolkit · aic8800-install").code == "BC250-BUILD-003"


def test_red_info_dialog_uses_the_shared_human_diagnostic(qtbot):
    dialog = InfoDialog(
        "Could not update settings",
        "Cyan D-Bus is not ready",
        tone="red",
        notice="",
    )
    qtbot.addWidget(dialog)
    body = next(label for label in dialog.findChildren(QLabel) if label.objectName() == "DialogBody")
    assert "The GPU governor did not expose its D-Bus controls." in body.text()
    # The code heads the window, in the identity sheet above the explanation.
    identity = [label.text() for label in dialog.findChildren(QLabel) if label.objectName() == "DialogIdentityValue"]
    assert "BC250-DBUS-001" in identity


UMR_WGP_READ_FAILED = (
    "[ERR ] failed to read cyan_skillfish.gfx1013.mmSPI_PG_ENABLE_STATIC_WGP_MASK with umr. "
    "Set UMR_ASIC to the exact selector if your board differs."
)


@pytest.mark.parametrize(
    "message",
    (
        UMR_WGP_READ_FAILED,
        "umr: error while loading shared libraries: libLLVM.so.22.1: cannot open shared object file: No such file or directory",
        "umr is installed but does not start: a library it needs is missing.",
    ),
)
def test_a_broken_umr_asks_for_a_reinstall_instead_of_the_generic_cu_advice(message):
    assert diagnose_error(message, context="COMPUTE UNITS").code == "BC250-UMR-001"


@pytest.mark.parametrize(
    ("family", "command", "finish"),
    (
        ("cachyos", "paru -S umr-git", "4. Close Control Center"),
        ("ubuntu", "sudo apt install --reinstall -y umr", "tick UMR and press Prepare selected"),
        ("fedora", "sudo dnf reinstall -y umr", "4. Close Control Center"),
        ("bazzite", "sudo rpm-ostree upgrade", "4. Restart the computer"),
    ),
)
def test_umr_steps_name_this_systems_command_and_what_to_do_after(family, command, finish):
    result = format_error_for_user(UMR_WGP_READ_FAILED, os_family=family)
    assert "1. Press Copy command" in result and finish in result
    assert command in umr_repair_command(UMR_WGP_READ_FAILED, os_family=family)


def test_steamos_and_unknown_systems_get_steps_but_no_command_to_paste():
    steamos = format_error_for_user(UMR_WGP_READ_FAILED, os_family="steamos")
    assert "you do not need a terminal" in steamos and "Copy command" not in steamos
    assert "package manager" in format_error_for_user(UMR_WGP_READ_FAILED, os_family="gentoo")
    assert umr_repair_command(UMR_WGP_READ_FAILED, os_family="steamos") == ""
    assert umr_repair_command("Cyan D-Bus is not ready", os_family="cachyos") == ""


def test_umr_dialog_puts_its_copy_button_in_the_footer_where_the_steps_point(qtbot, monkeypatch):
    from PyQt6.QtWidgets import QApplication, QPushButton

    from apps.desktop.core import error_diagnostics

    monkeypatch.setattr(error_diagnostics, "_os_family", lambda: "cachyos")
    monkeypatch.setattr("apps.desktop.components.widgets.record_window_error", lambda *a, **k: None)
    dialog = InfoDialog("Compute Units operation failed", UMR_WGP_READ_FAILED, tone="red", notice="")
    qtbot.addWidget(dialog)
    copy = next(button for button in dialog.findChildren(QPushButton) if button.text() == "Copy command")
    copy.click()
    assert QApplication.clipboard().text() == umr_repair_command(UMR_WGP_READ_FAILED, os_family="cachyos")
    assert copy.text() == "Copied"


#: Errors a virtual user met in clean containers (Fedora 43/44), with the
#: code each one deserves: the first-matching generic rules gave them
#: "another operation is still running" and "a program is missing".
@pytest.mark.parametrize(
    ("message", "code"),
    (
        ("GPU governor service management is not supported on unknown init. Live GPU telemetry and an "
         "already-running Cyan D-Bus range remain readable.", "BC250-SERVICE-003"),
        ("Error getting authority: Error initializing authority: Could not connect: No such file or directory",
         "BC250-AUTH-003"),
        ("Governor configuration is unavailable: [Errno 2] No such file or directory: "
         "'/etc/cyan-skillfish-governor-smu/config.toml'", "BC250-GPU-007"),
        ("Cyan is not installed. Press Prepare dependencies on the Dashboard, then start Cyan from the governor card.",
         "BC250-GPU-007"),
        ("Another update is already running for this component.", "BC250-BUSY-001"),
        # Thermalright LCD on Fedora 43: trcc-linux needs a package Fedora does not ship.
        ("Problem: conflicting requests\n - nothing provides python3-sounddevice needed by "
         "trcc-linux-9.10.4-1.fc44.noarch from @commandline", "BC250-PKG-004"),
        ("The following packages have unmet dependencies:", "BC250-PKG-004"),
    ),
)
def test_errors_from_clean_systems_get_the_code_they_deserve(message, code):
    assert diagnose_error(message).code == code


@pytest.mark.parametrize("message", (
    "The installation permission repair is unavailable. Update Control Center.",
    "Update or reinstall Control Center to install the local name repair helper.",
    "Update or reinstall Control Center to install the LAN firewall helper.",
))
def test_missing_maintenance_helpers_report_the_installation_problem(message):
    assert diagnose_error(message).code == "BC250-HELPER-001"


MISSING_UMR = (
    "The CU backend cannot find the UMR executable. Prepare the UMR component from the Dashboard; on "
    "Bazzite, reboot if its installation is queued for the next deployment, then retry. No CU routing was changed."
)


@pytest.mark.parametrize(
    ("family", "command"),
    (
        ("cachyos", "sudo pacman -S --needed umr || paru -S --needed umr"),
        ("arch", "sudo pacman -S --needed umr || paru -S --needed umr"),
        ("ubuntu", "sudo apt update && sudo apt install -y umr"),
        ("fedora", "sudo dnf install -y umr"),
        ("bazzite", "rpm-ostree install -y umr"),
    ),
)
def test_a_missing_umr_gets_the_install_command_of_this_distribution(family, command):
    assert umr_repair_command(MISSING_UMR, os_family=family) == command
    result = format_error_for_user(MISSING_UMR, os_family=family)
    assert "UMR is not installed." in result and "Install UMR by following these steps:" in result


def test_a_missing_umr_on_steamos_has_steps_but_no_command():
    assert umr_repair_command(MISSING_UMR, os_family="steamos") == ""
    assert "you do not need a terminal" in format_error_for_user(MISSING_UMR, os_family="steamos")


def test_a_missing_umr_is_an_error_window_with_its_command_and_the_report_button(qtbot, monkeypatch):
    from bc250cc.shared.errors import ActionNeeded
    from PyQt6.QtWidgets import QApplication, QPushButton

    from apps.desktop.core import error_diagnostics

    monkeypatch.setattr(error_diagnostics, "_os_family", lambda: "bazzite")
    monkeypatch.setattr("apps.desktop.components.widgets.record_window_error", lambda *a, **k: None)
    dialog = InfoDialog("Compute Units operation failed", str(ActionNeeded(MISSING_UMR)), tone="red", notice="")
    qtbot.addWidget(dialog)
    texts = [button.text() for button in dialog.findChildren(QPushButton)]
    assert "Report this problem" in texts and "Copy command" in texts
    assert dialog.report_code == "BC250-UMR-001"
    next(button for button in dialog.findChildren(QPushButton) if button.text() == "Copy command").click()
    assert QApplication.clipboard().text() == "rpm-ostree install -y umr"


def test_only_the_missing_umr_keeps_the_error_window_among_the_refusals(qtbot, monkeypatch):
    from bc250cc.shared.errors import ActionNeeded
    from PyQt6.QtWidgets import QPushButton

    from apps.desktop.core import raw_errors

    monkeypatch.setattr("apps.desktop.components.widgets.record_window_error", lambda *a, **k: None)
    refusal = ActionNeeded("Close Steam completely first (Steam > Exit), then try again.")
    raw_errors.remember(refusal)
    calm = InfoDialog("Could not change the Steam launch option", str(refusal), tone="red", notice="")
    qtbot.addWidget(calm)
    assert "Report this problem" not in [button.text() for button in calm.findChildren(QPushButton)]
    missing = ActionNeeded(MISSING_UMR)
    raw_errors.remember(missing)
    window = InfoDialog("Compute Units operation failed", str(missing), tone="red", notice="")
    qtbot.addWidget(window)
    assert "Report this problem" in [button.text() for button in window.findChildren(QPushButton)]


def test_rectangular_ai_error_opens_prefilled_report(qtbot, monkeypatch):
    from PyQt6.QtWidgets import QFrame

    from apps.desktop.components.feedback_dialog import FeedbackDialog

    shown = []
    monkeypatch.setattr("apps.desktop.components.widgets.record_window_error", lambda *a, **k: None)
    monkeypatch.setattr(FeedbackDialog, "exec", lambda dialog: shown.append(dialog))
    dialog = InfoDialog("llama.cpp · Vulkan", "BC250_TOOL_FAILURE: BC250_TOOL_AI_SMU", tone="red")
    qtbot.addWidget(dialog)
    dialog.show()
    footer = dialog.findChild(QFrame, "DialogFooter")
    assert footer.isAncestorOf(dialog.report_button)
    assert dialog.report_button.isVisible()
    dialog.report_button.click()
    assert shown[-1].code.text() == "BC250-AI-002"
