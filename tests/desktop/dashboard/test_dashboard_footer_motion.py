"""Coverage for the dashboard link animations."""

from __future__ import annotations

from PyQt6.QtCore import Qt

from apps.desktop.components.dashboard_footer import DashboardFooter


def test_the_animations_take_turns_at_random_one_at_a_time(qtbot):
    import random

    footer = DashboardFooter()
    qtbot.addWidget(footer)
    footer.set_report_glow(True)
    footer.show()
    qtbot.waitExposed(footer)
    footer._turns.stop()  # the test takes the turns itself
    footer._random = random.Random(7)
    animated = [footer.repositories_button, footer.contact_button, footer.telegram_button,
                footer.report_button, footer.support_button]
    for button in animated:
        # Offscreen, the pointer rests on the first button and would pause it.
        button.setAttribute(Qt.WidgetAttribute.WA_UnderMouse, False)
    order = []
    for _ in range(60):
        chosen = footer.take_turn()
        assert chosen is not None
        # One at a time: nobody else may start while it moves.
        assert footer.take_turn() is None
        assert [button for button in animated if button.playing()] == [chosen]
        order.append(chosen)
        chosen.motion.setCurrentTime(chosen.motion.duration())  # let it finish
        qtbot.waitUntil(lambda button=chosen: not button.playing(), timeout=1000)
    assert set(order) == set(animated)
    assert all(first is not second for first, second in zip(order, order[1:]))
    assert order[:len(animated)] != animated  # not left to right any more
    # The update badge keeps its own loop and never takes a turn.
    assert footer.update_button not in order
    footer.telegram_button._set("_dx", 0.6)
    footer.contact_button._set("_sx", 1.18)
    footer.repositories_button._set("_dy", -0.26)
    for button in animated:
        assert not button.grab().isNull()
    footer.set_report_glow(False)
    assert footer.take_turn() is None
    assert all(button._at_rest() and not button.glowing() for button in animated)
