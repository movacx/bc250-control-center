"""Firmware (BIOS): turns a USB drive into a BIOS update kit for the BC-250.

Flashing a BC-250 used to start with a list of chores that each stop a
newcomer: find the right image among forks and Discord attachments, find the
flash tool, know the stick must be FAT32, know how to format one on Linux,
know which folder goes where. This page does all of it. The user picks a
firmware and a USB drive; the page downloads the pinned files, checks their
SHA-256, erases the drive through UDisks2, formats it FAT32, copies a kit that
boots into a menu, reads every file back, and unmounts it.

The page is laid out the way it is read, in two columns. On the left, the
full height of the page, the images, grouped into modded and stock and
compared on the same four facts and what each offers, so choosing one is
reading down a column rather than parsing a paragraph per card. On the right,
from top to bottom: what to know before starting, then one table of what is
done with the choice: the custom boot logo, the BIOS this board runs now, the
drive, and the preparation with its button. How to boot the stick and flash
lives in the guided tour: the page itself is for doing it. Where every file
comes from is credited in Settings, with the other projects the app uses.

The logo, optional, is a picture of the user's own for the screen the board
starts on. Nothing changes until the USB is prepared; then it goes into the
chosen image, which is checked to differ from the published one in its logo
and nothing else before a byte reaches the drive.

The page never flashes anything itself. The flash happens on the board, from
the USB, after the kit has saved the BIOS it replaces.
"""

from __future__ import annotations

import logging
from datetime import datetime
from pathlib import Path

from bc250cc.application.firmware import secure_boot
from bc250cc.domain.firmware.boot_logo import LOGO_HEIGHT, LOGO_WIDTH
from bc250cc.domain.firmware.catalog import (
    DEFAULT_FAMILY,
    FAMILIES_BY_KEY,
    FIRMWARE_FAMILIES,
    FirmwareFamily,
    FirmwareImage,
    archives_of,
    sources_for,
)
from bc250cc.domain.firmware.usb import UsbDrive, format_size
from bc250cc.domain.firmware.usb_kit import plan_kit
from bc250cc.infrastructure.firmware import lzma1, udisks
from bc250cc.infrastructure.firmware.board import (
    BoardFirmware,
    read_board_firmware,
    record_prepared_kit,
)
from bc250cc.infrastructure.firmware.preparation import STEPS, UsbPreparation, steps_for
from bc250cc.infrastructure.firmware.store import FirmwareStore
from PyQt6.QtCore import QRectF, QSize, Qt, QTimer, QUrl, QVariantAnimation, pyqtSignal
from PyQt6.QtGui import (
    QColor,
    QDesktopServices,
    QImage,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
)
from PyQt6.QtWidgets import (
    QComboBox,
    QDialog,
    QFileDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QScrollArea,
    QSizePolicy,
    QSlider,
    QVBoxLayout,
    QWidget,
)

from ..components.async_tools import BackgroundExecutor
from ..components.busy_spinner import BusySpinner
from ..components.buttons import WrappingButton as QPushButton
from ..components.dashboard_instruments import HeadingLabel
from ..components.page_widgets import ConfirmDialog, SectionCard, caption
from ..components.sidebar import SidebarButton
from ..components.wheel_guard import GuardedComboBox
from ..components.widgets import InfoDialog, icon
from ..core.boot_logo_image import (
    SIZE_RANGE,
    LogoImageError,
    Picture,
    encode_logo,
    load_picture,
    readable_patterns,
    render_logo,
)
from ..core.diagnostic_history import record_diagnosis
from ..core.error_diagnostics import diagnose_error
from ..core.external_links import open_external_url
from ..core.firmware_session import UsbDriveWatcher, UsbPreparationJob
from ..core.workflow_watch import read_exit_status
from ..i18n import tr, tr_format
from ..secure_boot_guide import SecureBootGuideDialog
from ..secure_boot_guide import text as linux_text
from ..theme import COLORS

logger = logging.getLogger(__name__)

#: Same breakpoint as the CPU and GPU modules, so the screens reflow together.
STACK_WIDTH = 1180
#: Height of the firmware list when it sits above the rest instead of beside
#: it: enough for two images and the start of a third, so the scroll bar
#: announces that there is more.
STACKED_LIST_HEIGHT = 430
#: Width at which a firmware's four facts stop fitting on one line.
FACTS_ONE_ROW_WIDTH = 520
#: The two columns: the firmware list, and everything done with the choice.
CONTROLS_STRETCH = 11
SIDE_STRETCH = 9
#: Side by side, the columns end this far above the bottom of the page: just
#: above the sidebar's own Firmware button, which the rail keeps 112 px from
#: the bottom of the window whatever its height.
FOOT_CLEARANCE = 124
PAGE_BOTTOM = 24
#: Between two sections of the side table, around each hairline divider.
SECTION_GAP = 16
#: "Before you start" heads the right column when shown. Hidden, its warning
#: is still given where it is acted on: in the confirmation and the tour.
SAFETY_PANEL_SHOWN = False
STEP_TITLES = {
    "download": "Download and verify the firmware",
    "logo": "Add your boot logo",
    "check": "Check the USB drive",
    "erase": "Erase the USB drive",
    "format": "Format it FAT32",
    "copy": "Copy the update kit",
    "verify": "Read back and verify every file",
}
#: Each step's share of the whole bar: downloads and copying dominate.
STEP_WEIGHTS = {
    "download": 45, "logo": 4, "check": 2, "erase": 5, "format": 5, "copy": 25, "verify": 18,
}
#: The images, in the two groups the list shows them in.
CATEGORIES = (("modded", "Modded BIOS"), ("stock", "Stock BIOS (ASRock)"))
#: A BC-250's die has eight CPU cores, whatever the firmware leaves running.
DIE_CORES = 8
RECOVERY_GUIDE = "https://elektricm.github.io/amd-bc250-docs/bios/recovery/"
#: Said on the page, in the confirmation and in the tour, because it is the one
#: thing that makes a finished flash look like a dead board.
AFTER_FLASH_WARNING = (
    "After flashing, the board can show no picture until the CMOS is cleared: "
    "unplug it and take the coin battery out for a minute."
)
#: The slider waits this long after its last move before encoding again.
LOGO_SETTLE_MS = 120
LOGO_CODEC_MISSING = (
    "Adding a logo needs liblzma 5.4 or newer, from the xz package, and this "
    "system does not have it."
)
LOGO_NOT_THIS_FIRMWARE = "This firmware cannot take a custom logo. The USB gets it as published."


def _megabytes(size: int) -> str:
    return f"{size / 1000 ** 2:.1f} MB"


def _kilobytes(size: int) -> str:
    return f"{size / 1000:.0f} KB"


def _note(text: str = "", tone: str = "caution") -> QLabel:
    label = QLabel(text)
    label.setProperty("firmwareNote", tone)
    label.setWordWrap(True)
    label.setMinimumWidth(0)
    return label


def _heading(text: str, role: str = "groupTitle") -> HeadingLabel:
    """An upper-case section heading that stays switchable between languages."""
    label = HeadingLabel()
    label.source_text = text
    label.setText(tr(text))
    label.setProperty(role, True)
    label.setMinimumWidth(0)
    return label


def _result_action(key: str, label: str, glyph: str) -> SidebarButton:
    button = SidebarButton(key, label, glyph, "blue")
    button.setCheckable(False)
    button.set_collapsed(True)
    button.setAccessibleName(button.toolTip())
    return button


def _hairline() -> QFrame:
    line = QFrame()
    line.setProperty("instrumentHairline", True)
    line.setFixedHeight(1)
    return line


def _repolish(widget: QWidget) -> None:
    widget.style().unpolish(widget)
    widget.style().polish(widget)


def _enclosing_scroll_area(widget: QWidget) -> QScrollArea | None:
    node = widget.parentWidget()
    while node is not None and not isinstance(node, QScrollArea):
        node = node.parentWidget()
    return node


class _Fact(QFrame):
    """One line of a summary: name on the left, value on the right.

    The dashboard's reading row, minus its unit column: a firmware name has
    no unit, and the reading's habit of lifting a trailing word into one
    would have cut "CachyOS logo" in half.
    """

    def __init__(self, label: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setProperty("reading", True)
        self.setMinimumWidth(0)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 7, 0, 7)
        row.setSpacing(12)
        self.label = QLabel(tr(label))
        self.label.setProperty("readingLabel", True)
        self.label.setMinimumWidth(0)
        row.addWidget(self.label, 0, Qt.AlignmentFlag.AlignTop)
        self.value = QLabel("--")
        self.value.setProperty("readingValue", True)
        self.value.setProperty("i18nLiteral", True)
        self.value.setWordWrap(True)
        self.value.setMinimumWidth(0)
        self.value.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        row.addWidget(self.value, 1)


class _FactList(QWidget):
    """A heading and its facts, separated by hairlines."""

    def __init__(self, title: str, labels: tuple[tuple[str, str], ...], parent: QWidget | None = None) -> None:
        super().__init__(parent)
        box = QVBoxLayout(self)
        box.setContentsMargins(0, 0, 0, 0)
        box.setSpacing(0)
        self.title = _heading(title)
        box.addWidget(self.title)
        box.addSpacing(4)
        self.facts: dict[str, _Fact] = {}
        for index, (key, label) in enumerate(labels):
            if index:
                box.addWidget(_hairline())
            self.facts[key] = _Fact(label)
            box.addWidget(self.facts[key])

    def set(self, key: str, value: str) -> None:
        self.facts[key].value.setText(value)


class _FactCell(QWidget):
    """One fact of a strip: a small upper-case name over its value."""

    def __init__(self, label: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setMinimumWidth(0)
        box = QVBoxLayout(self)
        box.setContentsMargins(0, 0, 0, 0)
        box.setSpacing(4)
        self.label = _heading(label, "firmwareFactLabel")
        box.addWidget(self.label)
        self.value = QLabel("--")
        self.value.setProperty("firmwareFactValue", True)
        self.value.setProperty("i18nLiteral", True)
        self.value.setWordWrap(True)
        self.value.setMinimumWidth(0)
        box.addWidget(self.value)


class _FactStrip(QWidget):
    """A heading and its facts side by side, the way a firmware card shows its
    own: a few short values read across instead of down."""

    def __init__(self, title: str, labels: tuple[tuple[str, str], ...], parent: QWidget | None = None) -> None:
        super().__init__(parent)
        box = QVBoxLayout(self)
        box.setContentsMargins(0, 0, 0, 0)
        box.setSpacing(10)
        self.title = _heading(title)
        box.addWidget(self.title)
        row = QGridLayout()
        row.setContentsMargins(0, 0, 0, 0)
        row.setHorizontalSpacing(18)
        row.setVerticalSpacing(10)
        self.facts: dict[str, _FactCell] = {}
        for index, (key, label) in enumerate(labels):
            self.facts[key] = _FactCell(label)
            line, column = divmod(index, 3)
            row.addWidget(self.facts[key], line, column, Qt.AlignmentFlag.AlignTop)
            row.setColumnStretch(column, 1)
        box.addLayout(row)

    def set(self, key: str, value: str) -> None:
        self.facts[key].value.setText(value)


class _Highlight(QWidget):
    """One thing an image offers: an accent bullet and a short line."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setMinimumWidth(0)
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(7)
        # A glyph rather than a drawn dot: it shares the line's font, so it
        # sits on the first line whatever the text size.
        self.mark = QLabel("•")
        self.mark.setProperty("firmwareHighlightMark", True)
        row.addWidget(self.mark, 0, Qt.AlignmentFlag.AlignTop)
        self.text = QLabel()
        self.text.setProperty("firmwareHighlight", True)
        self.text.setProperty("i18nLiteral", True)
        self.text.setWordWrap(True)
        self.text.setMinimumWidth(0)
        # Beside a line that wraps, a short one keeps to its bullet.
        self.text.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        row.addWidget(self.text, 1)


class _SelectableCard(QFrame):
    """A card a click, Enter, Space or the controller's A button selects."""

    activated = pyqtSignal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setProperty("profileCard", True)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self._selected = False

    def set_selected(self, selected: bool) -> None:
        if bool(selected) == self._selected:
            return
        self._selected = bool(selected)
        self.setProperty("selectedProfile", self._selected)
        _repolish(self)

    def gamepad_activate(self) -> None:
        if self.isEnabled():
            self.activated.emit()

    def mouseReleaseEvent(self, event) -> None:  # noqa: N802 - Qt API name
        super().mouseReleaseEvent(event)
        if event.button() == Qt.MouseButton.LeftButton and self.isEnabled():
            self.activated.emit()

    def keyPressEvent(self, event) -> None:  # noqa: N802 - Qt API name
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter, Qt.Key.Key_Space):
            self.gamepad_activate()
            return
        super().keyPressEvent(event)

    def focusInEvent(self, event) -> None:  # noqa: N802 - Qt API name
        super().focusInEvent(event)
        # Tab and the controller move focus through a list taller than its
        # box; the list follows, so the focused card is never out of sight.
        area = _enclosing_scroll_area(self)
        if area is not None:
            area.ensureWidgetVisible(self, 0, 12)


class _ImageCard(_SelectableCard):
    """One firmware image: what it is, and the four facts it is chosen by."""

    #: key, label: the columns every card shares, so a choice is made by
    #: reading down them.
    FACTS = (
        ("vram", "VRAM in the BIOS"),
        ("cores", "CPU cores"),
        ("logo", "Boot logo"),
        ("after", "After flashing"),
    )

    def __init__(self, title: str, highlights: tuple[str, ...] | tuple[tuple[str, str], ...], parent: QWidget | None = None) -> None:
        super().__init__(parent)
        root = QVBoxLayout(self)
        root.setContentsMargins(14, 12, 14, 13)
        root.setSpacing(6)

        head = QHBoxLayout()
        head.setSpacing(10)
        self.title = QLabel(title)
        self.title.setProperty("profileTitle", True)
        self.title.setProperty("i18nLiteral", True)
        self.title.setWordWrap(True)
        self.title.setMinimumWidth(0)
        head.addWidget(self.title, 1)
        self.status = QLabel()
        self.status.setProperty("fieldHint", True)
        self.status.setProperty("i18nLiteral", True)
        self.status.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        head.addWidget(self.status, 0, Qt.AlignmentFlag.AlignTop)
        root.addLayout(head)

        self.summary = QLabel()
        self.summary.setProperty("profileDescription", True)
        self.summary.setWordWrap(True)
        self.summary.setMinimumWidth(0)
        root.addWidget(self.summary)

        # What the image offers beyond the four facts. Two columns once the
        # facts fit on one row; the second starts where the third fact does.
        self.highlights = QWidget(self)
        self.highlights_grid = QGridLayout(self.highlights)
        self.highlights_grid.setContentsMargins(0, 2, 0, 0)
        self.highlights_grid.setHorizontalSpacing(18)
        self.highlights_grid.setVerticalSpacing(3)
        self.highlight_rows = [_Highlight() for _line in highlights]
        self._highlight_columns = 0
        self.highlights.setVisible(bool(self.highlight_rows))
        root.addWidget(self.highlights)

        self.facts_grid = QGridLayout()
        self.facts_grid.setContentsMargins(0, 6, 0, 0)
        self.facts_grid.setHorizontalSpacing(18)
        self.facts_grid.setVerticalSpacing(8)
        self.fact_labels: dict[str, HeadingLabel] = {}
        self.fact_values: dict[str, QLabel] = {}
        self._fact_columns = 0
        for key, label in self.FACTS:
            self.fact_labels[key] = _heading(label, "firmwareFactLabel")
            value = QLabel()
            value.setProperty("firmwareFactValue", True)
            value.setProperty("i18nLiteral", True)
            value.setWordWrap(True)
            value.setMinimumWidth(0)
            self.fact_values[key] = value
        self._place_facts(4)
        self._place_highlights(2)
        root.addLayout(self.facts_grid)

    def set_status(self, text: str, tone: str = "") -> None:
        self.status.setText(text)
        self.status.setProperty("firmwareNote", tone or None)
        _repolish(self.status)

    def _place_facts(self, columns: int) -> None:
        if columns == self._fact_columns:
            return
        self._fact_columns = columns
        for key, _label in self.FACTS:
            self.facts_grid.removeWidget(self.fact_labels[key])
            self.facts_grid.removeWidget(self.fact_values[key])
        for index, (key, _label) in enumerate(self.FACTS):
            row, column = divmod(index, columns)
            self.facts_grid.addWidget(self.fact_labels[key], row * 2, column)
            self.facts_grid.addWidget(self.fact_values[key], row * 2 + 1, column)
        for column in range(4):
            self.facts_grid.setColumnStretch(column, 1 if column < columns else 0)

    def _place_highlights(self, columns: int) -> None:
        if columns == self._highlight_columns:
            return
        self._highlight_columns = columns
        for row in self.highlight_rows:
            self.highlights_grid.removeWidget(row)
        for index, row in enumerate(self.highlight_rows):
            self.highlights_grid.addWidget(row, *divmod(index, columns), Qt.AlignmentFlag.AlignTop)
        for column in range(2):
            self.highlights_grid.setColumnStretch(column, 1 if column < columns else 0)

    def resizeEvent(self, event) -> None:  # noqa: N802 - Qt API name
        super().resizeEvent(event)
        wide = event.size().width() >= FACTS_ONE_ROW_WIDTH
        self._place_facts(4 if wide else 2)
        self._place_highlights(2 if wide else 1)

    def _set_fact(self, key: str, text: str, tone: str = "") -> None:
        value = self.fact_values[key]
        value.setText(text)
        value.setProperty("tone", tone or None)
        _repolish(value)

class SecureBootCard(_ImageCard):
    FACTS = (
        ("method", "Installation"), ("tpm", "fTPM"), ("boot", "Secure Boot"), ("iommu", "IOMMU"),
    )

    HIGHLIGHTS = (
        ("Extra CPU cores · off by default", "Núcleos extra de CPU · desactivados de fábrica"),
        ("Secure Boot key management", "Gestión de claves de Secure Boot"),
        ("Keeps the VRAM split", "Conserva el reparto de VRAM"),
        ("Optional GPU fix for IOMMU", "Ajuste opcional de IOMMU para la GPU"),
    )

    def __init__(self) -> None:
        super().__init__(secure_boot.TITLE, self.HIGHLIGHTS)
        self.retranslate()

    def retranslate(self) -> None:
        self.summary.setText(linux_text(
            "Ciphay adds fTPM 2.0 and Secure Boot. This BIOS has no CU unlock or MeiMeiDXE v3 SMU patches.",
            "Ciphay añade fTPM 2.0 y Secure Boot. Esta BIOS no incluye el desbloqueo de CU ni los parches SMU de MeiMeiDXE v3.",
        ))
        for row, labels in zip(self.highlight_rows, self.HIGHLIGHTS):
            row.text.setText(linux_text(*labels))
        self._set_fact("method", "Linux · flashrom")
        self._set_fact("tpm", "2.0")
        self._set_fact("boot", linux_text("Off by default", "Inicialmente inactivo"))
        self._set_fact("iommu", linux_text("Optional", "Opcional"))

class MastaGCard(_ImageCard):
    FACTS = (("method", "Installation"), ("cores", "CPU cores"), ("cu", "Compute units"), ("boot", "Secure Boot"))
    HIGHLIGHTS = (
        ("AMD fTPM 2.0", "AMD fTPM 2.0"),
        ("MeiMeiDXE v3 · SMU and ACPI patches", "MeiMeiDXE v3 · Parches SMU y ACPI"),
        ("CU pairs selectable in BIOS", "Pares de CU seleccionables en la BIOS"),
        ("Cold boot fix", "Corrección del arranque en frío"),
    )

    def __init__(self):
        super().__init__(secure_boot.MASTAG_TITLE, self.HIGHLIGHTS)
        self.retranslate()

    def retranslate(self):
        self.summary.setText(linux_text(
            "MastaG combines Ciphay’s fTPM and Secure Boot with MeiMeiDXE v3. Update the kernel before flashing.",
            "MastaG combina el fTPM y Secure Boot de Ciphay con MeiMeiDXE v3. Actualiza el kernel antes de flashear.",
        ))
        for row, labels in zip(self.highlight_rows, self.HIGHLIGHTS):
            row.text.setText(linux_text(*labels))
        self._set_fact("method", "Linux · flashrom")
        self._set_fact("cores", "8 / 8")
        self._set_fact("cu", linux_text("Up to 40", "Hasta 40"))
        self._set_fact("boot", linux_text("Off by default", "Inicialmente inactivo"))


class FirmwareCard(_ImageCard):
    variant_changed = pyqtSignal(str)

    def __init__(self, family: FirmwareFamily, parent: QWidget | None = None) -> None:
        super().__init__(family.title, family.highlights, parent)
        self.family = family
        root = self.layout()
        self.variant_row = QWidget()
        variant = QHBoxLayout(self.variant_row)
        variant.setContentsMargins(0, 6, 0, 0)
        variant.setSpacing(10)
        self.variant_label = QLabel()
        self.variant_label.setProperty("fieldLabel", True)
        variant.addWidget(self.variant_label, 0)
        self.variant_combo = GuardedComboBox()
        self.variant_combo.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToContents)
        self.variant_combo.setMinimumWidth(0)
        for image in family.images:
            self.variant_combo.addItem(tr(image.label), image.key)
        default = family.image().key
        self.variant_combo.setCurrentIndex(max(0, self.variant_combo.findData(default)))
        self.variant_combo.currentIndexChanged.connect(
            lambda _index: self.variant_changed.emit(str(self.variant_combo.currentData()))
        )
        variant.addWidget(self.variant_combo, 0)
        variant.addStretch(1)
        self.variant_row.setVisible(False)
        root.addWidget(self.variant_row)

        # Said once the image is chosen, not on every card: five warnings in
        # a list read as none.
        self.caution = _note()
        self.caution.setVisible(False)
        root.addWidget(self.caution)
        self.retranslate()

    @property
    def image_key(self) -> str:
        return str(self.variant_combo.currentData() or self.family.image().key)

    def set_selected(self, selected: bool) -> None:
        super().set_selected(selected)
        self.variant_row.setVisible(selected and self.family.has_variants)
        self.caution.setVisible(selected and bool(self.family.caution))

    def retranslate(self) -> None:
        family = self.family
        self.summary.setText(tr(family.summary))
        for row, line in zip(self.highlight_rows, family.highlights):
            row.text.setText(tr(line))
        self._set_fact("vram", tr("Yes") if family.vram_menu else tr("No"),
                       "" if family.vram_menu else "muted")
        self._set_fact(
            "cores",
            tr_format("{active} of {total}", active=family.cpu_cores, total=DIE_CORES),
            "" if family.cpu_cores == DIE_CORES else "muted",
        )
        if family.boot_logos:
            self._set_fact("logo", tr_format("{count} to choose from", count=family.boot_logos))
        else:
            self._set_fact("logo", tr("As shipped"), "muted")
        # Every image, MeiMeiDXE included: on a real board its /CLRCFG flash
        # still needed the coin battery pulled before it would start.
        self._set_fact("after", tr("Clear CMOS"), "caution")
        if family.caution:
            self.caution.setText(tr(family.caution))
        if family.variant_title:
            self.variant_label.setText(tr(family.variant_title))
        for index, image in enumerate(family.images):
            self.variant_combo.setItemText(index, tr(image.label))


class UsbDriveCard(_SelectableCard):
    """One attached USB drive, and whether it can be used."""

    def __init__(self, drive: UsbDrive, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.drive = drive
        root = QHBoxLayout(self)
        root.setContentsMargins(12, 10, 14, 11)
        root.setSpacing(12)
        glyph = QLabel()
        glyph.setPixmap(icon("fw_usb").pixmap(22, 22))
        glyph.setFixedSize(22, 22)
        root.addWidget(glyph, 0, Qt.AlignmentFlag.AlignTop)
        copy = QVBoxLayout()
        copy.setSpacing(2)
        self.title = QLabel(drive.display_name)
        self.title.setProperty("profileTitle", True)
        self.title.setProperty("i18nLiteral", True)
        self.title.setWordWrap(True)
        self.title.setMinimumWidth(0)
        copy.addWidget(self.title)
        self.detail = QLabel()
        self.detail.setProperty("fieldHint", True)
        self.detail.setProperty("i18nLiteral", True)
        self.detail.setWordWrap(True)
        self.detail.setMinimumWidth(0)
        copy.addWidget(self.detail)
        self.note = _note()
        copy.addWidget(self.note)
        root.addLayout(copy, 1)
        self.setEnabled(drive.eligible)
        self.retranslate()

    def retranslate(self) -> None:
        drive = self.drive
        labels = ", ".join(drive.volume_labels) or tr("No volumes")
        self.detail.setText(f"{drive.path}  ·  {format_size(drive.size)}  ·  {labels}")
        blocker, warning = drive.blocker(), drive.warning()
        self.note.setProperty("firmwareNote", "danger" if blocker else "caution")
        self.note.setText(tr(blocker or warning))
        self.note.setVisible(bool(blocker or warning))
        _repolish(self.note)


class StepRow(QWidget):
    """One preparation step: a state mark, its name and what it is doing."""

    STATE_ICONS = {"pending": "fw_step_pending", "done": "fw_step_done", "failed": "fw_step_failed"}

    def __init__(self, key: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.key = key
        self.state = "pending"
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 3, 0, 3)
        row.setSpacing(10)
        self.mark = QLabel()
        self.mark.setFixedSize(16, 16)
        self.spinner = BusySpinner(14)
        row.addWidget(self.mark, 0, Qt.AlignmentFlag.AlignVCenter)
        row.addWidget(self.spinner, 0, Qt.AlignmentFlag.AlignVCenter)
        self.title = QLabel(tr(STEP_TITLES[key]))
        self.title.setWordWrap(True)
        self.title.setMinimumWidth(0)
        row.addWidget(self.title, 1)
        self.detail = QLabel()
        self.detail.setProperty("fieldHint", True)
        self.detail.setProperty("i18nLiteral", True)
        self.detail.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.detail.setMinimumWidth(0)
        self.detail.setMaximumWidth(240)
        row.addWidget(self.detail, 0)
        self.set_state("pending")

    def set_state(self, state: str, detail: str = "") -> None:
        self.state = state
        self.title.setProperty("firmwareStepTitle", state)
        _repolish(self.title)
        self.spinner.set_running(state == "active")
        self.mark.setVisible(state != "active")
        self.mark.setPixmap(icon(self.STATE_ICONS.get(state, "fw_step_pending")).pixmap(16, 16))
        metrics = self.detail.fontMetrics()
        self.detail.setText(metrics.elidedText(detail, Qt.TextElideMode.ElideMiddle, 230))
        self.detail.setToolTip(detail)

    def retranslate(self) -> None:
        self.title.setText(tr(STEP_TITLES[self.key]))


class _LogoPreview(QWidget):
    """The logo on the board's black screen, at the logo's own proportions.

    What it draws is the JPEG that goes into the firmware, decoded again, so
    the preview shows what the board will show, compression included.
    """

    #: Beside the picture's facts, scales dynamically up to the native 672 px
    #: width of the BC-250 boot logo on large displays while staying compact
    #: in normal windows.
    MAX_WIDTH = LOGO_WIDTH
    DEFAULT_WIDTH = 340
    MIN_WIDTH = 200
    #: The board's screen is black whatever the theme; so is the placeholder's.
    PLACEHOLDER_INK = QColor(138, 143, 152)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._pixmap: QPixmap | None = None
        self._placeholder = ""
        self.setMinimumWidth(self.MIN_WIDTH)
        self.setMaximumWidth(self.MAX_WIDTH)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setFixedHeight(self.DEFAULT_WIDTH * LOGO_HEIGHT // LOGO_WIDTH)

    def sizeHint(self) -> QSize:  # noqa: N802 - Qt API name
        return QSize(self.DEFAULT_WIDTH, self.DEFAULT_WIDTH * LOGO_HEIGHT // LOGO_WIDTH)

    def set_logo(self, image: QImage | None, placeholder: str) -> None:
        self._pixmap = QPixmap.fromImage(image) if image is not None and not image.isNull() else None
        self._placeholder = placeholder
        self.update()

    def resizeEvent(self, event) -> None:  # noqa: N802 - Qt API name
        super().resizeEvent(event)
        # The height follows the width, never the other way round, so this
        # settles on the first pass.
        height = max(1, event.size().width()) * LOGO_HEIGHT // LOGO_WIDTH
        if height != self.height():
            self.setFixedHeight(height)

    def paintEvent(self, _event) -> None:  # noqa: N802 - Qt API name
        width = min(self.width(), self.height() * LOGO_WIDTH // LOGO_HEIGHT)
        height = width * LOGO_HEIGHT // LOGO_WIDTH
        frame = QRectF((self.width() - width) / 2, (self.height() - height) / 2, width, height)
        frame = frame.adjusted(0.5, 0.5, -0.5, -0.5)
        outline = QPainterPath()
        outline.addRoundedRect(frame, 8, 8)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        painter.fillPath(outline, QColor(0, 0, 0))
        painter.save()
        painter.setClipPath(outline)
        if self._pixmap is not None:
            painter.drawPixmap(frame, self._pixmap, QRectF(self._pixmap.rect()))
        elif self._placeholder:
            painter.setPen(self.PLACEHOLDER_INK)
            painter.drawText(
                frame.adjusted(16, 0, -16, 0),
                int(Qt.AlignmentFlag.AlignCenter | Qt.TextFlag.TextWordWrap),
                self._placeholder,
            )
        painter.restore()
        painter.setPen(QPen(QColor(COLORS["border_soft"]), 1))
        painter.drawPath(outline)
        painter.end()

    @property
    def showing_logo(self) -> bool:
        return self._pixmap is not None


class _LogoSection(QWidget):
    """The logo's part of the side table, which sizes its preview by itself.

    The preview takes the larger share of the width, but never so much that
    the picture's facts beside it lose the room their longest line needs.
    """

    GAP = 20
    #: The preview's share of the width, and the least the facts keep.
    PREVIEW_SHARE = 0.54
    FACTS_WIDTH = 300

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.preview: _LogoPreview | None = None

    def update_preview_bounds(self, width: int | None = None) -> None:
        if self.preview is None:
            return
        usable = (self.width() if width is None else width) - self.GAP
        share = min(int(usable * self.PREVIEW_SHARE), usable - self.FACTS_WIDTH)
        window = self.window()
        if window is not None and window.height() > 0:
            # Keep the preview compact in normal windows (~850-920 px tall) so
            # USB drives and Prepare USB stay visible without scrolling, while
            # scaling up smoothly on tall/maximized screens.
            height_budget = max(_LogoPreview.MIN_WIDTH, int((window.height() - 520) * LOGO_WIDTH / LOGO_HEIGHT))
            share = min(share, max(_LogoPreview.DEFAULT_WIDTH, height_budget))
        self.preview.setMaximumWidth(max(_LogoPreview.MIN_WIDTH, min(_LogoPreview.MAX_WIDTH, share)))

    def resizeEvent(self, event) -> None:  # noqa: N802 - Qt API name
        super().resizeEvent(event)
        self.update_preview_bounds(event.size().width())


class _FirmwareList(QScrollArea):
    """The images, in a box of their own height with its own scroll bar.

    It asks for a modest height and takes whatever its column gives it:
    beside the other column it runs the full height of the page, stacked
    above it it is capped so the drive and the button stay within reach.
    """

    def sizeHint(self) -> QSize:  # noqa: N802 - Qt API name
        return QSize(super().sizeHint().width(), 380)


class FirmwarePage(QWidget):
    flash_progressed = pyqtSignal(str)

    """Firmware (BIOS): prepare a USB drive that updates the board's BIOS."""

    def __init__(self, controller=None, parent: QWidget | None = None, *, console=None) -> None:
        super().__init__(parent)
        self.controller = controller
        self.setProperty("redesignedModule", True)
        self.store = FirmwareStore()
        self.watcher = UsbDriveWatcher(parent=self)
        self.watcher.drives_changed.connect(self._show_drives)
        self._background = BackgroundExecutor(self)
        self._board = BoardFirmware()
        self._udisks_ready: bool | None = None
        self._family_key = DEFAULT_FAMILY.key
        self._linux_selected = False
        self._linux_kit: Path | None = None
        self._linux_revision = secure_boot.REVISION
        self._checked: secure_boot.ChipResult | None = None
        self._flash_step = ""
        self._flash_finished = False
        self._recovery_needed = False
        self._console = console
        self._monitor = None
        self._monitor_id = None
        self._log_lines: list[str] = []
        self._restoring = False
        self.flash_progressed.connect(self._update_flash_progress)
        self._package_status = ""
        self._package_reboot = False
        self._restart_pending = False
        self._package_message = ""
        self._linux_task_kind = ""
        self._align_card_timer = QTimer(self)
        self._align_card_timer.setSingleShot(True)
        self._align_card_timer.timeout.connect(lambda: self.firmware_list.ensureWidgetVisible(
            self.mastag_card if self._linux_revision == secure_boot.MASTAG else self.linux_card
        ))
        self._package_timer = QTimer(self)
        self._package_timer.setInterval(750)
        self._package_timer.timeout.connect(self._poll_packages)
        self._drive_name = ""
        self._job: UsbPreparationJob | None = None
        self._stacked: bool | None = None
        self._run_steps = tuple(step for step in STEPS if step != "logo")
        self._logo_picture: Picture | None = None
        self._logo_jpeg = b""
        self._logo_shown: QImage | None = None
        #: Source text of what went wrong with the picture, or "", and the
        #: file it went wrong with: a failed new file keeps the old picture.
        self._logo_error = ""
        self._logo_error_file = ""
        #: Why logos cannot be built here at all; None until first asked.
        self._logo_codec: str | None = None

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        outer.addWidget(self.scroll)
        content = QWidget()
        content.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        self.scroll.setWidget(content)
        layout = QVBoxLayout(content)
        layout.setContentsMargins(16, 12, 16, PAGE_BOTTOM)
        layout.setSpacing(12)
        self.workspace = QGridLayout()
        self.workspace.setContentsMargins(0, 0, 0, 0)
        self.workspace.setHorizontalSpacing(12)
        self.workspace.setVerticalSpacing(12)
        # Side by side, the workspace takes whatever height the window has,
        # so on a tall screen the firmware list shows more images instead of
        # the page ending in a band of nothing. Stacked, the list has a height
        # of its own and the spare height goes below the page instead, never
        # into the cards (see _reflow).
        self.content_layout = layout
        layout.addLayout(self.workspace, 1)
        layout.addStretch(0)

        self.firmware_panel = self._build_firmware_panel()
        self.safety_panel = self._build_safety_panel()
        # Owned by the page even while it is not laid out.
        self.safety_panel.setParent(content)
        self.safety_panel.setVisible(SAFETY_PANEL_SHOWN)
        self.side_panel = self._build_side_panel()
        self._reflow(1400)
        self._select_family(self._family_key)
        self._sync_board()
        if secure_boot.recovery_path().exists():
            self._resume_recovery()

    # ------------------------------------------------------------ building

    def _build_firmware_panel(self) -> SectionCard:
        card = SectionCard("Firmware")
        card.drop_header()
        card.body.setSpacing(6)
        card.body.addWidget(_heading("Firmware"))
        self.catalog_caption = caption("")
        card.body.addWidget(self.catalog_caption)
        self.firmware_list = _FirmwareList()
        self.firmware_list.setWidgetResizable(True)
        self.firmware_list.setFrameShape(QFrame.Shape.NoFrame)
        self.firmware_list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.firmware_list.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.firmware_list.setMinimumHeight(260)
        holder = QWidget()
        holder.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        rows = QVBoxLayout(holder)
        # The right margin keeps the cards clear of the scroll bar.
        rows.setContentsMargins(0, 4, 10, 4)
        rows.setSpacing(8)
        self.firmware_cards: dict[str, FirmwareCard] = {}
        self.category_headings: dict[str, HeadingLabel] = {}
        modded_order = ("meimeidxe-v3", "linux_ftpm", "mastag_linux", "p3-chipset-menu", "bc250-native")
        for origin, title in CATEGORIES:
            heading = _heading(title, "firmwareCategory")
            if self.category_headings:
                rows.addSpacing(8)
            rows.addWidget(heading)
            self.category_headings[origin] = heading
            origin_cards: dict[str, QWidget] = {}
            for family in FIRMWARE_FAMILIES:
                if family.origin != origin:
                    continue
                firmware_card = FirmwareCard(family)
                firmware_card.activated.connect(lambda key=family.key: self._select_family(key))
                firmware_card.variant_changed.connect(lambda _key: self._sync_selection())
                self.firmware_cards[family.key] = firmware_card
                origin_cards[family.key] = firmware_card
            if origin == "modded":
                self.linux_card = SecureBootCard()
                self.linux_card.activated.connect(self._select_linux)
                origin_cards["linux_ftpm"] = self.linux_card
                self.mastag_card = MastaGCard()
                self.mastag_card.activated.connect(lambda: self._select_linux(secure_boot.MASTAG))
                origin_cards["mastag_linux"] = self.mastag_card
                for key in modded_order:
                    if key in origin_cards:
                        rows.addWidget(origin_cards.pop(key))
            for widget in origin_cards.values():
                rows.addWidget(widget)
        rows.addStretch(1)
        self.firmware_list.setWidget(holder)
        card.body.addWidget(self.firmware_list, 1)
        return card

    @property
    def _linux_title(self):
        return secure_boot.MASTAG_TITLE if self._linux_revision == secure_boot.MASTAG else secure_boot.TITLE

    def _select_linux(self, revision=secure_boot.REVISION) -> None:
        if self.busy:
            return
        if revision != self._linux_revision:
            if self._recovery_needed:
                return
            self._linux_revision = revision
            self._checked = self._backup = self._linux_kit = None
            self._flash_finished = False
            self.check_result.hide()
            self.show_log.hide()
            self.flash_label.hide()
        self._linux_selected = True
        self.guide_motion.start()
        self._board = read_board_firmware()
        self.linux_card.set_selected(revision == secure_boot.REVISION)
        self.mastag_card.set_selected(revision == secure_boot.MASTAG)
        for card in self.firmware_cards.values():
            card.set_selected(False)
        self._sync_selection()

    def _build_linux_panel(self) -> QWidget:
        panel = QWidget()
        box = QVBoxLayout(panel)
        box.setContentsMargins(0, 0, 0, 0)
        box.setSpacing(8)
        header = QHBoxLayout()
        header.addWidget(_heading("Installation from Linux"), 1)
        self.linux_guide = QPushButton()
        self.guide_icon = QLabel(self.linux_guide)
        self.guide_icon.setPixmap(icon("guide_book_blue").pixmap(18, 18))
        self.guide_icon.setFixedSize(18, 18)
        self.guide_icon.move(8, 8)
        self.guide_icon.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.guide_motion = QVariantAnimation(self)
        self.guide_motion.setDuration(2200)
        self.guide_motion.setLoopCount(-1)
        for position, height in ((0, 0), (0.10, 5), (0.20, 0), (0.27, 2), (0.35, 0), (1, 0)):
            self.guide_motion.setKeyValueAt(position, height)
        self.guide_motion.valueChanged.connect(lambda height: self.guide_icon.move(8, 8 - height))
        self.linux_guide.setFixedSize(34, 34)
        self.linux_guide.setProperty("ghostButton", True)
        self.linux_guide.setCursor(Qt.CursorShape.PointingHandCursor)
        guide = linux_text("Installation and recovery guide", "Guía de instalación y recuperación")
        self.linux_guide.setToolTip(guide)
        self.linux_guide.setAccessibleName(guide)
        self.linux_guide.clicked.connect(self._show_secure_boot)
        self.guide_callout = QLabel("Read first →")
        self.guide_callout.setProperty("firmwareHintCallout", True)
        self.guide_callout.setStyleSheet(
            f"color: {COLORS['muted']}; font-size: 11.5px; font-weight: 700; padding-right: 4px;"
        )
        header.addWidget(self.guide_callout, 0, Qt.AlignmentFlag.AlignVCenter)
        header.addWidget(self.linux_guide)
        box.addLayout(header)
        self.linux_facts = _FactStrip("System requirements", (
            ("board", "Board"), ("version", "Version"), ("tools", "Tools"),
        ))
        box.addWidget(self.linux_facts)
        self.linux_warning = _note()
        box.addWidget(self.linux_warning)
        self.package_actions = QWidget()
        actions = QHBoxLayout(self.package_actions)
        actions.setContentsMargins(0, 0, 0, 0)
        self.install_button = QPushButton("Install missing tools")
        self.install_button.setProperty("primaryAction", True)
        self.install_button.setObjectName("PrimaryAction")
        self.install_button.clicked.connect(self._install_linux_tools)
        actions.addWidget(self.install_button, 1)
        self.recheck_button = QPushButton()
        self.recheck_button.setIcon(icon("refresh_gray"))
        self.recheck_button.setFixedSize(34, 34)
        self.recheck_button.setCursor(Qt.CursorShape.PointingHandCursor)
        refresh = linux_text("Check again", "Volver a comprobar")
        self.recheck_button.setToolTip(refresh)
        self.recheck_button.setAccessibleName(refresh)
        self.recheck_button.setProperty("ghostButton", True)
        self.recheck_button.clicked.connect(self._recheck_linux)
        self.recheck_button.hide()
        header.insertWidget(1, self.recheck_button)
        box.addWidget(self.package_actions)
        self.boot_facts = _FactStrip("Current boot", (
            ("tpm", "TPM"), ("secure", "Secure Boot"), ("lockdown", "Kernel lockdown"),
            ("iommu", "IOMMU · GPU"), ("driver", "GPU driver"),
        ))
        self._section_divider(box)
        box.addWidget(self.boot_facts)
        self._section_divider(box)
        self.linux_plan = _FactStrip("Preparation", (
            ("source", "Project"), ("size", "Download"),
        ))
        self.linux_plan.set("source", f"Ciphay · {secure_boot.REVISION[:7]}")
        box.addWidget(self.linux_plan)
        self.kit_path = caption("")
        self.kit_path.setTextFormat(Qt.TextFormat.PlainText)
        self.kit_path.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        box.addWidget(self.kit_path)
        self.check_button = QPushButton("Check chip and back up")
        self.check_button.setObjectName("PrimaryAction")
        self.check_button.setProperty("primaryAction", True)
        self.check_button.clicked.connect(self._check_chip)
        checking_row = QHBoxLayout(self.check_button)
        checking_row.setContentsMargins(0, 0, 0, 0)
        checking_row.setSpacing(6)
        checking_row.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.check_label = QLabel(self.check_button)
        self.check_label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.check_label.setStyleSheet(
            f"background: transparent; border: none; padding: 0; color: {COLORS['disabled_text']}; font-weight: 780;"
        )
        self.check_label.hide()
        self.check_spinner = BusySpinner(16, "blue", self.check_button)
        checking_row.addWidget(self.check_label)
        checking_row.addWidget(self.check_spinner)
        box.addWidget(self.check_button)
        self.linux_hint = caption("")
        box.addWidget(self.linux_hint)
        self.check_result = QWidget()
        result = QVBoxLayout(self.check_result)
        result.setContentsMargins(0, 8, 0, 0)
        result.setSpacing(9)
        result.addWidget(_hairline())
        result_header = QHBoxLayout()
        result_header.setContentsMargins(0, 4, 0, 0)
        result_header.addWidget(_heading("BIOS check"), 1)
        self.show_log = _result_action("firmware-log", "View log", "logs_gray")
        self.show_log.clicked.connect(self._show_log)
        self.show_log.hide()
        result_header.addWidget(self.show_log)
        result.addLayout(result_header)

        self.result_facts = _FactStrip("", (
            ("status", "Result"), ("chip", "SPI"),
            ("backup", "Backup"),
        ))
        self.result_facts.title.hide()
        self.result_title = self.result_facts.facts["status"].value
        result.addWidget(self.result_facts)
        self.recovery_warning = _note(
            "Do not power off or restart. Restore the original backup first.",
            "danger",
        )
        self.recovery_warning.hide()
        result.addWidget(self.recovery_warning)

        location = QHBoxLayout()
        location.setSpacing(10)
        self.result_detail = QLabel()
        self.result_detail.setProperty("firmwareHighlight", True)
        self.result_detail.setProperty("i18nLiteral", True)
        self.result_detail.setMinimumWidth(0)
        self.result_detail.setWordWrap(True)
        self.result_detail.setTextFormat(Qt.TextFormat.PlainText)
        self.result_detail.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        location.addWidget(self.result_detail, 1)
        self.open_backup = _result_action(
            "firmware-backup", "Open backup folder", "nav_folder"
        )
        self.open_backup.clicked.connect(self._open_backup)
        location.addWidget(self.open_backup, 0, Qt.AlignmentFlag.AlignVCenter)
        result.addLayout(location)
        self.flash_label = caption("")
        self.flash_label.setTextFormat(Qt.TextFormat.PlainText)
        self.flash_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.flash_label.hide()
        result.addWidget(self.flash_label)
        self.flash_button = QPushButton("Install firmware")
        self.flash_button.setObjectName("PrimaryAction")
        self.flash_button.setProperty("primaryAction", True)
        self.flash_button.clicked.connect(self._install_firmware)
        self.flash_button.hide()
        result.addWidget(self.flash_button)
        self.restore_button = QPushButton("Restore backup")
        self.restore_button.setObjectName("PrimaryAction")
        self.restore_button.setProperty("primaryAction", True)
        self.restore_button.clicked.connect(self._restore_firmware)
        self.restore_button.hide()
        result.addWidget(self.restore_button)
        self.check_result.hide()
        box.addWidget(self.check_result)
        self._backup: Path | None = None

        self._section_divider(box)
        self.iommu_facts = _FactStrip("IOMMU · GPU passthrough", (
            ("fix", "Fix status"),
            ("next", "Next step"),
        ))
        box.addWidget(self.iommu_facts)
        self.iommu_button = QPushButton("Install IOMMU fix")
        self.iommu_button.setProperty("ghostButton", True)
        self.iommu_button.clicked.connect(self._toggle_iommu_fix)
        box.addWidget(self.iommu_button)
        self.iommu_hint = caption("")
        box.addWidget(self.iommu_hint)

        self._section_divider(box)
        self.sb_facts = _FactStrip("Secure Boot", (
            ("mode", "BIOS mode"),
            ("tool", "Signer"),
            ("boot", "Bootloader"),
        ))
        box.addWidget(self.sb_facts)
        sb_row = QHBoxLayout()
        self.sb_primary_button = QPushButton("Create keys & sign boot")
        self.sb_primary_button.setProperty("ghostButton", True)
        self.sb_primary_button.clicked.connect(self._run_sb_primary)
        self.sb_verify_button = QPushButton("Verify signatures")
        self.sb_verify_button.setProperty("ghostButton", True)
        self.sb_verify_button.clicked.connect(self._run_sb_verify)
        sb_row.addWidget(self.sb_primary_button, 1)
        sb_row.addWidget(self.sb_verify_button, 1)
        box.addLayout(sb_row)
        self.sb_hint = caption("")
        box.addWidget(self.sb_hint)
        return panel

    def _recheck_linux(self) -> None:
        if self._recovery_needed and self._checked is None and not self.busy:
            self._resume_recovery()
            return
        if not self._restart_pending:
            self._package_message = ""
        self._refresh_board()

    def _install_linux_tools(self) -> None:
        if self.busy or not self._linux_selected:
            return
        plan = secure_boot.package_plan(secure_boot.missing_tools())
        if plan is None:
            self._sync_linux()
            return
        notice = linux_text(
            "Restart to activate the packages, then check again.",
            "Reinicia para activar los paquetes y vuelve a comprobarlos.",
        ) if plan.reboot else ""
        dialog = ConfirmDialog(
            linux_text("Prepare firmware tools", "Preparar herramientas de firmware"),
            linux_text(
                "Your package manager will install the missing tools in the terminal. It may ask for your password and list additional dependencies. This step only installs packages.",
                "El gestor de paquetes instalará las herramientas que faltan en la terminal. Puede pedirte la contraseña y mostrar dependencias adicionales. Este paso solo instala paquetes.",
            ),
            summary=((linux_text("Packages", "Paquetes"), ", ".join(plan.packages)),
                     (linux_text("Command", "Comando"), plan.command)),
            notice=notice, eyebrow=secure_boot.TITLE, parent=self, cancel_default=True,
            confirm_text=linux_text("Install", "Instalar"),
        )
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        try:
            result = secure_boot.install_tools(plan)
        except (OSError, RuntimeError) as error:
            self._package_message = str(error)
            self._sync_linux()
            return
        self._package_status = result.status_file
        self._package_reboot = plan.reboot
        self._linux_task_kind = "packages"
        self._package_message = linux_text("Installing in the terminal…", "Instalando en la terminal…")
        self._package_timer.start()
        self._set_controls_enabled(False)

    def _poll_packages(self) -> None:
        code = read_exit_status(self._package_status)
        if code is None:
            return
        self._package_timer.stop()
        kind = self._linux_task_kind or "packages"
        self._package_status = ""
        self._linux_task_kind = ""
        self._package_message = ""
        if code:
            self._package_message = linux_text(
                f"Operation ended with code {code}. Check the terminal output.",
                f"La operación terminó con el código {code}. Revisa la salida de la terminal.",
            )
        elif kind in {"iommu-install", "iommu-remove"}:
            fix = secure_boot.iommu_fix_status()
            if kind == "iommu-remove":
                if fix.state == "not-installed":
                    self._package_message = linux_text("IOMMU fix removed.", "Ajuste IOMMU retirado.")
                elif fix.atomic_or_fedora:
                    self._package_message = linux_text(
                        "Keep IOMMU off. Restart and remove the fix again to finish removing the service.",
                        "Mantén IOMMU desactivado. Reinicia y vuelve a retirar el ajuste para eliminar el servicio.",
                    )
                else:
                    self._package_message = linux_text("Removal incomplete. Check the log.", "Retirada incompleta. Revisa el registro.")
            elif fix.state == "pending-reboot":
                self._package_message = linux_text(
                    "IOMMU fix staged. Restart once with IOMMU still off and verify 'Active' before enabling it in the BIOS.",
                    "Ajuste IOMMU preparado. Reinicia una vez con IOMMU aún desactivado y comprueba «Activo» antes de habilitarlo en la BIOS.",
                )
            elif fix.state == "active" or (fix.state == "installed" and fix.can_remove):
                self._package_message = linux_text(
                    "IOMMU fix installed. Check the GPU status below.",
                    "Ajuste IOMMU instalado. Comprueba el estado de la GPU abajo.",
                )
            else:
                self._package_message = linux_text(
                    "IOMMU fix not verified. Keep IOMMU off and check the service.",
                    "Ajuste IOMMU sin verificar. Mantén IOMMU desactivado y revisa el servicio.",
                )
        elif kind == "sb-install":
            self._package_message = linux_text("sbctl installed.", "sbctl instalado.")
        elif kind == "sb-enroll":
            self._package_message = linux_text(
                "Keys enrolled and boot signed. Enable Security › Secure Boot in the BIOS.",
                "Claves registradas y arranque firmado. Activa Security › Secure Boot en la BIOS.",
            )
        elif kind == "sb-verify":
            self._package_message = linux_text("Signature check finished.", "Comprobación de firmas terminada.")
        elif not secure_boot.missing_tools():
            self._package_message = linux_text("Tools verified.", "Herramientas verificadas.")
        elif self._package_reboot:
            self._restart_pending = True
            self._package_message = linux_text(
                "Restart to activate the packages.", "Reinicia para activar los paquetes.",
            )
        else:
            self._package_message = linux_text(
                "Some tools are still missing. Check the terminal output.",
                "Todavía faltan herramientas. Revisa la salida de la terminal.",
            )
        self._set_controls_enabled(True)
        self._refresh_board()

    def _toggle_iommu_fix(self) -> None:
        if self.busy or not self._linux_selected or self._recovery_needed or self.iommu_button.isHidden():
            return
        fix = secure_boot.iommu_fix_status()
        removing = fix.state != "not-installed"
        if not removing and secure_boot.kernel_has_builtin_iommu_identity():
            return
        if not fix.can_remove:
            InfoDialog(
                linux_text("IOMMU · GPU passthrough", "IOMMU · GPU en passthrough"),
                linux_text(
                    "Disable IOMMU in the BIOS before removing the fix, or the screen may stay black.",
                    "Desactiva primero IOMMU en la BIOS antes de retirar el ajuste, o la pantalla puede quedarse en negro.",
                ),
                parent=self,
                tone="orange",
            ).exec()
            return
        if removing:
            dialog = ConfirmDialog(
                linux_text("Remove IOMMU GPU fix", "Retirar ajuste IOMMU de la GPU"),
                linux_text(
                    "This removes the early GPU passthrough service and rebuilds the initramfs or kernel arguments in the embedded terminal.",
                    "Se retirará el servicio de passthrough temprano para la GPU y se actualizará el initramfs o los parámetros del kernel en la terminal integrada.",
                ),
                notice=linux_text(
                    "Keep IOMMU disabled in the BIOS while removing this fix.",
                    "Mantén IOMMU desactivado en la BIOS mientras retiras este ajuste.",
                ),
                eyebrow=self._linux_title, parent=self, cancel_default=True,
                confirm_text=linux_text("Remove", "Retirar"),
            )
        else:
            notice = linux_text(
                "After this finishes with OK, restart once with IOMMU still off and verify 'Active' before enabling IOMMU in the BIOS.",
                "Cuando termine con OK, reinicia una vez con IOMMU aún desactivado y comprueba «Activo» antes de activarlo en la BIOS.",
            ) if fix.atomic_or_fedora else linux_text(
                "Keep IOMMU disabled in the BIOS until this finishes with OK, then enable AMD CBS › NB Configuration › IOMMU.",
                "Mantén IOMMU desactivado en la BIOS hasta que termine con OK; después activa AMD CBS › NB Configuration › IOMMU.",
            )
            dialog = ConfirmDialog(
                linux_text("Install IOMMU GPU fix", "Instalar ajuste IOMMU para la GPU"),
                linux_text(
                    "Verifies Ciphay’s pinned linux/iommu.sh script (SHA-256) and installs the early GPU identity-mode service so Linux boots with video when IOMMU is enabled.",
                    "Verifica el script fijado linux/iommu.sh de Ciphay (SHA-256) e instala el servicio de modo identity para la GPU para que Linux arranque con vídeo al activar IOMMU.",
                ),
                notice=notice, eyebrow=self._linux_title, parent=self, cancel_default=True,
                confirm_text=linux_text("Install", "Instalar"),
            )
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        action = "remove" if removing else "install"
        try:
            if secure_boot.iommu_fix_status() != fix:
                raise RuntimeError(linux_text(
                    "IOMMU status changed. Check again before continuing.",
                    "El estado de IOMMU cambió. Vuelve a comprobarlo antes de continuar.",
                ))
            result = secure_boot.run_iommu_action(action, self.store)
        except (OSError, RuntimeError, ValueError) as error:
            InfoDialog(self._linux_title, str(error), parent=self, tone="red").exec()
            return
        self._package_status = result.status_file
        self._package_reboot = False
        self._linux_task_kind = f"iommu-{action}"
        self._package_message = linux_text("Running IOMMU setup in the terminal…", "Ejecutando ajuste IOMMU en la terminal…")
        self._package_timer.start()
        self._set_controls_enabled(False)

    def _run_sb_primary(self) -> None:
        if self.busy or not self._linux_selected or self._recovery_needed or not self.sb_primary_button.isEnabled():
            return
        sb = secure_boot.secure_boot_setup_status()
        if sb.uses_distribution_keys:
            return
        if not sb.sbctl_available:
            plan = sb.sbctl_plan
            if plan is None:
                InfoDialog(
                    "Secure Boot",
                    linux_text(
                        "Install sbctl with your distribution’s package manager, then check again.",
                        "Instala sbctl con el gestor de paquetes de tu distribución y vuelve a comprobar.",
                    ),
                    parent=self,
                ).exec()
                return
            dialog = ConfirmDialog(
                linux_text("Install sbctl", "Instalar sbctl"),
                linux_text(
                    "Your package manager will install sbctl in the embedded terminal to create Secure Boot keys and sign boot files.",
                    "El gestor de paquetes instalará sbctl en la terminal integrada para crear claves de Secure Boot y firmar el arranque.",
                ),
                summary=((linux_text("Command", "Comando"), plan.command),),
                eyebrow=self._linux_title, parent=self, cancel_default=True,
                confirm_text=linux_text("Install", "Instalar"),
            )
            if dialog.exec() != QDialog.DialogCode.Accepted:
                return
            action = "install-sbctl"
            kind = "sb-install"
            msg = linux_text("Installing sbctl in the terminal…", "Instalando sbctl en la terminal…")
        else:
            notice = linux_text(
                "If enrollment asks for Setup Mode, open BIOS › Security › Secure Boot › Custom › Reset To Setup Mode first. Microsoft keys are preserved (-m).",
                "Si el registro pide Setup Mode, abre antes BIOS › Security › Secure Boot › Custom › Reset To Setup Mode. Se conservan las claves de Microsoft (-m).",
            )
            if self._linux_revision == secure_boot.MASTAG:
                notice = linux_text(
                    "Keep Secure Boot off until the terminal confirms signing. Microsoft keys are included (-m).",
                    "Mantén Secure Boot desactivado hasta que la terminal confirme la firma. Se incluyen las claves de Microsoft (-m).",
                )
            dialog = ConfirmDialog(
                linux_text("Create Secure Boot keys and sign boot", "Crear claves de Secure Boot y firmar arranque"),
                linux_text(
                    "The terminal uses existing keys or creates them if needed, enrolls them in Setup Mode and signs the boot files. For Limine it signs the EFI bootloader.",
                    "La terminal usa las claves existentes o las crea si faltan, las registra en Setup Mode y firma el arranque. En Limine firma el gestor EFI.",
                ),
                notice=notice, eyebrow=self._linux_title, parent=self, cancel_default=True,
                confirm_text=linux_text("Enroll and sign", "Registrar y firmar"),
            )
            if dialog.exec() != QDialog.DialogCode.Accepted:
                return
            action = "enroll-and-sign"
            kind = "sb-enroll"
            msg = linux_text("Enrolling Secure Boot keys and signing boot…", "Registrando claves de Secure Boot y firmando el arranque…")
        try:
            result = secure_boot.run_secure_boot_action(action, revision=self._linux_revision)
        except (OSError, RuntimeError, ValueError) as error:
            InfoDialog("Secure Boot", str(error), parent=self, tone="red").exec()
            return
        self._package_status = result.status_file
        self._package_reboot = False
        self._linux_task_kind = kind
        self._package_message = msg
        self._package_timer.start()
        self._set_controls_enabled(False)

    def _run_sb_verify(self) -> None:
        if self.busy or not self._linux_selected or self._recovery_needed:
            return
        try:
            result = secure_boot.run_secure_boot_action("verify")
        except (OSError, RuntimeError, ValueError) as error:
            InfoDialog("Secure Boot", str(error), parent=self, tone="red").exec()
            return
        self._package_status = result.status_file
        self._package_reboot = False
        self._linux_task_kind = "sb-verify"
        self._package_message = linux_text("Checking Secure Boot signatures…", "Comprobando firmas de Secure Boot…")
        self._package_timer.start()
        self._set_controls_enabled(False)

    def _show_secure_boot(self) -> None:
        SecureBootGuideDialog(self._linux_kit, parent=self, mastag=self._linux_revision == secure_boot.MASTAG).exec()

    def _refresh_linux_status(self) -> None:
        pending = sum(source.size for source in secure_boot.sources() if not self.store.is_cached(source))
        size = tr("Already downloaded")
        if pending:
            size = _kilobytes(pending) if pending < 100_000 else _megabytes(pending)
        self.linux_card.set_status(tr_format("{size} to download.", size=size) if pending else size)
        archive = secure_boot.MASTAG_ARCHIVE
        cached = self.store.is_cached(archive) or all(
            self.store.is_cached(s) for s in secure_boot.sources(secure_boot.MASTAG)
        )
        mastag_size = tr("Already downloaded") if cached else _megabytes(archive.size)
        self.mastag_card.set_status(mastag_size if cached else tr_format("{size} to download.", size=mastag_size))
        if self._linux_revision == secure_boot.MASTAG:
            size = mastag_size
            self.linux_plan.set("source", f"MastaG · {secure_boot.MASTAG}")
        else:
            self.linux_plan.set("source", f"Ciphay · {secure_boot.REVISION[:7]}")
        self.linux_plan.set("size", linux_text("Verified", "Verificada") if self._linux_kit else size)

    def _sync_linux(self) -> None:
        board = self._board
        self.linux_facts.set("board", board.board or "--")
        self.linux_facts.set("version", board.version or "--")
        missing = secure_boot.missing_tools()
        plan = secure_boot.package_plan(missing)
        if not missing:
            self._restart_pending = False
        tools = ", ".join(missing) if missing else linux_text("Available", "Disponibles")
        self.linux_facts.set("tools", tools)
        status = secure_boot.boot_status()
        unknown = linux_text("Unknown", "Sin datos")
        on = linux_text("Enabled", "Activado")
        off = linux_text("Disabled", "Desactivado")
        self.boot_facts.set("tpm", {
            "1": "TPM 1.x", "2": "TPM 2.0", "detected": linux_text("Detected", "Detectado"),
            "absent": linux_text("Not detected", "No detectado"),
        }.get(status.tpm, unknown))
        self.boot_facts.set("secure", unknown if status.secure_boot is None else on if status.secure_boot else off)
        self.boot_facts.set("lockdown", unknown if status.lockdown is None else on if status.lockdown else off)
        self.boot_facts.set("iommu", {
            "unknown": unknown, "no-group": linux_text("No group", "Sin grupo"),
            "identity": linux_text("Active · identity", "Activo · identity"),
        }.get(status.iommu, status.iommu))
        self.boot_facts.set("driver", linux_text("None", "Ninguno") if status.gpu_driver == "none"
                            else status.gpu_driver or unknown)
        self.install_button.setVisible(bool(missing) and plan is not None and not self._restart_pending)
        self.package_actions.setVisible(not self.install_button.isHidden())
        self.install_button.setEnabled(not self.busy)
        self.recheck_button.setEnabled(not self.busy)
        warning = ""
        if not secure_boot.supported_board(board):
            warning = linux_text("Checking requires an AMD BC-250 with P3.00.", "La comprobación requiere una AMD BC-250 con BIOS P3.00.")
        elif status.lockdown is None or status.secure_boot is None:
            warning = f"Secure Boot / {linux_text('Kernel lockdown', 'Bloqueo del kernel')} · {unknown}"
        elif status.lockdown or status.secure_boot:
            warning = linux_text(
                "Boot the regular kernel with Secure Boot off before checking the chip.",
                "Arranca con el kernel normal y Secure Boot desactivado antes de comprobar el chip.",
            )
        elif missing and plan and not self._restart_pending:
            warning = linux_text("Packages to install", "Paquetes por instalar") + " · " + ", ".join(plan.packages)
        elif missing and not self._restart_pending:
            warning = linux_text(
                "Install these tools with your distribution’s package manager.",
                "Instala estas herramientas con el gestor de paquetes de tu distribución.",
            )
        elif not secure_boot.regular_user():
            warning = linux_text("Use a regular user session.", "Usa una sesión de usuario normal.")
        if self._package_message and not warning:
            warning = self._package_message
        elif self._package_message:
            warning = self._package_message + "\n" + warning
        self.linux_warning.setProperty(
            "firmwareNote",
            "neutral" if not missing and status.lockdown is False and status.secure_boot is False else "caution",
        )
        self.linux_warning.setText(warning)
        self.linux_warning.setVisible(bool(warning))
        self.kit_path.setVisible(self._linux_kit is not None and self.check_result.isHidden())
        self.kit_path.setText(str(self._linux_kit or ""))
        self.linux_guide.setEnabled(not self.busy)
        ready = secure_boot.can_check(board, status) and not self.busy
        mastag = self._linux_revision == secure_boot.MASTAG
        if mastag:
            problem = secure_boot.mastag_preflight(status, check_service=False)
            if problem:
                self.linux_warning.setText(linux_text("Before checking the chip", "Antes de comprobar el chip") + " · " + problem)
                self.linux_warning.show()
                ready = False
        self.check_button.setEnabled(ready and not self._flash_finished)
        primary = self.check_result.isHidden() and not self._flash_finished
        if self.check_button.property("primaryAction") != primary:
            self.check_button.setObjectName("PrimaryAction" if primary else "")
            self.check_button.setProperty("primaryAction", primary)
            self.check_button.setProperty("ghostButton", not primary)
            _repolish(self.check_button)
        self.install_button.setEnabled(not self.busy and not self._recovery_needed)
        self.flash_button.setVisible(bool(self._checked and self._checked.revision == self._linux_revision
                                          and self._checked.compatible and self._checked.digest
                                          and self._checked.backup.is_file() and not self._flash_finished and not self.busy))
        self.flash_button.setEnabled(ready)
        self.restore_button.setVisible(self._recovery_needed and self._checked is not None and not self.busy)
        backup_present = bool(self._backup and self._backup.is_file())
        self.restore_button.setEnabled(not self.busy and backup_present and secure_boot.can_restore(board, status))
        if self._recovery_needed and not backup_present:
            self.linux_warning.setText(linux_text(
                "Original backup missing. Return it to its original path and check again.",
                "Falta la copia original. Devuélvela a su ruta original y vuelve a comprobar.",
            ))
            self.linux_warning.show()
        self.open_backup.setEnabled(not self.busy)
        checking = self._background.is_running("chip-check")
        label = (linux_text("Checking chip…", "Comprobando chip…") if checking else
                 linux_text("Check chip and back up", "Comprobar chip y guardar copia"))
        self.check_button.setAccessibleName(label)
        self.check_button.setText("" if checking else label)
        self.check_label.setText(label if checking else "")
        self.check_label.setVisible(checking)
        self.check_spinner.set_running(checking)
        self.linux_hint.setVisible(not self._flash_finished and self.check_result.isHidden())
        self.linux_hint.setText(linux_text(
            "Two reads, one verified backup. The chip stays unchanged.",
            "Se lee el chip dos veces y se verifica la copia. La BIOS queda intacta.",
        ))

        fix = secure_boot.iommu_fix_status(status=status)
        removing_iommu = fix.state != "not-installed"
        native_identity = secure_boot.kernel_has_builtin_iommu_identity()
        self.iommu_button.setVisible(removing_iommu or not native_identity)
        self.iommu_facts.set("fix", {
            "not-installed": linux_text("Not installed", "No instalado"),
            "installed": linux_text("Installed", "Instalado"),
            "active": linux_text("Active", "Activo"),
            "pending-reboot": linux_text("Restart needed", "Requiere reinicio"),
            "failed": linux_text("Service failed", "Error en servicio"),
        }.get(fix.state, unknown))
        if not fix.iommu_known:
            next_step = linux_text("Check GPU IOMMU status", "Comprobar el estado IOMMU de la GPU")
        elif fix.state == "not-installed" and fix.iommu_active and status.iommu == "identity" and status.gpu_driver == "amdgpu":
            next_step = linux_text("Ready · GPU in identity mode", "Listo · GPU en modo identity")
        elif fix.state == "not-installed" and fix.iommu_active:
            next_step = linux_text("Disable IOMMU and restart first", "Desactivar IOMMU y reiniciar primero")
        elif not removing_iommu and native_identity:
            next_step = linux_text("Built into the kernel", "Integrado en el kernel")
        elif fix.state == "not-installed" and mastag:
            next_step = linux_text("Optional · before enabling IOMMU", "Opcional · antes de activar IOMMU")
        elif fix.state == "not-installed":
            next_step = linux_text("Install fix before enabling BIOS IOMMU", "Instalar ajuste antes de activar en BIOS")
        elif fix.state == "pending-reboot":
            next_step = linux_text("Restart with IOMMU still off", "Reiniciar con IOMMU desactivado")
        elif fix.state == "failed":
            next_step = linux_text("Leave IOMMU off and inspect service", "Dejar IOMMU desactivado y revisar servicio")
        elif fix.iommu_active and status.iommu != "identity":
            next_step = linux_text("Check GPU group before continuing", "Revisar el grupo de la GPU antes de continuar")
        elif fix.iommu_active and status.iommu == "identity":
            next_step = linux_text("Ready · GPU in identity mode", "Listo · GPU en modo identity")
        elif mastag:
            next_step = linux_text("Leave IOMMU off unless needed", "Dejar IOMMU desactivado salvo que se necesite")
        else:
            next_step = linux_text("Enable AMD CBS › NB Configuration › IOMMU", "Activar AMD CBS › NB Configuration › IOMMU")
        self.iommu_facts.set("next", next_step)
        self.iommu_button.setText(
            linux_text("Remove IOMMU fix", "Retirar ajuste IOMMU") if removing_iommu else
            linux_text("Install IOMMU fix", "Instalar ajuste IOMMU")
        )
        iommu_primary = (
            not removing_iommu
            and status.tpm == "2"
            and not self._recovery_needed
            and not native_identity
            and not mastag
        )
        if self.iommu_button.property("primaryAction") != iommu_primary:
            self.iommu_button.setObjectName("PrimaryAction" if iommu_primary else "")
            self.iommu_button.setProperty("primaryAction", iommu_primary)
            self.iommu_button.setProperty("ghostButton", not iommu_primary)
            _repolish(self.iommu_button)
        self.iommu_button.setEnabled(
            secure_boot.supported_board(board) and secure_boot.regular_user()
            and not self.busy and not self._recovery_needed
            and fix.can_remove and (removing_iommu or not native_identity)
        )
        if not fix.iommu_known:
            self.iommu_hint.setText(linux_text(
                "Linux could not confirm the GPU group. Check again before changing the fix.",
                "Linux no pudo confirmar el grupo de la GPU. Vuelve a comprobarlo antes de cambiar el ajuste.",
            ))
        elif not removing_iommu and fix.iommu_active and status.iommu == "identity" and status.gpu_driver == "amdgpu":
            self.iommu_hint.setText(linux_text("Ready · GPU in identity mode", "Listo · GPU en modo identity"))
        elif not removing_iommu and not fix.iommu_active and native_identity:
            self.iommu_hint.setText(linux_text(
                "Linux 7.4 or newer handles GPU identity mode. Enable IOMMU only if you need it.",
                "Linux 7.4 o posterior gestiona el modo identity de la GPU. Activa IOMMU solo si lo necesitas.",
            ))
        elif not removing_iommu and fix.iommu_active:
            self.iommu_hint.setText(linux_text(
                "Disable IOMMU in the BIOS and reboot before installation.",
                "Desactiva IOMMU en la BIOS y reinicia antes de instalar el ajuste.",
            ))
        elif removing_iommu and not fix.can_remove:
            self.iommu_hint.setText(linux_text(
                "Disable IOMMU in the BIOS, reboot and verify the GPU has no IOMMU group before removal.",
                "Desactiva IOMMU en la BIOS, reinicia y comprueba que la GPU no tenga grupo IOMMU antes de retirar el ajuste.",
            ))
        elif fix.state in {"failed", "pending-reboot"}:
            self.iommu_hint.setText(linux_text(
                "Keep IOMMU disabled until the service is active.",
                "Mantén IOMMU desactivado hasta que el servicio esté activo.",
            ))
        elif mastag:
            self.iommu_hint.setText(linux_text(
                "MastaG recommends leaving IOMMU off unless needed. On older kernels, install the fix first.",
                "MastaG recomienda dejar IOMMU desactivado salvo que lo necesites. En kernels antiguos, instala primero el ajuste.",
            ))
        elif removing_iommu:
            self.iommu_hint.setText(linux_text(
                "In BIOS: AMD CBS › NB Configuration › IOMMU: Enabled, then press F10.",
                "En BIOS: AMD CBS › NB Configuration › IOMMU: Enabled y guarda con F10.",
            ))
        else:
            self.iommu_hint.setText(linux_text(
                "Required before enabling IOMMU in the BIOS so amdgpu keeps video output.",
                "Necesario antes de activar IOMMU en la BIOS para que amdgpu mantenga vídeo.",
            ))

        sb = secure_boot.secure_boot_setup_status()
        self.sb_facts.set("mode", (
            unknown if sb.setup_mode is None else
            "Setup Mode" if sb.setup_mode else "User Mode"
        ))
        self.sb_facts.set("tool", (
            linux_text("sbctl ready", "sbctl disponible") if sb.sbctl_available else
            linux_text("sbctl missing", "sbctl no instalado")
        ))
        self.sb_facts.set("boot", {
            "limine": "Limine", "systemd-boot": "systemd-boot", "grub": "GRUB", "ostree": "OSTree",
        }.get(sb.bootloader, unknown))
        distro_keys = sb.uses_distribution_keys
        self.sb_primary_button.setVisible(not distro_keys)
        if distro_keys:
            self.sb_verify_button.hide()
            self.sb_facts.set("tool", linux_text("Distribution keys", "Claves de la distribución"))
            if sb.distribution == "bazzite":
                self.sb_hint.setText(linux_text(
                    "Use Bazzite’s Secure Boot guide to enroll its key with ujust enroll-secure-boot-key. EAC requires distribution-managed keys.",
                    "Sigue la guía de Bazzite para registrar su clave con ujust enroll-secure-boot-key. EAC requiere claves gestionadas por la distribución.",
                ))
            elif sb.distribution == "steamos":
                self.sb_hint.setText(linux_text(
                    "SteamOS has no verified EAC Linux v2 setup on the BC-250.",
                    "SteamOS no tiene una configuración de EAC Linux v2 verificada en la BC-250.",
                ))
            else:
                self.sb_hint.setText(linux_text(
                    "Use the distribution’s signed boot chain. Personal sbctl keys do not meet EAC requirements.",
                    "Usa el arranque firmado de la distribución. Las claves personales de sbctl no cumplen los requisitos de EAC.",
                ))
        elif not sb.sbctl_available:
            self.sb_primary_button.setText(linux_text("Install sbctl", "Instalar sbctl"))
            self.sb_primary_button.setEnabled(
                sb.sbctl_plan is not None and not self.busy and not self._recovery_needed
            )
            self.sb_verify_button.hide()
            self.sb_hint.setText(
                linux_text(
                    "Install sbctl to create keys and sign your bootloader without using the terminal.",
                    "Instala sbctl para crear claves y firmar el arranque sin usar la terminal.",
                ) if sb.sbctl_plan is not None else linux_text(
                    "Install sbctl with your distribution’s package manager to manage Secure Boot keys.",
                    "Instala sbctl con el gestor de paquetes de tu distribución para gestionar claves.",
                )
            )
        else:
            iommu_ready_for_sb = secure_boot.iommu_ready_for_secure_boot(fix, status)
            if mastag and status.iommu == "no-group":
                iommu_ready_for_sb = status.gpu_driver == "amdgpu"
            can_enroll = status.secure_boot is False and sb.setup_mode is True and status.tpm == "2"
            self.sb_primary_button.setVisible(status.secure_boot is not True and (not mastag or can_enroll))
            self.sb_primary_button.setText(linux_text("Enroll keys & sign boot", "Crear claves y firmar arranque"))
            self.sb_primary_button.setEnabled(
                secure_boot.regular_user() and not self.busy and not self._recovery_needed and iommu_ready_for_sb
                and status.secure_boot is False and sb.setup_mode is True and (can_enroll or not mastag)
            )
            self.sb_verify_button.show()
            self.sb_verify_button.setEnabled(
                secure_boot.regular_user() and not self.busy and not self._recovery_needed
            )
            if status.secure_boot:
                self.sb_hint.setText(linux_text(
                    "Secure Boot is active on this boot.",
                    "Secure Boot está activo en este arranque.",
                ))
            elif mastag and status.tpm != "2":
                self.sb_hint.setText(linux_text(
                    "After installing MastaG, restart and verify TPM 2.0 before setting up Secure Boot.",
                    "Tras instalar MastaG, reinicia y comprueba que TPM 2.0 esté activo antes de configurar Secure Boot.",
                ))
            elif mastag and (status.secure_boot is None or sb.setup_mode is None):
                self.sb_hint.setText(linux_text(
                    "Check Secure Boot and Setup Mode in the BIOS before enrolling keys.",
                    "Comprueba Secure Boot y Setup Mode en la BIOS antes de registrar claves.",
                ))
            elif mastag and sb.setup_mode is False:
                self.sb_hint.setText(linux_text(
                    "Keys are already enrolled. Verify signatures before enabling Secure Boot in the BIOS.",
                    "Ya hay claves registradas. Comprueba las firmas antes de activar Secure Boot en la BIOS.",
                ))
            elif mastag and not iommu_ready_for_sb:
                self.sb_hint.setText(linux_text(
                    "Check the GPU driver and IOMMU status before signing. MastaG recommends leaving IOMMU off.",
                    "Comprueba el controlador de la GPU y el estado de IOMMU antes de firmar. MastaG recomienda dejar IOMMU desactivado.",
                ))
            elif not iommu_ready_for_sb:
                self.sb_hint.setText(linux_text(
                    "Install the IOMMU fix above first so the updated initramfs is included before signing.",
                    "Instala primero el ajuste IOMMU arriba antes de registrar claves y firmar el arranque.",
                ))
            elif sb.setup_mode is False:
                self.sb_hint.setText(linux_text(
                    "In BIOS › Security › Secure Boot, switch to Custom › Reset To Setup Mode before enrolling keys.",
                    "En BIOS › Security › Secure Boot, selecciona Custom › Reset To Setup Mode antes de registrar claves.",
                ))
            else:
                self.sb_hint.setText(linux_text(
                    "Enroll keys (keeping Microsoft keys) and sign boot, then enable Security › Secure Boot in the BIOS.",
                    "Registra las claves (conservando Microsoft) y firma el arranque; luego activa Security › Secure Boot en la BIOS.",
                ))

    def _check_chip(self) -> None:
        if self.busy or not self._linux_selected or not self.check_button.isEnabled():
            return
        kit = self._linux_kit
        folder = None
        if kit is None:
            chosen = QFileDialog.getExistingDirectory(self, tr("Backup folder"), str(Path.home()))
            if not chosen:
                return
            folder = Path(chosen)
        dialog = ConfirmDialog(
            linux_text("Read the BIOS chip", "Leer el chip de la BIOS"),
            linux_text(
                "Control Center will verify the files, ask for administrator access and read the chip twice. It will save a backup only if both reads match.",
                "Control Center verificará los archivos, pedirá autorización y leerá el chip dos veces. Guardará la copia solo si coinciden ambas lecturas.",
            ),
            summary=((linux_text("Destination", "Destino"), str(kit or folder)),),
            notice=linux_text("Use the regular kernel with Secure Boot off.", "Usa el kernel normal con Secure Boot desactivado."),
            confirm_text=linux_text("Check and back up", "Comprobar y guardar"), parent=self, cancel_default=True,
            eyebrow=self._linux_title,
        )
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        def work():
            if self._linux_revision == secure_boot.MASTAG:
                target = kit if kit is not None else secure_boot.prepare(folder, self.store, secure_boot.MASTAG)
                return secure_boot.check_chip(target, secure_boot.MASTAG)
            target = kit if kit is not None else secure_boot.prepare(folder, self.store)
            return secure_boot.check_chip(target)

        self.check_result.hide()
        self._backup = None
        self._checked = None
        self.flash_label.hide()
        self.show_log.hide()
        self._background.start("chip-check", work, self._chip_ready, self._chip_failed,
                               lambda: self._set_controls_enabled(True))
        self._set_controls_enabled(False)

    def _chip_ready(self, result: secure_boot.ChipResult) -> None:
        if result.revision != self._linux_revision:
            return
        self._linux_kit = result.backup.parent
        self._backup = result.backup
        self._checked = result
        self.result_title.setText(linux_text("Compatible", "Compatible") if result.compatible else
                                  linux_text("Incompatible", "Incompatible"))
        self._show_backup(result)
        self.flash_label.setText(result.detail or linux_text(
            "Copy the backup to another device before installing.",
            "Copia el respaldo a otro dispositivo antes de instalar.",
        ))
        self.flash_label.show()
        self.check_result.show()
        self._refresh_cache_status()
        self._sync_linux()
        self.scroll.ensureWidgetVisible(self.check_result)

    def _show_backup(self, result: secure_boot.ChipResult) -> None:
        self.result_facts.set("chip", result.chip)
        self.result_facts.set("backup", linux_text("Verified", "Verificada"))
        self.result_detail.setText(str(result.backup))
        self.open_backup.show()

    def _chip_failed(self, message: str) -> None:
        self.result_title.setText(linux_text("Interrupted", "Interrumpida"))
        self.result_facts.set("chip", "—")
        self.result_facts.set("backup", "—")
        self.result_detail.setText(message)
        self.open_backup.hide()
        self.check_result.show()
        self._sync_linux()
        self.scroll.ensureWidgetVisible(self.check_result)

    def _install_firmware(self) -> None:
        checked = self._checked
        if self.busy or not self._linux_selected or self.flash_button.isHidden() or not checked:
            return
        if checked.revision != self._linux_revision or not self.flash_button.isEnabled():
            return
        dialog = ConfirmDialog(
            linux_text("Install MastaG firmware", "Instalar firmware de MastaG")
            if checked.revision == secure_boot.MASTAG else linux_text("Install Ciphay firmware", "Instalar firmware de Ciphay"),
            linux_text(
                "This writes four BIOS regions. A power loss may prevent booting. Keep the board powered on until verification ends.",
                "Se escribirán cuatro regiones de la BIOS. Un corte de energía puede impedir el arranque. Mantén la placa encendida hasta que termine la verificación.",
            ),
            summary=(("Firmware", self._linux_title), ("SPI", checked.chip),
                     (linux_text("Backup", "Copia"), str(checked.backup))),
            notice=linux_text(
                "Copy the backup to another device and have a 3.3 V SPI programmer ready. Suspend BitLocker if used. Type FLASH to confirm.",
                "Copia el respaldo a otro dispositivo y ten a mano un programador SPI de 3,3 V. Suspende BitLocker si lo usas. Escribe FLASH para confirmar.",
            ),
            required_text="FLASH", cancel_default=True, tone="orange", parent=self, eyebrow=self._linux_title,
            confirm_text=linux_text("Install firmware", "Instalar firmware"),
        )
        if dialog.exec() != QDialog.DialogCode.Accepted or dialog.confirmation.text() != "FLASH":
            return
        self._start_write(restoring=False)

    def _append_log(self, text: str) -> None:
        for line in text.splitlines():
            self._log_lines.append(line)
            if self._monitor is not None and self._monitor.monitoring:
                self._monitor.append_monitor(line)

    def _show_log(self) -> None:
        title = linux_text("BIOS recovery", "Restauración de BIOS") if self._restoring else self._linux_title
        if self._console is not None:
            if self._monitor is not None and self._console.show_monitor(self._monitor, self._monitor_id):
                return
            if self._background.is_running("firmware-write") or not self._log_lines:
                self._monitor = self._console.start_monitor(title)
                if self._monitor is not None:
                    self._monitor_id = self._monitor.monitor_id
                    for line in self._log_lines:
                        self._monitor.append_monitor(line)
                    return
            elif self._console.show_text("\n".join(self._log_lines), title=title):
                return
        if self._log_lines:
            InfoDialog(title, "\n".join(self._log_lines), parent=self).exec()

    def _resume_recovery(self) -> None:
        self._select_linux()
        self._recovery_needed = True
        self._flash_finished = True
        self.check_result.show()
        self.recovery_warning.show()
        self.result_title.setText(linux_text("Pending recovery", "Recuperación pendiente"))
        self.result_facts.set("chip", "—")
        self.result_facts.set("backup", "—")
        self.result_detail.setText(linux_text("Verifying the original backup…", "Verificando la copia original…"))
        self.open_backup.hide()
        self._background.start("recovery-check", secure_boot.pending_recovery,
                               self._resume_ready, self._resume_failed, lambda: self._set_controls_enabled(True))
        self._set_controls_enabled(False)

    def _resume_ready(self, checked: secure_boot.ChipResult | None) -> None:
        if checked is None:
            self._flash_finished = self._recovery_needed = False
            self.check_result.hide()
            self.recovery_warning.hide()
            return
        self._linux_revision = checked.revision
        self.linux_card.set_selected(checked.revision == secure_boot.REVISION)
        self.mastag_card.set_selected(checked.revision == secure_boot.MASTAG)
        self._checked = checked
        self._log_lines = secure_boot.recovery_log()
        self.show_log.setVisible(bool(self._log_lines))
        self._backup = checked.backup
        self._linux_kit = checked.backup.parent
        self._show_backup(checked)
        self._refresh_cache_status()
        self._sync_linux()

    def _resume_failed(self, message: str) -> None:
        self._checked = None
        self.result_detail.setText(message)
        self.result_title.setText(linux_text("Recovery blocked", "Recuperación bloqueada"))
        self._log_lines = secure_boot.recovery_log()
        self.show_log.setVisible(bool(self._log_lines))

    def _restore_firmware(self) -> None:
        checked = self._checked
        if self.busy or not self._linux_selected or not self._recovery_needed or checked is None:
            return
        if not self.restore_button.isEnabled() or self.restore_button.isHidden():
            return
        dialog = ConfirmDialog(
            linux_text("Restore the original BIOS", "Restaurar la BIOS anterior"),
            linux_text(
                "Keep the board powered on. Control Center will save the current chip separately, then restore the four regions from your original backup and verify them.",
                "Mantén la placa encendida. Control Center guardará el estado actual del chip por separado y restaurará las cuatro regiones de tu copia original. Después verificará la BIOS.",
            ),
            summary=(("SPI", checked.chip), (linux_text("Original backup", "Copia original"), str(checked.backup))),
            notice=linux_text(
                "You may be asked to authorize reading and writing separately. Type RESTORE to confirm.",
                "El sistema puede pedir autorización para leer y para escribir por separado. Escribe RESTORE para confirmar.",
            ),
            required_text="RESTORE", cancel_default=True, tone="orange", parent=self, eyebrow=self._linux_title,
            confirm_text=linux_text("Restore backup", "Restaurar copia de seguridad"),
        )
        if dialog.exec() != QDialog.DialogCode.Accepted or dialog.confirmation.text() != "RESTORE":
            return
        self._start_write(restoring=True)

    def _start_write(self, *, restoring: bool) -> None:
        checked = self._checked
        if checked is None or self.busy or restoring != self._recovery_needed:
            return
        self._restoring = restoring
        self.result_title.setText(linux_text("Restoring", "Restaurando") if restoring else
                                  linux_text("Installing", "Instalando"))
        self._flash_step = ""
        self._log_lines.clear()
        self._monitor = None
        self._monitor_id = None
        self.show_log.show()
        self._show_log()
        self.flash_label.setText(linux_text("Checking the backup…", "Verificando la copia…"))
        self.flash_label.show()
        operation = secure_boot.restore_firmware if restoring else secure_boot.install_firmware
        self._append_log(self.flash_label.text())
        self._background.start(
            "firmware-write", lambda: operation(checked, self.flash_progressed.emit),
            self._flash_done, self._flash_error, lambda: self._set_controls_enabled(True),
        )
        self._set_controls_enabled(False)
        self.scroll.ensureWidgetVisible(self.check_result)
        self._align_card_timer.start(360)

    def _update_flash_progress(self, step: str) -> None:
        if step.startswith("log:"):
            self._append_log(step[4:])
            return
        self._flash_step = step
        if step == "snapshot":
            self.flash_label.setText(linux_text("Backing up the current chip…", "Guardando el estado actual del chip…"))
            self._append_log(self.flash_label.text())
            return
        if step == "complete":
            return
        index = secure_boot.FLASH_STEPS.index(step)
        action, _, region = step.partition("-")
        message = {
            "read": linux_text("Reading the chip twice", "Leyendo el chip dos veces"),
            "compare": linux_text("Comparing with the backup", "Comparando con la copia"),
            "write": linux_text("Writing", "Escribiendo"),
            "verify": linux_text("Verifying", "Verificando"),
            "final": linux_text("Reading back the BIOS", "Verificación final de la BIOS"),
        }[action]
        if self._restoring and action == "write":
            message = linux_text("Restoring", "Restaurando")
        self.flash_label.setText(f"{message} {region} · {index + 1}/{len(secure_boot.FLASH_STEPS)}")
        self._append_log(self.flash_label.text())

    def _flash_error(self, message: str) -> None:
        started = self._flash_step.startswith(("write-", "verify-")) or self._flash_step in {"final", "complete"}
        self._flash_done(secure_boot.FlashResult(False, started or secure_boot.recovery_path().exists(), message))

    def _flash_done(self, result: secure_boot.FlashResult) -> None:
        self._recovery_needed = not result.success and (self._restoring or result.writing_started)
        self._flash_finished = result.success or self._recovery_needed
        self.recovery_warning.setVisible(self._recovery_needed)
        if self._recovery_needed and self._backup:
            self.result_detail.setText(str(self._backup))
        if not self._recovery_needed:
            self._checked = None
        if result.success:
            if self._restoring:
                self.result_title.setText(linux_text("Restored", "Restaurada"))
            else:
                self.result_title.setText(linux_text("Installed", "Instalada"))
            message = linux_text("Power off completely, then turn the board back on.",
                                 "Apaga la placa por completo y vuelve a encenderla.")
            if self._linux_revision == secure_boot.MASTAG:
                message = linux_text(
                    "Shut down and unplug power for 10 seconds. Check GPU temperature before playing.",
                    "Apaga y desconecta la alimentación 10 segundos. Comprueba la temperatura de la GPU antes de jugar.",
                )
        elif self._recovery_needed:
            if self._restoring:
                self.result_title.setText(linux_text("Recovery incomplete", "Restauración incompleta"))
            else:
                self.result_title.setText(linux_text("Writing interrupted", "Escritura interrumpida"))
            message = linux_text("Last step", "Último paso") + " · " + self._flash_step if self._flash_step else ""
            self.guide_motion.start()
        else:
            self.result_title.setText(linux_text("Installation stopped", "Instalación detenida"))
            message = linux_text("Check the chip again before installing.", "Vuelve a comprobar el chip antes de instalar.")
        if result.snapshot:
            message += "\n" + linux_text("Before restoration", "Antes de restaurar") + " · " + str(result.snapshot)
        if result.detail:
            message = (message + "\n" + result.detail).strip()
        self.flash_label.setText(message)
        self._append_log(self.result_title.text())
        self._append_log(message)
        if self._monitor is not None and self._monitor.monitoring:
            self._monitor.finish_monitor(result.success)
        self.flash_label.setVisible(bool(message))
        self.flash_label.setTextFormat(Qt.TextFormat.PlainText)
        self.flash_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.flash_button.hide()
        self._sync_linux()
        self.scroll.ensureWidgetVisible(self.check_result)

    def _open_backup(self) -> None:
        if self._backup and self._backup.is_file():
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(self._backup.parent)))

    def _build_side_panel(self) -> SectionCard:
        """Everything done with the chosen image, top to bottom: the logo that
        can go into it, the board it is for, the drive it goes on and the
        button that puts it there."""
        card = SectionCard("Firmware (BIOS)")
        card.drop_header()
        card.body.setSpacing(0)

        self.linux_panel = self._build_linux_panel()
        card.body.addWidget(self.linux_panel)
        self.usb_workflow = QWidget()
        usb_body = QVBoxLayout(self.usb_workflow)
        usb_body.setContentsMargins(0, 0, 0, 0)
        usb_body.setSpacing(0)
        card.body.addWidget(self.usb_workflow)
        # Sections keep a compact, natural rhythm separated by clean hairlines;
        # the card sizes dynamically to its content instead of stretching huge
        # empty voids when the window is maximized.
        self.logo_panel = self._build_logo_section()
        usb_body.addWidget(self.logo_panel)
        self._section_divider(usb_body)

        board = QWidget()
        board_box = QVBoxLayout(board)
        board_box.setContentsMargins(0, 0, 0, 0)
        board_box.setSpacing(6)
        self.board_facts = _FactStrip(
            "INSTALLED BIOS", (("version", "Version"), ("date", "Date"), ("board", "Board"))
        )
        board_box.addWidget(self.board_facts)
        self.board_note = _note(tr(
            "This computer is not a BC-250. The USB can still be prepared here "
            "and used on the board."
        ))
        self.board_note.hide()
        board_box.addWidget(self.board_note)
        usb_body.addWidget(board)
        self._section_divider(usb_body)

        self.usb_panel = QWidget()
        usb_box = QVBoxLayout(self.usb_panel)
        usb_box.setContentsMargins(0, 0, 0, 0)
        usb_box.setSpacing(8)
        usb_box.addWidget(_heading("USB drive"))
        self.usb_empty = QWidget()
        empty = QHBoxLayout(self.usb_empty)
        empty.setContentsMargins(0, 6, 0, 6)
        empty.setSpacing(9)
        self.usb_spinner = BusySpinner(14)
        empty.addWidget(self.usb_spinner, 0, Qt.AlignmentFlag.AlignVCenter)
        self.usb_empty_label = QLabel(tr("Looking for USB drives…"))
        self.usb_empty_label.setProperty("fieldHint", True)
        self.usb_empty_label.setWordWrap(True)
        empty.addWidget(self.usb_empty_label, 1)
        usb_box.addWidget(self.usb_empty)
        self.usb_list = QVBoxLayout()
        self.usb_list.setContentsMargins(0, 0, 0, 0)
        self.usb_list.setSpacing(8)
        usb_box.addLayout(self.usb_list)
        usb_box.addWidget(caption(
            "Plug in a USB drive of at least 1 GB and it shows up here by itself. "
            "Everything on it will be erased."
        ))
        self.usb_cards: dict[str, UsbDriveCard] = {}
        usb_body.addWidget(self.usb_panel)
        self._section_divider(usb_body)

        self.prepare_panel = QWidget()
        prepare_box = QVBoxLayout(self.prepare_panel)
        prepare_box.setContentsMargins(0, 0, 0, 0)
        prepare_box.setSpacing(10)
        self.plan_facts = _FactList(
            "Preparation",
            (("firmware", "Firmware"), ("drive", "USB drive"), ("download", "Download")),
        )
        prepare_box.addWidget(self.plan_facts)
        self.udisks_note = _note(
            tr(
                "Preparing a USB needs UDisks2, the service desktop disk tools "
                "use, and busctl. They did not answer on this system."
            ),
            "danger",
        )
        self.udisks_note.hide()
        prepare_box.addWidget(self.udisks_note)

        self.steps_host = QWidget()
        steps = QVBoxLayout(self.steps_host)
        steps.setContentsMargins(0, 2, 0, 2)
        steps.setSpacing(1)
        self.step_rows = {key: StepRow(key) for key in STEPS}
        for row in self.step_rows.values():
            steps.addWidget(row)
        steps.addSpacing(6)
        self.progress = QProgressBar()
        self.progress.setProperty("firmwareProgress", True)
        self.progress.setRange(0, 1000)
        self.progress.setTextVisible(False)
        self.progress.setFixedHeight(6)
        steps.addWidget(self.progress)
        self.steps_host.hide()
        prepare_box.addWidget(self.steps_host)

        self.result = QFrame()
        self.result.setProperty("firmwareResult", "neutral")
        result = QVBoxLayout(self.result)
        result.setContentsMargins(12, 10, 12, 10)
        self.result_text = QLabel()
        self.result_text.setWordWrap(True)
        self.result_text.setProperty("i18nLiteral", True)
        result.addWidget(self.result_text)
        self.result.hide()
        prepare_box.addWidget(self.result)

        actions = QHBoxLayout()
        actions.setSpacing(8)
        self.cancel_button = QPushButton(tr("Cancel"))
        self.cancel_button.setProperty("ghostButton", True)
        self.cancel_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.cancel_button.clicked.connect(self._cancel)
        self.cancel_button.hide()
        actions.addWidget(self.cancel_button, 0)
        self.prepare_button = QPushButton(tr("Prepare USB"))
        self.prepare_button.setObjectName("PrimaryAction")
        self.prepare_button.setProperty("primaryAction", True)
        self.prepare_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.prepare_button.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.prepare_button.clicked.connect(self._prepare)
        actions.addWidget(self.prepare_button, 1)
        prepare_box.addLayout(actions)
        usb_body.addWidget(self.prepare_panel)
        return card

    @staticmethod
    def _section_divider(box: QVBoxLayout) -> None:
        """Compact, fixed rhythm between two sections of the side panel."""
        box.addSpacing(SECTION_GAP)
        box.addWidget(_hairline())
        box.addSpacing(SECTION_GAP)

    def _build_safety_panel(self) -> SectionCard:
        """What to know before flashing, first in the column it applies to."""
        card = SectionCard("Before you start")
        card.drop_header()
        card.body.setSpacing(8)
        card.body.addWidget(_heading("Before you start"))
        # The one thing that makes a finished flash look like a dead board,
        # in a box of its own so it is read before the rest.
        callout = QFrame()
        callout.setProperty("firmwareCallout", "caution")
        callout_box = QVBoxLayout(callout)
        callout_box.setContentsMargins(12, 9, 12, 10)
        self.after_flash_note = _note(tr(AFTER_FLASH_WARNING))
        callout_box.addWidget(self.after_flash_note)
        card.body.addWidget(callout)
        self.safety_notes: list[_Highlight] = []
        for text in (
            "Keep the power steady. A power cut during the flash is the one thing "
            "that can leave the board unable to start.",
            "If something goes wrong, the same USB puts your previous BIOS back: "
            "type restore.",
            "A board that no longer starts at all can still be recovered with an "
            "SPI programmer such as a CH347.",
        ):
            note = _Highlight()
            note.text.setProperty("firmwareHighlight", "muted")
            note.text.setProperty("i18nLiteral", False)
            note.text.setText(tr(text))
            self.safety_notes.append(note)
            card.body.addWidget(note)
        recovery = QPushButton(tr("BIOS recovery guide"))
        recovery.setProperty("linkButton", True)
        recovery.setProperty("flushLeft", True)
        recovery.setIcon(icon("external_gray"))
        recovery.setCursor(Qt.CursorShape.PointingHandCursor)
        recovery.clicked.connect(lambda: open_external_url(RECOVERY_GUIDE))
        card.body.addWidget(recovery, 0, Qt.AlignmentFlag.AlignLeft)
        return card

    def _build_logo_section(self) -> QWidget:
        """The custom boot logo: the picture as the board will show it and
        what it is, side by side, with what to know underneath."""
        section = _LogoSection()
        box = QVBoxLayout(section)
        box.setContentsMargins(0, 0, 0, 0)
        box.setSpacing(8)
        box.addWidget(_heading("Custom boot logo"))
        box.addWidget(caption(
            "Put your own picture on the screen the board shows while it starts. It "
            "goes into the chosen firmware when the USB is prepared, and nothing "
            "else in that firmware changes."
        ))

        self.logo_picture = QWidget()
        picture = QHBoxLayout(self.logo_picture)
        picture.setContentsMargins(0, 6, 0, 0)
        picture.setSpacing(_LogoSection.GAP)
        self.logo_preview = _LogoPreview()
        section.preview = self.logo_preview
        self.logo_preview.setToolTip(tr(
            "Black is the board's own screen. The picture is drawn at 672 × 378 "
            "pixels, in the middle."
        ))
        picture.addWidget(self.logo_preview, 0, Qt.AlignmentFlag.AlignTop)
        beside = QVBoxLayout()
        beside.setContentsMargins(0, 0, 0, 0)
        beside.setSpacing(10)
        self.logo_facts = _FactList(
            "Picture",
            (
                ("file", "File name"),
                ("source", "Original size"),
                ("stored", "In the firmware"),
            ),
        )
        beside.addWidget(self.logo_facts)
        beside.addStretch(1)
        picture.addLayout(beside, 1)
        box.addWidget(self.logo_picture)

        # What changes the picture sits with the facts it changes.
        scale = QHBoxLayout()
        scale.setSpacing(12)
        scale_label = QLabel(tr("Size"))
        scale_label.setProperty("fieldLabel", True)
        scale.addWidget(scale_label, 0)
        self.logo_scale = QSlider(Qt.Orientation.Horizontal)
        self.logo_scale.setProperty("logoScale", True)
        self.logo_scale.setRange(*SIZE_RANGE)
        self.logo_scale.setSingleStep(5)
        self.logo_scale.setPageStep(10)
        self.logo_scale.setValue(SIZE_RANGE[1])
        self.logo_scale.valueChanged.connect(self._logo_scale_moved)
        scale.addWidget(self.logo_scale, 1)
        self.logo_scale_value = QLabel(f"{SIZE_RANGE[1]} %")
        self.logo_scale_value.setProperty("fieldHint", True)
        self.logo_scale_value.setProperty("i18nLiteral", True)
        self.logo_scale_value.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.logo_scale_value.setMinimumWidth(44)
        scale.addWidget(self.logo_scale_value, 0)
        beside.addLayout(scale)
        actions = QHBoxLayout()
        actions.setSpacing(8)
        self.logo_choose = QPushButton(tr("Choose picture…"))
        self.logo_choose.setProperty("ghostButton", True)
        self.logo_choose.setIcon(icon("fw_logo"))
        self.logo_choose.setCursor(Qt.CursorShape.PointingHandCursor)
        self.logo_choose.clicked.connect(self._choose_logo)
        actions.addWidget(self.logo_choose, 0)
        self.logo_remove = QPushButton(tr("Remove"))
        self.logo_remove.setProperty("ghostButton", True)
        self.logo_remove.setCursor(Qt.CursorShape.PointingHandCursor)
        self.logo_remove.clicked.connect(self._remove_logo)
        actions.addWidget(self.logo_remove, 0)
        actions.addStretch(1)
        beside.addLayout(actions)

        # Under both: what went wrong with a picture, and what to know first.
        self.logo_controls = QWidget()
        controls = QVBoxLayout(self.logo_controls)
        controls.setContentsMargins(0, 4, 0, 0)
        controls.setSpacing(10)
        self.logo_note = _note()
        self.logo_note.hide()
        controls.addWidget(self.logo_note)
        controls.addWidget(caption(
            "Before the USB is written, the new firmware is read back and compared "
            "with the published one: only the logo may differ. Custom logos have been "
            "tested on real boards with P2.00, P3.00, P5.00 and MeiMeiDXE v3. As with "
            "any BIOS change, an SPI programmer at hand is the way back."
        ))
        box.addWidget(self.logo_controls)

        self._logo_settle = QTimer(self)
        self._logo_settle.setSingleShot(True)
        self._logo_settle.setInterval(LOGO_SETTLE_MS)
        self._logo_settle.timeout.connect(self._render_logo)
        return section

    # ------------------------------------------------------------- layout

    def resizeEvent(self, event) -> None:  # noqa: N802 - Qt API name
        super().resizeEvent(event)
        self._reflow(event.size().width())
        if isinstance(self.logo_panel, _LogoSection):
            self.logo_panel.update_preview_bounds()

    def _reflow(self, width: int) -> None:
        stacked = width < STACK_WIDTH
        if stacked == self._stacked:
            return
        self._stacked = stacked
        for panel in (self.firmware_panel, self.safety_panel, self.side_panel):
            self.workspace.removeWidget(panel)
        # The right column, top to bottom: what to know first, when shown,
        # then the table of what is done with the choice.
        column = [self.safety_panel, self.side_panel] if SAFETY_PANEL_SHOWN else [self.side_panel]
        for row in range(3):
            self.workspace.setRowStretch(row, 0)
        if stacked:
            # In reading order: what goes on the USB, then the rest.
            for row, panel in enumerate([self.firmware_panel, *column]):
                self.workspace.addWidget(panel, row, 0)
            self.workspace.setColumnStretch(0, 1)
            self.workspace.setColumnStretch(1, 0)
            self.content_layout.setContentsMargins(16, 12, 16, PAGE_BOTTOM)
            self.content_layout.setStretch(0, 0)
            self.content_layout.setStretch(1, 1)
            self.firmware_list.setMaximumHeight(STACKED_LIST_HEIGHT)
        else:
            # The list runs the full height of the page on the left; the right
            # card aligns to the top and sizes dynamically to its content
            # (logo preview, drives, progress steps) without stretching empty
            # white gaps across a tall screen.
            self.workspace.addWidget(self.firmware_panel, 0, 0, len(column), 1)
            for row, panel in enumerate(column):
                self.workspace.addWidget(panel, row, 1, Qt.AlignmentFlag.AlignTop)
            self.workspace.setRowStretch(len(column) - 1, 1)
            self.workspace.setColumnStretch(0, CONTROLS_STRETCH)
            self.workspace.setColumnStretch(1, SIDE_STRETCH)
            self.content_layout.setContentsMargins(16, 12, 16, FOOT_CLEARANCE)
            self.content_layout.setStretch(0, 1)
            self.content_layout.setStretch(1, 0)
            self.firmware_list.setMaximumHeight(16777215)

    # ------------------------------------------------------------ activity

    def set_updates_active(self, active: bool) -> None:
        """Watch for USB drives only while the page is on screen."""
        if active:
            self.watcher.start()
            self._refresh_board()
            self._refresh_cache_status()
            if self._udisks_ready is None:
                self._background.start("udisks-available", udisks.available, self._udisks_answer)
        elif not self.busy:
            self.watcher.stop()

    @property
    def busy(self) -> bool:
        # From the moment a preparation is set up until it has finished, not
        # only while its thread runs: the controls are disabled right before
        # the thread starts, and they must stay disabled.
        return bool(self._package_status) or self._job is not None or any(
            self._background.is_running(key) for key in ("secure-boot-kit", "chip-check", "firmware-write", "recovery-check")
        )

    def close_blocker(self) -> str:
        """Why the window must not close now, or ""."""
        if self._background.is_running("firmware-write"):
            return linux_text("Wait until BIOS verification finishes before closing.",
                              "Espera a que termine la verificación de la BIOS antes de cerrar.")
        if self._job is not None and self._job.isRunning() and not self._job.can_cancel:
            return (
                "A USB drive is being written. Closing now would leave it unusable. "
                "Wait until it is ready; it takes about a minute."
            )
        return ""

    def stop_for_close(self) -> None:
        """Cancel a preparation that has not touched the drive yet."""
        if self._job is not None and self._job.isRunning():
            self._job.cancel()
            self._job.wait(5000)

    def _udisks_answer(self, ready: object) -> None:
        self._udisks_ready = bool(ready)
        self._sync_selection()

    def _refresh_board(self) -> None:
        self._board = read_board_firmware()
        self._sync_board()

    def _sync_board(self) -> None:
        board = self._board
        self.board_facts.set("version", board.version or "--")
        self.board_facts.set("date", board.date or "--")
        self.board_facts.set("board", board.board or "--")
        self.board_facts.facts["board"].value.setToolTip(board.vendor)
        # Only once DMI has been read: before that nothing is known either way.
        self.board_note.setVisible(bool(board.board or board.version) and not board.is_bc250)
        if self._linux_selected:
            self._sync_linux()

    def _refresh_cache_status(self) -> None:
        self._refresh_linux_status()
        for firmware_card in self.firmware_cards.values():
            family = firmware_card.family
            image = family.image(firmware_card.image_key)
            firmware_card.set_status(*self._cache_status(family, image))

    def _missing_bytes(self, family: FirmwareFamily, image: FirmwareImage) -> int:
        pending: dict[str, int] = {}
        for source in sources_for(family, image):
            if not self.store.is_cached(source):
                archive = archives_of(source)
                pending[archive.sha256] = archive.size
        return sum(pending.values())

    def _cache_status(self, family: FirmwareFamily, image: FirmwareImage) -> tuple[str, str]:
        """What the card says about its files, and in which tone."""
        if not self.store.can_unpack(image.rom):
            return tr("Needs 7-Zip or bsdtar to unpack."), "caution"
        missing = self._missing_bytes(family, image)
        if not missing:
            return tr("Already downloaded"), ""
        return tr_format("{size} to download.", size=_megabytes(missing)), ""

    # ----------------------------------------------------------- selection

    def selected_family(self) -> FirmwareFamily:
        return FAMILIES_BY_KEY[self._family_key]

    def selected_image(self) -> FirmwareImage:
        return self.selected_family().image(self.firmware_cards[self._family_key].image_key)

    def selected_drive(self) -> UsbDrive | None:
        for drive in self.watcher.drives:
            if drive.name == self._drive_name and drive.eligible:
                return drive
        return None

    def _select_family(self, key: str) -> None:
        if self.busy or self._recovery_needed or key not in self.firmware_cards:
            return
        self._linux_selected = False
        self.guide_motion.stop()
        self.guide_icon.move(8, 8)
        self.linux_card.set_selected(False)
        self.mastag_card.set_selected(False)
        self._family_key = key
        for family_key, firmware_card in self.firmware_cards.items():
            firmware_card.set_selected(family_key == key)
        self._sync_selection()

    def _select_drive(self, name: str) -> None:
        if self.busy:
            return
        self._drive_name = name
        for drive_name, drive_card in self.usb_cards.items():
            drive_card.set_selected(drive_name == name)
        self._sync_selection()

    def _show_drives(self, drives: object) -> None:
        drives = tuple(drives or ())
        wanted = {drive.name: drive for drive in drives}
        for name in list(self.usb_cards):
            drive_card = self.usb_cards[name]
            if name not in wanted or wanted[name] != drive_card.drive:
                self.usb_list.removeWidget(drive_card)
                drive_card.deleteLater()
                del self.usb_cards[name]
        for index, drive in enumerate(drives):
            if drive.name in self.usb_cards:
                continue
            drive_card = UsbDriveCard(drive)
            drive_card.activated.connect(lambda name=drive.name: self._select_drive(name))
            self.usb_cards[drive.name] = drive_card
            self.usb_list.insertWidget(index, drive_card)
        eligible = [drive for drive in drives if drive.eligible]
        if self._drive_name not in {drive.name for drive in eligible}:
            # The chosen stick left, or none was chosen: one eligible stick is
            # an obvious choice; two or more are the user's to make.
            self._drive_name = eligible[0].name if len(eligible) == 1 else ""
        for name, drive_card in self.usb_cards.items():
            drive_card.set_selected(name == self._drive_name)
        self.usb_empty.setVisible(not drives)
        self.usb_spinner.set_running(not drives)
        self.usb_empty_label.setText(tr(
            "Waiting for a USB drive…" if self.watcher.known else "Looking for USB drives…"
        ))
        self._sync_selection()

    def _image_title(self, family: FirmwareFamily, image: FirmwareImage) -> str:
        return f"{family.title} — {tr(image.label)}" if family.has_variants else family.title

    def _plan_title(self, family: FirmwareFamily, image: FirmwareImage) -> str:
        if self._logo_for_plan() is not None:
            return tr_format("{firmware}, with your boot logo", firmware=family.title)
        return self._image_title(family, image)

    def _sync_selection(self) -> None:
        self.catalog_caption.setText(linux_text(
            "Control Center verifies each file against the SHA-256 of the selected revision.",
            "Control Center comprueba el SHA-256 de cada archivo de la revisión seleccionada.",
        ))
        self.linux_panel.setVisible(self._linux_selected)
        self.usb_workflow.setVisible(not self._linux_selected)
        self._refresh_linux_status()
        if self._linux_selected:
            self._sync_linux()
            self.prepare_button.setEnabled(False)
            return
        family, image = self.selected_family(), self.selected_image()
        drive = self.selected_drive()
        self.firmware_cards[family.key].set_status(*self._cache_status(family, image))
        self.plan_facts.set("firmware", self._plan_title(family, image))
        self.plan_facts.set(
            "drive",
            f"{drive.display_name} · {format_size(drive.size)}" if drive is not None
            else tr("Choose a USB drive"),
        )
        missing = self._missing_bytes(family, image)
        self.plan_facts.set(
            "download", _megabytes(missing) if missing else tr("Already downloaded")
        )
        self.udisks_note.setVisible(self._udisks_ready is False)
        ready = (
            drive is not None
            and self._udisks_ready is not False
            and self.store.can_unpack(image.rom)
            and not self.busy
        )
        self.prepare_button.setEnabled(ready)
        self._sync_logo()

    # ----------------------------------------------------------- boot logo

    def _logo_unavailable(self, family: FirmwareFamily) -> str:
        """Why no logo can go into ``family`` now, or ""."""
        if self._logo_codec is None:
            self._logo_codec = lzma1.available()
        if self._logo_codec:
            return LOGO_CODEC_MISSING
        if not family.logo_replaceable:
            return LOGO_NOT_THIS_FIRMWARE
        return ""

    def _logo_for_plan(self) -> bytes | None:
        """The JPEG the next USB gets as its logo, or None for the published image."""
        if self._logo_jpeg and not self._logo_unavailable(self.selected_family()):
            return self._logo_jpeg
        return None

    def _choose_logo(self) -> None:
        if self.busy or self._background.is_running("boot-logo"):
            return
        path, _pattern = QFileDialog.getOpenFileName(
            self,
            tr("Choose a boot logo"),
            str(Path.home()),
            f"{tr('Pictures')} ({readable_patterns()})",
        )
        if not path:
            return
        self._logo_error, self._logo_error_file = "", Path(path).name
        self._background.start(
            "boot-logo",
            lambda: load_picture(path),
            self._logo_loaded,
            self._logo_failed,
            self._sync_logo,
        )
        self._sync_logo()

    def _logo_loaded(self, picture: object) -> None:
        if not isinstance(picture, Picture):
            self._logo_failed("The file is not a picture this system can read.")
            return
        self._logo_picture = picture
        self._render_logo()

    def _logo_failed(self, message: str) -> None:
        self._logo_error = message or "The file is not a picture this system can read."
        self._sync_logo()

    def _logo_scale_moved(self, value: int) -> None:
        self.logo_scale_value.setText(f"{value} %")
        if self._logo_picture is not None:
            self._logo_settle.start()

    def _render_logo(self) -> None:
        picture = self._logo_picture
        if picture is None:
            return
        try:
            jpeg = encode_logo(render_logo(picture, self.logo_scale.value()))
        except LogoImageError as error:
            self._logo_jpeg, self._logo_shown, self._logo_error = b"", None, str(error)
            self._logo_error_file = picture.name
        else:
            self._logo_jpeg, self._logo_error = jpeg, ""
            self._logo_shown = QImage.fromData(jpeg, "JPEG")
        self._sync_selection()

    def _remove_logo(self) -> None:
        if self.busy:
            return
        self._logo_settle.stop()
        self._logo_picture, self._logo_jpeg, self._logo_shown, self._logo_error = None, b"", None, ""
        self._logo_error_file = ""
        self.logo_scale.setValue(SIZE_RANGE[1])
        self._sync_selection()

    def _sync_logo(self) -> None:
        family = self.selected_family()
        picture = self._logo_picture
        unavailable = self._logo_unavailable(family)
        self.logo_facts.set("file", picture.name if picture is not None else "--")
        self.logo_facts.set(
            "source", f"{picture.width} × {picture.height} px" if picture is not None else "--"
        )
        self.logo_facts.set(
            "stored",
            f"{LOGO_WIDTH} × {LOGO_HEIGHT} px · JPEG · {_kilobytes(len(self._logo_jpeg))}"
            if self._logo_jpeg else "--",
        )
        if self._logo_error:
            message, tone = tr(self._logo_error), "danger"
            if self._logo_error_file:
                message = f"{self._logo_error_file} — {message}"
        elif unavailable and (picture is not None or unavailable == LOGO_CODEC_MISSING):
            message, tone = tr(unavailable), "caution"
        else:
            message, tone = "", "caution"
        self.logo_note.setText(message)
        self.logo_note.setProperty("firmwareNote", tone)
        _repolish(self.logo_note)
        self.logo_note.setVisible(bool(message))
        self.logo_preview.set_logo(self._logo_shown, tr("Your picture shows here"))
        loading = self._background.is_running("boot-logo")
        self.logo_choose.setEnabled(not self.busy and not loading and self._logo_codec == "")
        self.logo_remove.setEnabled(not self.busy and not loading and picture is not None)
        self.logo_scale.setEnabled(not self.busy and not loading and picture is not None)

    # ------------------------------------------------------------- prepare

    def _prepare(self) -> None:
        drive = self.selected_drive()
        if self._linux_selected or drive is None or self.busy:
            return
        family, image = self.selected_family(), self.selected_image()
        missing = self._missing_bytes(family, image)
        if self._logo_settle.isActive():
            # The slider moved a moment ago: the USB gets the size it shows.
            self._logo_settle.stop()
            self._render_logo()
        logo = self._logo_for_plan()
        summary = [
            ("USB drive", f"{drive.display_name} · {format_size(drive.size)}"),
            ("Device", drive.path),
            ("Contains", ", ".join(drive.volume_labels) or tr("No volumes")),
            ("Firmware", self._plan_title(family, image)),
            (
                "Download",
                tr_format("{size}, checked by SHA-256", size=_megabytes(missing))
                if missing
                else tr("Already downloaded"),
            ),
        ]
        if logo is not None and self._logo_picture is not None:
            summary.append(("Boot logo", self._logo_picture.name))
        dialog = ConfirmDialog(
            "Erase this USB drive?",
            "Everything on it will be erased and replaced by the BIOS update kit. "
            "This cannot be undone.",
            summary=tuple(summary),
            notice=AFTER_FLASH_WARNING,
            confirm_text="Erase and prepare",
            eyebrow="ERASE USB DRIVE",
            tone="red",
            parent=self,
        )
        if dialog.exec() != dialog.DialogCode.Accepted:
            return
        stamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        plan = plan_kit(family, image, prepared=f"{stamp}, BC250 Control Center", logo=logo)
        self._run_steps = steps_for(plan)
        preparation = UsbPreparation(self.store, udisks.UDisksClient())
        self._job = UsbPreparationJob(preparation, plan, drive, self)
        self._job.progressed.connect(self._on_progress)
        self._job.succeeded.connect(self._on_success)
        self._job.failed.connect(self._on_failure)
        self._job.stopped.connect(self._on_stopped)
        self._job.finished.connect(self._on_finished)
        for key, row in self.step_rows.items():
            row.set_state("pending")
            row.setVisible(key in self._run_steps)
        self.progress.setValue(0)
        self.steps_host.show()
        self.result.hide()
        self.cancel_button.setEnabled(True)
        self.cancel_button.show()
        self._set_controls_enabled(False)
        self._job.start()

    def _set_controls_enabled(self, enabled: bool) -> None:
        self.linux_card.setEnabled(enabled)
        self.mastag_card.setEnabled(enabled)
        for firmware_card in self.firmware_cards.values():
            firmware_card.setEnabled(enabled)
        for drive_card in self.usb_cards.values():
            drive_card.setEnabled(enabled and drive_card.drive.eligible)
        self._sync_selection()

    def _cancel(self) -> None:
        if self._job is not None and self._job.can_cancel:
            self._job.cancel()
            self.cancel_button.setEnabled(False)

    def _on_progress(self, step: str, fraction: float, detail: str) -> None:
        steps = self._run_steps
        if step not in steps:
            return
        index = steps.index(step)
        for position, key in enumerate(steps):
            row = self.step_rows[key]
            if position < index and row.state != "done":
                row.set_state("done")
        self.step_rows[step].set_state("done" if fraction >= 1.0 else "active", detail)
        done = sum(STEP_WEIGHTS[key] for key in steps[:index])
        total = sum(STEP_WEIGHTS[key] for key in steps)
        overall = (done + STEP_WEIGHTS[step] * max(0.0, min(1.0, fraction))) / total
        self.progress.setValue(int(overall * 1000))
        # Once the drive is being changed there is no clean way back.
        if self._job is not None and not self._job.can_cancel:
            self.cancel_button.setEnabled(False)

    def _show_result(self, tone: str, text: str) -> None:
        self.result.setProperty("firmwareResult", tone)
        _repolish(self.result)
        self.result_text.setText(text)
        self.result.show()

    def _on_success(self, report: object) -> None:
        for key, row in self.step_rows.items():
            if key in self._run_steps:
                row.set_state("done")
        self.progress.setValue(1000)
        lines = [tr(
            "The USB is ready and unmounted. Switch the BC-250 off, unplug "
            "its drives, start it from this USB and type flash."
        )]
        lines.append(tr(AFTER_FLASH_WARNING))
        self._show_result("success", "\n".join(lines))
        self._refresh_cache_status()
        # The dashboard names the installed BIOS. DMI reports the same
        # "P3.00" for three images; which one this USB carried, and the
        # version the board reported before it, is what tells them apart.
        family = self.selected_family()
        try:
            record_prepared_kit(family.key, family.version, self._board.version)
        except OSError:
            logger.debug("Could not note the prepared firmware kit", exc_info=True)

    def _on_failure(self, step: str, message: str) -> None:
        if step in self.step_rows:
            self.step_rows[step].set_state("failed")
        diagnosis = diagnose_error(message, context="firmware usb")
        record_diagnosis(diagnosis, source="window", title="Firmware (BIOS)", detail=message)
        lines = [tr(diagnosis.summary)]
        if step in {"erase", "format", "copy", "verify"}:
            lines.append(tr(
                "The USB was erased but is not a working kit. Prepare it again, or "
                "format it to use it for something else."
            ))
        lines.append(tr(diagnosis.action))
        lines.append(f"{tr('Technical detail')}: {message}  [{diagnosis.code}]")
        self._show_result("danger", "\n".join(lines))
        self._refresh_cache_status()

    def _on_stopped(self) -> None:
        for row in self.step_rows.values():
            if row.state == "active":
                row.set_state("pending")
        self._show_result("neutral", tr("Cancelled. The USB drive was not touched."))
        self._refresh_cache_status()

    def _on_finished(self) -> None:
        self.cancel_button.hide()
        self._job = None
        self._set_controls_enabled(True)
        # The stick was just rewritten: read the drives again.
        self.watcher.refresh()
        if not self.isVisible():
            self.watcher.stop()

    # -------------------------------------------------------- translation

    def _refresh_palette(self) -> None:
        self.open_backup.apply_appearance()
        self.show_log.apply_appearance()

    def retranslate_dynamic_copy(self) -> None:
        self.linux_card.retranslate()
        self.mastag_card.retranslate()
        guide = tr("Installation and recovery guide")
        self.linux_guide.setToolTip(guide)
        self.linux_guide.setAccessibleName(guide)
        refresh = tr("Check again")
        self.recheck_button.setToolTip(refresh)
        self.recheck_button.setAccessibleName(refresh)
        for action, label in (
            (self.show_log, "View log"),
            (self.open_backup, "Open backup folder"),
        ):
            action.source_text = label
            action.retranslate()
            action.setAccessibleName(action.toolTip())
            action.apply_appearance()
        for firmware_card in self.firmware_cards.values():
            firmware_card.retranslate()
        for drive_card in self.usb_cards.values():
            drive_card.retranslate()
        for row in self.step_rows.values():
            row.retranslate()
        self._sync_board()
        self._sync_linux()
        self._refresh_cache_status()
        self._sync_selection()


def confirm_close_while_writing(parent: QWidget, message: str) -> None:
    """Tell the user why the window stays open."""
    InfoDialog(tr("Firmware (BIOS)"), tr(message), parent=parent, eyebrow="").exec()
