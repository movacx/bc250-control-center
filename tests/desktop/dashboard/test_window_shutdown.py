from threading import Event

from PyQt6.QtCore import QThread
from PyQt6.QtWidgets import QMainWindow

from apps.desktop.app import ControlCenterWindow


class PendingTask(QThread):
    def __init__(self, release: Event, parent=None):
        super().__init__(parent)
        self.release = release

    def run(self) -> None:
        self.release.wait()


class BareWindow(ControlCenterWindow):
    def __init__(self):
        QMainWindow.__init__(self)
        self.gamepad = None
        self._gamemode_session = False


def test_close_waits_for_running_child_thread(qtbot):
    release = Event()
    window = BareWindow()
    qtbot.addWidget(window)
    window.show()

    task = PendingTask(release, window)
    task.start()
    qtbot.waitUntil(task.isRunning)

    try:
        window.close()
        assert window.isVisible()
    finally:
        release.set()
        assert task.wait(1000)

    qtbot.waitUntil(lambda: not window.isVisible())


def test_blocked_tasks_share_a_shutdown_deadline(qtbot, monkeypatch):
    window = BareWindow()
    qtbot.addWidget(window)
    window.show()
    release = Event()
    tasks = [PendingTask(release, window) for _ in range(2)]
    for task in tasks:
        task.start()
        qtbot.waitUntil(task.isRunning)
    monkeypatch.setattr(window, "BACKGROUND_WAIT_MS", 10)
    monkeypatch.setattr(window, "BACKGROUND_DRAIN_MS", 10)
    try:
        window.close()
        qtbot.waitUntil(lambda: not window.isVisible(), timeout=1000)
        assert window.shutdown_timed_out
    finally:
        release.set()
        for task in tasks:
            assert task.wait(1000)
