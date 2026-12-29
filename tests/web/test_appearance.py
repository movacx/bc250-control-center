"""The palettes the web draws with are the desktop's own."""

from types import SimpleNamespace

from apps.desktop.theme import ACCENTS, STYLES, THEMES, theme_palette
from apps.web.modules import configuracion
from apps.web.server import theme_data


def test_every_desktop_palette_is_offered():
    data = theme_data({})
    assert set(data["palettes"]) == {f"{style}/{theme}/{accent}" for style in STYLES for theme in THEMES for accent in ACCENTS}
    assert (data["theme"], data["accent"]) == ("dark", "green")
    for key, colours in data["palettes"].items():
        style, theme, accent = key.split("/")
        desktop = theme_palette(theme, accent, style)
        assert {name: colours[name] for name in desktop if isinstance(desktop[name], str)} == {
            name: value for name, value in desktop.items() if isinstance(value, str)}


def test_the_saved_choice_is_used_and_a_bad_one_is_not():
    assert theme_data({"web_theme": "light", "web_accent": "teal"})["theme"] == "light"
    data = theme_data({"web_theme": "../x", "web_accent": 7})
    assert (data["theme"], data["accent"]) == ("dark", "green")


def test_dashboard_board_header_is_opt_in_in_appearance_and_is_resettable():
    key = "dashboard_board_header"
    stored = {"web_prefs": {"density": "compact"}}
    context = SimpleNamespace(settings=SimpleNamespace(read_local_config=lambda: stored, save_local_config=stored.update))

    def switch_state():
        preferences = configuracion.preferencias(stored)
        groups = configuracion.apariencia(context, preferences)
        return next(row["control"]["activo"] for group in groups for row in group["bloques"]
                    if row.get("control", {}).get("clave") == key)

    assert switch_state() is False
    configuracion.guardar_preferencia(context, {"key": key, "value": True})
    assert switch_state() is True
    assert configuracion.preferencias(stored)["density"] == "compact"
    configuracion.reiniciar_preferencias(context, {})
    assert switch_state() is False
