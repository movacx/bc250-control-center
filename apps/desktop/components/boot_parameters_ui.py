"""Rectangular UI components for the Kernel Boot Parameters tab and dialogs."""

from __future__ import annotations

import re
from collections.abc import Mapping

from bc250cc.application.system.kernel_option_rows import valid_mastag_value

from PyQt6.QtCore import QPoint, Qt, QTimer, pyqtSignal
from PyQt6.QtWidgets import (
    QAbstractScrollArea,
    QDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from ..i18n import localize_widget_tree, tr
from ..theme import ACTIVE_MODE, COLORS, application_stylesheet
from .buttons import WrappingButton as QPushButton
from .dialogs import center_dialog, enable_adaptive_dialog
from .widgets import apply_shadow, tighten_dialog

_PATTERNS = {
    "wgp-mask": re.compile(r"^0x[01]?[0-9a-f](?:,0x[01]?[0-9a-f]){3}$", re.IGNORECASE),
    "hdr10plus": re.compile(r"^8b8490[0-9a-f]{48}$", re.IGNORECASE),
}


def _lbl(text: str, prop: str = "", *, literal: bool = False, wrap: bool = True) -> QLabel:
    widget = QLabel(text if literal else tr(text))
    if literal:
        widget.setProperty("i18nLiteral", True)
    if prop:
        widget.setProperty(prop, True)
    widget.setWordWrap(wrap)
    widget.setMinimumWidth(0)
    return widget


class MastagBootParametersCard(QFrame):
    """Flat, unboxed rectangular table for valued MastaG kernel boot parameters."""

    action_requested = pyqtSignal(object)

    SPECS = (
        ("wgp-mask", "Selective CU mask", "amdgpu.bc250_cc_wgp_mask"),
        ("hdr10plus", "HDR10+ fixed payload (experimental)", "amdgpu.bc250_hdr10plus_vsif"),
    )
    TOOLTIPS = {
        "wgp-mask": (
            "Sets a custom hexadecimal WGP mask per shader engine in the MastaG kernel "
            "to isolate faulty compute unit pairs at boot."
        ),
        "hdr10plus": (
            "Experimental: sends a fixed 27-byte HDR10+ vendor-specific infoframe "
            "payload over HDMI at boot."
        ),
    }

    def __init__(self) -> None:
        super().__init__()
        self.setProperty("bootFlatSection", True)
        self.setProperty("upscalingGames", True)

        body = QVBoxLayout(self)
        body.setContentsMargins(0, 2, 0, 4)
        body.setSpacing(6)

        self.table = QFrame()
        self.table.setProperty("gameTable", True)
        self.grid = QGridLayout(self.table)
        self.grid.setContentsMargins(0, 0, 0, 0)
        self.grid.setHorizontalSpacing(16)
        self.grid.setVerticalSpacing(0)
        self.grid.setColumnStretch(0, 5)
        self.grid.setColumnStretch(1, 4)
        self.grid.setColumnStretch(2, 3)
        self.grid.setColumnStretch(3, 0)

        head_band = QFrame()
        head_band.setProperty("gameTableHead", True)
        self.grid.addWidget(head_band, 0, 0, 1, 4)
        for col, text in enumerate(("Parameter", "Kernel argument", "Current value")):
            head = QLabel(tr(text))
            head.source_text = text  # type: ignore[attr-defined]
            head.setProperty("gameColumn", True)
            head.setContentsMargins(14 if col == 0 else 0, 0, 0, 0)
            self.grid.addWidget(head, 0, col)

        self.buttons: dict[str, QPushButton] = {}
        self._row_widgets: dict[str, tuple[QWidget, QLabel, QLabel, QWidget, QFrame | None]] = {}

        line = 1
        for idx, (key, title, arg_name) in enumerate(self.SPECS):
            rule: QFrame | None = None
            if idx > 0:
                rule = QFrame()
                rule.setProperty("instrumentHairline", True)
                rule.setFixedHeight(1)
                self.grid.addWidget(rule, line, 0, 1, 4)
                line += 1

            name_host = QWidget()
            name_layout = QVBoxLayout(name_host)
            name_layout.setContentsMargins(14, 9, 0, 9)
            name_layout.setSpacing(2)
            name_layout.addWidget(_lbl(title, "gameName", wrap=False))

            arg_lbl = _lbl(arg_name, "engineVersion", literal=True, wrap=False)
            val_lbl = _lbl("Default", "gameState", wrap=False)

            tip_source = self.TOOLTIPS.get(key, "")
            act_host = QWidget()
            if tip_source:
                act_host.setToolTip(tr(tip_source))
                act_host.setProperty("i18nSourceToolTip", tip_source)
            act_row = QHBoxLayout(act_host)
            act_row.setContentsMargins(0, 6, 14, 6)
            act_row.addStretch(1)
            btn = QPushButton(tr("Configure"))
            btn.setProperty("compactAction", True)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            if tip_source:
                btn.setToolTip(tr(tip_source))
                btn.setProperty("i18nSourceToolTip", tip_source)
            btn.clicked.connect(
                lambda _checked=False, k=key: self.action_requested.emit(
                    {"action": f"mastag_value_{k}", "governor": ""}
                )
            )
            act_row.addWidget(btn)

            self.grid.addWidget(name_host, line, 0)
            self.grid.addWidget(arg_lbl, line, 1)
            self.grid.addWidget(val_lbl, line, 2)
            self.grid.addWidget(act_host, line, 3)

            self.buttons[key] = btn
            self._row_widgets[key] = (name_host, arg_lbl, val_lbl, act_host, rule)
            line += 1

        body.addWidget(self.table)

    def tooltip_for(self, key: str, *, external: bool = False) -> str:
        source = self.TOOLTIPS.get(key, "")
        text = tr(source) if source else ""
        if external:
            note = tr("Set outside Control Center")
            return f"{text}\n({note})" if text else note
        return text

    def sync_rows(self, values: Mapping[str, object]) -> None:
        first_visible = True
        for key, _title, arg_name in self.SPECS:
            btn = self.buttons[key]
            visible = not btn.isHidden()
            name_host, arg_lbl, val_lbl, act_host, rule = self._row_widgets[key]
            for widget in (name_host, arg_lbl, val_lbl, act_host):
                widget.setVisible(visible)
            if rule is not None:
                rule.setVisible(visible and not first_visible)
            if not visible:
                continue
            first_visible = False

            raw_item = values.get(arg_name)
            item = raw_item if isinstance(raw_item, Mapping) else {}
            managed = str(item.get("managed") or "").strip()
            active = str(item.get("active") or "").strip()
            configured = str(item.get("configured") or "").strip()
            external = bool(item.get("external"))

            def _short(val: str) -> str:
                return f"{val[:14]}...{val[-8:]}" if len(val) > 26 else val

            if external and not managed:
                ext_val = str(item.get("external_value") or configured or active)
                text = f"{_short(ext_val)} ({tr('external')})" if ext_val else tr("Set outside Control Center")
                tone = "warning"
            elif configured != active:
                target = _short(configured) if configured else tr("Default")
                text = f"{target} ({tr('reboot required')})"
                tone = "warning"
            elif active:
                text = _short(active)
                tone = "good"
            else:
                text = tr("Default")
                tone = ""

            val_lbl.setProperty("i18nLiteral", True)
            val_lbl.setText(text)
            val_lbl.setProperty("tone", tone)
            val_lbl.style().unpolish(val_lbl)
            val_lbl.style().polish(val_lbl)


class BootParameterDialog(QDialog):
    """Clean, rectangular, icon-free editor for valued kernel boot arguments."""

    RESTORE = 2

    def __init__(
        self,
        *,
        option_key: str,
        param_name: str,
        state: Mapping[str, object],
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.option_key = option_key
        self.param_name = param_name
        self._state = dict(state)
        self._pattern = _PATTERNS.get(option_key)
        self._drag_offset: QPoint | None = None

        if option_key == "wgp-mask":
            self.param_title = tr("Selective CU mask")
            placeholder = "0x1f,0x1f,0x1f,0x1f"
            format_spec = tr("Four 5-bit hex values: SE0.SH0,SE0.SH1,SE1.SH0,SE1.SH1 (0x00 to 0x1f each)")
            notes_spec = tr("Turn off any live CU unlock service before enabling a kernel mask. Applies at the next boot.")
        else:
            self.param_title = tr("HDR10+ fixed payload (experimental)")
            placeholder = "8b8490" + ("0" * 48)
            format_spec = tr("54 hexadecimal digits starting with 8b8490")
            notes_spec = tr("Sends a static HDR10+ InfoFrame test packet. Dynamic per-frame metadata requires compositor support.")

        self.setObjectName("BootParamEditorDialog")
        self.setModal(True)
        self.setWindowTitle(self.param_title)
        self.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setStyleSheet(application_stylesheet() + "\n" + self._qss())
        enable_adaptive_dialog(self, preferred_width=720, minimum_width=540, minimum_height=240)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(20, 20, 20, 20)

        card = QFrame()
        card.setObjectName("BootParamCard")
        apply_shadow(card, blur=24, y=6, alpha=38)
        outer.addWidget(card)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        header = QFrame()
        header.setObjectName("BootParamHeader")
        header_row = QHBoxLayout(header)
        header_row.setContentsMargins(20, 14, 14, 14)
        header_row.setSpacing(12)

        title_col = QVBoxLayout()
        title_col.setContentsMargins(0, 0, 0, 0)
        title_col.setSpacing(2)
        t_lbl = _lbl(self.param_title, literal=True, wrap=False)
        t_lbl.setObjectName("BootParamTitle")
        m_lbl = _lbl(f"{tr('Kernel parameter')}: {param_name}", literal=True, wrap=False)
        m_lbl.setObjectName("BootParamMeta")
        title_col.addWidget(t_lbl)
        title_col.addWidget(m_lbl)
        header_row.addLayout(title_col, 1)

        close_btn = QPushButton("×")
        close_btn.setObjectName("BootParamClose")
        close_btn.setFixedSize(28, 28)
        close_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        close_btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        close_btn.clicked.connect(self.reject)
        header_row.addWidget(close_btn, 0, Qt.AlignmentFlag.AlignTop)
        layout.addWidget(header)

        scroll = QScrollArea()
        scroll.setObjectName("BootParamScroll")
        self.setProperty("contentCap", 540)
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll.setSizeAdjustPolicy(QAbstractScrollArea.SizeAdjustPolicy.AdjustToContents)
        scroll.setMinimumHeight(140)
        scroll.setMaximumHeight(540)
        self._content_scroll = scroll

        content = QWidget()
        content.setObjectName("BootParamBody")
        body = QVBoxLayout(content)
        body.setContentsMargins(20, 16, 20, 16)
        body.setSpacing(14)

        active_val = str(state.get("active") or "").strip()
        managed_val = str(state.get("managed") or "").strip()

        spec_frame = QFrame()
        spec_frame.setProperty("bootSpecTable", True)
        spec_grid = QGridLayout(spec_frame)
        spec_grid.setContentsMargins(12, 8, 12, 8)
        spec_grid.setHorizontalSpacing(16)
        spec_grid.setVerticalSpacing(6)
        rows = [
            (tr("Active this boot"), active_val or tr("Default"), bool(active_val)),
            (tr("Expected format"), format_spec, False),
            (tr("Notes"), notes_spec, False),
        ]
        g_row = 0
        for idx, (k_text, v_text, is_mono) in enumerate(rows):
            if idx > 0:
                sep = QFrame()
                sep.setProperty("bootRowLine", True)
                sep.setFixedHeight(1)
                spec_grid.addWidget(sep, g_row, 0, 1, 2)
                g_row += 1
            k_lbl = _lbl(k_text, "bootSpecKey", literal=True)
            k_lbl.setProperty("naturalHeight", True)
            v_lbl = _lbl(v_text, "bootSpecMono" if is_mono else "bootSpecVal", literal=True)
            v_lbl.setProperty("naturalHeight", True)
            v_lbl.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            spec_grid.addWidget(k_lbl, g_row, 0, Qt.AlignmentFlag.AlignTop)
            spec_grid.addWidget(v_lbl, g_row, 1)
            g_row += 1
        spec_grid.setColumnStretch(1, 1)
        body.addWidget(spec_frame)

        input_col = QVBoxLayout()
        input_col.setSpacing(6)
        input_col.addWidget(_lbl(tr("Value for next boot (leave empty to restore default):"), "bootInputLabel", literal=True))
        self.input_edit = QLineEdit(managed_val)
        self.input_edit.setObjectName("BootParamInput")
        self.input_edit.setPlaceholderText(placeholder)
        self.input_edit.textChanged.connect(self._validate)
        input_col.addWidget(self.input_edit)

        self.validation_label = _lbl("", "bootValidationHint", literal=True)
        input_col.addWidget(self.validation_label)
        body.addLayout(input_col)

        body.addStretch(1)
        scroll.setWidget(content)
        layout.addWidget(scroll)

        footer_frame = QFrame()
        footer_frame.setObjectName("BootParamFooter")
        footer = QHBoxLayout(footer_frame)
        footer.setContentsMargins(20, 11, 20, 11)
        footer.setSpacing(8)

        if managed_val:
            restore_btn = QPushButton(tr("Restore default"))
            restore_btn.setProperty("rectBtn", "secondary")
            restore_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            restore_btn.clicked.connect(lambda: self.done(self.RESTORE))
            footer.addWidget(restore_btn)

        footer.addStretch(1)
        cancel_btn = QPushButton(tr("Cancel"))
        cancel_btn.setProperty("rectBtn", "secondary")
        cancel_btn.setProperty("gamepadCancel", True)
        cancel_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        cancel_btn.clicked.connect(self.reject)
        footer.addWidget(cancel_btn)

        self.save_btn = QPushButton(tr("Save for next boot"))
        self.save_btn.setProperty("rectBtn", "primary")
        self.save_btn.setDefault(True)
        self.save_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.save_btn.setMinimumWidth(
            self.save_btn.fontMetrics().horizontalAdvance(self.save_btn.text()) + 36
        )
        self.save_btn.clicked.connect(self.accept)
        footer.addWidget(self.save_btn)

        layout.addWidget(footer_frame)
        self._validate()
        localize_widget_tree(self)
        self.fit_to_content()

    def value_text(self) -> str:
        return self.input_edit.text().strip()

    def _validate(self) -> None:
        raw = self.value_text()
        if not raw:
            self.validation_label.setText(tr("Saving an empty value removes this parameter from the boot configuration."))
            self.validation_label.setProperty("invalid", False)
            self.save_btn.setEnabled(True)
        elif self._state.get("external"):
            self.validation_label.setText(tr("Set outside Control Center"))
            self.validation_label.setProperty("invalid", True)
            self.save_btn.setEnabled(False)
        elif valid_mastag_value(self.option_key, raw):
            self.validation_label.setText(f"{self.param_name}={raw}")
            self.validation_label.setProperty("invalid", False)
            self.save_btn.setEnabled(True)
        else:
            self.validation_label.setText(tr("Value does not match the expected hexadecimal format yet."))
            self.validation_label.setProperty("invalid", True)
            self.save_btn.setEnabled(False)
        self.validation_label.style().unpolish(self.validation_label)
        self.validation_label.style().polish(self.validation_label)

    @staticmethod
    def _qss() -> str:
        c = COLORS
        alt_bg = c["panel_alt"] if ACTIVE_MODE == "light" else c["panel_raised"]
        primary_bg = "#1E293B" if ACTIVE_MODE == "light" else c["blue"]
        primary_hover = "#0F172A" if ACTIVE_MODE == "light" else c["focus"]
        return f"""
        QFrame#BootParamCard {{
            background: {c['panel']};
            border: 1px solid {c['border_strong']};
            border-radius: 4px;
        }}
        QFrame#BootParamHeader {{
            background: {alt_bg};
            border-bottom: 1px solid {c['border']};
            border-top-left-radius: 4px;
            border-top-right-radius: 4px;
        }}
        QLabel#BootParamTitle {{
            color: {c['text']};
            font-size: 15px;
            font-weight: 700;
        }}
        QLabel#BootParamMeta {{
            color: {c['subtle']};
            font-family: 'JetBrains Mono', 'Noto Sans Mono', monospace;
            font-size: 11.5px;
        }}
        QPushButton#BootParamClose {{
            background: transparent;
            border: 1px solid transparent;
            border-radius: 3px;
            color: {c['muted']};
            font-size: 16px;
            font-weight: 600;
            padding: 0px;
            min-height: 0px;
        }}
        QPushButton#BootParamClose:hover {{
            background: {c['control_hover']};
            border-color: {c['border']};
            color: {c['text']};
        }}
        QWidget#BootParamBody, QScrollArea#BootParamScroll {{
            background: {c['panel']};
        }}
        QFrame[bootSpecTable='true'] {{
            background: {alt_bg};
            border: 1px solid {c['border_soft']};
            border-radius: 3px;
        }}
        QFrame[bootRowLine='true'] {{
            background: {c['border_soft']};
            border: none;
        }}
        QLabel[bootSpecKey='true'] {{
            color: {c['muted']};
            font-size: 12px;
            font-weight: 600;
            min-width: 145px;
        }}
        QLabel[bootSpecVal='true'] {{
            color: {c['text']};
            font-size: 12px;
        }}
        QLabel[bootSpecMono='true'] {{
            color: {c['text']};
            font-family: 'JetBrains Mono', 'Noto Sans Mono', monospace;
            font-size: 11.5px;
        }}
        QLabel[bootInputLabel='true'] {{
            color: {c['text']};
            font-size: 12px;
            font-weight: 600;
        }}
        QLineEdit#BootParamInput {{
            background: {c['control']};
            border: 1px solid {c['border']};
            border-radius: 3px;
            color: {c['text']};
            font-family: 'JetBrains Mono', 'Noto Sans Mono', monospace;
            font-size: 12px;
            min-height: 26px;
            padding: 5px 10px;
        }}
        QLineEdit#BootParamInput:focus {{
            border-color: {c['blue']};
        }}
        QLabel[bootValidationHint='true'] {{
            color: {c['subtle']};
            font-family: 'JetBrains Mono', 'Noto Sans Mono', monospace;
            font-size: 11px;
        }}
        QLabel[bootValidationHint='true'][invalid='true'] {{
            color: {c['orange']};
            font-family: sans-serif;
        }}
        QFrame#BootParamFooter {{
            background: {alt_bg};
            border-top: 1px solid {c['border']};
            border-bottom-left-radius: 4px;
            border-bottom-right-radius: 4px;
        }}
        QPushButton[rectBtn='secondary'] {{
            background: {c['control']};
            border: 1px solid {c['border']};
            border-radius: 3px;
            color: {c['text']};
            font-size: 12px;
            font-weight: 600;
            min-height: 22px;
            padding: 5px 14px;
        }}
        QPushButton[rectBtn='secondary']:hover {{
            background: {c['control_hover']};
            border-color: {c['border_strong']};
        }}
        QPushButton[rectBtn='primary'] {{
            background: {primary_bg};
            border: 1px solid {primary_bg};
            border-radius: 3px;
            color: #FFFFFF;
            font-size: 12px;
            font-weight: 600;
            min-height: 22px;
            padding: 5px 16px;
        }}
        QPushButton[rectBtn='primary']:hover {{
            background: {primary_hover};
            border-color: {primary_hover};
        }}
        QPushButton[rectBtn='primary']:disabled {{
            background: {c['disabled_bg']};
            border-color: {c['border']};
            color: {c['disabled_text']};
        }}
        """

    def mousePressEvent(self, event) -> None:  # noqa: N802
        if event.button() == Qt.MouseButton.LeftButton and event.position().y() <= 64:
            self._drag_offset = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event) -> None:  # noqa: N802
        if self._drag_offset is not None and (event.buttons() & Qt.MouseButton.LeftButton):
            self.move(event.globalPosition().toPoint() - self._drag_offset)
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event) -> None:  # noqa: N802
        self._drag_offset = None
        super().mouseReleaseEvent(event)

    def showEvent(self, event) -> None:  # noqa: N802
        super().showEvent(event)
        self.fit_to_content()
        tighten_dialog(self, self._content_scroll)
        center_dialog(self)
        QTimer.singleShot(0, lambda: tighten_dialog(self, self._content_scroll))
