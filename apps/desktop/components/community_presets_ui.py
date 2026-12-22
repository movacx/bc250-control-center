"""Desktop UI for Proton MastaG and BC-250 community per-game presets."""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path

from PyQt6.QtCore import QPoint, Qt, QTimer, pyqtSignal
from PyQt6.QtWidgets import (
    QAbstractScrollArea,
    QCheckBox,
    QDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMenu,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)
from PyQt6.QtWidgets import QPushButton as RawPushButton

from .. import theme
from ..i18n import localize_widget_tree, tr, tr_format
from ..theme import COLORS, application_stylesheet
from .buttons import WrappingButton as QPushButton
from .dialogs import center_dialog, enable_adaptive_dialog
from .page_widgets import SectionCard
from .wheel_guard import GuardedComboBox
from .widgets import dialog_card, dialog_header, tighten_dialog

_ICON_DIR = (Path(__file__).resolve().parents[1] / "theme" / "icons").as_posix()


def _text_label(text: str, prop: str = "", *, literal: bool = False, wrap: bool = True) -> QLabel:
    lbl = QLabel(text if literal else tr(text))
    if literal:
        lbl.setProperty("i18nLiteral", True)
    if prop:
        lbl.setProperty(prop, True)
    lbl.setWordWrap(wrap)
    lbl.setMinimumWidth(0)
    return lbl


def _human_compat(compat: str) -> str:
    value = compat.strip().lower()
    if value == "working":
        return tr("Compatible")
    if value == "partial":
        return tr("Partial support")
    if value == "broken":
        return tr("Not compatible")
    return compat.strip().capitalize() if compat.strip() else tr("Compatible")


def _human_fg(fg: Mapping) -> str:
    raw_in = str(fg.get("input") or "").strip().lower()
    fg_name = {"dlssg": "DLSS-G", "fsr31": "FSR 3.1 FG", "fsr3": "FSR 3 FG"}.get(raw_in, raw_in.upper() or "FG")
    raw_adv = str(fg.get("advice") or "").strip().lower()
    adv_map = {
        "works": tr("supported"),
        "disabled": tr("disabled"),
        "broken": tr("not working"),
    }
    state = adv_map.get(raw_adv, raw_adv)
    up_in = str(fg.get("upscaler_input") or "").strip()
    up_label = {"fsr31": "FSR 3.1", "fsr3": "FSR 3", "dlss": "DLSS", "xess": "XeSS"}.get(up_in.lower(), up_in)
    base = f"{fg_name} ({state})" if state else fg_name
    if up_label:
        return f"{base}, {tr('input')}: {up_label}"
    return base


class CommunityPresetsSection(SectionCard):
    """Installed Steam games matched against Proton MastaG and BC-250 community fixes."""

    action_requested = pyqtSignal(object)

    TONES = {"green": "good", "orange": "warning", "red": "danger", "blue": "", "gray": "", "": ""}
    STRETCH = (5, 4, 4, 4)

    def __init__(self) -> None:
        super().__init__(
            "Community game presets",
            "Proton MastaG upscaling & frame-generation presets and BC-250 community fixes for your installed Steam games.",
            icon_name="",
        )
        self.setProperty("upscalingGames", True)
        self.setGraphicsEffect(None)
        self.root.removeItem(self._header_grid)
        self._header_grid.setParent(None)
        self._header_grid.setContentsMargins(16, 11, 16, 11)
        self.header_band = QFrame()
        self.header_band.setProperty("upscalerHead", True)
        self.header_band.setLayout(self._header_grid)
        self.root.insertWidget(0, self.header_band)
        self.root.setContentsMargins(0, 0, 0, 14)
        self.body.setContentsMargins(16, 2, 16, 0)
        self._divider.hide()

        self.catalog_label = QLabel(tr("Not loaded"))
        self.catalog_label.setProperty("engineVersion", True)
        self.catalog_label.setMinimumWidth(0)
        self.catalog_label.setContentsMargins(0, 0, 6, 0)

        self._header_buttons.append(self.catalog_label)
        self.refresh_button = self.add_header_button(
            "Refresh catalogs",
            lambda: self.action_requested.emit({"action": "community_game_presets_refresh", "governor": ""}),
        )
        self.refresh_button.setToolTip(
            tr("Download the latest Proton MastaG and BC-250 community preset catalogs from GitHub.")
        )

        self.search = QLineEdit()
        self.search.setPlaceholderText(tr("Search games"))
        self.search.setClearButtonEnabled(True)
        self.search.setProperty("gameSearch", True)
        self.search.textChanged.connect(self._filter)
        self.body.addWidget(self.search)

        self.table = QFrame()
        self.table.setProperty("gameTable", True)
        self.grid = QGridLayout(self.table)
        self.grid.setContentsMargins(0, 0, 0, 0)
        self.grid.setHorizontalSpacing(18)
        self.grid.setVerticalSpacing(0)
        self.body.addWidget(self.table)

        self.empty = _text_label("", "fieldHint")
        self.empty.hide()
        self.body.addWidget(self.empty)

        self._signature: object = None
        self._rows: list[tuple[str, list[QWidget]]] = []
        self.controls: dict[str, list[QPushButton]] = {}
        self._menu: QMenu | None = None

    @staticmethod
    def _head(text: str, column: int) -> QLabel:
        label = QLabel(tr(text))
        label.source_text = text  # type: ignore[attr-defined]
        label.setProperty("gameColumn", True)
        label.setContentsMargins(14 if column == 0 else 0, 0, 0, 0)
        return label

    @staticmethod
    def _rule() -> QFrame:
        rule = QFrame()
        rule.setProperty("instrumentHairline", True)
        rule.setFixedHeight(1)
        return rule

    def set_catalog_state(self, data: Mapping) -> None:
        loaded = bool(data.get("loaded"))
        counts = data.get("counts") if isinstance(data.get("counts"), Mapping) else {}
        mastag_count = int(counts.get("mastag") or 0)
        community_count = int(counts.get("community") or 0)
        raw_games = [dict(g) for g in (data.get("games") or ()) if isinstance(g, Mapping)]

        if loaded:
            self.catalog_label.setText(
                tr_format("{mastag} MastaG / {community} BC-250", mastag=mastag_count, community=community_count)
            )
            self.catalog_label.setProperty("i18nLiteral", True)
        else:
            self.catalog_label.setProperty("i18nLiteral", False)
            self.catalog_label.setText(tr("Catalogs not downloaded"))
        btn_width = max(
            RawPushButton.sizeHint(self.refresh_button).width(),
            self.refresh_button.fontMetrics().horizontalAdvance(self.refresh_button.text()) + 30,
        )
        self.refresh_button.setProperty("headerActionWidth", btn_width)
        self._layout_header(force=True)

        empty_msg = (
            "No matching presets for your installed Steam games."
            if loaded
            else "Press Refresh catalogs to download Proton MastaG and BC-250 community game presets."
        )
        signature = (tr("Community game presets"), loaded, mastag_count, community_count, repr(raw_games))
        if signature == self._signature:
            return
        self._signature = signature

        while self.grid.count():
            item = self.grid.takeAt(0)
            if item.widget() is not None:
                item.widget().hide()
                item.widget().deleteLater()

        self._rows, self.controls = [], {}
        for col, stretch in enumerate(self.STRETCH):
            self.grid.setColumnStretch(col, stretch)

        if raw_games:
            band = QFrame()
            band.setProperty("gameTableHead", True)
            self.grid.addWidget(band, 0, 0, 1, 4)
            for col, title in enumerate(("Game", "Proton MastaG", "BC-250 community fix")):
                self.grid.addWidget(self._head(title, col), 0, col)

        line = 1
        for idx, game in enumerate(raw_games):
            appid = str(game.get("appid") or "")
            game_name = str(game.get("name") or appid)
            current = game.get("current") if isinstance(game.get("current"), Mapping) else {}

            name_host = QWidget()
            name_col = QVBoxLayout(name_host)
            name_col.setContentsMargins(14, 8, 0, 8)
            name_col.setSpacing(3)
            name_col.addWidget(_text_label(game_name, "gameName", literal=True, wrap=False))
            sub_parts = [f"AppID {appid}"]
            if current.get("compat_tool"):
                sub_parts.append(str(current["compat_tool"]))
            name_col.addWidget(_text_label(", ".join(sub_parts), "gameDetail", literal=True, wrap=False))

            mastag_cell = self._build_mastag_cell(game, current)
            comm_cell = self._build_community_cell(game, current)
            actions_host = self._build_actions(appid, current)

            row_widgets = [name_host, mastag_cell, comm_cell, actions_host]
            self.grid.addWidget(name_host, line, 0)
            self.grid.addWidget(mastag_cell, line, 1)
            self.grid.addWidget(comm_cell, line, 2)
            self.grid.addWidget(actions_host, line, 3)

            if idx < len(raw_games) - 1:
                rule = self._rule()
                self.grid.addWidget(rule, line + 1, 0, 1, 4)
                row_widgets.append(rule)

            self._rows.append((f"{game_name} {appid}".casefold(), row_widgets))
            line += 2

        self.search.setVisible(len(raw_games) > 6)
        self._empty_text = tr(empty_msg)
        self._filter()

    def _build_mastag_cell(self, game: Mapping, current: Mapping) -> QLabel:
        if not game.get("mastag"):
            cell = _text_label("-", "gameState", literal=True)
            cell.setProperty("tone", "")
            return cell

        details = game.get("mastag_details") if isinstance(game.get("mastag_details"), Mapping) else {}
        mode = str(current.get("mastag_mode") or "automatic")
        has_fg = bool(details.get("has_frame_gen"))
        if mode == "matching":
            text, tone = tr("Active (matching)"), "green"
        elif mode == "everything":
            text, tone = tr("Active (all settings)"), "green"
        elif mode == "off":
            text, tone = tr("Disabled in Steam"), "orange"
        elif has_fg:
            text, tone = tr("Automatic (upscale + FG)"), ""
        else:
            text, tone = tr("Automatic"), ""

        cell = _text_label(text, "gameState", literal=True)
        cell.setProperty("tone", self.TONES.get(tone, ""))

        tip_lines = [tr("MastaG Proton applies matching settings automatically when selected in Steam.")]
        if details.get("proxy"):
            tip_lines.append(f"Proxy DLL: {', '.join(details['proxy'])}")
        for fg in details.get("fg_advice") or ():
            if isinstance(fg, Mapping):
                tip_lines.append(_human_fg(fg))
        if game.get("settings"):
            tip_lines.append(", ".join(str(s) for s in list(game["settings"])[:6]))
        cell.setToolTip("\n".join(tip_lines))
        return cell

    def _build_community_cell(self, game: Mapping, current: Mapping) -> QLabel:
        variants = [v for v in (game.get("community") or ()) if isinstance(v, Mapping)]
        if not variants:
            cell = _text_label("-", "gameState", literal=True)
            cell.setProperty("tone", "")
            return cell

        primary = variants[0]
        applied_variant = str(current.get("applied_variant") or "")
        has_radv = bool(current.get("radv"))
        cur_launch = str(current.get("launch_options") or "")
        matched_launch = any(
            v.get("launch_options") and str(v["launch_options"]) in cur_launch for v in variants
        )

        if applied_variant or has_radv or matched_launch:
            badge_name = applied_variant or str(primary.get("label") or tr("Recommended"))
            text = tr_format("Applied ({label})", label=badge_name)
            tone = "green"
        else:
            parts = []
            if tool := (primary.get("proton") or primary.get("compat_tool")):
                parts.append(str(tool))
            reqs = primary.get("requires") if isinstance(primary.get("requires"), Mapping) else {}
            if reqs.get("uma_min_mb"):
                uma_mb = int(reqs["uma_min_mb"])
                parts.append(f"UMA >= {uma_mb // 1024} GB" if uma_mb >= 1024 else f"UMA >= {uma_mb} MB")
            elif primary.get("stability"):
                parts.append(str(primary["stability"]).capitalize())
            text = ", ".join(parts) or tr("Available")
            tone = "orange" if reqs.get("uma_min_mb", 0) and int(reqs.get("uma_min_mb") or 0) >= 4096 else ""

        cell = _text_label(text, "gameState", literal=True)
        cell.setProperty("tone", self.TONES.get(tone, ""))

        tip_lines = []
        if len(variants) > 1:
            tip_lines.append(tr_format("{count} community variants available", count=len(variants)))
        if primary.get("notes"):
            tip_lines.append(str(primary["notes"]))
        reqs = primary.get("requires") if isinstance(primary.get("requires"), Mapping) else {}
        if reqs.get("note"):
            tip_lines.append(str(reqs["note"]))
        cell.setToolTip("\n".join(tip_lines))
        return cell

    def _build_actions(self, appid: str, current: Mapping) -> QWidget:
        host = QWidget()
        box = QHBoxLayout(host)
        box.setContentsMargins(0, 6, 14, 6)
        box.setSpacing(6)
        box.addStretch(1)

        configure = QPushButton(tr("Configure"))
        configure.setProperty("compactAction", True)
        configure.setCursor(Qt.CursorShape.PointingHandCursor)
        configure.clicked.connect(
            lambda _checked=False, aid=appid: self.action_requested.emit(
                {"action": f"community_preset_open:{aid}", "governor": ""}
            )
        )
        box.addWidget(configure)
        buttons = [configure]

        can_restore = bool(
            current.get("has_backup")
            or current.get("radv")
            or str(current.get("mastag_mode") or "automatic") != "automatic"
        )
        if can_restore:
            more = QPushButton("...")
            more.setProperty("compactAction", True)
            more.setProperty("iconAction", True)
            more.setCursor(Qt.CursorShape.PointingHandCursor)
            more.setToolTip(tr("More actions"))
            more.setAccessibleName(tr("More actions"))
            more.clicked.connect(lambda _checked=False, src=more, aid=appid: self._open_row_menu(src, aid))
            box.addWidget(more)
            buttons.append(more)

        self.controls[appid] = buttons
        return host

    def _open_row_menu(self, source: QPushButton, appid: str) -> None:
        menu = QMenu(source)
        menu.setProperty("upscalingMenu", True)
        restore = menu.addAction(tr("Restore Steam defaults"))
        restore.triggered.connect(
            lambda _checked=False, aid=appid: self.action_requested.emit(
                {"action": f"community_preset_restore:{aid}", "governor": ""}
            )
        )
        self._menu = menu
        menu.popup(source.mapToGlobal(source.rect().bottomRight()) - QPoint(menu.sizeHint().width(), 0))

    def _filter(self) -> None:
        query = self.search.text().strip().casefold()
        shown = 0
        for key_text, widgets in self._rows:
            visible = query in key_text
            shown += int(visible)
            for widget in widgets:
                widget.setVisible(visible)
        self.table.setVisible(shown > 0)
        self.empty.setText(tr("No matching games") if self._rows else getattr(self, "_empty_text", ""))
        self.empty.setVisible(shown == 0)


class CommunityPresetDialog(QDialog):
    """Clean, rectangular, icon-free configuration window for per-game presets."""

    RESTORE = 2

    def __init__(self, game: Mapping, *, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.game = dict(game)
        self.appid = str(game.get("appid") or "")
        raw_name = str(game.get("name") or "").strip()
        mastag_title = str((game.get("mastag_details") or {}).get("title") or "").strip()
        self.game_name = (
            raw_name if raw_name and raw_name != self.appid else (mastag_title or f"AppID {self.appid}")
        )
        self.has_mastag = bool(game.get("mastag"))
        self.mastag_details = dict(game.get("mastag_details") or {})
        self.variants = [dict(v) for v in (game.get("community") or ()) if isinstance(v, Mapping)]
        self.current = dict(game.get("current") or {})
        self._drag_offset: QPoint | None = None

        self.setObjectName("PresetEditorDialog")
        self.setModal(True)
        self.setWindowTitle(self.game_name)
        self.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setStyleSheet(application_stylesheet() + "\n" + self._rectangular_qss())
        enable_adaptive_dialog(self, preferred_width=780, minimum_width=580, minimum_height=260)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(20, 20, 20, 20)

        card = dialog_card(self)
        outer.addWidget(card)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        sub_parts = [f"Steam AppID {self.appid}"]
        if self.current.get("compat_tool"):
            sub_parts.append(f"Proton: {self.current['compat_tool']}")
        layout.addWidget(dialog_header(self, self.game_name, "  |  ".join(sub_parts), literal=True))

        scroll = QScrollArea()
        scroll.setObjectName("PresetRectScroll")
        self.setProperty("contentCap", 660)
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll.setSizeAdjustPolicy(QAbstractScrollArea.SizeAdjustPolicy.AdjustToContents)
        scroll.setMinimumHeight(120)
        scroll.setMaximumHeight(660)
        self._content_scroll = scroll

        content = QWidget()
        content.setObjectName("PresetRectBody")
        body = QVBoxLayout(content)
        body.setContentsMargins(20, 16, 20, 16)
        body.setSpacing(14)

        if self.current.get("launch_options"):
            cur_box = QFrame()
            cur_box.setProperty("presetTable", True)
            cur_row = QGridLayout(cur_box)
            cur_row.setContentsMargins(12, 8, 12, 8)
            cur_row.setHorizontalSpacing(16)
            cur_key = _text_label(tr("Current Steam command"), "presetKey", literal=True)
            cur_val = _text_label(str(self.current["launch_options"]), "presetMono", literal=True)
            cur_val.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            cur_row.addWidget(cur_key, 0, 0, Qt.AlignmentFlag.AlignTop)
            cur_row.addWidget(cur_val, 0, 1)
            cur_row.setColumnStretch(1, 1)
            body.addWidget(cur_box)

        self.mastag_combo: GuardedComboBox | None = None
        if self.has_mastag or game.get("graphics_supported"):
            body.addWidget(self._build_mastag_section())

        self.variant_combo: GuardedComboBox | None = None
        self.variant_summary_host: QVBoxLayout | None = None
        self.chk_launch: QCheckBox | None = None
        self.chk_proton: QCheckBox | None = None
        self.chk_radv: QCheckBox | None = None
        if self.variants:
            if self.has_mastag:
                sep = QFrame()
                sep.setObjectName("PresetDivider")
                sep.setFixedHeight(1)
                body.addWidget(sep)
            body.addWidget(self._build_community_section())

        note = _text_label(
            tr("Close Steam before saving launch options or Proton changes. A backup of localconfig.vdf and config.vdf is kept automatically."),
            "presetFootnote",
            literal=True,
        )
        body.addWidget(note)
        body.addStretch(1)

        scroll.setWidget(content)
        layout.addWidget(scroll)

        footer_frame = QFrame()
        footer_frame.setObjectName("DialogFooter")
        footer = QHBoxLayout(footer_frame)
        footer.setContentsMargins(20, 11, 20, 11)
        footer.setSpacing(8)

        can_restore = bool(
            self.current.get("has_backup")
            or self.current.get("radv")
            or str(self.current.get("mastag_mode") or "automatic") != "automatic"
        )
        if can_restore:
            restore_btn = QPushButton(tr("Restore defaults"))
            restore_btn.setObjectName("DialogSecondary")
            restore_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            restore_btn.clicked.connect(lambda: self.done(self.RESTORE))
            footer.addWidget(restore_btn)

        footer.addStretch(1)
        cancel_btn = QPushButton(tr("Cancel"))
        cancel_btn.setObjectName("DialogSecondary")
        cancel_btn.setProperty("gamepadCancel", True)
        cancel_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        cancel_btn.clicked.connect(self.reject)
        footer.addWidget(cancel_btn)

        apply_btn = QPushButton(tr("Save to Steam"))
        apply_btn.setObjectName("DialogPrimary")
        apply_btn.setDefault(True)
        apply_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        apply_btn.clicked.connect(self.accept)
        footer.addWidget(apply_btn)

        layout.addWidget(footer_frame)
        localize_widget_tree(self)
        self.fit_to_content()

    @staticmethod
    def _rectangular_qss() -> str:
        c = COLORS
        alt_bg = c["panel_alt"] if theme.ACTIVE_MODE == "light" else c["panel_raised"]
        arrow = "chevron_down_gray.svg"
        return f"""
        QWidget#PresetRectBody, QScrollArea#PresetRectScroll {{
            background: {c['panel']};
        }}
        QFrame#PresetDivider {{
            background: {c['border_soft']};
            border: none;
        }}
        QLabel[presetSectionTitle='true'] {{
            color: {c['text']};
            font-size: 13px;
            font-weight: 700;
        }}
        QLabel[presetHint='true'] {{
            color: {c['muted']};
            font-size: 12px;
        }}
        QLabel[presetFootnote='true'] {{
            color: {c['subtle']};
            font-size: 11.5px;
        }}
        QFrame[presetTable='true'] {{
            background: {alt_bg};
            border: 1px solid {c['border_soft']};
            border-radius: 3px;
        }}
        QFrame[presetRowLine='true'] {{
            background: {c['border_soft']};
            border: none;
        }}
        QLabel[presetKey='true'] {{
            color: {c['muted']};
            font-size: 12px;
            font-weight: 600;
            min-width: 155px;
        }}
        QLabel[presetVal='true'] {{
            color: {c['text']};
            font-size: 12px;
        }}
        QLabel[presetMono='true'] {{
            color: {c['text']};
            font-family: 'JetBrains Mono', 'Noto Sans Mono', monospace;
            font-size: 11.5px;
        }}
        QDialog#PresetEditorDialog QComboBox {{
            background: {c['control']};
            border: 1px solid {c['border']};
            border-radius: 3px;
            color: {c['text']};
            font-size: 12px;
            font-weight: 500;
            min-height: 24px;
            padding: 4px 28px 4px 10px;
        }}
        QDialog#PresetEditorDialog QComboBox:hover {{
            border-color: {c['border_strong']};
        }}
        QDialog#PresetEditorDialog QComboBox:focus {{
            border-color: {c['blue']};
        }}
        QDialog#PresetEditorDialog QComboBox::drop-down {{
            border: none;
            background: transparent;
            width: 24px;
        }}
        QDialog#PresetEditorDialog QComboBox::down-arrow {{
            image: url({_ICON_DIR}/{arrow});
            width: 11px;
            height: 11px;
        }}
        QDialog#PresetEditorDialog QCheckBox {{
            color: {c['text']};
            font-size: 12px;
            spacing: 8px;
        }}
        QDialog#PresetEditorDialog QCheckBox::indicator {{
            width: 15px;
            height: 15px;
            border: 1px solid {c['border_strong']};
            border-radius: 2px;
            background: {c['control']};
        }}
        QDialog#PresetEditorDialog QCheckBox::indicator:checked {{
            background: {c['blue']};
            border-color: {c['blue']};
            image: url({_ICON_DIR}/check_white.svg);
        }}
        """

    def _build_spec_table(self, rows: list[tuple[str, str, bool]]) -> QFrame:
        """Build a clean rectangular 2-column specification table.

        Each tuple is ``(label, value, monospace)``.
        """
        frame = QFrame()
        frame.setProperty("presetTable", True)
        grid = QGridLayout(frame)
        grid.setContentsMargins(12, 8, 12, 8)
        grid.setHorizontalSpacing(16)
        grid.setVerticalSpacing(6)
        grid_row = 0
        for index, (label, value, mono) in enumerate(rows):
            if index > 0:
                line = QFrame()
                line.setProperty("presetRowLine", True)
                line.setFixedHeight(1)
                grid.addWidget(line, grid_row, 0, 1, 2)
                grid_row += 1
            key_lbl = _text_label(label, "presetKey", literal=True)
            key_lbl.setProperty("naturalHeight", True)
            val_lbl = _text_label(value, "presetMono" if mono else "presetVal", literal=True)
            val_lbl.setProperty("naturalHeight", True)
            val_lbl.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            grid.addWidget(key_lbl, grid_row, 0, Qt.AlignmentFlag.AlignTop)
            grid.addWidget(val_lbl, grid_row, 1)
            grid_row += 1
        grid.setColumnStretch(1, 1)
        return frame

    def _build_mastag_section(self) -> QWidget:
        box = QWidget()
        col = QVBoxLayout(box)
        col.setContentsMargins(0, 0, 0, 0)
        col.setSpacing(8)

        # Control row first so the user never has to scroll to change the mode
        top_bar = QHBoxLayout()
        top_bar.setSpacing(14)
        sec_title = _text_label(tr("Proton MastaG"), "presetSectionTitle", literal=True, wrap=False)
        top_bar.addWidget(sec_title, 0)
        top_bar.addStretch(1)

        mode_lbl = _text_label(tr("Launch mode:"), "presetHint", literal=True, wrap=False)
        if self.has_mastag:
            top_bar.addWidget(mode_lbl, 0)

        combo = GuardedComboBox()
        combo.setMinimumWidth(300)
        modes = (
            ("automatic", tr("Automatic (Proton default)")),
            ("matching", tr("Apply matching settings (matching)")),
            ("everything", tr("Apply all settings (everything)")),
            ("off", tr("Disabled (0)")),
        )
        current_mode = str(self.current.get("mastag_mode") or "automatic")
        for key, label in modes:
            combo.addItem(label, key)
        combo.setCurrentIndex(max(0, combo.findData(current_mode)))
        if self.has_mastag:
            top_bar.addWidget(combo, 0)
        col.addLayout(top_bar)
        from bc250cc.infrastructure.steam.community_presets import (
            FRAME_GENERATION,
            SCALERS,
        )

        self.graphics_combos = {}
        for key, label, choices in (
            ("scaler", "Upscaler", SCALERS), ("frame_generation", "Frame generation", FRAME_GENERATION),
        ):
            row = QHBoxLayout()
            row.setSpacing(14)
            row.addWidget(_text_label(tr(label), "presetKey", literal=True, wrap=False), 0)
            selector = GuardedComboBox()
            active = choices.get(str(self.current.get(key)), "Automatic")
            selector.addItem(f"{tr('Keep current configuration')}: {tr(active)}", None)
            for value, name in choices.items():
                selector.addItem(tr(name), value)
            row.addWidget(selector, 1)
            col.addLayout(row)
            self.graphics_combos[key] = selector
        col.addWidget(_text_label(
            tr("Graphics selections can be saved separately from the community profile."),
            "presetFootnote", literal=True,
        ))

        if self.has_mastag:
            rows: list[tuple[str, str, bool]] = [
                (tr("Status"), _human_compat(str(self.mastag_details.get("compat") or "working")), False),
            ]
            if self.mastag_details.get("proxy"):
                rows.append((tr("OptiScaler DLL"), ", ".join(self.mastag_details["proxy"]), True))
            fg_lines = [
                _human_fg(fg)
                for fg in (self.mastag_details.get("fg_advice") or ())
                if isinstance(fg, Mapping)
            ]
            if fg_lines:
                rows.append((tr("Frame generation"), "\n".join(fg_lines), False))

            settings_detail = self.mastag_details.get("settings_detail") or ()
            if settings_detail:
                formatted = []
                for item in settings_detail[:10]:
                    if isinstance(item, Mapping):
                        line = (
                            f"{item.get('key')} = {item.get('value')}"
                            if item.get("value") != ""
                            else str(item.get("key"))
                        )
                        if item.get("when"):
                            line += f"  ({item['when']})"
                        formatted.append(line)
                if formatted:
                    rows.append((tr("Parameters"), "\n".join(formatted), True))

            col.addWidget(self._build_spec_table(rows))
        self.mastag_combo = combo if self.has_mastag else None
        return box

    def _build_community_section(self) -> QWidget:
        box = QWidget()
        col = QVBoxLayout(box)
        col.setContentsMargins(0, 0, 0, 0)
        col.setSpacing(8)

        top_bar = QHBoxLayout()
        top_bar.setSpacing(14)
        top_bar.addWidget(
            _text_label(tr("BC-250 community configuration"), "presetSectionTitle", literal=True, wrap=False),
            0,
        )
        top_bar.addStretch(1)

        if len(self.variants) > 1:
            top_bar.addWidget(_text_label(tr("Profile:"), "presetHint", literal=True, wrap=False), 0)
            combo = GuardedComboBox()
            combo.setMinimumWidth(260)
            for idx, var in enumerate(self.variants):
                lbl = str(var.get("label") or f"Profile {idx + 1}")
                if var.get("stability"):
                    lbl = f"{lbl} ({var['stability']})"
                combo.addItem(lbl, idx)
            combo.currentIndexChanged.connect(self._refresh_variant_details)
            top_bar.addWidget(combo, 0)
            self.variant_combo = combo

        col.addLayout(top_bar)

        summary_container = QWidget()
        self.variant_summary_host = QVBoxLayout(summary_container)
        self.variant_summary_host.setContentsMargins(0, 0, 0, 0)
        self.variant_summary_host.setSpacing(6)
        col.addWidget(summary_container)

        checks_row = QHBoxLayout()
        checks_row.setContentsMargins(0, 2, 0, 0)
        checks_row.setSpacing(18)
        self.chk_launch = QCheckBox(tr("Apply launch options"))
        self.chk_proton = QCheckBox(tr("Set recommended Proton"))
        self.chk_radv = QCheckBox(tr("Write RADV rule (~/.drirc)"))
        for chk in (self.chk_launch, self.chk_proton, self.chk_radv):
            checks_row.addWidget(chk)
        checks_row.addStretch(1)
        col.addLayout(checks_row)

        self._refresh_variant_details()
        return box

    def _selected_variant(self) -> dict | None:
        if not self.variants:
            return None
        if self.variant_combo is None:
            return self.variants[0]
        idx = int(self.variant_combo.currentData() or 0)
        return self.variants[idx] if 0 <= idx < len(self.variants) else self.variants[0]

    def _refresh_variant_details(self) -> None:
        variant = self._selected_variant()
        if variant is None or self.variant_summary_host is None:
            return
        while self.variant_summary_host.count():
            item = self.variant_summary_host.takeAt(0)
            if item.widget() is not None:
                item.widget().hide()
                item.widget().deleteLater()

        rows: list[tuple[str, str, bool]] = []
        if variant.get("stability"):
            stab = str(variant["stability"]).capitalize()
            if variant.get("tested_on"):
                stab = f"{stab}, {variant['tested_on']}"
            rows.append((tr("Stability"), stab, False))

        proton_display = str(variant.get("proton") or variant.get("compat_tool") or "")
        if proton_display:
            if variant.get("compat_tool") and "proton_installed" in variant:
                status = tr("installed") if variant["proton_installed"] else tr("not installed")
                proton_display = f"{proton_display} ({status})"
            if variant.get("proton_branch"):
                proton_display += f", branch: {variant['proton_branch']}"
            rows.append((tr("Proton"), proton_display, False))
        if variant.get("proton_note"):
            rows.append((tr("Proton setup"), str(variant["proton_note"]), False))

        reqs = variant.get("requires") if isinstance(variant.get("requires"), Mapping) else {}
        if reqs:
            req_parts = []
            if reqs.get("uma_min_mb"):
                req_parts.append(f"UMA >= {reqs['uma_min_mb']} MB")
            if reqs.get("gttsize"):
                req_parts.append(f"amdgpu.gttsize={reqs['gttsize']}")
            if reqs.get("note"):
                req_parts.append(str(reqs["note"]))
            if req_parts:
                rows.append((tr("Memory"), "\n".join(req_parts), False))

        if variant.get("launch_options"):
            rows.append((tr("Launch options"), str(variant["launch_options"]), True))

        radv = variant.get("radv") if isinstance(variant.get("radv"), Mapping) else None
        if radv and isinstance(radv.get("options"), Mapping):
            opts_text = ", ".join(f"{k}={v}" for k, v in radv["options"].items())
            rows.append((tr("RADV (~/.drirc)"), f"{radv.get('match')}: {opts_text}", True))

        if variant.get("notes"):
            rows.append((tr("Notes"), str(variant["notes"]), False))

        if rows:
            self.variant_summary_host.addWidget(self._build_spec_table(rows))

        has_launch = bool(variant.get("launch_options"))
        has_proton = bool(variant.get("compat_tool"))
        has_radv = bool(radv) or bool(self.current.get("radv"))

        if self.chk_launch is not None:
            self.chk_launch.setVisible(has_launch)
            self.chk_launch.setChecked(has_launch)
        if self.chk_proton is not None:
            self.chk_proton.setVisible(has_proton)
            self.chk_proton.setChecked(has_proton and bool(variant.get("proton_installed", True)))
        if self.chk_radv is not None:
            self.chk_radv.setVisible(has_radv)
            self.chk_radv.setChecked(has_radv)
        if hasattr(self, "fit_to_content"):
            self.fit_to_content()

    def selected_plan(self) -> dict:
        mastag_mode = str(self.mastag_combo.currentData()) if self.mastag_combo is not None else None
        graphics = {key: combo.currentData() for key, combo in getattr(self, "graphics_combos", {}).items()
                    if combo.currentData() is not None}
        if graphics:
            mode_changed = mastag_mode != str(self.current.get("mastag_mode") or "automatic")
            return {
                "appid": self.appid, "mastag_mode": mastag_mode if mode_changed else None, **graphics,
                "variant_index": None, "apply_launch": False, "apply_proton": False, "apply_radv": False,
            }
        variant = self._selected_variant()
        variant_index = int(variant["index"]) if variant is not None else None
        return {
            "appid": self.appid,
            "mastag_mode": mastag_mode,
            "variant_index": variant_index,
            "apply_launch": bool(self.chk_launch and not self.chk_launch.isHidden() and self.chk_launch.isChecked()),
            "apply_proton": bool(self.chk_proton and not self.chk_proton.isHidden() and self.chk_proton.isChecked()),
            "apply_radv": bool(self.chk_radv and not self.chk_radv.isHidden() and self.chk_radv.isChecked()),
        }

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
