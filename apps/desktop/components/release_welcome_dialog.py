"""First-launch 2.0.0 developer note and New Year dialog."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

from PyQt6.QtCore import QSize, Qt
from PyQt6.QtGui import QIcon, QMovie, QPixmap
from PyQt6.QtWidgets import (
    QApplication,
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QScrollArea,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from ..i18n import localize_widget_tree, tr
from .buttons import WrappingButton as QPushButton
from .dialogs import center_dialog, enable_adaptive_dialog
from .widgets import ICON_DIR, dialog_card

KOFI_URL = "https://ko-fi.com/movacx"
RELEASE_WELCOME_KEY = "announcements/welcome_2_0_1_seen"


def release_welcome_pending(settings) -> bool:
    if settings is None:
        return False
    value = settings.value(RELEASE_WELCOME_KEY, False)
    if isinstance(value, bool):
        return not value
    return str(value).strip().lower() not in {"1", "true", "yes"}


def mark_release_welcome_done(settings) -> None:
    if settings is None:
        return
    settings.setValue(RELEASE_WELCOME_KEY, True)


def _body_label(text: str, name: str = "DialogBody") -> QLabel:
    label = QLabel(tr(text))
    label.setObjectName(name)
    label.setWordWrap(True)
    label.setProperty("naturalHeight", True)
    return label


class ReleaseWelcomeDialog(QDialog):
    """One-time 2.0.0 note in the 1.23 developer note style, fully themed."""

    def __init__(
        self,
        parent: QWidget | None = None,
        *,
        on_update_decky: Callable[[], None] | None = None,
        on_suggest_idea: Callable[[], None] | None = None,
        kofi_url: str = KOFI_URL,
    ) -> None:
        super().__init__(parent)
        self._on_update_decky = on_update_decky
        self._on_suggest_idea = on_suggest_idea
        self._kofi_url = kofi_url

        self.setObjectName("InfoDialog")
        self.setModal(True)
        self.setWindowTitle(tr("A note from the developer"))
        self.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        enable_adaptive_dialog(
            self,
            preferred_width=820,
            preferred_height=690,
            minimum_width=520,
            minimum_height=460,
        )

        outer = QVBoxLayout(self)
        outer.setContentsMargins(24, 24, 24, 24)
        card = dialog_card(self)
        outer.addWidget(card)
        frame = QVBoxLayout(card)
        frame.setContentsMargins(30, 24, 30, 20)
        frame.setSpacing(14)

        titles = QVBoxLayout()
        titles.setSpacing(4)
        top_row = QHBoxLayout()
        eyebrow = QLabel(tr("A note from the developer"))
        eyebrow.setObjectName("DialogEyebrow")
        top_row.addWidget(eyebrow)
        top_row.addStretch(1)
        self.step_label = QLabel("1 / 3")
        self.step_label.setObjectName("DialogSubtitle")
        self.step_label.setProperty("i18nLiteral", True)
        top_row.addWidget(self.step_label)
        titles.addLayout(top_row)

        title = QLabel(tr("Happy New Year and welcome to 2.0.0"))
        title.setObjectName("DialogTitle")
        title.setWordWrap(True)
        titles.addWidget(title)

        subtitle = QLabel("BC250 Control Center · 2.0.0")
        subtitle.setObjectName("DialogSubtitle")
        subtitle.setProperty("i18nLiteral", True)
        titles.addWidget(subtitle)
        frame.addLayout(titles)

        self.pages = QStackedWidget()
        frame.addWidget(self.pages, 1)

        # Page 1: New Year greeting + Redesigned Decky Quick Access GIF preview
        page1 = QWidget()
        p1 = QVBoxLayout(page1)
        p1.setContentsMargins(0, 2, 0, 0)
        p1.setSpacing(12)

        p1.addWidget(
            _body_label(
                "Happy New Year! Thank you very much for all the support, reports, and testing you sent "
                "over these months. Every improvement in 2.0.0 exists thanks to the community."
            )
        )

        decky_box = QFrame()
        decky_box.setObjectName("DialogDetail")
        decky_col = QVBoxLayout(decky_box)
        decky_col.setContentsMargins(18, 14, 18, 16)
        decky_col.setSpacing(10)

        decky_header = QHBoxLayout()
        decky_header.setSpacing(12)
        decky_text_col = QVBoxLayout()
        decky_text_col.setSpacing(4)
        decky_title = QLabel(tr("Redesigned Decky Quick Access"))
        decky_title.setObjectName("DialogDetailText")
        decky_text_col.addWidget(decky_title)
        decky_desc = _body_label(
            "Decky Quick Access was redesigned from scratch with game presets, boot parameters, "
            "native sleep controls, and cleaner GPU and fan profiles."
        )
        decky_text_col.addWidget(decky_desc)
        decky_header.addLayout(decky_text_col, 1)

        self.decky_button = QPushButton(tr("Install / Update"))
        self.decky_button.setObjectName("DialogSecondary")
        self.decky_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.decky_button.clicked.connect(self._handle_update_decky)
        decky_header.addWidget(self.decky_button, 0, Qt.AlignmentFlag.AlignTop)
        decky_col.addLayout(decky_header)

        self._decky_movie: QMovie | None = None
        decky_gif = Path(__file__).resolve().parents[3] / "assets" / "screenshots" / "decky" / "demo-decky.gif"
        if decky_gif.is_file():
            preview_wrap = QHBoxLayout()
            preview_wrap.setContentsMargins(0, 4, 0, 0)
            preview = QLabel()
            preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
            movie = QMovie(str(decky_gif), parent=self)
            movie.setCacheMode(QMovie.CacheMode.CacheNone)
            movie.setScaledSize(QSize(640, 407))
            if movie.isValid():
                self._decky_movie = movie
                preview.setMovie(movie)
                movie.start()
                preview_wrap.addStretch(1)
                preview_wrap.addWidget(preview)
                preview_wrap.addStretch(1)
                decky_col.addLayout(preview_wrap)
        p1.addWidget(decky_box)
        p1.addStretch(1)
        self.pages.addWidget(page1)

        # Page 2: Ciphay firmware and the optional EAC setup.
        firmware_page = QWidget()
        firmware_layout = QVBoxLayout(firmware_page)
        firmware_layout.setContentsMargins(0, 2, 0, 0)
        firmware_layout.setSpacing(10)
        firmware_layout.addWidget(_body_label(
            "The Firmware page now includes Ciphay's P3.00 BIOS with fTPM 2.0 and Secure Boot."
        ))
        firmware_box = QFrame()
        firmware_box.setObjectName("DialogDetail")
        firmware_column = QVBoxLayout(firmware_box)
        firmware_column.setContentsMargins(18, 14, 18, 16)
        firmware_column.setSpacing(8)
        firmware_title = QLabel(tr("fTPM 2.0 and Secure Boot"))
        firmware_title.setObjectName("DialogDetailText")
        firmware_column.addWidget(firmware_title)
        firmware_column.addWidget(_body_label(
            "I tested this firmware on my personal BC-250 with CachyOS and was able to play Fortnite. "
            "Results may vary. Installing firmware is at your own risk; BC250CC is not responsible for "
            "damage. Keep a verified backup and a 3.3 V SPI programmer available."
        ))
        firmware_column.addWidget(_body_label(
            "The CachyOS EAC kernel is available in Additional settings under Compatibility. "
            "Several boot parameters related to EAC anti-cheat were also added under Boot parameters. "
            "Read the firmware guide before making changes."
        ))
        self.firmware_preview = QLabel()
        self.firmware_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.firmware_preview.setAccessibleName(tr("Firmware (BIOS)"))
        screenshot = Path(__file__).resolve().parents[3] / "assets" / "screenshots" / "firmware-2.0.1.png"
        self._firmware_pixmap = QPixmap(str(screenshot))
        if not self._firmware_pixmap.isNull():
            self.firmware_preview.setPixmap(self._firmware_pixmap.scaled(
                640, 365, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation
            ))
            firmware_column.addWidget(self.firmware_preview)
        firmware_layout.addWidget(firmware_box)
        firmware_layout.addStretch(1)
        firmware_scroll = QScrollArea()
        firmware_scroll.setWidgetResizable(True)
        firmware_scroll.setFrameShape(QFrame.Shape.NoFrame)
        firmware_scroll.setWidget(firmware_page)
        self.pages.addWidget(firmware_scroll)

        # Page 2: Additional settings / sensors notice + community feedback screen
        page2 = QWidget()
        p2 = QVBoxLayout(page2)
        p2.setContentsMargins(0, 12, 0, 0)
        p2.setSpacing(14)

        updates_box = QFrame()
        updates_box.setObjectName("DialogDetail")
        updates_col = QVBoxLayout(updates_box)
        updates_col.setContentsMargins(24, 20, 24, 20)
        updates_col.setSpacing(10)

        updates_title = QLabel(tr("Additional settings and sensor dependencies"))
        updates_title.setObjectName("DialogDetailText")
        updates_col.addWidget(updates_title)

        updates_col.addWidget(
            _body_label(
                "More options were added in Additional settings. Please review them and let us know if anything is missing."
            )
        )
        updates_col.addWidget(
            _body_label(
                "Prepare dependencies now includes power and VRAM sensor options for Ubuntu, Fedora, Debian, Arch, and derivatives. OpenRC support is still pending."
            )
        )
        p2.addWidget(updates_box)

        idea_box = QFrame()
        idea_box.setObjectName("DialogDetail")
        idea_col = QVBoxLayout(idea_box)
        idea_col.setContentsMargins(24, 20, 24, 20)
        idea_col.setSpacing(12)

        idea_title = QLabel(tr("Want a tool integrated? Is one missing?"))
        idea_title.setObjectName("DialogDetailText")
        idea_col.addWidget(idea_title)

        idea_desc = _body_label(
            "If there is a tool, script, or BC-250 tweak you think is missing, send it here so we can review and add it."
        )
        idea_col.addWidget(idea_desc)

        idea_actions = QHBoxLayout()
        idea_actions.setContentsMargins(0, 6, 0, 0)
        self.idea_button = QPushButton(tr("Suggest an idea"))
        self.idea_button.setObjectName("DialogPrimary")
        self.idea_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.idea_button.clicked.connect(self._handle_suggest_idea)
        idea_actions.addWidget(self.idea_button)
        idea_actions.addStretch(1)
        idea_col.addLayout(idea_actions)
        p2.addWidget(idea_box)
        p2.addStretch(1)
        self.pages.addWidget(page2)

        footer = QHBoxLayout()
        footer.setSpacing(8)
        self.kofi_button = QPushButton()
        self.kofi_button.setObjectName("DialogSecondary")
        self.kofi_button.setProperty("iconOnly", True)
        self.kofi_button.setIcon(QIcon(str(ICON_DIR / "kofi_cup.png")))
        self.kofi_button.setIconSize(QSize(20, 20))
        self.kofi_button.setFixedSize(38, 38)
        self.kofi_button.setAccessibleName(tr("Support on Ko-fi"))
        self.kofi_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.kofi_button.setToolTip(tr("Support on Ko-fi"))
        self.kofi_button.clicked.connect(self._open_kofi)
        footer.addWidget(self.kofi_button)

        self.kofi_link = QPushButton("Ko-fi  ↗")
        self.kofi_link.setObjectName("DialogLink")
        self.kofi_link.setProperty("i18nLiteral", True)
        self.kofi_link.setCursor(Qt.CursorShape.PointingHandCursor)
        self.kofi_link.setToolTip(tr("Support on Ko-fi"))
        self.kofi_link.clicked.connect(self._open_kofi)
        footer.addWidget(self.kofi_link)

        footer.addStretch(1)
        self.back_button = QPushButton(tr("Back"))
        self.back_button.setObjectName("DialogSecondary")
        self.back_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.back_button.clicked.connect(lambda: self._go_to_page(self.pages.currentIndex() - 1))
        footer.addWidget(self.back_button)

        self.next_button = QPushButton(tr("Next"))
        self.next_button.setObjectName("DialogPrimary")
        self.next_button.setDefault(True)
        self.next_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.next_button.clicked.connect(lambda: self._go_to_page(self.pages.currentIndex() + 1))
        footer.addWidget(self.next_button)

        self.close_button = QPushButton(tr("Close"))
        self.close_button.setObjectName("DialogPrimary")
        self.close_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.close_button.clicked.connect(self.accept)
        footer.addWidget(self.close_button)
        frame.addLayout(footer)

        self._go_to_page(0)
        localize_widget_tree(self)

    def _go_to_page(self, index: int) -> None:
        self.pages.setCurrentIndex(index)
        self.step_label.setText(f"{index + 1} / {self.pages.count()}")
        on_first = index == 0
        self.back_button.setVisible(not on_first)
        self.next_button.setVisible(index < self.pages.count() - 1)
        self.close_button.setVisible(index == self.pages.count() - 1)
        if self._decky_movie is not None:
            if on_first:
                self._decky_movie.start()
            else:
                self._decky_movie.setPaused(True)

    def _handle_update_decky(self) -> None:
        self.accept()
        if self._on_update_decky is not None:
            self._on_update_decky()

    def _handle_suggest_idea(self) -> None:
        self.accept()
        if self._on_suggest_idea is not None:
            self._on_suggest_idea()

    def _open_kofi(self) -> None:
        from ..core.external_links import open_external_url

        opened, _message = open_external_url(self._kofi_url)
        if not opened:
            clipboard = QApplication.clipboard()
            if clipboard is not None:
                clipboard.setText(self._kofi_url)
            self.kofi_button.setToolTip(tr("Copied"))

    def done(self, result: int) -> None:
        if self._decky_movie is not None:
            self._decky_movie.stop()
        super().done(result)

    def showEvent(self, event) -> None:  # noqa: N802 - Qt API name
        super().showEvent(event)
        center_dialog(self)
