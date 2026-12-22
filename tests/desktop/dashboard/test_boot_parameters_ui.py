"""Qt tests for the rectangular Boot Parameters section and dialog."""

from __future__ import annotations

from bc250cc.application.system.kernel_option_rows import ROWS, TOOLTIPS
from bc250cc.infrastructure.ipc.system_setup import KERNEL_OPTIONS
from PyQt6.QtWidgets import QLabel

from apps.desktop.components.boot_parameters_ui import (
    BootParameterDialog,
    MastagBootParametersCard,
)
from apps.desktop.i18n import current_language, localize_widget_tree, set_language
from apps.desktop.pages.additional_settings import AdditionalSettingsPage


def test_mastag_boot_parameters_card_syncs_values_and_emits_actions(qtbot):
    card = MastagBootParametersCard()
    qtbot.addWidget(card)

    seen: list[dict] = []
    card.action_requested.connect(seen.append)

    card.sync_rows({
        "amdgpu.bc250_cc_wgp_mask": {
            "supported": True,
            "managed": "0x1f,0x1f,0x1e,0x1f",
            "configured": "0x1f,0x1f,0x1e,0x1f",
            "active": "0x1f,0x1f,0x1e,0x1f",
        },
        "amdgpu.bc250_hdr10plus_vsif": {"supported": True},
    })

    # No introductory paragraph or heading sits above the table.
    top_labels = [
        lbl.text()
        for lbl in card.findChildren(QLabel)
        if lbl.parentWidget() is card
    ]
    assert top_labels == []
    assert card.buttons["wgp-mask"].toolTip().strip()
    assert card.buttons["hdr10plus"].toolTip().strip()

    card.buttons["wgp-mask"].click()
    assert seen == [{"action": "mastag_value_wgp-mask", "governor": ""}]


def test_boot_parameter_dialog_validates_hex_formats(qtbot):
    dialog = BootParameterDialog(
        option_key="wgp-mask",
        param_name="amdgpu.bc250_cc_wgp_mask",
        state={"active": "", "managed": ""},
    )
    qtbot.addWidget(dialog)

    # Empty is allowed (restores default)
    assert dialog.save_btn.isEnabled()

    # Invalid format disables save
    dialog.input_edit.setText("invalid-mask")
    assert not dialog.save_btn.isEnabled()

    # Valid 4x 5-bit hex mask enables save
    dialog.input_edit.setText("0x1f,0x1f,0x1e,0x1f")
    assert dialog.save_btn.isEnabled()
    assert dialog.value_text() == "0x1f,0x1f,0x1e,0x1f"


def test_boot_tab_shows_only_the_table_and_localized_button_tooltips(qtbot):
    prev_lang = current_language()
    try:
        set_language("en")
        page = AdditionalSettingsPage()
        qtbot.addWidget(page)
        page.resize(1200, 900)
        page.show()
        panel = page.panel

        assert set(TOOLTIPS) == {opt for opt, *_ in ROWS}

        arguments = {
            opt: {"managed": False, "configured": False, "active": False, "external": False}
            for opt in KERNEL_OPTIONS
        }
        tools = {
            "system_setup": {
                "helper_available": True,
                "kernel_options": {
                    "available": True,
                    "arguments": arguments,
                    "cu_unlock": {"supported": False, "mode": ""},
                    "parameters": {opt: {"supported": True} for opt in KERNEL_OPTIONS},
                },
            }
        }
        panel._update_kernel_options_control(tools)

        # No introductory blurb above the table.
        panel_texts = [lbl.text() for lbl in panel.kernel_options_panel.findChildren(QLabel)]
        assert not any("Each applies at the next boot" in text for text in panel_texts)

        # Every boot option button carries its descriptive hover tooltip.
        for option, *_ in ROWS:
            _name, _pill, button = panel.kernel_option_controls[option]
            assert button.toolTip() == TOOLTIPS[option]

        # Switching to Spanish translates every button tooltip cleanly.
        set_language("es")
        localize_widget_tree(page, "es")
        panel._update_kernel_options_control(tools)
        for option, *_ in ROWS:
            _name, _pill, button = panel.kernel_option_controls[option]
            assert button.toolTip()
            assert button.toolTip() != TOOLTIPS[option]

        # External options retain the explanation alongside the external note.
        arguments["mitigations=off"]["external"] = True
        panel._update_kernel_options_control(tools)
        mit_tip = panel.kernel_option_controls["mitigations=off"][2].toolTip()
        assert "CPU" in mit_tip
        assert "Control Center" in mit_tip
    finally:
        set_language(prev_lang)
