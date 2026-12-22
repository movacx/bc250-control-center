"""Qt UI tests for CommunityPresetsSection and CommunityPresetDialog."""

from __future__ import annotations

from apps.desktop.components.community_presets_ui import (
    CommunityPresetDialog,
    CommunityPresetsSection,
)


def _sample_game() -> dict:
    return {
        "appid": "2362060",
        "name": "Code Vein 2",
        "mastag": True,
        "mastag_details": {
            "compat": "working",
            "proxy": ["dxgi.dll"],
            "fg_advice": [{"advice": "works", "input": "dlssg", "upscaler_input": "fsr31"}],
            "has_frame_gen": True,
            "settings_detail": [{"key": "Spoofing.Dxgi", "value": "false", "when": ""}],
            "settings": ["Spoofing.Dxgi"],
        },
        "settings": ["Spoofing.Dxgi"],
        "community": [
            {
                "index": 0,
                "label": "Recommended",
                "stability": "stable",
                "proton": "GE-Proton10-34",
                "compat_tool": "GE-Proton10-34",
                "proton_installed": True,
                "launch_options": "MANGOHUD=1 %command%",
                "radv": {"match": "CodeVein2.exe", "options": {"radv_enable_unified_heap_on_apu": False}},
                "requires": {"uma_min_mb": 4096, "note": "UMA >= 4G"},
                "notes": "UE5 DX12",
            },
            {
                "index": 1,
                "label": "Alternative",
                "stability": "testing",
                "compat_tool": "proton_experimental",
                "proton_installed": True,
                "launch_options": "RADV_PERFTEST=gpl %command%",
            },
        ],
        "current": {
            "launch_options": "",
            "compat_tool": "",
            "mastag_mode": "automatic",
            "radv": None,
            "applied_variant": None,
            "has_backup": True,
        },
    }


def test_community_presets_section_renders_rows_and_emits_actions(qtbot):
    section = CommunityPresetsSection()
    qtbot.addWidget(section)

    emitted: list[dict] = []
    section.action_requested.connect(emitted.append)

    section.set_catalog_state({
        "loaded": True,
        "counts": {"mastag": 749, "community": 17},
        "games": [_sample_game()],
    })

    assert "2362060" in section.controls
    # Configure button + overflow menu button (has_backup=True)
    assert len(section.controls["2362060"]) == 2

    section.controls["2362060"][0].click()
    assert emitted == [{"action": "community_preset_open:2362060", "governor": ""}]


def test_community_preset_dialog_builds_selected_plan(qtbot):
    dialog = CommunityPresetDialog(_sample_game())
    qtbot.addWidget(dialog)

    assert dialog.mastag_combo is not None
    assert dialog.variant_combo is not None

    dialog.mastag_combo.setCurrentIndex(dialog.mastag_combo.findData("matching"))
    dialog.variant_combo.setCurrentIndex(1)

    plan = dialog.selected_plan()
    assert plan == {
        "appid": "2362060",
        "mastag_mode": "matching",
        "variant_index": 1,
        "apply_launch": True,
        "apply_proton": True,
        "apply_radv": False,
    }


def test_graphics_selection_does_not_apply_the_default_community_variant(qtbot):
    dialog = CommunityPresetDialog(_sample_game())
    qtbot.addWidget(dialog)
    scaler = dialog.graphics_combos["scaler"]
    scaler.setCurrentIndex(scaler.findData("freefg-hlxfsr4"))
    plan = dialog.selected_plan()
    assert plan["scaler"] == "freefg-hlxfsr4"
    assert plan["mastag_mode"] is None
    assert plan["variant_index"] is None
    assert not plan["apply_launch"] and not plan["apply_proton"] and not plan["apply_radv"]


def test_shared_dialog_scrolls_long_copy_on_a_short_screen(qtbot):
    from types import SimpleNamespace

    from PyQt6.QtCore import QRect
    from PyQt6.QtWidgets import QFrame

    from apps.desktop.components.widgets import IconBadge, InfoDialog

    dialog = InfoDialog("llama.cpp · Vulkan", "\n".join(f"Line {i}" for i in range(80)))
    dialog.screen = lambda: SimpleNamespace(availableGeometry=lambda: QRect(0, 0, 680, 360))
    qtbot.addWidget(dialog)
    dialog.show()

    scroll = dialog._content_scroll
    qtbot.waitUntil(lambda: scroll.verticalScrollBar().maximum() > 0)
    header = dialog.findChild(QFrame, "DialogHeader")
    footer = dialog.findChild(QFrame, "DialogFooter")
    assert not header.findChildren(IconBadge)
    assert dialog.height() <= 360
    assert dialog.rect().contains(footer.mapTo(dialog, footer.rect().bottomRight()))

    bar = scroll.verticalScrollBar()
    bar.setValue(bar.maximum())
    assert bar.value() > 0
    assert footer.isVisible()


def test_shared_dialog_keeps_short_copy_without_scroll(qtbot):
    from apps.desktop.components.widgets import InfoDialog

    dialog = InfoDialog("llama.cpp · Vulkan", "A short message.")
    qtbot.addWidget(dialog)
    dialog.show()
    qtbot.waitUntil(lambda: dialog._content_scroll.viewport().height() > 50)
    assert dialog._content_scroll.verticalScrollBar().maximum() == 0


def test_shared_confirmation_preserves_cancel_as_default(qtbot):
    from PyQt6.QtCore import Qt
    from PyQt6.QtWidgets import QDialog, QPushButton

    from apps.desktop.components.page_widgets import ConfirmDialog

    dialog = ConfirmDialog("Terminal", "A workflow is running.", cancel_default=True)
    qtbot.addWidget(dialog)
    dialog.show()
    cancel = dialog.findChild(QPushButton, "DialogSecondary")
    assert cancel.isDefault()
    with qtbot.waitSignal(dialog.finished) as result:
        qtbot.keyClick(cancel, Qt.Key.Key_Return)
    assert result.args == [QDialog.DialogCode.Rejected]
