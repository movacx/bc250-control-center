"""Upstream's "-f": unlock a board whose core mask is not the usual 0x77.

Asked for on Telegram (2026-09-29): a board with a different mask passed the
owner's tests, and the upstream tool (rw-r-r-0644/bc250-core-unlock) refuses
it unless run with -f. The danger zone's "Unlock support" row became a box for
it; the helper passes -f only when that box sent --ignore-core-mask.

2026-11-19: a 0xB7 owner's report turned the box into a list of masks. A mask
other than 0x77 is sent as --accept-mask: the helper probes upstream without
-f and goes on with -f only when the board really reads the chosen mask.
"""

from __future__ import annotations

import os
import runpy
import subprocess
from pathlib import Path

import pytest
from PyQt6.QtWidgets import QDialog

from bc250cc.infrastructure.cpu_repository import CORE_UNLOCK_REPOSITORY, CPURepository
from frontends.desktop.pages import cpu_smu
from frontends.desktop.pages.cpu_control_view import CoreUnlockState, CpuControlView
from frontends.desktop.pages.cpu_smu import CpuSmuPage

HELPER = Path(__file__).resolve().parents[3] / "privileged" / "helpers" / "bc250-core-unlock-helper"


# ------------------------------------------------------------------ helper


def _helper_run(monkeypatch, tmp_path, argv, results=None):
    """Run the helper's main() up to the upstream call, with nothing real.

    ``results`` are the upstream runs' (returncode, stdout, stderr), in order;
    every run succeeds silently when it is not given."""
    helper_globals = runpy.run_path(str(HELPER))["main"].__globals__
    monkeypatch.setitem(helper_globals, "STAGING_PARENT", str(tmp_path))
    launched = []
    monkeypatch.setattr(os, "geteuid", lambda: 0)
    fakes = {
        "_trusted_self": lambda: True,
        "_bc250_identity_present": lambda: True,
        "Path": lambda _path: type("P", (), {"is_file": lambda self: True})(),
        "_invoking_user": lambda: (1000, 1000, tmp_path),
        "_validate_repository": lambda path, *_: b"print('ok')\n",
        "_stop_gpu_governors": lambda: (),
        "_reboot_after_core_unlock": lambda: None,
    }
    for name, fake in fakes.items():
        monkeypatch.setitem(helper_globals, name, fake)
    pending = list(results or ())

    def fake_run(command, **_):
        launched.append(command)
        code, out, err = pending.pop(0) if pending else (0, "", "")
        return subprocess.CompletedProcess(command, code, out, err)

    monkeypatch.setattr(subprocess, "run", fake_run)
    helper_globals["main"](argv)
    return launched[-1] if results is None else launched


def test_the_helper_runs_upstream_without_f_by_default(monkeypatch, tmp_path):
    command = _helper_run(monkeypatch, tmp_path, ["helper", "--repo", str(tmp_path), "--reboot"])
    assert command[:2] == ["/usr/bin/python3", "-I"]
    assert command[2].endswith("/bc250-unlock-cores.py")
    assert "-f" not in command


def test_the_helper_passes_f_only_for_the_owners_explicit_flag(monkeypatch, tmp_path):
    command = _helper_run(
        monkeypatch, tmp_path, ["helper", "--repo", str(tmp_path), "--reboot", "--ignore-core-mask"]
    )
    assert command[3:] == ["-f"]


@pytest.mark.parametrize(
    "arguments",
    [
        ["--ignore-core-mask", "--repo", "/r", "--reboot"],
        ["--repo", "/r", "--reboot", "-f"],
        ["--repo", "/r", "--reboot", "--ignore-core-mask", "--ignore-core-mask"],
        ["--repo", "/r", "--ignore-core-mask", "--reboot"],
        ["--repo", "/r", "--reboot", "--accept-mask"],
        ["--repo", "/r", "--reboot", "--ignore-core-mask", "--accept-mask", "0xB7"],
        ["--accept-mask", "0xB7", "--repo", "/r", "--reboot"],
    ],
)
def test_the_helper_refuses_any_other_argument_shape(monkeypatch, tmp_path, arguments):
    with pytest.raises(RuntimeError, match="Expected exactly"):
        _helper_run(monkeypatch, tmp_path, ["helper", *arguments])


REFUSED = "non-0x77 presence mask detected, high probability of defective cores - STOPPING!"


def _probe(mask):
    return (1, f"core presence mask: 0x{mask:08X}\n", REFUSED)


def test_an_accepted_mask_unlocks_only_after_the_probe_reads_it(monkeypatch, tmp_path, capsys):
    runs = _helper_run(
        monkeypatch, tmp_path,
        ["helper", "--repo", str(tmp_path), "--reboot", "--accept-mask", "0xB7"],
        results=[_probe(0xB7), (0, "after write       : 0x000000FF\n", "")],
    )
    assert len(runs) == 2
    assert "-f" not in runs[0] and runs[1][3:] == ["-f"]
    assert "matches the owner's choice" in capsys.readouterr().out


def test_a_different_mask_is_refused_before_any_write(monkeypatch, tmp_path):
    launched = []
    with pytest.raises(RuntimeError, match="0x7E, not the 0xB7") as error:
        launched = _helper_run(
            monkeypatch, tmp_path,
            ["helper", "--repo", str(tmp_path), "--reboot", "--accept-mask", "0xB7"],
            results=[_probe(0x7E)],
        )
    assert "Nothing was written to the SMU" in str(error.value)
    assert launched == []  # raised on the probe: no second, forced run


def test_a_stock_board_unlocks_on_the_probe_itself(monkeypatch, tmp_path):
    runs = _helper_run(
        monkeypatch, tmp_path,
        ["helper", "--repo", str(tmp_path), "--reboot", "--accept-mask", "0xB7"],
        results=[(0, "core presence mask: 0x00000077\nOK.", "")],
    )
    assert len(runs) == 1 and "-f" not in runs[0]


@pytest.mark.parametrize("mask", ["0x77", "0xFF", "0x3F", "0x1B7", "zz", "0x00"])
def test_only_six_core_harvests_other_than_stock_are_accepted(monkeypatch, tmp_path, mask):
    with pytest.raises(RuntimeError, match="(?i)core mask"):
        _helper_run(monkeypatch, tmp_path, ["helper", "--repo", str(tmp_path), "--reboot", "--accept-mask", mask])


# ------------------------------------------------------------------ command


class _Repository(CPURepository):
    def __init__(self, tools):
        self.tools = tools

    def _tool_dir(self):
        return self.tools

    def _core_unlock_helper_path(self):
        return "/usr/libexec/bc250-control-center/bc250-core-unlock-helper"

    def _command_path(self, name):
        return "/usr/bin/pkexec" if name == "pkexec" else ""

    def _core_unlock_repository_state(self, _repository):
        return CORE_UNLOCK_REPOSITORY, True, True


def test_the_command_carries_the_flag_only_when_asked(tmp_path):
    repository = tmp_path / "bc250-core-unlock"
    (repository / ".git").mkdir(parents=True)
    (repository / "bc250-unlock-cores.py").write_text("#!/usr/bin/python3\n", encoding="utf-8")
    plain = _Repository(tmp_path).comando_desbloquear_nucleos_cpu()
    forced = _Repository(tmp_path).comando_desbloquear_nucleos_cpu(ignore_core_mask=True)
    assert plain[-1] == "--reboot"
    assert forced[-2:] == ["--reboot", "--ignore-core-mask"]
    assert forced[:-1] == plain
    accepted = _Repository(tmp_path).comando_desbloquear_nucleos_cpu(accept_mask=0xB7)
    assert accepted[-3:] == ["--reboot", "--accept-mask", "0xB7"]
    stock = _Repository(tmp_path).comando_desbloquear_nucleos_cpu(accept_mask=0x77)
    assert stock == plain


# ------------------------------------------------------------------ page


def _page(monkeypatch):
    dialogs, operations = [], []

    class Dialog:
        def __init__(self, title, message, summary=(), **_):
            dialogs.append((message, dict(summary)))

        def exec(self):
            return QDialog.DialogCode.Accepted

    monkeypatch.setattr(cpu_smu, "ConfirmDialog", Dialog)
    requested = []
    controller = type("C", (), {
        "comando_desbloquear_nucleos_cpu": lambda self, ignore_core_mask=False, accept_mask=None: requested.append(
            (ignore_core_mask, accept_mask)
        ),
    })()
    page = type("Page", (), {
        "_request_core_unlock": CpuSmuPage._request_core_unlock,
        "process": None,
        "controller": controller,
        "current_state": {"core_unlock_repository_ready": True, "core_unlock_helper_ready": True},
        "_build_and_start_process": lambda self, operation, *_: operations.append(operation),
    })()
    return page, dialogs, operations, requested


def test_the_one_confirmation_says_the_mask_check_is_skipped(monkeypatch):
    page, dialogs, operations, requested = _page(monkeypatch)
    page._request_core_unlock(ignore_core_mask=True)
    message, summary = dialogs[0]
    assert "(-f)" in message and "MCE" in message
    assert summary["Core mask check"] == "Skipped (-f)"
    operations[0]()
    assert requested == [(True, None)]


def test_a_chosen_mask_is_named_in_the_confirmation(monkeypatch):
    page, dialogs, operations, requested = _page(monkeypatch)
    page._request_core_unlock(0xB7)
    message, summary = dialogs[0]
    assert "0xB7" in message and "MCE" in message and "(-f)" not in message
    assert summary["Core mask check"] == "Only 0xB7"
    operations[0]()
    assert requested == [(False, 0xB7)]


def test_without_the_box_the_confirmation_is_the_usual_one(monkeypatch):
    page, dialogs, operations, requested = _page(monkeypatch)
    page._request_core_unlock()
    message, summary = dialogs[0]
    assert "(-f)" not in message and "Core mask check" not in summary
    operations[0]()
    assert requested == [(False, None)]


# ------------------------------------------------------------------ view


def test_the_mask_list_and_the_force_box_ride_on_the_button(qtbot):
    view = CpuControlView()
    qtbot.addWidget(view)
    line, box = view.core_mask_line, view.ignore_mask_line
    assert view._risk_panel.isAncestorOf(line) and view._risk_panel.isAncestorOf(box)
    assert not line.isEnabled() and not box.isEnabled()
    masks = [line.combo.itemData(i) for i in range(line.combo.count())]
    # Read on real boards.  0x7E was restored after its owner confirmed it
    # works; it remains a non-standard mask and is never silently forced.
    assert masks == [0x77, 0xB7, 0x7E, 0xE7, 0x7D, 0xD7]

    view._apply_unlock(CoreUnlockState(helper_ready=True, unlock_allowed=True))
    assert line.isEnabled() and line.mask() == 0x77 and not box.check.isChecked()
    sent = []
    view.unlock_cores_requested.connect(lambda mask, force: sent.append((mask, force)))
    view.unlock_button.click()
    line.combo.setCurrentIndex(1)
    view.unlock_button.click()
    # Forced: the list means nothing, and goes back to the stock mask.
    box.check.setChecked(True)
    assert not line.isEnabled()
    view.unlock_button.click()
    box.check.setChecked(False)
    assert line.isEnabled()
    assert sent == [(0x77, False), (0xB7, False), (0x77, True)]

    # Losing the unlock (helper gone, operation running) clears both.
    box.check.setChecked(True)
    view._apply_unlock(CoreUnlockState(helper_ready=False, unlock_allowed=False))
    assert not line.isEnabled() and line.mask() == 0x77 and not box.check.isChecked()


@pytest.mark.parametrize("text, mask", [
    ("ERROR: This board's core mask is 0xE7, not the 0x7E you chose.", 0xE7),
    ("core presence mask: 0x000000B7\nnon-0x77 presence mask detected", 0xB7),
    ("Mask still 0x7D with 12 threads after 2 attempt(s)", 0x7D),
    ("Non-standard core mask 0xD7; refusing.", 0xD7),
    ("core presence mask: 0x000000FF", None),
    ("", None),
])
def test_the_mask_a_tool_read_is_recognised(text, mask):
    from frontends.desktop.pages.cpu_control_view import reported_core_mask

    assert reported_core_mask(text) == mask


def test_the_mask_read_on_this_board_is_listed_and_picked_once(qtbot):
    view = CpuControlView()
    qtbot.addWidget(view)
    view._apply_unlock(CoreUnlockState(helper_ready=True, unlock_allowed=True))
    view.set_board_core_mask(0xBD)
    line = view.core_mask_line
    assert line.mask() == 0xBD and "0xBD" in line.combo.itemText(line.combo.currentIndex())
    # The owner's pick stands on the next refresh.
    line.combo.setCurrentIndex(0)
    view.set_board_core_mask(0xBD)
    view._apply_unlock(CoreUnlockState(helper_ready=True, unlock_allowed=True))
    assert line.mask() == 0x77
    view.set_board_core_mask(0x3F)  # not three per CCX: never offered
    assert line.combo.findData(0x3F) < 0


def test_a_refused_cpu_unlock_is_not_a_gpu_fault():
    from frontends.desktop.core.error_diagnostics import diagnose_error

    text = ("This board's core mask is 0xE7, not the 0x7E you chose. Nothing was written to the SMU; "
            "the GPU governors are back as they were.")
    assert diagnose_error(text, context="CPU SMU").code == "BC250-CPU-900"


def test_a_refused_unlock_hands_the_mask_to_the_card(qtbot):
    from frontends.desktop.pages import cpu_control_integration
    from frontends.desktop.pages.cpu_smu import CORE_UNLOCK_OPERATIONS

    source = __import__("inspect").getsource(CpuSmuPage._process_finished)
    assert cpu_control_integration._ATTRIBUTE in source
    assert "Unlock CPU cores and restart" in CORE_UNLOCK_OPERATIONS


def test_a_mask_an_owner_saw_crash_says_so_in_brackets(qtbot):
    from frontends.desktop.pages.cpu_control_view import CORE_MASK_LABEL, CoreMaskLine

    line = CoreMaskLine(CORE_MASK_LABEL)
    qtbot.addWidget(line)
    assert "not verified (crashed one board" in line._text(0xE7)
    assert "(" not in line._text(0xB7)
    # It is still said when that is the mask this board reads.
    line.set_board_mask(0xE7)
    assert "read on this board (crashed one board" in line._text(0xE7)
