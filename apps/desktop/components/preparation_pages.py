"""The pages and panels the preparation sidebar builds."""

from __future__ import annotations

from collections.abc import Mapping

from bc250cc.application.system import accessory_rows
from bc250cc.infrastructure.distros.bazzite.bazzite_async_compute import (
    BAZZITE_ASYNC_COMPUTE_ICD,
)
from bc250cc.infrastructure.gpu.stack.radv_async_compute import RADV_ASYNC_LAUNCH_OPTION
from bc250cc.infrastructure.ipc.system_setup import CU_UNLOCK_THERMAL_NOTE
from PyQt6.QtCore import (
    Qt,
    QTimer,
)
from PyQt6.QtWidgets import (
    QBoxLayout,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMenu,
    QProgressBar,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)
from PyQt6.QtWidgets import QPushButton as IconButton

from ..core.feature_visibility import (
    FSR4_UI_ENABLED,
    GFX1013_FSR4_UI_ENABLED,
    HELIXSR_UI_ENABLED,
)
from ..i18n import tr, tr_format
from .buttons import WrappingButton as QPushButton
from .dashboard_widgets import (  # noqa: E402
    PreparationComponentCard,
    PreparationInfoCard,
    _AllocationTimeline,
    _FittedLineEdit,
    _HelixSRSettings,
    _label,
    _mapping,
    _MemoryOptionRow,
    _UpscalerSection,
    _UpscalingGames,
)
from .real_toolkit import (
    REAL_TOOLKIT_SCOPE,
    RealToolkitRows,
    SteamOSAlternativeRows,
    action_label,
)
from .system_setup_controls import (
    BAZZITE_MEMORY_OPTIONS,
    MEMORY_OPTIONS,
    STEAMOS_MEMORY_OPTIONS,
    VRAM_SIZE_CHOICES,
    is_bazzite_host,
    is_steamos_host,
    vram_size_label,
)
from .wheel_guard import GuardedComboBox
from .widgets import IconBadge, PillLabel, icon


class PreparationPagesMixin:
    """Methods of ``PreparationSidebar`` split out of ``dashboard_widgets``."""

    def _components_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(16, 10, 16, 10)
        layout.setSpacing(10)

        self.components_host = QWidget()
        self.components_grid = QGridLayout(self.components_host)
        self.components_grid.setContentsMargins(0, 0, 0, 0)
        self.components_grid.setHorizontalSpacing(8)
        self.components_grid.setVerticalSpacing(8)
        self.component_cards: dict[str, PreparationComponentCard] = {}
        for index, (key, title, detail) in enumerate(self.COMPONENTS):
            card = PreparationComponentCard(key, title, detail)
            if key == "board_sensors":
                card.checkbox.setChecked(False)
            card.setProperty("gamepadHorizontalIndex", index)
            card.checkbox.toggled.connect(self._sync_components)
            self.component_cards[key] = card
        self._steamos_readonly_panel()
        from .boot_parameters_ui import MastagBootParametersCard

        self.mastag_boot_card = MastagBootParametersCard()
        self.mastag_value_buttons = self.mastag_boot_card.buttons
        self.mastag_boot_card.action_requested.connect(self._forward_dependency_action)
        self.mastag_boot_card.hide()
        self._boot_panels = (
            self._bazzite_mitigations_panel(),
            self._bazzite_smt_panel(),
            self._bazzite_boot_messages_panel(),
            *self._bazzite_extra_panels(),
            self._kernel_options_panel(),
            self.mastag_boot_card,
        )
        self._boot_holder = QWidget()
        self._boot_holder.setProperty("bootPanelsHost", True)
        holder_layout = QVBoxLayout(self._boot_holder)
        holder_layout.setContentsMargins(0, 0, 0, 0)
        holder_layout.setSpacing(12)
        for boot_panel in self._boot_panels:
            holder_layout.addWidget(boot_panel)
        self._boot_holder.hide()
        if not self._standalone:
            holder_layout.addWidget(self.readonly_panel)
            layout.addWidget(self._boot_holder)
        layout.addWidget(self.components_host)
        layout.addStretch(1)
        return page

    def _boot_page(self) -> QWidget:
        page = QWidget()
        page.setProperty("bootTabPage", True)
        page.setProperty("redesignedModule", True)
        if self._standalone:
            layout = QVBoxLayout(page)
            layout.setContentsMargins(16, 14, 16, 14)
            layout.setSpacing(12)
            layout.addWidget(self._boot_holder)
            self._boot_empty = _label("Checking…", "dashboardMemoryDetail")
            layout.addWidget(self._boot_empty)
            layout.addStretch(1)
        return page

    def _memory_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(14, 12, 14, 10)
        layout.setSpacing(8)
        layout.addWidget(self._build_memory_panel())
        layout.addStretch(1)
        return page

    def _build_memory_panel(self) -> QFrame:
        self.memory_panel = QFrame()
        memory_layout = QVBoxLayout(self.memory_panel)
        memory_layout.setContentsMargins(0, 0, 0, 0)
        memory_layout.setSpacing(16)

        panel_header = QHBoxLayout()
        panel_header.setSpacing(10)
        header_copy = QVBoxLayout()
        header_copy.setSpacing(3)
        header_copy.addWidget(_label("Memory & Swap", "dashboardCardTitle"))
        self.memory_detail = _label("Not detected", "dashboardCardSubtitle")
        header_copy.addWidget(self.memory_detail)
        panel_header.addLayout(header_copy, 1)
        self.memory_status_button = QPushButton(tr("View detailed status"))
        self.memory_status_button.setProperty("dashboardCardAction", True)
        self.memory_status_button.setIcon(icon("terminal_blue"))
        self.memory_status_button.setToolTip(
            tr("Opens a full technical report of the current memory and swap state in the built-in terminal.")
        )
        self.memory_status_button.clicked.connect(self._show_memory_status_report)
        panel_header.addWidget(self.memory_status_button, 0, Qt.AlignmentFlag.AlignTop)
        memory_layout.addLayout(panel_header)

        summary = QGridLayout()
        summary.setContentsMargins(0, 0, 0, 0)
        summary.setHorizontalSpacing(10)
        summary.setVerticalSpacing(10)
        self.memory_ram_tile = self._memory_summary_tile("Physical RAM", "—")
        self.memory_zram_tile = self._memory_summary_tile("ZRAM", "—")
        self.memory_backing_tile = self._memory_summary_tile("Disk swap", "—")
        self.memory_zswap_tile = self._memory_summary_tile("ZSWAP", "—")
        for column, tile in enumerate(
            (
                self.memory_ram_tile,
                self.memory_zram_tile,
                self.memory_backing_tile,
                self.memory_zswap_tile,
            )
        ):
            summary.addWidget(tile, 0, column)
            summary.setColumnStretch(column, 1)
        memory_layout.addLayout(summary)
        columns = QHBoxLayout()
        memory_layout.addLayout(columns)

        # ---- Swap and compression ----
        swap_card, swap_layout, swap_header = self._memory_card(
            "memory_green", "green_soft", "Swap and compression"
        )
        self.memory_swap_card = swap_card
        self.memory_scope = PillLabel("Bazzite only", "gray")
        swap_header.addWidget(self.memory_scope)

        self.memory_option_rows_host = QWidget()
        self.memory_option_rows_layout = QVBoxLayout(self.memory_option_rows_host)
        self.memory_option_rows_layout.setContentsMargins(0, 0, 0, 0)
        self.memory_option_rows_layout.setSpacing(8)
        self.memory_option_rows: list[_MemoryOptionRow] = []
        swap_layout.addWidget(self.memory_option_rows_host)

        self.memory_swap_target_label = _label(
            "Swapfile location", "dashboardMemoryControlLabel"
        )
        self.memory_swap_target_combo = GuardedComboBox()
        self.memory_swap_target_combo.setProperty("dashboardMemoryCombo", True)
        self.memory_swap_target_combo.addItem(tr("Default (/var/lib)"), "")
        swap_layout.addWidget(self.memory_swap_target_label)
        swap_layout.addWidget(self.memory_swap_target_combo)
        self.memory_swap_target_label.hide()
        self.memory_swap_target_combo.hide()

        self.memory_zram_warning_frame = QFrame()
        self.memory_zram_warning_frame.setProperty("dashboardMemoryNote", True)
        self.memory_zram_warning_frame.setProperty("tone", "orange")
        warning_row = QHBoxLayout(self.memory_zram_warning_frame)
        warning_row.setContentsMargins(10, 8, 10, 8)
        warning_row.setSpacing(8)
        warning_row.addWidget(IconBadge("warning_orange", "orange_soft", 32))
        self.memory_zram_warning = _label("", "dashboardMemoryWarning")
        self.memory_zram_warning.setWordWrap(True)
        warning_row.addWidget(self.memory_zram_warning, 1)
        self.memory_zram_warning_frame.hide()
        swap_layout.addWidget(self.memory_zram_warning_frame)

        usage_row = QHBoxLayout()
        usage_row.setSpacing(8)
        self.memory_swap_usage_bar = QProgressBar()
        self.memory_swap_usage_bar.setProperty("dashboardMemoryUsage", True)
        self.memory_swap_usage_bar.setTextVisible(False)
        self.memory_swap_usage_bar.setRange(0, 100)
        self.memory_swap_usage_bar.setFixedHeight(6)
        usage_row.addWidget(self.memory_swap_usage_bar, 1)
        self.memory_swap_usage_label = _label("", "dashboardMemoryDetail", wrap=False)
        usage_row.addWidget(self.memory_swap_usage_label)
        self.memory_usage_row = usage_row
        self.memory_swap_usage_bar.hide()
        self.memory_swap_usage_label.hide()
        swap_layout.addLayout(usage_row)

        self.memory_policy_combo = GuardedComboBox()
        self.memory_policy_combo.setProperty("dashboardMemoryCombo", True)
        tools = getattr(self, "_tools", {})
        options = (BAZZITE_MEMORY_OPTIONS if is_bazzite_host(tools)
                   else STEAMOS_MEMORY_OPTIONS if is_steamos_host(tools) else MEMORY_OPTIONS)
        for label, value in options:
            self.memory_policy_combo.addItem(tr(label), value)
        # The combo stays the real, tested source of truth for the selected
        # policy; _MemoryOptionRow is only its on-screen presentation.
        self.memory_policy_combo.hide()
        swap_actions = QHBoxLayout()
        swap_actions.addStretch(1)
        self.memory_swap_apply_button = QPushButton(tr("Apply Swap"))
        self.memory_swap_apply_button.setProperty("dashboardCardAction", True)
        self.memory_swap_apply_button.clicked.connect(self._request_memory_swap)
        swap_actions.addWidget(self.memory_swap_apply_button)
        swap_layout.addLayout(swap_actions)
        columns.addWidget(swap_card, 3, Qt.AlignmentFlag.AlignTop)

        # ---- TTM + VRAM ----
        gpu_column = QVBoxLayout()
        gpu_column.setSpacing(16)
        columns.addLayout(gpu_column, 2)

        ttm_card, ttm_layout, _ttm_header = self._memory_card(
            "gpu_purple", "purple_soft", "Dynamic GPU Memory Limit (TTM)"
        )
        self.memory_ttm_card = ttm_card
        self.memory_ttm_readout = _label("—", "metricTileValue", wrap=False)
        ttm_layout.addWidget(self.memory_ttm_readout)
        # What the next boot will use, from the state Game Mode shares.
        self.memory_ttm_state = _label("", "dashboardMemoryDetail")
        ttm_layout.addWidget(self.memory_ttm_state)
        self.ttm_limit_combo = GuardedComboBox()
        self.ttm_limit_combo.setProperty("dashboardMemoryCombo", True)
        self.ttm_limit_combo.addItem(tr("Keep current TTM limit"), 0)
        self.ttm_limit_combo.addItem(tr("Kernel default (remove BC250 TTM limit)"), -1)
        for target in (8, 10, 12, 14):
            self.ttm_limit_combo.addItem(
                tr_format("Limit GPU allocations to {size} GiB", size=target), target
            )
        self.ttm_limit_combo.hide()
        self.ttm_limit_combo.currentIndexChanged.connect(self._update_ttm_readout)
        self.memory_ttm_timeline = _AllocationTimeline(self.ttm_limit_combo)
        ttm_layout.addWidget(self.memory_ttm_timeline)
        ttm_layout.addWidget(
            _label(
                "TTM limits managed GPU pages; it is not a guaranteed VRAM reservation.",
                "dashboardMemoryDetail",
            )
        )
        self.memory_ttm_apply_button = QPushButton(tr("Apply TTM"))
        self.memory_ttm_apply_button.setProperty("dashboardCardAction", True)
        self.memory_ttm_apply_button.clicked.connect(self._request_memory_ttm)
        ttm_layout.addWidget(self.memory_ttm_apply_button)
        gpu_column.addWidget(ttm_card)

        vram_card, vram_layout, _vram_header = self._memory_card(
            "vram_gray", "cyan_soft", "VRAM size (UMA_SIZE)"
        )
        self.memory_vram_card = vram_card
        self.memory_vram_readout = _label("—", "metricTileValue", wrap=False)
        vram_layout.addWidget(self.memory_vram_readout)
        self._tools_snapshot: Mapping[str, object] = dict(getattr(self, "_tools", {}))
        self.vram_size_combo = GuardedComboBox()
        self.vram_size_combo.setProperty("dashboardMemoryCombo", True)
        self.vram_size_combo.addItem(tr("Keep current VRAM size"), 0)
        for target in VRAM_SIZE_CHOICES:
            self.vram_size_combo.addItem(vram_size_label(target), target)
        self.vram_size_combo.hide()
        self.vram_size_combo.currentIndexChanged.connect(self._update_vram_control)
        self.memory_vram_timeline = _AllocationTimeline(self.vram_size_combo)
        vram_layout.addWidget(self.memory_vram_timeline)
        self.vram_apply_button = QPushButton(tr("Apply VRAM"))
        self.vram_apply_button.setProperty("dashboardCardAction", True)
        self.vram_apply_button.clicked.connect(self._request_vram_apply)
        vram_layout.addWidget(self.vram_apply_button)
        gpu_column.addWidget(vram_card)
        gpu_column.addStretch(1)

        self._sync_memory_option_rows()
        self._update_ttm_readout()
        self._update_vram_readout()
        self._arrange_memory_workspace(memory_layout)
        self.couch_memory_card = PreparationInfoCard(
            "Couch 250 memory profiles",
            "Save, apply or restore UMA, GTT, ZRAM and boot settings together.",
            scope_text="CachyOS · GRUB",
        )
        self.couch_memory_button = self.couch_memory_card.add_action(
            "Memory profiles", {"action": "couch_memory", "governor": ""}
        )
        self.couch_launcher_button = self.couch_memory_card.add_action(
            "Open Couch 250 launcher", {"action": "couch_launcher"}
        )
        self.couch_memory_card.action_requested.connect(self._forward_dependency_action)
        self.couch_memory_card.hide()
        memory_layout.addWidget(self.couch_memory_card)
        return self.memory_panel

    def _arrange_memory_workspace(self, memory_layout: QVBoxLayout) -> None:
        """Lay the panel out as the Fans page: a table of memory, an editor beside it.

        Everything built above stays built and fed; what the workspace does
        not show waits in a hidden holder, so the render code can keep
        writing to it.
        """
        from .memory_workspace import MemoryWorkspace

        holder = QWidget(self.memory_panel)
        holder.hide()
        holder_layout = QVBoxLayout(holder)
        while memory_layout.count():
            item = memory_layout.takeAt(0)
            if item.widget() is not None:
                holder_layout.addWidget(item.widget())
            elif item.layout() is not None:
                holder_layout.addLayout(item.layout())
        self._memory_holder = holder
        self.memory_workspace = MemoryWorkspace(self)
        memory_layout.addWidget(self.memory_workspace)

    def _build_memory_status_report(self) -> str:
        """Compose the human-readable report shown in the embedded terminal.

        Pulled entirely from the state already cached for the on-screen
        tiles/combos, so opening it never waits on the privileged helper or
        touches the system — it is read-only by construction.
        """
        tools = _mapping(self._tools_snapshot) or _mapping(self._tools)
        setup = _mapping(tools.get("system_setup"))
        memory = _mapping(setup.get("memory"))
        runtime = _mapping(tools.get("memory_runtime"))
        host_label = (
            "Bazzite" if is_bazzite_host(tools)
            else "SteamOS" if is_steamos_host(tools)
            else tr("Generic Linux host")
        )

        physical = self._report_gib(runtime.get("physical_ram_bytes"), default=tr("unknown"))
        zram_active = bool(runtime.get("zram_active"))
        zram_line = (
            self._report_gib(runtime.get("zram_total_bytes"), default=tr("unknown"))
            if zram_active else tr("Disabled")
        )
        backing_line = tr("Active") if runtime.get("backing_swap_active") else tr("None")
        zswap_line = tr("Active") if runtime.get("zswap_enabled") is True else tr("Disabled")
        # Which compressor each one really uses, read from the kernel.
        zram_algorithms = [str(name) for name in runtime.get("zram_algorithms") or () if name]
        if zram_active and zram_algorithms:
            zram_line = f"{zram_line} · {', '.join(zram_algorithms)}"
        zswap_compressor = str(runtime.get("zswap_compressor") or "")
        if runtime.get("zswap_enabled") is True and zswap_compressor:
            zswap_line = f"{zswap_line} · {zswap_compressor}"
        ttm_bytes = runtime.get("ttm_limit_bytes")
        ttm_line = (
            self._report_gib(ttm_bytes, default=tr("unknown"))
            if isinstance(ttm_bytes, (int, float)) and ttm_bytes
            else tr("Kernel default (no BC250 limit set)")
        )

        used_bytes = memory.get("swap_used_bytes")
        swap_active = bool(memory.get("swap_active"))
        usage_line = (
            tr_format(
                "{used} in use",
                used=self._report_gib(used_bytes, default=tr("unknown")),
            )
            if swap_active and isinstance(used_bytes, (int, float))
            else tr("Not in use right now")
        )
        configured_id = str(memory.get("configured_policy") or "")
        # The policy's own label from the list ("Advanced · ZSWAP + 32 GiB
        # swapfile"), not its id; the id when the list does not offer it.
        policy_combo, ttm_combo = self.memory_policy_combo, self.ttm_limit_combo
        find = getattr(policy_combo, "findData", None)
        index = find(configured_id) if configured_id and find else -1
        configured_policy = (
            self.memory_policy_combo.itemText(index) if index >= 0 and configured_id != "preserve"
            else configured_id or tr("none applied yet")
        )
        reboot_pending = any(
            memory.get(key)
            for key in ("restore_pending", "zram_pending", "zram_restore_pending", "zswap_pending")
        )

        selected_policy = self.memory_policy_combo.currentText()
        selected_ttm = self.ttm_limit_combo.currentText()
        # "Keep current" says what is kept, so a choice just applied does not
        # read as if nothing had been picked.
        policy_data = getattr(policy_combo, "currentData", lambda: None)()
        ttm_data = getattr(ttm_combo, "currentData", lambda: None)()
        if policy_data == "preserve" and configured_id not in {"", "preserve"}:
            selected_policy = f"{selected_policy} ({configured_policy})"
        if ttm_data == 0 and isinstance(ttm_bytes, (int, float)) and ttm_bytes:
            selected_ttm = f"{selected_ttm} ({ttm_line})"
        selected_vram = self.vram_size_combo.currentText()

        lines: list[str] = []
        lines += self._report_banner(tr("BC250 CONTROL CENTER - MEMORY & SWAP STATUS"))

        lines += self._report_heading(tr("Current state"))
        lines.append(self._report_field(tr("Detected system"), host_label))
        lines.append(self._report_field(tr("Physical RAM"), physical))
        lines.append("")
        lines.append(self._report_field(tr("ZRAM (compressed RAM swap)"), zram_line))
        lines.append(self._report_field(tr("Disk swap (swapfile on disk)"), backing_line))
        lines.append(self._report_field(tr("ZSWAP (compressed cache before swap)"), zswap_line))
        lines.append(self._report_field(tr("Swap usage right now"), usage_line))
        lines.append("")
        lines.append(self._report_field(tr("Active swap policy"), tr(configured_policy)))
        lines.append(self._report_field(tr("GPU memory limit (TTM) applied"), ttm_line))
        if reboot_pending:
            lines.append("")
            lines += self._report_paragraph(
                tr("[!] A change is saved but needs a REBOOT before it takes full effect.")
            )

        lines += self._report_heading(tr("Selected in the UI (not applied yet)"))
        lines.append(self._report_field(tr("Swap option"), selected_policy))
        lines.append(self._report_field(tr("TTM limit"), selected_ttm))
        lines.append(self._report_field(tr("VRAM size"), selected_vram))
        lines.append("")
        lines += self._report_paragraph(
            tr(
                "Nothing above changes anything by itself: press \"Apply Swap\", "
                "\"Apply TTM\" or \"Apply VRAM\" in the dashboard to actually apply it."
            )
        )
        return "\n".join(lines)

    def _kernel_options_panel(self) -> QFrame:
        """mitigations=off, nosmt and the kernel's CU unlock for mutable distributions.

        Bazzite keeps its own mitigations card, so this panel only appears
        where the protected helper reports a Limine, GRUB, grubby or SteamOS
        boot configuration it can manage. SteamOS has no CU unlock row.
        """
        panel = QFrame()
        self.kernel_options_panel = panel
        panel.setProperty("bootFlatSection", True)
        panel.setProperty("upscalingGames", True)
        panel.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

        body = QVBoxLayout(panel)
        body.setContentsMargins(0, 2, 0, 4)
        body.setSpacing(10)

        table = QFrame()
        table.setProperty("gameTable", True)
        grid = QGridLayout(table)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setHorizontalSpacing(16)
        grid.setVerticalSpacing(0)
        grid.setColumnStretch(0, 5)
        grid.setColumnStretch(1, 4)
        grid.setColumnStretch(2, 0)
        grid.setColumnStretch(3, 0)
        body.addWidget(table)

        table_head = QFrame()
        table_head.setProperty("gameTableHead", True)
        grid.addWidget(table_head, 0, 0, 1, 4)
        for col, col_text in enumerate(("Option", "Kernel argument")):
            h_lbl = QLabel(tr(col_text))
            h_lbl.source_text = col_text  # type: ignore[attr-defined]
            h_lbl.setProperty("gameColumn", True)
            h_lbl.setContentsMargins(14 if col == 0 else 0, 0, 0, 0)
            grid.addWidget(h_lbl, 0, col)

        self.kernel_option_controls: dict[str, tuple[QLabel, PillLabel, QPushButton]] = {}
        self.kernel_option_params: dict[str, QLabel] = {}
        self.kernel_option_grid = grid
        self.kernel_option_rows: dict[str, int] = {}
        self.kernel_option_rules: dict[str, QFrame] = {}

        for index, (option, title, _disable, _restore) in enumerate(self.KERNEL_OPTION_ROWS):
            row = 1 + index * 2
            if index:
                rule = QFrame()
                rule.setProperty("instrumentHairline", True)
                rule.setFixedHeight(1)
                grid.addWidget(rule, row - 1, 0, 1, 4)
                self.kernel_option_rules[option] = rule
            name = _label(title, "gameName", wrap=False)
            name.setContentsMargins(14, 8, 0, 8)
            param_lbl = QLabel(option)
            param_lbl.setProperty("i18nLiteral", True)
            param_lbl.setProperty("engineVersion", True)
            pill = PillLabel("Checking", "gray")
            pill.setMinimumWidth(self._KERNEL_STATE_WIDTH)
            button = QPushButton(tr(_disable))
            button.setProperty("dashboardCardAction", True)
            button.setProperty("compactAction", True)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.setMinimumWidth(self._KERNEL_ACTION_WIDTH)
            button.setSizePolicy(QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed)
            tip_source = self.KERNEL_OPTION_TOOLTIPS.get(option, "")
            if tip_source:
                button.setToolTip(tr(tip_source))
                button.setProperty("i18nSourceToolTip", tip_source)
            button.clicked.connect(lambda _checked=False, value=option: self._request_kernel_option(value))
            button_margins = QWidget()
            if tip_source:
                button_margins.setToolTip(tr(tip_source))
                button_margins.setProperty("i18nSourceToolTip", tip_source)
            btn_box = QHBoxLayout(button_margins)
            btn_box.setContentsMargins(0, 6, 14, 6)
            btn_box.addWidget(button)
            button._row_host = button_margins  # type: ignore[attr-defined]

            grid.addWidget(name, row, 0, Qt.AlignmentFlag.AlignVCenter)
            grid.addWidget(param_lbl, row, 1, Qt.AlignmentFlag.AlignVCenter)
            grid.addWidget(pill, row, 2, Qt.AlignmentFlag.AlignVCenter)
            grid.addWidget(button_margins, row, 3, Qt.AlignmentFlag.AlignVCenter)
            grid.setRowMinimumHeight(row, self._KERNEL_ROW_HEIGHT)
            self.kernel_option_rows[option] = row
            self.kernel_option_controls[option] = (name, pill, button)
            self.kernel_option_params[option] = param_lbl

        # Said once, under the rows, and only while the unlock row is shown.
        self.kernel_cu_note = _label(
            "The kernel unlocks the compute units itself, so umr and the CU live manager are not needed: turn the live manager's boot service off so only one of them sets the CUs. If your board has a damaged CU pair, not all 40 will work; mask the pair with amdgpu.disable_cu (see the linux-cachyos-bc250 README). Applies at the next boot.",
            "sectionSubtitle",
        )
        self.kernel_cu_note.setWordWrap(True)
        self.kernel_cu_note.hide()
        body.addWidget(self.kernel_cu_note)
        # Power and heat are the real cost of the extra units, so they are said
        # next to the unlock and not only when it is confirmed.
        self.kernel_cu_heat = _label(CU_UNLOCK_THERMAL_NOTE, "sectionSubtitle")
        self.kernel_cu_heat.setWordWrap(True)
        self.kernel_cu_heat.hide()
        body.addWidget(self.kernel_cu_heat)
        self.smt_live_grid_row = 1 + len(self.KERNEL_OPTION_ROWS) * 2
        row = self.smt_live_grid_row
        self.smt_live_rule = QFrame()
        self.smt_live_rule.setProperty("instrumentHairline", True)
        self.smt_live_rule.setFixedHeight(1)
        grid.addWidget(self.smt_live_rule, row - 1, 0, 1, 4)
        self.smt_live_label = _label("SMT right now", "gameName", wrap=False)
        self.smt_live_label.setContentsMargins(14, 8, 0, 8)
        grid.addWidget(self.smt_live_label, row, 0, Qt.AlignmentFlag.AlignVCenter)
        self.smt_live_scope = _label("Current session", "engineVersion", wrap=False)
        grid.addWidget(self.smt_live_scope, row, 1, Qt.AlignmentFlag.AlignVCenter)
        self.smt_live_pill = PillLabel("Checking", "gray")
        self.smt_live_pill.setMinimumWidth(self._KERNEL_STATE_WIDTH)
        grid.addWidget(self.smt_live_pill, row, 2, Qt.AlignmentFlag.AlignVCenter)
        self.smt_live_pill.hide()
        self.smt_live_row = QWidget()
        live = QHBoxLayout(self.smt_live_row)
        live.setContentsMargins(0, 6, 14, 6)
        self.smt_live_button = QPushButton(tr("Turn SMT off now"))
        self.smt_live_button.setProperty("dashboardCardAction", True)
        self.smt_live_button.setProperty("compactAction", True)
        self.smt_live_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.smt_live_button.setMinimumWidth(self._KERNEL_ACTION_WIDTH)
        self.smt_live_button.setSizePolicy(QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed)
        tip = "Switches simultaneous multithreading (SMT) on or off right now without rebooting. Not saved for future boots."
        self.smt_live_button.setToolTip(tr(tip))
        self.smt_live_button.setProperty("i18nSourceToolTip", tip)
        self.smt_live_button.clicked.connect(self._request_smt_live)
        live.addWidget(self.smt_live_button)
        grid.addWidget(self.smt_live_row, row, 3, Qt.AlignmentFlag.AlignVCenter)
        self._smt_live_target = "off"
        self._show_smt_live(False)
        self._kernel_options_state: dict[str, object] = {}
        panel.hide()
        return panel

    def _compatibility_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(14, 12, 14, 10)
        layout.setSpacing(8)

        self.compatibility_filter_panel = QFrame()
        self.compatibility_filter_panel.setProperty(
            "dashboardCompatibilityFilter", True
        )
        filter_layout = QHBoxLayout(self.compatibility_filter_panel)
        filter_layout.setContentsMargins(12, 8, 12, 8)
        filter_layout.setSpacing(8)
        filter_layout.addWidget(
            _label("Show compatibility for", "dashboardCompatibilityLabel", wrap=False)
        )
        self.compatibility_filter = GuardedComboBox()
        self.compatibility_filter.setProperty("dashboardMemoryCombo", True)
        self.compatibility_filter.setProperty("gamepadEntry", True)
        self.compatibility_filter.setMinimumWidth(0)
        self.compatibility_filter.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed
        )
        self.compatibility_filter.setAccessibleName(
            tr("Compatibility distribution filter")
        )
        self.compatibility_filter.setToolTip(
            tr(
                "The detected distribution is selected by default. Your last filter is remembered."
            )
        )
        self.compatibility_filter_entries = (
            ("Detected system", "detected"),
            ("All distributions", "all"),
            ("SteamOS", "steamos"),
            ("Bazzite", "bazzite"),
            ("Arch Linux / CachyOS / Manjaro", "arch"),
            ("Fedora", "fedora"),
            ("Ubuntu / Debian", "debian"),
            ("Other distributions", "other"),
        )
        for label, identifier in self.compatibility_filter_entries:
            self.compatibility_filter.addItem(tr(label), identifier)
        stored_filter = str(
            self._settings.value("compatibility/distribution_filter", "detected")
            or "detected"
        )
        selected_index = self.compatibility_filter.findData(stored_filter)
        self.compatibility_filter.setCurrentIndex(max(0, selected_index))
        self.compatibility_filter.currentIndexChanged.connect(
            self._compatibility_filter_changed
        )
        filter_layout.addWidget(self.compatibility_filter, 1)
        layout.addWidget(self.compatibility_filter_panel)
        # The distribution filter stays wired (settings, tests, and the
        # "detected" default all still go through it) but is not shown: it
        # sat above every card fighting for attention, and "detected" is
        # already the right choice for the one system this window is on.
        self.compatibility_filter_panel.hide()
        self.acpi_card = PreparationInfoCard(
            "CPU power management · ACPI",
            "Upstream CPU idle and frequency tables. The original boot entry remains available for recovery.",
            scope_text="Validated · Arch / CachyOS / Manjaro",
            status_text="Not installed",
        )
        self.acpi_card.action_requested.connect(self._forward_dependency_action)
        self.acpi_detail = self.acpi_card.detail
        self.acpi_status = self.acpi_card.status
        self.acpi_install_button = self.acpi_card.add_action(
            "Install correction", {"action": "acpi-install"}
        )
        self.acpi_update_button = self.acpi_card.add_action(
            "Update correction", {"action": "acpi-update"}
        )
        self.acpi_remove_button = self.acpi_card.add_action(
            "Uninstall", {"action": "acpi-uninstall"}, danger=True
        )
        self.acpi_check_button = self.acpi_card.add_action(
            "Check status", {"action": "acpi-status"}
        )
        self.acpi_upstream_button = self.acpi_card.add_action(
            "Open upstream project", {"action": "acpi_upstream"}
        )
        self.acpi_install_button.setEnabled(False)
        self.acpi_update_button.setEnabled(False)
        self.acpi_update_button.setVisible(False)
        self.acpi_remove_button.setEnabled(False)
        layout.addWidget(self.acpi_card)
        self._build_pacman_lock_card(layout)
        self._build_kernel_headers_card(layout)
        self.cyan_card = PreparationInfoCard(
            "Cyan Skillfish Governor",
            "Recommended GPU governor. Supports SMU or patched-kernel controls, selectable load monitoring and D-Bus ranges.",
            action_text="Install / update",
            payload={"action": "prepare", "governor": "cyan-skillfish-governor-smu"},
            secondary_action_text="Uninstall",
            secondary_payload={
                "action": "remove",
                "governor": "cyan-skillfish-governor-smu",
            },
            scope_text="Arch · Fedora · Debian/Ubuntu · Bazzite",
            status_text="Not installed",
        )
        self.oberon_card = PreparationInfoCard(
            "Oberon Governor",
            "Alternative YAML-based backend. GPU telemetry repair remains a separate compatibility step.",
            action_text="Install / update",
            payload={"action": "prepare", "governor": "oberon-governor"},
            secondary_action_text="Uninstall",
            secondary_payload={"action": "remove", "governor": "oberon-governor"},
            scope_text="Alternative backend",
            status_text="Not installed",
        )
        # Where each governor comes from, as every other compatibility tool says.
        self.cyan_card.add_action("Open upstream project", {"action": "cyan_upstream", "governor": ""})
        self.oberon_card.add_action("Open upstream project", {"action": "oberon_upstream", "governor": ""})
        for card in (self.cyan_card, self.oberon_card):
            card.action_requested.connect(self._forward_dependency_action)
            layout.addWidget(card)
        self.gfx_card = PreparationInfoCard(
            "GFX1013 async compute",
            "Kernel and Mesa must be matched. The interface enables installation only on a reviewed distribution path.",
            scope_text="Detecting distribution",
            status_text="Checking",
        )
        self.gfx_primary_button = self.gfx_card.add_action(
            "Open upstream project", {"action": "gfx1013_upstream", "governor": ""}
        )
        self.gfx_secondary_button = self.gfx_card.add_action(
            "Open upstream project", {"action": "gfx1013_upstream", "governor": ""}
        )
        self.gfx_tertiary_button = self.gfx_card.add_action(
            "Open upstream project", {"action": "gfx1013_upstream", "governor": ""}
        )
        self.gfx_quaternary_button = self.gfx_card.add_action(
            "Open upstream project", {"action": "gfx1013_upstream", "governor": ""}
        )
        self.gfx_quinary_button = self.gfx_card.add_action(
            "Open upstream project",
            {"action": "gfx1013_upstream", "governor": ""},
            danger=True,
        )
        self.gfx_secondary_button.hide()
        self.gfx_tertiary_button.hide()
        self.gfx_tertiary_button.setEnabled(GFX1013_FSR4_UI_ENABLED)
        self.gfx_quaternary_button.hide()
        self.gfx_quinary_button.hide()
        self.gfx_card.primary_button = self.gfx_primary_button
        self.gfx_card.secondary_button = self.gfx_secondary_button
        self.gfx_card.action_requested.connect(self._forward_dependency_action)
        self.steamos_graphics_state = QFrame()
        self.steamos_graphics_state.setProperty("dashboardCompatibilityState", True)
        steamos_state_layout = QHBoxLayout(self.steamos_graphics_state)
        steamos_state_layout.setContentsMargins(9, 6, 9, 6)
        steamos_state_layout.setSpacing(8)
        self.steamos_kernel_status = PillLabel("Not installed", "gray")
        self.steamos_radv_status = PillLabel("Not installed", "gray")
        self.steamos_fsr4_status = PillLabel("Not installed", "gray")
        steamos_graphics_rows = [
            ("Kernel / AMDGPU", self.steamos_kernel_status),
            ("Mesa / RADV", self.steamos_radv_status),
        ]
        if GFX1013_FSR4_UI_ENABLED:
            steamos_graphics_rows.append(
                ("FSR4 per game", self.steamos_fsr4_status)
            )
        for label, pill in steamos_graphics_rows:
            steamos_state_layout.addWidget(
                _label(label, "dashboardCompatibilityLabel", wrap=False)
            )
            steamos_state_layout.addWidget(pill)
        steamos_state_layout.addStretch(1)
        self.gfx_card.layout().insertWidget(2, self.steamos_graphics_state)
        self.steamos_graphics_state.hide()
        self.steamos_fsr4_launch_row = QFrame()
        self.steamos_fsr4_launch_row.setProperty("fsr4LaunchOption", True)
        steamos_fsr4_launch_layout = QHBoxLayout(self.steamos_fsr4_launch_row)
        steamos_fsr4_launch_layout.setContentsMargins(8, 5, 6, 5)
        steamos_fsr4_launch_layout.setSpacing(7)
        steamos_fsr4_launch_layout.addWidget(
            _label("Steam launch option", "dashboardCompatibilityLabel", wrap=False)
        )
        steamos_fsr4_launch_layout.addStretch(1)
        self.steamos_fsr4_copy_button = IconButton("⧉")
        self.steamos_fsr4_copy_button.setProperty("fsr4LaunchCopy", True)
        self.steamos_fsr4_copy_button.setFixedSize(30, 30)
        self.steamos_fsr4_copy_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.steamos_fsr4_copy_button.setAccessibleName(
            tr("Copy Steam launch option")
        )
        self.steamos_fsr4_copy_button.setToolTip(tr("Copy Steam launch option"))
        self.steamos_fsr4_copy_restore_timer = QTimer(self.steamos_fsr4_copy_button)
        self.steamos_fsr4_copy_restore_timer.setSingleShot(True)
        self.steamos_fsr4_copy_restore_timer.timeout.connect(
            self._restore_steamos_fsr4_copy_button
        )
        self.steamos_fsr4_copy_button.clicked.connect(
            self._copy_steamos_fsr4_launch_option
        )
        steamos_fsr4_launch_layout.addWidget(self.steamos_fsr4_copy_button)
        if GFX1013_FSR4_UI_ENABLED:
            self.gfx_card.layout().insertWidget(3, self.steamos_fsr4_launch_row)
        self.steamos_fsr4_launch_row.hide()
        self._steamos_fsr4_launch_option = ""
        # Always-on is off by default after install: without it, async compute
        # only applies to processes launched with VK_DRIVER_FILES set, so the
        # enable command and the per-game launch option both need a quick copy.
        # The value is upstream's own driver_files(): the patched 64-bit ICD,
        # the stock 32-bit one for Proton's helpers, and llvmpipe as the only
        # Vulkan left should amdgpu ever fail to load.
        self._bazzite_async_enable_command = "sudo bc250-async-compute always enable"
        self._bazzite_async_launch_option = (
            f"VK_DRIVER_FILES={BAZZITE_ASYNC_COMPUTE_ICD}:"
            "/usr/share/vulkan/icd.d/radeon_icd.i686.json:"
            "/usr/share/vulkan/icd.d/lvp_icd.x86_64.json %command%"
        )
        self.bazzite_enable_row, self.bazzite_enable_copy_button = self._copy_row(
            "Always-on enable command", "Copy enable command",
            lambda: self._bazzite_async_enable_command,
        )
        self.bazzite_launch_row, self.bazzite_launch_copy_button = self._copy_row(
            "Per-game launch option", "Copy launch option",
            lambda: self._bazzite_async_launch_option,
        )
        # The Arch/Fedora route's own per-game option: the same patched RADV
        # for one game, when the session does not use it (switched off, or
        # not logged out yet, or Steam started without the session variable).
        self.radv_launch_row, self.radv_launch_copy_button = self._copy_row(
            "Per-game launch option", "Copy launch option",
            lambda: RADV_ASYNC_LAUNCH_OPTION,
        )
        # Above the action buttons, whichever optional rows came before.
        gfx_layout = self.gfx_card.layout()
        actions_index = gfx_layout.indexOf(self.gfx_card.actions_panel)
        gfx_layout.insertWidget(actions_index, self.radv_launch_row)
        gfx_layout.insertWidget(actions_index, self.bazzite_launch_row)
        gfx_layout.insertWidget(actions_index, self.bazzite_enable_row)
        layout.addWidget(self.gfx_card)
        self._build_directmesh_card()
        layout.addWidget(self.directmesh_card)
        self.steamos_proton_card = PreparationInfoCard(
            "Proton · SteamOS Real Toolkit",
            action_label('proton-install'),
            scope_text=REAL_TOOLKIT_SCOPE,
            status_text="Optional",
        )
        for action, label in (
            ("install", "Install / update"),
            ("status", "Check Proton"),
            ("uninstall", "Remove Proton"),
        ):
            self.steamos_proton_card.add_action(
                label, {"action": f"steamos_proton_{action}", "governor": ""},
                danger=action == "uninstall",
            )
        self.steamos_proton_card.action_requested.connect(self._forward_dependency_action)
        self.steamos_proton_card.hide()
        self.steamos_proton_card.setEnabled(False)
        layout.addWidget(self.steamos_proton_card)
        # Provider components are ordinary rows of their topic, each marked with
        # the provider it comes from; the pages below place them.
        self.real_toolkit_rows = RealToolkitRows()
        self.steamos_alternative_rows = SteamOSAlternativeRows()
        for rows in (self.real_toolkit_rows, self.steamos_alternative_rows):
            rows.action_requested.connect(self._forward_dependency_action)
            rows.set_visible(False)
            rows.set_enabled(False)
        self.cachyos_stack_card = PreparationInfoCard(
            "Arch / CachyOS BC-250 graphics stack · includes GFX1013 fix",
            "MastaG's matched kernel and Mesa/RADV include the GFX1013 async-compute fix. They can be installed separately or together; the current kernel stays as a boot fallback.",
            scope_text="Arch Linux · CachyOS",
            status_text="Checking",
        )
        cachyos_state = QFrame()
        cachyos_state.setProperty("dashboardCompatibilityState", True)
        cachyos_state_layout = QHBoxLayout(cachyos_state)
        cachyos_state_layout.setContentsMargins(9, 6, 9, 6)
        cachyos_state_layout.setSpacing(10)
        cachyos_state_layout.addWidget(
            _label("Kernel", "dashboardCompatibilityLabel", wrap=False)
        )
        self.cachyos_kernel_status = PillLabel("Not installed", "gray")
        cachyos_state_layout.addWidget(self.cachyos_kernel_status)
        cachyos_state_layout.addSpacing(8)
        cachyos_state_layout.addWidget(
            _label("Mesa / RADV", "dashboardCompatibilityLabel", wrap=False)
        )
        self.cachyos_mesa_status = PillLabel("Not installed", "gray")
        cachyos_state_layout.addWidget(self.cachyos_mesa_status)
        cachyos_state_layout.addSpacing(8)
        cachyos_state_layout.addWidget(
            _label("Proton BC-250", "dashboardCompatibilityLabel", wrap=False)
        )
        self.cachyos_proton_status = PillLabel("Not installed", "gray")
        cachyos_state_layout.addWidget(self.cachyos_proton_status)
        cachyos_state_layout.addStretch(1)
        self.cachyos_stack_card.layout().insertWidget(2, cachyos_state)
        # Which kernel is running, whether it is the BC-250 one, and what
        # stays behind as the boot fallback.
        self.cachyos_kernel_detail = _label("", "dashboardCompatibilityLabel", wrap=True)
        self.cachyos_stack_card.layout().insertWidget(3, self.cachyos_kernel_detail)
        self.cachyos_dependency_note = QLabel("")
        self.cachyos_dependency_note.setWordWrap(True)
        self.cachyos_dependency_note.hide()
        self.cachyos_stack_card.layout().addWidget(self.cachyos_dependency_note)
        self.cachyos_pahole_button = self.cachyos_stack_card.add_action(
            "Prepare dependencies", {"action": "cachyos_bc250_pahole", "governor": ""}
        )
        self.cachyos_pahole_button.hide()
        self.cachyos_kernel_button = self.cachyos_stack_card.add_action(
            "Install kernel", {"action": "cachyos_bc250_kernel", "governor": ""}
        )
        self.cachyos_mesa_git_button = self.cachyos_stack_card.add_action(
            "Install Mesa Git (experimental)", {"action": "cachyos_bc250_mesa-git", "governor": ""}
        )
        self.cachyos_mesa_git_button.hide()
        self.cachyos_mesa_button = self.cachyos_stack_card.add_action(
            "Install Mesa", {"action": "cachyos_bc250_mesa", "governor": ""}
        )
        self.cachyos_full_button = self.cachyos_stack_card.add_action(
            "Install kernel + Mesa", {"action": "cachyos_bc250_full", "governor": ""}
        )
        self.cachyos_proton_native_button = self.cachyos_stack_card.add_action(
            "Install Proton BC-250 (recommended)",
            {"action": "cachyos_bc250_proton-native", "governor": ""},
        )
        self.cachyos_proton_ge_button = self.cachyos_stack_card.add_action(
            "Install Proton-GE BC-250",
            {"action": "cachyos_bc250_proton-ge", "governor": ""},
        )
        self.cachyos_proton_remove_button = self.cachyos_stack_card.add_action(
            "Remove Proton BC-250",
            {"action": "cachyos_bc250_remove-proton", "governor": ""},
        )
        # Small optional packages of the same repository.
        self.cachyos_fixes_button = self.cachyos_stack_card.add_action(
            "Install BC-250 fixes", {"action": "cachyos_bc250_extra-fixes", "governor": ""}
        )
        self.cachyos_fixes_remove_button = self.cachyos_stack_card.add_action(
            "Remove BC-250 fixes", {"action": "cachyos_bc250_remove-extra-fixes", "governor": ""}
        )
        self.cachyos_paccache_button = self.cachyos_stack_card.add_action(
            "Install pacman cache cleanup", {"action": "cachyos_bc250_extra-paccache", "governor": ""}
        )
        self.cachyos_paccache_remove_button = self.cachyos_stack_card.add_action(
            "Remove pacman cache cleanup", {"action": "cachyos_bc250_remove-extra-paccache", "governor": ""}
        )
        # Files only: the flash itself is a manual command upstream documents.
        self.cachyos_ch7218_button = self.cachyos_stack_card.add_action(
            "Install UGREEN adapter firmware files", {"action": "cachyos_bc250_extra-ch7218", "governor": ""}
        )
        self.cachyos_ch7218_remove_button = self.cachyos_stack_card.add_action(
            "Remove UGREEN adapter firmware files", {"action": "cachyos_bc250_remove-extra-ch7218", "governor": ""}
        )
        # A permanent Dolby Digital 5.1 output: the same job as Control
        # Center's own 5.1 output, so it is offered only while that is unused.
        self.cachyos_dual_audio_button = self.cachyos_stack_card.add_action(
            "Install dual audio output (Dolby 5.1)", {"action": "cachyos_bc250_extra-dual-audio", "governor": ""}
        )
        self.cachyos_dual_audio_remove_button = self.cachyos_stack_card.add_action(
            "Remove dual audio output", {"action": "cachyos_bc250_remove-extra-dual-audio", "governor": ""}
        )
        # The other two kernels of the repository, beside the stable one.
        self.cachyos_rc_button = self.cachyos_stack_card.add_action(
            "Install RC kernel", {"action": "cachyos_bc250_kernel-rc", "governor": ""}
        )
        self.cachyos_bore_button = self.cachyos_stack_card.add_action(
            "Install BORE kernel", {"action": "cachyos_bc250_kernel-bore", "governor": ""}
        )
        # Upstream's recommended set in one package (about 4.5 GB).
        self.cachyos_meta_button = self.cachyos_stack_card.add_action(
            "Install the full BC-250 bundle", {"action": "cachyos_bc250_meta", "governor": ""}
        )
        self.cachyos_stack_card.primary_button = self.cachyos_kernel_button
        self.cachyos_stack_card.secondary_button = self.cachyos_mesa_button
        self.cachyos_stack_card.action_requested.connect(
            self._forward_dependency_action
        )
        # Compatibility aliases for callers that previously addressed three cards.
        self.cachyos_kernel_card = self.cachyos_stack_card
        self.cachyos_mesa_card = self.cachyos_stack_card
        self.cachyos_full_card = self.cachyos_stack_card

        # FSR4 INT8 through the BC250 build of OptiScaler Client
        # (daniel-h-0/bc250-fsr4-fork). It patches games with OptiScaler and
        # the optimised DLL, keeps its own backups, and needs no kernel, Mesa
        # or root -- so one workflow serves every distribution.
        self.fsr4_card = PreparationInfoCard(
            "FSR4 INT8 · OptiScaler Client",
            "Installs OptiScaler and the BC250 FSR4 DLL into the games you choose, with a backup of every file it replaces. Your driver and Proton stay as they are.",
            scope_text="All distributions · per game · no root",
            status_text="Checking",
        )
        self._fsr4_launch_option = ""
        self.fsr4_install_button = self.fsr4_card.add_action(
            "Install FSR4", {"action": "fsr4_install", "governor": ""}
        )
        self.fsr4_launch_button = self.fsr4_card.add_action(
            "Open OptiScaler Client", {"action": "fsr4_launch", "governor": ""}
        )
        self.fsr4_steam_all_button = self.fsr4_card.add_action(
            "Add to every Steam game", {"action": "fsr4_steam_option_all", "governor": ""}
        )
        self.fsr4_remove_button = self.fsr4_card.add_action(
            "Remove",
            {"action": "fsr4_uninstall", "governor": ""},
            danger=True,
        )
        self.fsr4_legacy_button = self.fsr4_card.add_action(
            "Remove old FSR4 V3 runtime",
            {"action": "fsr4_legacy_uninstall", "governor": ""},
            danger=True,
        )
        self.fsr4_upstream_button = self.fsr4_card.add_action(
            "Step-by-step guide", {"action": "fsr4_upstream", "governor": ""}
        )
        self.fsr4_card.action_requested.connect(self._forward_dependency_action)
        self.fsr4_card.setEnabled(FSR4_UI_ENABLED)

        self.cachyos_eac_card = PreparationInfoCard(
            "Easy Anti-Cheat kernel (CachyOS)",
            "Installs CachyOS's signed EAC kernel (linux-cachyos-eac) and a separate UEFI boot entry via eac-setup for Easy Anti-Cheat Linux v2 games such as Fortnite. Boot it with the launch button below (starting it from Limine does not pass EAC); the next reboot returns to your normal kernel.",
            scope_text="CachyOS · EAC v2",
            status_text="Checking",
        )
        self.cachyos_eac_setup_button = self.cachyos_eac_card.add_action(
            "Install / repair EAC kernel",
            {"action": "cachyos_eac_setup", "governor": ""},
        )
        self.cachyos_eac_boot_button = self.cachyos_eac_card.add_action(
            "Reboot into EAC kernel",
            {"action": "cachyos_eac_boot", "governor": ""},
        )
        self.cachyos_eac_status_button = self.cachyos_eac_card.add_action(
            "Check EAC status",
            {"action": "cachyos_eac_status", "governor": ""},
        )
        self.cachyos_eac_card.primary_button = self.cachyos_eac_setup_button
        self.cachyos_eac_card.secondary_button = self.cachyos_eac_boot_button
        self.cachyos_eac_card.action_requested.connect(self._forward_dependency_action)

        self.bazzite_eac_card = PreparationInfoCard(
            "Easy Anti-Cheat (Bazzite)",
            "Applies or reverts Bazzite's official Easy Anti-Cheat Linux v2 kernel arguments via ujust check-anticheat. Reboot after changing them.",
            scope_text="Bazzite · EAC v2",
            status_text="Checking",
        )
        self.bazzite_eac_enable_button = self.bazzite_eac_card.add_action(
            "Enable EAC boot args",
            {"action": "bazzite_eac_enable", "governor": ""},
        )
        self.bazzite_eac_revert_button = self.bazzite_eac_card.add_action(
            "Revert EAC boot args",
            {"action": "bazzite_eac_revert", "governor": ""},
        )
        self.bazzite_eac_status_button = self.bazzite_eac_card.add_action(
            "Check EAC status",
            {"action": "bazzite_eac_status", "governor": ""},
        )
        self.bazzite_eac_card.primary_button = self.bazzite_eac_enable_button
        self.bazzite_eac_card.secondary_button = self.bazzite_eac_revert_button
        self.bazzite_eac_card.action_requested.connect(self._forward_dependency_action)

        self.cachyos_cards = (self.cachyos_stack_card,)
        # MastaG's kernel and Mesa: the project they come from.
        self.cachyos_stack_card.add_action(
            "Open upstream project", {"action": "cachyos_stack_upstream", "governor": ""}
        )
        self._build_helixsr_card()
        for card in (*self.cachyos_cards, self.cachyos_eac_card, self.bazzite_eac_card):
            layout.addWidget(card)
        self._build_mesa_card()
        layout.addWidget(self.mesa_card)
        self.dynamic_uma_card = PreparationInfoCard(
            "Dynamic UMA (512 MiB)",
            "Prepare the BC-250 scanout patch for your kernel with DKMS.",
            scope_text="DKMS",
            status_text="Optional",
        )
        self.dynamic_uma_native_button = self.dynamic_uma_card.add_action("Enable Dynamic UMA", {})
        self.dynamic_uma_native_button.hide()
        self.dynamic_uma_module_buttons = []
        for action, label in (
            ("status", "Check status"),
            ("build", "Build UMA module"),
            ("install", "Install UMA module"),
            ("remove", "Uninstall"),
        ):
            button = self.dynamic_uma_card.add_action(
                label, {"action": f"dynamic_uma_{action}", "governor": ""}, danger=action == "remove"
            )
            if action == "status":
                button.setProperty("pointsToMore", True)
            else:
                self.dynamic_uma_module_buttons.append(button)
                if action == "build":
                    self.dynamic_uma_build_button = button
                elif action == "install":
                    self.dynamic_uma_install_button = button
                    self.dynamic_uma_reboot_step = self.dynamic_uma_card.add_action(
                        "Reboot required", {"action": "", "governor": ""}
                    )
                    self.dynamic_uma_reboot_step.setEnabled(False)
                    self.dynamic_uma_reboot_step.hide()
                elif action == "remove":
                    self.dynamic_uma_remove_button = button
        self.dynamic_uma_local_button = self.dynamic_uma_card.add_action(
            "Install local kmod", {"action": "dynamic_uma_install_local", "governor": ""}
        )
        self.dynamic_uma_local_button.hide()
        self.dynamic_uma_card.add_action(
            "Open upstream project", {"action": "dynamic_uma_upstream", "governor": ""}
        )
        self.dynamic_uma_card.action_requested.connect(self._forward_dependency_action)
        layout.addWidget(self.dynamic_uma_card)
        self._build_vaapi_card()
        layout.addWidget(self.vaapi_card)
        self._build_vram_sensor_card()
        self._build_real_sleep_card()
        layout.addWidget(self.real_sleep_card)
        from bc250cc.application.preparation.advanced_tools import (
            AI_GUIDES,
            AI_HELP_ACTIONS,
            LABELS,
            TITLES,
            VULKAN_TOOLS,
        )

        self.advanced_tool_cards = {}
        for key, (title, detail) in TITLES.items():
            card = PreparationInfoCard(title, detail, status_text="Optional")
            actions = ("install", "check", "remove")
            if key in VULKAN_TOOLS:
                actions = (*VULKAN_TOOLS[key], *actions, "update")
            elif key == "q36":
                actions = ("launch", *actions)
            elif key == "images":
                actions = ("status", "stage", "reboot")
            elif key == "rocm_check":
                actions = ("check", "prepare")
            elif key == "hdr_dynamic":
                actions = ("check",)
            if key in AI_GUIDES:
                actions = (*actions, *AI_HELP_ACTIONS)
            buttons = {
                action: card.add_action(LABELS[action], {"action": f"advanced_tool:{key}:{action}"},
                                        danger=action in {"stage", "reboot", "remove"})
                for action in actions
            }
            card.action_requested.connect(self._forward_dependency_action)
            card.hide()
            self.advanced_tool_cards[key] = (card, buttons)
            layout.addWidget(card)
        layout.addWidget(self.apu_telemetry_card)
        layout.addWidget(self.vrm_sensor_card)
        layout.addWidget(self.vram_sensor_card)
        layout.addStretch(1)
        if self._standalone:
            self._organise_compatibility(layout)
        return page

    def _build_vram_sensor_card(self) -> None:
        """Hexxeh's bc250-memory driver: the GDDR6 temperatures as a kernel sensor.

        Listed with the kernel tools on Compatibility, where owners look for a
        kernel module. Its buttons are an accessory's (install, remove,
        upstream), wired with the others in ``_build_accessory_cards``.
        """
        # The wired route first: it works on every distribution the service
        # installs on, the two kernel drivers only on Arch-based systems.
        self.apu_telemetry_card = PreparationInfoCard(
            "Power delivery readings (I2C mod)",
            "Author: onlinermm, BC250-Telemetry. A service that reads the voltage regulators: input voltage, rails and VRM "
            "temperatures. With the bc250_vrm driver loaded it reads that driver and needs no modification; without it, it "
            "needs the I2C wires soldered to the board. It also writes the readings to /run/bc250 for CoolerControl and MangoHud.",
            scope_text="Board sensor",
            status_text="Checking",
        )
        self.vrm_sensor_card = PreparationInfoCard(
            "Power delivery readings (kernel driver)",
            "Author: Liam McLoughlin (Hexxeh), bc250-vrm-dkms. Reads the voltage regulator through "
            "the fan chip, without the I2C wires: input voltage, CPU and GPU rails and VRM "
            "temperatures. Builds with DKMS for the running kernel.",
            scope_text="Board sensor",
            status_text="Checking",
        )
        self.vram_sensor_card = PreparationInfoCard(
            "VRAM temperature (kernel driver)",
            "Author: Liam McLoughlin (Hexxeh), bc250-memory-dkms. Reads the eight GDDR6 chips "
            "through the SMU and shows them as a normal sensor in Control Center, sensors and "
            "MangoHud. Builds with DKMS for the running kernel and follows kernel updates.",
            scope_text="Board sensor",
            status_text="Checking",
        )

    def _build_real_sleep_card(self) -> None:
        """movacx's bc250-native-sleep: native ACPI S3 and hibernation support."""
        self.real_sleep_card = PreparationInfoCard(
            "Sleep · bc250-native-sleep",
            accessory_rows.REAL_SLEEP_DETAIL,
            scope_text=accessory_rows.REAL_SLEEP_TAG,
            status_text="Checking",
        )
        self.real_sleep_card.hide()

    def _build_directmesh_card(self) -> None:
        """DirectMesh (lonewolf0622): Mesh shaders through upstream's installer.

        The title row matches every other Compatibility row (title, where it
        applies, status). Inside: one line on what it is, the Steam launch
        option to copy, the version row, then the actions.
        """
        card = PreparationInfoCard(
            "Mesh shaders · DirectMesh",
            "Mesh shaders for DX12 Ultimate games on the BC-250. Development build: a game can hang the GPU.",
            scope_text="Detecting distribution", status_text="Checking",
        )
        self.directmesh_card = card
        body = card.layout()

        # The launch option as a compact "label ··· ⧉" row, like GFX1013's:
        # the long path is not worth reading, only copying. Where to paste it
        # is the row's tooltip.
        self._directmesh_launch_option = ""
        self.directmesh_launch_row, self.directmesh_copy_button = self._copy_row(
            "Steam launch option", "Copy Steam launch option",
            lambda: self._directmesh_launch_option,
        )
        self.directmesh_launch_row.setToolTip(tr(
            "Paste it in Steam > right-click the game > Properties > Launch options. "
            "Remove it to turn DirectMesh off for that game."
        ))
        body.insertWidget(2, self.directmesh_launch_row)

        # The release Install brings in, GitHub's list, and a newer one.
        # Rarely needed: hidden until More › Choose version opens it.
        version_host = QWidget()
        self.directmesh_version_row = version_host
        version_row = QHBoxLayout(version_host)
        version_row.setContentsMargins(0, 0, 0, 0)
        version_row.setSpacing(6)
        version_row.addWidget(_label("Version", "dashboardComponentDetail", wrap=False))
        self.directmesh_version_combo = GuardedComboBox()
        self.directmesh_version_combo.setAccessibleName(tr("DirectMesh version"))
        self.directmesh_version_combo.setSizeAdjustPolicy(GuardedComboBox.SizeAdjustPolicy.AdjustToContents)
        self.directmesh_version_combo.setMinimumWidth(150)
        self.directmesh_version_combo.activated.connect(
            lambda index: self._forward_dependency_action({
                "action": f"directmesh_select:{self.directmesh_version_combo.itemData(index)}",
                "governor": "",
            })
        )
        self.directmesh_version_combo.currentIndexChanged.connect(
            lambda _index: self._sync_directmesh_main_action()
        )
        version_row.addWidget(self.directmesh_version_combo)
        version_row.addStretch(1)
        body.insertWidget(3, version_host)
        version_host.hide()

        # Its text and payload follow the version picked above (see
        # _sync_directmesh_main_action): install, reinstall, update or go back.
        self.directmesh_install_button = card.add_action(
            "Install", {"action": "directmesh_install", "governor": ""}
        )
        self.directmesh_check_button = card.add_action(
            "Check mesh shaders", {"action": "directmesh_check", "governor": ""}
        )
        self.directmesh_version_button = card.add_action(
            "Choose version", {"action": "directmesh_version_toggle", "governor": ""}
        )
        # Reading GitHub's list again is rare: it lives in More, not beside
        # the version picker.
        self.directmesh_releases_button = card.add_action(
            "Check for new releases", {"action": "directmesh_releases", "governor": ""}
        )
        card.add_action("Open upstream project", {"action": "directmesh_upstream", "governor": ""})
        self.directmesh_remove_button = card.add_action(
            "Remove", {"action": "directmesh_uninstall", "governor": ""}, danger=True
        )
        card.action_requested.connect(self._directmesh_action)
        card.setProperty("listRow", True)
        card.make_collapsible()

    def _directmesh_action(self, payload: object) -> None:
        values = dict(payload) if isinstance(payload, Mapping) else {}
        action = values.get("action")
        if action == "directmesh_version_toggle":
            self.set_directmesh_versions_visible(self.directmesh_version_row.isHidden())
            return
        if action == "directmesh_releases":
            # The list it reads is shown in the picker.
            self.set_directmesh_versions_visible(True)
        self._forward_dependency_action(values)

    def set_directmesh_versions_visible(self, visible: bool) -> None:
        """Show the version picker (with the row's details), or hide it again.
        Hidden, the pick returns to the release Install would use, so the main
        button never offers a version nobody can see."""
        self.directmesh_version_row.setVisible(bool(visible))
        if visible:
            browser = getattr(self, "compatibility_browser", None)
            if browser is not None:
                browser.show_details(self.directmesh_card)
        else:
            combo = self.directmesh_version_combo
            index = combo.findData(getattr(self, "_directmesh_selected_tag", ""))
            if index >= 0 and index != combo.currentIndex():
                combo.setCurrentIndex(index)
        self.directmesh_card.update_action(
            self.directmesh_version_button,
            text="Hide versions" if visible else "Choose version",
            payload={"action": "directmesh_version_toggle", "governor": ""},
            enabled=bool((getattr(self, "_directmesh_view", None) or {}).get("supported", True)),
        )

    def _build_mesa_card(self) -> None:
        """Mesa older than 26.1: Vulkan runs on the GPU but the desktop is drawn by the CPU."""
        self.mesa_card = PreparationInfoCard(
            "Desktop graphics · Mesa",
            "The Mesa of this system does not draw the desktop on the BC-250 GPU, so windows are drawn by the CPU and feel slow, although games using Vulkan already run on the GPU. Mesa 26.1 or newer fixes it. This adds the kisak-mesa PPA, a third-party source, and updates Mesa from it.",
            status_text="Mesa too old for the desktop",
        )
        self.mesa_card.action_requested.connect(self._forward_dependency_action)
        self.mesa_button = self.mesa_card.add_action(
            "Update Mesa", {"action": "mesa_ppa_install", "governor": ""}
        )
        self.mesa_card.setVisible(False)

    def _build_vaapi_card(self) -> None:
        """simpmix's VA-API driver: the video block the BC-250 does not have."""
        self.vaapi_card = PreparationInfoCard(
            "Hardware video · VA-API",
            "The BC-250 has no working video block, so programs fall back to software video. This driver encodes H.264 on the GPU and HEVC mostly on the CPU, and decodes both, for Sunshine, OBS, Steam Remote Play, ffmpeg and browsers.",
            scope_text="Beta",
            status_text="Not installed",
        )
        self.vaapi_card.action_requested.connect(self._forward_dependency_action)
        self.vaapi_install_button = self.vaapi_card.add_action(
            "Install", {"action": "vaapi_install", "governor": ""}
        )
        self.vaapi_test_button = self.vaapi_card.add_action(
            "Test", {"action": "vaapi_test", "governor": ""}
        )
        self.vaapi_flatpak_button = self.vaapi_card.add_action(
            "Allow Flatpak apps", {"action": "vaapi_flatpak", "governor": ""}
        )
        self.vaapi_32_button = self.vaapi_card.add_action(
            "Add 32-bit driver", {"action": "vaapi_install32", "governor": ""}
        )
        self.vaapi_remove_button = self.vaapi_card.add_action(
            "Remove", {"action": "vaapi_uninstall", "governor": ""}, danger=True
        )
        self.vaapi_upstream_button = self.vaapi_card.add_action(
            "Open upstream project", {"action": "vaapi_upstream", "governor": ""}
        )

    def _build_helixsr_card(self) -> None:
        """HelixSR (lonewolf0622/HelixSR): DLSS Model E behind an FSR 3.1 DLL.

        The card owns HelixSR's actions and their state; the Upscaling tab
        lays them out in its own section (see ``_upscaling_page``).
        """
        self.helixsr_card = PreparationInfoCard(
            "HelixSR",
            "DLSS's neural network running on this GPU, in place of a game's FSR 3.1 upscaler.",
            status_text="Checking",
        )
        self.helixsr_scan_button = self.helixsr_card.add_action(
            "Find FSR 3.1 games", {"action": "helixsr_scan", "governor": ""}
        )
        self.helixsr_network_button = self.helixsr_card.add_action(
            "Build network files", {"action": "helixsr_network", "governor": ""}
        )
        self.helixsr_install_button = self.helixsr_card.add_action(
            "Install HelixSR", {"action": "helixsr_install", "governor": ""}
        )
        # HelixSR 2.0 on: DLSS frame generation, for games with HelixSR Scaler.
        self.helixsr_fg_button = self.helixsr_card.add_action(
            "Build frame generation", {"action": "helixsr_fg", "governor": ""}
        )
        # HelixSR 3 on: the setup's optional builds, behind the card's menu.
        self.helixsr_preset_k_button = self.helixsr_card.add_action(
            "Build Preset K", {"action": "helixsr_network:preset_k", "governor": ""}
        )
        self.helixsr_vulkan_button = self.helixsr_card.add_action(
            "Build Vulkan kernels", {"action": "helixsr_network:vulkan,rebuild", "governor": ""}
        )
        self.helixsr_remove_button = self.helixsr_card.add_action(
            "Remove",
            {"action": "helixsr_uninstall", "governor": ""},
            danger=True,
        )
        self.helixsr_upstream_button = self.helixsr_card.add_action(
            "Open upstream project", {"action": "helixsr_upstream", "governor": ""}
        )
        self.helixsr_card.action_requested.connect(self._forward_dependency_action)
        self.helixsr_card.setEnabled(HELIXSR_UI_ENABLED)
        self.helixsr_card.setParent(self)
        self.helixsr_card.setVisible(HELIXSR_UI_ENABLED)

    def _upscaling_page(self) -> QWidget:
        """Additional settings > Upscaling, in the GPU page's style.

        One page card per upscaler, side by side: its state as readings,
        its games, and a footer with the next step as the blue button on
        the right. The FSR4 and HelixSR cards stay the owners of every
        action button (text, state, payload); they are only kept out of
        sight while their buttons sit in these sections.
        """
        page = QWidget()
        page.setProperty("upscalingPage", True)
        page.setProperty("redesignedModule", True)
        layout = QVBoxLayout(page)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(0)
        self.upscaling_sources = QWidget(page)
        sources = QVBoxLayout(self.upscaling_sources)
        for card in (self.fsr4_card, self.helixsr_card):
            sources.addWidget(card)
        self.upscaling_sources.hide()

        self.fsr4_section = _UpscalerSection(
            "FSR4 INT8", "AMD's FSR 4 in INT8, installed per game by OptiScaler Client.", "fsr4"
        )
        self.fsr4_guide_button = self.fsr4_section.add_header_button(
            "Guide", lambda: self.fsr4_upstream_button.click()
        )
        self._as_guide_link(self.fsr4_guide_button)
        self.fsr4_guide_button.setToolTip(tr(
            "Step by step on GitHub (daniel-h-0/bc250-fsr4-fork): installing OptiScaler in a game, the Steam launch option and undoing it."
        ))
        # The Steam launch option: always in view at the head of the games
        # table, where each game says whether it has it, with a copy.
        # The client build Install or Update brings in, as for HelixSR: the
        # recommended one unless the user picks another from GitHub's list.
        self.fsr4_version_combo = GuardedComboBox()
        self.fsr4_version_combo.setAccessibleName(tr("OptiScaler Client version"))
        self.fsr4_version_combo.setToolTip(tr(
            "The OptiScaler Client build Install or Update brings in. The recommended one is the build this version of Control Center was checked with."
        ))
        self.fsr4_version_combo.activated.connect(self._select_fsr4_release)
        self.fsr4_releases_button = self._releases_button(
            "Checks GitHub for newer OptiScaler Client builds. Control Center also checks on its own twice a day.",
            "fsr4_releases",
        )
        # The Steam launch option: what loads OptiScaler, so it serves every
        # game that has one (OptiScaler Client's, HelixSR Scaler, one put in
        # by hand). A strip at the head of the games table, with a copy.
        self.fsr4_launch_panel = QFrame()
        self.fsr4_launch_panel.setProperty("launchStrip", True)
        launch_row = QHBoxLayout(self.fsr4_launch_panel)
        launch_row.setContentsMargins(12, 6, 6, 6)
        launch_row.setSpacing(8)
        launch_text = QVBoxLayout()
        launch_text.setSpacing(0)
        launch_text.addWidget(_label("Steam launch option", "readingLabel", wrap=False))
        launch_text.addWidget(_label("For games with OptiScaler or HelixSR Scaler", "settingHint", wrap=False))
        launch_row.addLayout(launch_text)
        launch_row.addStretch(1)
        self.fsr4_launch_field = _FittedLineEdit()
        self.fsr4_launch_field.setAccessibleName(tr("Steam launch option"))
        self.fsr4_launch_field.setToolTip(
            tr("Steam loads OptiScaler only with this option. Close Steam before adding it.")
        )
        self.fsr4_launch_field.setReadOnly(True)
        self.fsr4_launch_field.setProperty("i18nLiteral", True)
        self.fsr4_launch_field.setProperty("launchOption", True)
        self.fsr4_launch_field.setMinimumWidth(320)
        launch_row.addWidget(self.fsr4_launch_field)
        self.fsr4_copy_button = QPushButton(tr("Copy"))
        self.fsr4_copy_button.setProperty("compactAction", True)
        self.fsr4_copy_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.fsr4_copy_button.setToolTip(tr("Copy Steam launch option"))
        self.fsr4_copy_button.setAccessibleName(tr("Copy Steam launch option"))
        self.fsr4_copy_restore_timer = QTimer(self.fsr4_copy_button)
        self.fsr4_copy_restore_timer.setSingleShot(True)
        self.fsr4_copy_restore_timer.timeout.connect(self._restore_fsr4_copy_button)
        self.fsr4_copy_button.clicked.connect(self._copy_fsr4_launch_option)
        launch_row.addWidget(self.fsr4_copy_button)
        # Into every Steam game at once, while a game still lacks it.
        launch_row.addWidget(self.fsr4_steam_all_button)
        self.fsr4_section.set_header_control(
            self._version_control(self.fsr4_version_combo, self.fsr4_releases_button)
        )
        self.fsr4_upgrade_button = QPushButton("")
        self.fsr4_upgrade_button.clicked.connect(
            lambda: self._forward_dependency_action(
                {"action": f"fsr4_upgrade:{self.fsr4_upgrade_button.property('releaseTag') or ''}", "governor": ""}
            )
        )

        self.helixsr_section = _UpscalerSection(
            "HelixSR",
            "DLSS's neural network on this GPU, installed per game in place of FSR 3.1.",
            "helixsr",
        )
        self.helixsr_guide_button = self.helixsr_section.add_header_button(
            "Guide", lambda: self.helixsr_upstream_button.click()
        )
        self._as_guide_link(self.helixsr_guide_button)
        self.helixsr_guide_button.setToolTip(tr(
            "HelixSR's own guide on GitHub (lonewolf0622/HelixSR): its network files, each game, OptiScaler and every helixsr.ini setting."
        ))
        # The release Install or Update brings in: the recommended one unless
        # the user picks an older one or a pre-release.
        self.helixsr_version_combo = GuardedComboBox()
        self.helixsr_version_combo.setAccessibleName(tr("HelixSR version"))
        self.helixsr_version_combo.setToolTip(tr(
            "The HelixSR release Install or Update brings in. The recommended one is the release this version of Control Center was checked with."
        ))
        self.helixsr_version_combo.activated.connect(self._select_helixsr_release)
        self.helixsr_releases_button = self._releases_button(
            "Checks GitHub for newer HelixSR releases and pre-releases. Control Center also checks on its own twice a day.",
            "helixsr_releases",
        )
        self.helixsr_section.set_header_control(
            self._version_control(self.helixsr_version_combo, self.helixsr_releases_button)
        )
        self.helixsr_upgrade_button = QPushButton("")
        self.helixsr_upgrade_button.clicked.connect(
            lambda: self._forward_dependency_action(
                {"action": f"helixsr_upgrade:{self.helixsr_upgrade_button.property('releaseTag') or ''}", "governor": ""}
            )
        )
        # Every game against both upscalers, across the page.
        self.upscaling_games = _UpscalingGames()
        self.upscaling_games.action_requested.connect(self._forward_dependency_action)
        self.upscaling_games.hide_requested.connect(self._hide_upscaling_game)
        self.upscaling_games.body.insertWidget(0, self.fsr4_launch_panel)
        # Every game with another HelixSR release than the installed one.
        self.helixsr_update_all_button = self.upscaling_games.add_header_button(
            "Update all games",
            lambda: self._forward_dependency_action({"action": "helixsr_update_all", "governor": ""}),
        )
        self.helixsr_update_all_button.setToolTip(tr(
            "Gives every game the installed HelixSR release. A game that is open is skipped."
        ))
        # Games Steam does not know: the user points at the game's folder.
        self.helixsr_folder_button = QPushButton(tr("Add game folder"))
        self.helixsr_folder_button.clicked.connect(
            lambda: self._forward_dependency_action(
                {"action": "helixsr_add_folder", "governor": ""}
            ),
        )
        self.helixsr_folder_button.setToolTip(
            tr("For games outside Steam, choose the game's folder.")
        )
        # OptiScaler put in a game by hand, not by OptiScaler Client.
        self.helixsr_opti_folder_button = QPushButton(tr("Add OptiScaler game"))
        self.helixsr_opti_folder_button.clicked.connect(
            lambda: self._forward_dependency_action(
                {"action": "helixsr_add_opti_folder", "governor": ""}
            ),
        )
        self.helixsr_opti_folder_button.setToolTip(
            tr("For a game where you installed OptiScaler yourself: choose the game's folder and HelixSR can upscale through it.")
        )
        # Both ways to add a game, behind one button.
        self.upscaling_add_button = self.upscaling_games.add_header_button(
            "Add game", self._open_add_game_menu,
        )
        self.upscaling_add_button.setProperty("menuAction", True)
        self._add_game_holder = QWidget(self.upscaling_games)
        self._add_game_holder.hide()
        for button in (self.helixsr_folder_button, self.helixsr_opti_folder_button):
            button.setParent(self._add_game_holder)
        self.upscaling_games._layout_header(force=True)
        for button in (
            self.fsr4_install_button, self.fsr4_launch_button, self.fsr4_remove_button,
            self.fsr4_steam_all_button,
            self.fsr4_legacy_button, self.helixsr_install_button, self.helixsr_network_button,
            self.helixsr_scan_button, self.helixsr_remove_button,
            self.fsr4_upgrade_button, self.helixsr_upgrade_button,
        ):
            self._adopt(button, "compactAction")

        self.upscaling_row = QBoxLayout(QBoxLayout.Direction.LeftToRight)
        self.upscaling_row.setSpacing(12)
        self.upscaling_row.addWidget(self.fsr4_section, 1)
        self.upscaling_row.addWidget(self.helixsr_section, 1)
        layout.addLayout(self.upscaling_row)
        layout.addSpacing(12)
        layout.addWidget(self.upscaling_games)
        layout.addSpacing(12)
        from .community_presets_ui import CommunityPresetsSection

        self.community_presets_section = CommunityPresetsSection()
        self.community_presets_section.action_requested.connect(self._forward_dependency_action)
        layout.addWidget(self.community_presets_section)
        layout.addSpacing(12)
        # helixsr.ini, once for every game.
        self.helixsr_settings = _HelixSRSettings()
        self.helixsr_settings.save_requested.connect(
            lambda values: self._forward_dependency_action(
                {"action": "helixsr_settings", "helixsr_settings": values, "governor": ""}
            )
        )
        if hasattr(self, "_helixsr_settings_state"):
            self.helixsr_settings.set_int8_supported(getattr(self, "_helixsr_int8", True))
            self.helixsr_settings.set_fast_output_supported(getattr(self, "_helixsr_fast_output", True))
            self.helixsr_settings.set_release_settings(
                *getattr(self, "_helixsr_release_settings", ([], [])),
                scaler_games=getattr(self, "_helixsr_scaler_count", 0),
            )
            self.helixsr_settings.set_settings(*self._helixsr_settings_state)
            self.helixsr_settings.set_game_count(getattr(self, "_helixsr_game_count", 0))
        layout.addWidget(self.helixsr_settings)
        layout.addStretch(1)
        self._render_upscaling()
        return page

    @staticmethod
    def _as_guide_link(button: QPushButton) -> None:
        """The guide opens a web page: a clean text action without external icon."""
        button.setProperty("compactAction", False)
        button.setProperty("guideLink", True)
        button.style().unpolish(button)
        button.style().polish(button)

    def _releases_button(self, tooltip: str, action: str) -> QPushButton:
        """A clean rectangular button beside a version picker: read GitHub's list now."""
        button = QPushButton(tr("Check"))
        button.setProperty("compactAction", True)
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.setToolTip(tr(tooltip))
        button.setAccessibleName(tr("Check for new releases"))
        button.clicked.connect(lambda: self._forward_dependency_action({"action": action, "governor": ""}))
        return button

    @staticmethod
    def _version_control(combo, button) -> QWidget:
        host = QWidget()
        row = QHBoxLayout(host)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(6)
        combo.setSizeAdjustPolicy(GuardedComboBox.SizeAdjustPolicy.AdjustToContents)
        combo.setMinimumWidth(150)
        row.addWidget(combo)
        row.addWidget(button)
        return host

    def _hide_upscaling_game(self, key: str, name: str, installed: bool) -> None:
        """The row's trash button: off this list, nothing in the game changes.

        A game with HelixSR or FSR4 in it is asked about first: it keeps
        them, and Add game › Show hidden games brings the row back to manage them.
        """
        from .preparation_render import (
            hidden_upscaling_games,
            set_hidden_upscaling_games,
        )

        if installed:
            from PyQt6.QtWidgets import QDialog

            from .page_widgets import ConfirmDialog

            dialog = ConfirmDialog(
                "Remove from this list?",
                tr_format(
                    "{game} keeps what it has installed: HelixSR or FSR4 stay in the game. "
                    "To update or remove them later, show it again from Add game.",
                    game=name,
                ),
                confirm_text="Remove from list",
                eyebrow="UPSCALING",
                tone="orange",
                parent=self,
            )
            if dialog.exec() != QDialog.DialogCode.Accepted:
                return
        set_hidden_upscaling_games([*hidden_upscaling_games(), key])
        self._render_upscaling()

    def _show_hidden_upscaling_games(self) -> None:
        from .preparation_render import set_hidden_upscaling_games

        set_hidden_upscaling_games([])
        self._render_upscaling()

    def _open_add_game_menu(self) -> None:
        """Add game: a folder outside Steam, or a game with OptiScaler put in by hand."""
        from .preparation_render import hidden_upscaling_games

        menu = QMenu(self.upscaling_add_button)
        menu.setProperty("upscalingMenu", True)
        for button in (self.helixsr_folder_button, self.helixsr_opti_folder_button):
            if button.isHidden():
                continue
            action = menu.addAction(button.text())
            action.setToolTip(button.toolTip())
            action.triggered.connect(lambda _checked=False, source=button: source.click())
        hidden = len(hidden_upscaling_games())
        if hidden:
            if not menu.isEmpty():
                menu.addSeparator()
            menu.addAction(
                tr_format("Show hidden games ({count})", count=hidden), self._show_hidden_upscaling_games
            )
        if not menu.isEmpty():
            self._add_game_menu = menu
            menu.popup(self.upscaling_add_button.mapToGlobal(self.upscaling_add_button.rect().bottomLeft()))

    def _decky_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(14, 12, 14, 10)
        layout.setSpacing(8)
        self.decky_card = PreparationInfoCard(
            "Game Mode Quick Access (Beta)",
            "Decky is optional. It is never installed by generic dependency preparation.",
            action_text="Install Decky + Quick Access (Beta)",
            payload={"action": "quick_access_install_decky", "governor": ""},
        )
        self.decky_preview_button = self.decky_card.add_action(
            "Preview", {"action": "decky_preview", "governor": ""}
        )
        self.decky_card.action_requested.connect(self._handle_decky_action)
        layout.addWidget(self.decky_card)
        layout.addStretch(1)
        return page

    def _drivers_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(14, 10, 14, 10)
        layout.setSpacing(8)
        self.network_driver_card = PreparationInfoCard(
            "Wi-Fi and Bluetooth support",
            # Keep this source aligned with the complete driver catalog so the
            # Wi-Fi and Bluetooth preparation copy is available in every locale.
            "Active kernel drivers and official firmware packages.",
            action_text="Install support",
        )
        self.network_driver_card.action_requested.connect(
            lambda _payload: self.driver_support_requested.emit("connectivity")
        )
        self.printing_driver_card = PreparationInfoCard(
            "Printing support",
            "Driverless printing with CUPS, IPP and IPP-over-USB. Existing queues are preserved.",
            action_text="Install support",
        )
        self.printing_driver_card.action_requested.connect(
            lambda _payload: self.driver_support_requested.emit("printing")
        )
        layout.addWidget(self.network_driver_card)
        layout.addWidget(self.printing_driver_card)
        self._build_accessory_cards(layout)
        self.external_drivers_card = PreparationInfoCard(
            "External drivers",
            "Device-specific kernel modules are not generic driver packs.",
        )
        layout.addWidget(self.external_drivers_card)
        layout.addStretch(1)
        if self._standalone:
            self._organise_drivers(layout)
        return page

    def _organise_drivers(self, layout: QVBoxLayout) -> None:
        """Additional settings: the drivers in topics, as Compatibility lists its tools."""
        from .compat_browser import CompatibilityBrowser

        groups = (
            ("Connectivity", (self.network_driver_card, self.printing_driver_card, self.external_drivers_card)),
            ("Case accessories", (self.thermalright_card, self.corsair_card)),
            ("Audio and TV", (self.hdmi_ac3_card, self.hdmi_cec_card,
                              *self.real_toolkit_rows.cards_for("audio"))),
            ("Controllers and wireless", tuple(self.real_toolkit_rows.cards_for("drivers"))),
        )
        for _title, cards in groups:
            for card in cards:
                layout.removeWidget(card)
        # The scope line says whose row it is (this application's or a provider's).
        self.drivers_browser = CompatibilityBrowser(groups)
        layout.insertWidget(0, self.drivers_browser)

    def _build_accessory_cards(self, layout: QVBoxLayout) -> None:
        """Hardware a BC-250 case may carry beside the board.

        Neither card touches the board itself: one drives a cooler's LCD, the
        other a Corsair hub. Both install a pinned release and keep running
        through a user service, so they work in Desktop and Game Mode alike.
        """
        self.thermalright_card = PreparationInfoCard(
            "Thermalright cooler display",
            "TRCC Linux drives the LCD on Thermalright coolers. After you save a theme once, "
            "it plays in Desktop and Game Mode without any window open.",
            scope_text="Case accessory",
            status_text="Checking",
        )
        self.corsair_card = PreparationInfoCard(
            "Corsair fans and RGB",
            "OpenLinkHub replaces iCUE on Linux for Corsair hubs, AIOs, fans and lighting, "
            "with its own control panel. The NexGen3D Steam Machine PRO case uses it for its Commander Duo.",
            scope_text="Case accessory",
            status_text="Checking",
        )
        # The receiver and the TV: neither needs a program window, both are
        # settings of the sound server and of a daemon SteamOS already runs.
        self.hdmi_ac3_card = PreparationInfoCard(
            "HDMI audio · Dolby Digital 5.1",
            "Encodes 5.1 sound to AC-3 in real time for receivers and soundbars that only take "
            "Dolby Digital over HDMI, with PipeWire's own AC-3 profile and ALSA's a52 encoder.",
            scope_text="Audio and TV",
            status_text="Checking",
        )
        self.hdmi_cec_card = PreparationInfoCard(
            "TV control · HDMI-CEC",
            "Valve's cecd, the CEC daemon SteamOS uses: the TV turns on when the BC-250 wakes and "
            "sleeps when it suspends, and its remote works as input. Needs a DisplayPort-to-HDMI "
            "adapter that passes CEC.",
            scope_text="Audio and TV",
            status_text="Checking",
        )
        self.accessory_buttons: dict[str, dict[str, QPushButton]] = {}
        # One line under the description for what the current state asks of
        # the owner (restart, log out, plug the device in). Empty most of the time.
        self._accessory_notes: dict[str, QLabel] = {}
        self._accessory_cards = {
            "thermalright": self.thermalright_card,
            "corsair": self.corsair_card,
            "hdmi_ac3": self.hdmi_ac3_card,
            "hdmi_cec": self.hdmi_cec_card,
            "vram_sensor": self.vram_sensor_card,
            "vrm_sensor": self.vrm_sensor_card,
            "apu_telemetry": self.apu_telemetry_card,
            "real_sleep": self.real_sleep_card,
        }
        for key, card, configure_text in (
            ("thermalright", self.thermalright_card, "Open configuration"),
            ("corsair", self.corsair_card, "Open control panel"),
            ("hdmi_ac3", self.hdmi_ac3_card, "Open configuration"),
            ("hdmi_cec", self.hdmi_cec_card, "Open TV control"),
            ("vram_sensor", self.vram_sensor_card, "Open configuration"),
            ("vrm_sensor", self.vrm_sensor_card, "Open configuration"),
            ("apu_telemetry", self.apu_telemetry_card, "Open configuration"),
            ("real_sleep", self.real_sleep_card, "Use hibernation"),
        ):
            buttons = {
                "install": card.add_action("Install", {"accessory": key, "op": "install"}),
                "configure": card.add_action(configure_text, {"accessory": key, "op": "configure"}),
                "remove": card.add_action("Remove", {"accessory": key, "op": "remove"}, danger=True),
                "upstream": card.add_action("Open upstream project", {"accessory": key, "op": "upstream"}),
            }
            if key == "real_sleep":
                buttons["alternative"] = card.add_action(
                    "Install superkeka/bc250-sleep", {"accessory": key, "op": "superkeka-install"},
                )
                buttons["sleep_status"] = card.add_action(
                    "Check sleep status", {"accessory": key, "op": "superkeka-status"},
                )
                buttons["poweroff"] = card.add_action(
                    "Normal power off", {"accessory": key, "op": "poweroff-default"},
                )
            self.accessory_buttons[key] = buttons
            note = _label("", "dashboardComponentDetail")
            note.setProperty("accessoryNote", True)
            note.hide()
            card.layout().insertWidget(2, note)
            self._accessory_notes[key] = note
            card.action_requested.connect(self._forward_accessory_action)
            if card not in (
                self.vram_sensor_card, self.vrm_sensor_card, self.apu_telemetry_card, self.real_sleep_card,
            ):  # on Compatibility
                layout.addWidget(card)


#: What reads pacman's lock; a test replaces it so it never reads the real one.
PACMAN_LOCK_PROBE = None


def _pacman_lock_probe():
    if PACMAN_LOCK_PROBE is not None:
        return PACMAN_LOCK_PROBE()
    from bc250cc.infrastructure.distros.common.pacman_lock import lock_state

    return lock_state()


#: What reads the kernel headers' state; a test replaces it.
KERNEL_HEADERS_PROBE = None


def _kernel_headers_probe():
    if KERNEL_HEADERS_PROBE is not None:
        return KERNEL_HEADERS_PROBE()
    from bc250cc.infrastructure.distros.common.kernel_headers import headers_state

    return headers_state()


class PacmanLockCardMixin:
    """The pacman lock row under System (R-1bf75324, R-d8d8dc3d, R-48d27e43)."""

    PACMAN_LOCK_TIPS = (
        "Tips: let any running update finish first, including the software center and the update "
        "notifier. If pamac, Octopi or another package tool is open, close it and check again. "
        "Release the lock only when nothing is running. Afterwards, run sudo pacman -Syu once to "
        "finish the interrupted update."
    )

    def _build_pacman_lock_card(self, layout) -> None:
        self.pacman_lock_card = PreparationInfoCard(
            "Package manager lock · pacman",
            "pacman keeps a lock file while it changes packages. An update that was cut off "
            "(power loss, a closed terminal) leaves it behind, and every later install fails "
            "with \"unable to lock database\".",
            scope_text="Systems with pacman: Arch, CachyOS, Manjaro, SteamOS",
            status_text="Checking",
        )
        card = self.pacman_lock_card
        self.pacman_lock_holders = QLabel("")
        self.pacman_lock_holders.setProperty("dashboardComponentDetail", True)
        self.pacman_lock_holders.setWordWrap(True)
        self.pacman_lock_holders.hide()
        self.pacman_lock_tips = QLabel(tr(self.PACMAN_LOCK_TIPS))
        self.pacman_lock_tips.setProperty("dashboardComponentDetail", True)
        self.pacman_lock_tips.setProperty("i18nSourceText", self.PACMAN_LOCK_TIPS)
        self.pacman_lock_tips.setProperty("i18nSourceTextLanguage", "en")
        self.pacman_lock_tips.setWordWrap(True)
        # Between the description and the buttons, so they open with the details.
        card.layout().insertWidget(card.layout().indexOf(card.actions_panel), self.pacman_lock_holders)
        card.layout().insertWidget(card.layout().indexOf(card.actions_panel), self.pacman_lock_tips)
        self.pacman_unlock_button = card.add_action("Release lock", {"action": "pacman-unlock"})
        self.pacman_check_button = card.add_action("Check again", {"action": "pacman-lock-check"})
        card.action_requested.connect(self._pacman_lock_action)
        self.pacman_unlock_button.hide()
        layout.addWidget(card)
        self.pacman_lock_state: dict = {}

    def _build_kernel_headers_card(self, layout) -> None:
        self.kernel_headers_card = PreparationInfoCard(
            "Kernel headers · DKMS",
            "Drivers built with DKMS (fans, power and memory sensors) need the headers of the running "
            "kernel. A partial update can leave them for another version, and those drivers stop "
            "loading at the next restart.",
            scope_text="Systems with pacman, dnf or apt: Arch, CachyOS, Manjaro, Fedora, Ubuntu, Linux Mint, Debian",
            status_text="Checking",
        )
        card = self.kernel_headers_card
        self.kernel_headers_detail = QLabel("")
        self.kernel_headers_detail.setProperty("dashboardComponentDetail", True)
        self.kernel_headers_detail.setWordWrap(True)
        self.kernel_headers_detail.hide()
        card.layout().insertWidget(card.layout().indexOf(card.actions_panel), self.kernel_headers_detail)
        self.kernel_headers_repair_button = card.add_action("Repair", {"action": "kernel-headers-repair"})
        self.kernel_headers_check_button = card.add_action("Check again", {"action": "kernel-headers-check"})
        card.action_requested.connect(self._kernel_headers_action)
        self.kernel_headers_repair_button.hide()
        layout.addWidget(card)
        self.kernel_headers_state: dict = {}

    def _kernel_headers_action(self, payload: object) -> None:
        values = dict(payload) if isinstance(payload, Mapping) else {}
        if values.get("action") == "kernel-headers-check":
            self.refresh_kernel_headers()
            return
        self._forward_dependency_action(values)

    def refresh_kernel_headers(self, state: Mapping | None = None) -> dict:
        """Read whether the running kernel can build DKMS drivers, and show it."""
        from bc250cc.infrastructure import kernel_headers as headers

        try:
            current = dict(state) if state is not None else dict(_kernel_headers_probe())
        except Exception:  # noqa: BLE001 - a failed read must not break the page
            current = {"state": headers.NOT_APPLICABLE}
        self.kernel_headers_state = current
        card = self.kernel_headers_card
        kind = current.get("state")
        if kind == headers.NOT_APPLICABLE:
            card.hide()
            return current
        card.show()
        detail = ""
        if kind == headers.MISMATCH:
            card.set_status("Mismatched", "orange")
            detail = tr_format(
                "Running kernel: {kernel}. Installed headers: {headers}.",
                kernel=current.get("kernel_package") or current.get("kernel"), headers=current.get("headers"),
            )
        elif kind == headers.MISSING:
            card.set_status("Missing", "orange")
            detail = tr_format("No headers for the running kernel {kernel}.", kernel=current.get("kernel"))
        elif kind == headers.MODULES_MISSING:
            card.set_status("Drivers not built", "orange")
            detail = tr_format("Not built for this kernel: {names}.", names=", ".join(current.get("modules") or ()))
        elif kind == headers.REBOOT_PENDING:
            card.set_status("Restart needed", "orange")
            detail = tr("The kernel was updated. Restart the computer to use it.")
        else:
            card.set_status("Ready", "green")
        external = current.get("external_modules")
        if external:
            warning = tr_format("Not built for this kernel: {names}.", names=", ".join(external))
            detail = (detail + "\n" + tr("Warning") + " · DKMS · " + warning).strip()
        self.kernel_headers_detail.setText(detail)
        self.kernel_headers_detail.setVisible(bool(detail))
        repairable = kind in {headers.MISMATCH, headers.MISSING, headers.MODULES_MISSING}
        card.update_action(self.kernel_headers_repair_button, text="Repair", visible=repairable)
        if repairable:
            browser = getattr(self, "compatibility_browser", None)
            if browser is not None:
                browser.show_details(card)
        return current

    def _pacman_lock_action(self, payload: object) -> None:
        values = dict(payload) if isinstance(payload, Mapping) else {}
        if values.get("action") == "pacman-lock-check":
            self.refresh_pacman_lock()
            return
        self._forward_dependency_action(values)

    def refresh_pacman_lock(self, state: Mapping | None = None) -> dict:
        """Read the lock (or take ``state``) and show it; returns what was shown."""
        from bc250cc.infrastructure.distros.common.pacman_lock import (
            FREE,
            IN_USE,
            STALE,
        )

        try:
            current = dict(state) if state is not None else dict(_pacman_lock_probe())
        except Exception:  # noqa: BLE001 - a failed read must not break the page
            current = {"state": "not-applicable"}
        self.pacman_lock_state = current
        card = self.pacman_lock_card
        kind = current.get("state")
        if kind not in {FREE, IN_USE, STALE}:
            card.hide()
            return current
        card.show()
        holders = ", ".join(current.get("holders") or ())
        self.pacman_lock_holders.setText(
            tr_format("Running now: {names}", names=holders) if holders else ""
        )
        self.pacman_lock_holders.setVisible(bool(holders))
        if kind == STALE:
            card.set_status("Stuck", "orange")
        elif kind == IN_USE:
            card.set_status("In use", "gray")
        else:
            card.set_status("Not locked", "gray")
        card.update_action(
            self.pacman_unlock_button, text="Release lock", visible=kind == STALE
        )
        if kind == STALE:
            browser = getattr(self, "compatibility_browser", None)
            if browser is not None:
                browser.show_details(card)
        return current

