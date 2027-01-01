from PyQt6.QtCore import QSettings

from apps.desktop.components.release_welcome_dialog import (
    ReleaseWelcomeDialog,
    mark_release_welcome_done,
    release_welcome_pending,
)


def test_firmware_note_follows_first_page_and_is_shown_after_old_release(qtbot, tmp_path):
    settings = QSettings(str(tmp_path / "settings.ini"), QSettings.Format.IniFormat)
    settings.setValue("announcements/welcome_2_0_seen", True)
    assert release_welcome_pending(settings)
    dialog = ReleaseWelcomeDialog()
    qtbot.addWidget(dialog)
    dialog.show()
    assert dialog.pages.count() == 3
    dialog.next_button.click()
    assert dialog.pages.currentIndex() == 1
    assert dialog.step_label.text() == "2 / 3"
    assert not dialog.firmware_preview.pixmap().isNull()
    dialog.next_button.click()
    assert dialog.pages.currentIndex() == 2
    assert dialog.close_button.isVisible()
    dialog.back_button.click()
    assert dialog.pages.currentIndex() == 1
    mark_release_welcome_done(settings)
    assert not release_welcome_pending(settings)
