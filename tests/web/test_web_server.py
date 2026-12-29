"""The local web interface: who gets in, what a request may do, and that nothing outside the list runs."""

from __future__ import annotations

import http.client
import json
import re
import threading
import time
from pathlib import Path
from types import SimpleNamespace

import pytest
from bc250cc.application.system import web_access
from bc250cc.infrastructure import web_devices

from apps.web import actions, server

KEY = "ABCD-EFGH"


class Service:
    """Records what the web asked of the service layer; reads return small, valid shapes."""

    def __init__(self):
        self.calls = []

    def metricas_tiempo_real(self):
        return {"cpu": {"usage_percent": 1.0}}

    def __getattr__(self, name):
        def call(*args, **kwargs):
            self.calls.append((name, args))
            return {"message": "ok"}
        return call


class Settings:
    def read_local_config(self):
        return {}

    def save_local_config(self, values):
        return values


@pytest.fixture
def web(monkeypatch, tmp_path):
    monkeypatch.setattr("apps.tui.console.shutil.which", lambda _name: None)  # no pkttyagent in tests
    web_access.save_settings(pin=KEY, lan_password=False)
    web_devices.revoke_all()  # each test starts with no device: the list is bounded
    service = Service()
    container = SimpleNamespace(system_service=service, settings_service=Settings(), activity_service=None, platform=None)
    class Terminal:
        ready, closed = True, False

        def __init__(self, **_kwargs):
            self.job = {"id": 0}

        def request(self, op, **values):
            if op == "job":
                return self.job
            if op == "action":
                _, work = actions.all_actions()[values["action"]](httpd.web.ctx, values["params"], lambda _: "")
                work()
                self.job = {"id": self.job["id"] + 1, "done": True, "ok": True}
                return {"ok": True, "job": self.job["id"]}
            return {"ok": False}

        def close(self):
            self.closed = True

    httpd = server.Server(("127.0.0.1", 0), server.Web(container, terminal_factory=Terminal))
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    httpd.service = service
    yield httpd
    httpd.shutdown()
    httpd.server_close()


def test_duplicate_startup_cannot_revoke_the_active_servers_browsers(web):
    client = Client(web)
    assert client.login()[0].status == 200
    token = client.cookie.split("=", 1)[1]
    container = SimpleNamespace(system_service=web.service, settings_service=Settings(), activity_service=None, platform=None)
    for _attempt in range(3):
        candidate = server.Web(container)
        assert web_devices.session(token)
        with pytest.raises(OSError):
            server.Server(web.server_address, candidate)
        assert client.call("GET", "/api/session")[1]["authenticated"]
        assert web_devices.session(token)["control"]


def test_owner_selected_duration_and_hardware_permission_survive_server_restart(client):
    assert client.login()[0].status == 200
    token = client.cookie.split("=", 1)[1]
    device = web_devices.identity(token)
    web_devices.set_lifetime(device, 30 * 86400)
    original = web_devices.session(token)
    old_csrf = client.csrf
    container = SimpleNamespace(system_service=client.httpd.service, settings_service=Settings(), activity_service=None, platform=None)
    client.httpd.web = server.Web(container)
    assert not client.httpd.web.sessions
    response, restored = client.call("GET", "/api/session")
    assert response.status == 200 and restored["authenticated"] and restored["control"]
    assert restored["csrf"] == old_csrf
    assert web_devices.session(token)["expires"] == original["expires"]
    assert web_devices.session(token)["duration_seconds"] == 30 * 86400
    assert client.post("/api/performance/reset", {})[0].status == 200
    # Owner changes apply immediately to a resumed browser, too.
    web_devices.set_control(device, False)
    assert client.call("GET", "/api/session")[1]["control"] is False
    web_devices.revoke(device)
    assert client.call("GET", "/api/live")[0].status == 401


def test_expired_or_wrong_key_sessions_cannot_be_restored(client, monkeypatch):
    client.login()
    token = client.cookie.split("=", 1)[1]
    device = web_devices.identity(token)
    web_devices.set_lifetime(device, 30 * 86400)
    container = SimpleNamespace(system_service=client.httpd.service, settings_service=Settings(), activity_service=None, platform=None)
    web_access.save_settings(pin="NEWK-EY22")
    client.httpd.web = server.Web(container)
    assert client.call("GET", "/api/live")[0].status == 401
    # Changing the key back does not extend the owner's original deadline.
    web_access.save_settings(pin=KEY)
    client.httpd.web = server.Web(container)
    expiry = web_devices.session(token)["expires"]
    monkeypatch.setattr(web_devices.time, "time", lambda: expiry + 1)
    assert client.call("GET", "/api/live")[0].status == 401


def test_resume_cannot_use_a_device_code_as_a_cookie_or_grant_control(client):
    client.login(control=False)
    token = client.cookie.split("=", 1)[1]
    device = web_devices.identity(token)
    container = SimpleNamespace(system_service=client.httpd.service, settings_service=Settings(), activity_service=None, platform=None)
    client.httpd.web = server.Web(container)
    assert client.call("GET", "/api/session")[1]["control"] is False
    client.cookie = server.COOKIE + "=" + device
    assert client.call("GET", "/api/live")[0].status == 401


def test_binding_a_new_server_preserves_current_key_sessions_and_removes_old_generations(client):
    client.login()
    token = client.cookie.split("=", 1)[1]
    web_devices.set_lifetime(web_devices.identity(token), 30 * 86400)
    stale = web_devices.register("older-generation-cookie", "127.0.0.1", "Old", 3600, key_id="old-key")
    container = SimpleNamespace(system_service=client.httpd.service, settings_service=Settings(), activity_service=None, platform=None)
    resumed = server.Server(("127.0.0.1", 0), server.Web(container))
    thread = threading.Thread(target=resumed.serve_forever, daemon=True)
    thread.start()
    try:
        browser = Client(resumed)
        browser.cookie, browser.csrf = client.cookie, client.csrf
        assert browser.call("GET", "/api/session")[1]["control"] is True
        assert browser.post("/api/performance/reset", {})[0].status == 200
        assert all(entry["id"] != stale for entry in web_devices.devices())
    finally:
        resumed.shutdown()
        resumed.server_close()
        thread.join(timeout=5)


class Client:
    def __init__(self, httpd):
        self.port, self.cookie, self.csrf, self.httpd = httpd.server_address[1], "", "", httpd

    def call(self, method, path, body=None, headers=None):
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        sent = {"Host": f"127.0.0.1:{self.port}", **(headers or {})}
        if self.cookie:
            sent["Cookie"] = self.cookie
        if body is not None:
            sent["Content-Type"] = "application/json"
        connection.request(method, path, json.dumps(body) if body is not None else None, sent)
        response = connection.getresponse()
        raw = response.read()
        connection.close()
        try:
            return response, json.loads(raw)
        except ValueError:
            return response, raw

    def login(self, key=KEY, *, control=True):
        response, data = self.call("POST", "/api/login", {"key": key})
        if response.status == 200:
            self.cookie = response.getheader("Set-Cookie").split(";")[0]
            self.csrf = data["csrf"]
            # ``control=False`` stands for a session without control, as an older
            # version opened; a login today always gets it.
            web_devices.set_control(web_devices.identity(self.cookie.split("=", 1)[1]), control)
        return response, data

    def post(self, path, body, **headers):
        return self.call("POST", path, body, {"X-CSRF-Token": self.csrf, **headers})

    def action(self, name, params=None, **extra):
        return self.post("/api/action", {"action": name, "params": params or {}, **extra})[0].status

    def wait_idle(self):
        for _ in range(100):
            if self.call("GET", "/api/job")[1].get("done", True):
                return
            time.sleep(0.05)


@pytest.fixture
def client(web):
    return Client(web)


def test_the_page_is_public_but_every_api_route_needs_a_session(client):
    assert client.call("GET", "/")[0].status == 200
    assert client.call("GET", "/api/session")[1]["authenticated"] is False
    for route in ("/api/live", "/api/page?name=cpu", "/api/performance", "/api/job"):
        assert client.call("GET", route)[0].status == 401
    assert client.call("POST", "/api/action", {"action": "gpu.status"})[0].status == 401


def test_a_wrong_key_is_refused_and_five_wrong_keys_lock_even_the_right_one(client):
    for _ in range(5):
        assert client.login("WRONG-KEYS")[0].status == 401
    assert client.login()[0].status == 429


def test_login_sets_a_strict_http_only_cookie(client):
    response, data = client.login(KEY.lower().replace("-", " "))
    cookie = response.getheader("Set-Cookie")
    assert response.status == 200 and "HttpOnly" in cookie and "SameSite=Strict" in cookie
    assert data["csrf"] and client.call("GET", "/api/session")[1]["authenticated"] is True


def test_posts_need_the_csrf_token_and_the_same_origin(client):
    client.login()
    assert client.call("POST", "/api/logout", {})[0].status == 403
    assert client.post("/api/logout", {}, Origin="http://evil.example")[0].status == 403
    assert client.post("/api/logout", {}, **{"X-CSRF-Token": "x" * 43})[0].status == 403


def test_a_foreign_host_name_is_refused_against_dns_rebinding(client):
    client.login()
    assert client.call("GET", "/api/live", headers={"Host": "attacker.example"})[0].status == 400


def test_responses_carry_a_strict_policy_and_no_cors(client):
    response, _ = client.call("GET", "/")
    policy = response.getheader("Content-Security-Policy")
    assert "unsafe-inline" not in policy and "script-src 'self'" in policy and "frame-ancestors 'none'" in policy
    assert response.getheader("Access-Control-Allow-Origin") is None
    assert client.call("PUT", "/api/action", {})[0].status in (405, 501)
    assert client.call("DELETE", "/api/session")[0].status in (405, 501)


def test_only_listed_actions_run_and_their_parameters_are_checked(client):
    client.login()
    assert client.action("os.system", {"command": "id"}) == 400
    assert client.action("gpu.profile", {"min": "500; reboot", "max": 1000}, confirm=True) == 400
    assert client.action("gpu.profile", {"min": 500, "max": 99999}, confirm=True) == 400
    assert client.action("cu.apply", {"masks": [31, 31, 31, 99]}, confirm=True) == 400
    assert client.httpd.service.calls == []


def test_changes_need_confirmation_but_never_repeat_the_web_login_key(client, monkeypatch):
    from tools.qa.web.servicio_ejemplo import CU, GPU

    gpu = {
        **GPU,
        "allowed_min": 500,
        "allowed_max": 2400,
        "safe_points": [*GPU["safe_points"], {"frequency": 2400, "voltage": 1100}],
        "high_frequency_points": {"enabled": True, "ceiling_mhz": 2400},
    }
    monkeypatch.setattr(client.httpd.service, "estado_bc250", lambda: gpu)
    monkeypatch.setattr(client.httpd.service, "obtener_estado_cu_cache", lambda: CU)
    client.login()
    assert client.action("gpu.profile", {"min": 500, "max": 1800}) == 403
    assert client.action("gpu.profile", {"min": 500, "max": 1800}, confirm=True) == 200
    client.wait_idle()
    assert client.action("gpu.profile", {"min": 500, "max": 2400}, confirm=True) == 200
    client.wait_idle()
    assert client.action("cu.apply", {"masks": [7, 7, 7, 7]}) == 403
    assert client.action("cu.apply", {"masks": [7, 7, 7, 7]}, confirm=True) == 200
    client.wait_idle()
    assert [call for call in client.httpd.service.calls if call[0] == "aplicar_perfil_gpu"] == [
        ("aplicar_perfil_gpu", (500, 1800)), ("aplicar_perfil_gpu", (500, 2400))]


def test_the_password_is_only_typed_on_this_computer_unless_the_owner_allowed_it(client, monkeypatch):
    client.login()
    assert client.post("/api/job/input", {"text": "x"})[0].status == 200  # loopback
    monkeypatch.setattr(server, "is_loopback", lambda _address: False)
    assert client.post("/api/job/input", {"text": "x"})[0].status == 403
    web_access.save_settings(lan_password=True)
    assert client.post("/api/job/input", {"text": "x"})[0].status == 403


def test_the_action_list_is_closed_and_runs_nothing_outside_the_service_layer():
    assert set(actions.ACTIONS) == {
        "gddr6.monitor", "gddr6.prepare", "gpu.profile", "gpu.compat", "gpu.service", "gpu.high_points", "gpu.voltage", "gpu.voltage_custom", "gpu.save_boot",
        "gpu.status", "cpu.apply", "cpu.unlock", "cpu.unlock_persist", "cpu.unlock_persist_off", "cpu.persist", "cpu.persist_off", "cpu.export_decky", "cpu.review", "cu.sync", "cu.apply", "cu.save",
        "cu.action", "fan.channel", "fan.label", "fan.profile", "fan.service"}
    source = Path(actions.__file__).read_text(encoding="utf-8")
    assert not re.search(r"\b(subprocess|os\.system|eval|exec|open)\(|import (subprocess|os)\b", source)


def test_every_string_the_page_asks_for_is_in_the_catalogue():
    from apps.desktop.i18n.locale_catalog import LOCALE_DIRECTORY
    catalogue = json.loads((LOCALE_DIRECTORY / "en.json").read_text(encoding="utf-8"))
    strings = json.loads((server.DIST / "strings.json").read_text(encoding="utf-8"))
    assert strings and not [text for text in strings if text not in catalogue]


def test_the_theme_is_the_desktops_palette(client):
    data = client.call("GET", "/api/theme")[1]
    assert data["palettes"]["formal/light/green"]["panel"] == "#FFFFFF" and "blue_soft" in data["palettes"]["formal/dark/violet"]


def test_a_preference_needs_the_csrf_token_and_only_listed_ones_exist(client):
    client.login()
    assert client.post("/api/setting", {"action": "cpu.apply", "params": {}})[0].status == 400
    assert client.post("/api/setting", {"action": "cpu.profile", "params": {"key": "other"}})[0].status == 400
    csrf, client.csrf = client.csrf, "wrong"
    assert client.post("/api/setting", {"action": "cpu.profile", "params": {}})[0].status == 403
    client.csrf = csrf


@pytest.mark.parametrize("mask", [0, 0xFF, -1, "0x77", True, 3.5])
def test_the_core_unlock_takes_only_six_core_masks(client, mask):
    client.login()
    assert client.action("cpu.unlock", {"force_mask": False, "mask": mask}, confirm=True) == 400
    assert client.httpd.service.calls == []


def test_host_and_address_helpers():
    assert server.is_loopback("127.0.0.1") and server.is_loopback("::1") and not server.is_loopback("192.168.1.20")
    assert server.host_allowed("192.168.1.20:8250") and server.host_allowed("localhost:8250")
    assert not server.host_allowed("evil.example")
    assert server.host_allowed("bc250cc.local:8250")
    assert server.same_key("abcd efgh", KEY) and not server.same_key("", KEY)


def test_the_access_key_is_private_and_xdg_autostart_works_without_systemd(monkeypatch, tmp_path):
    from bc250cc.infrastructure import web_control
    key = web_control.access_key(renew=True)
    assert re.fullmatch(r"[A-Z2-9]{4}-[A-Z2-9]{4}", key) and web_control.settings_path().stat().st_mode & 0o777 == 0o600
    monkeypatch.setattr(web_control, "systemd_available", lambda: False)
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
    monkeypatch.setattr(web_control, "_command", lambda: ["/usr/bin/python", "-m", "apps.web"])
    assert web_control.set_autostart(True)["enabled"]
    assert web_control._desktop_path().is_file()
    assert not web_control.set_autostart(False)["enabled"]


def test_plain_http_lan_never_accepts_passwords_even_with_the_old_option(client, monkeypatch):
    client.login()
    monkeypatch.setattr(server, "is_loopback", lambda _address: False)
    web_access.save_settings(lan_password=True)
    assert client.post("/api/job/input", {"text": "secret"})[0].status == 403
    client.httpd.secure = True
    assert client.call("GET", "/api/session")[1]["password"] is True


def test_key_rotation_revokes_existing_browser_sessions(client):
    client.login()
    web_access.access_key(renew=True)
    assert client.call("GET", "/api/live")[0].status == 401


def test_another_browser_cannot_read_or_interrupt_a_job(client):
    client.login()
    other = Client(client.httpd)
    other.login()
    client.httpd.web.job_owner = client.cookie.split("=", 1)[1]
    assert other.call("GET", "/api/job")[1] == {"id": 0}
    assert other.post("/api/job/input", {"text": "secret"})[0].status == 403
    assert other.post("/api/job/interrupt", {})[0].status == 403


def test_delayed_console_input_cannot_reach_a_new_job(client):
    client.login()
    assert client.action("gpu.status") == 200
    client.wait_idle()
    job_id = client.call("GET", "/api/job")[1]["id"]
    assert client.action("gpu.status") == 200
    assert client.post("/api/job/input", {"id": job_id, "text": "old answer"})[0].status == 409
    assert client.post("/api/job/interrupt", {"id": job_id})[0].status == 409
    client.wait_idle()


def test_no_endpoint_opens_a_terminal(client):
    client.login()
    for path in ("ssh", "ssh/start", "ssh/input", "ssh/close", "shell", "terminal"):
        assert client.post("/api/" + path, {"text": "id"})[0].status == 404
        assert client.call("GET", "/api/" + path)[0].status == 404
    assert not any(name.startswith(("ssh", "shell")) for name in actions.all_actions())


def test_input_reaches_nothing_when_no_action_asks_for_it(client):
    client.login()
    assert client.post("/api/job/input", {"text": "id"})[1] == {"ok": False}


def test_failed_inherited_workflow_never_falls_back_to_another_terminal(monkeypatch):
    from apps.web.action_worker import InheritedTerminal
    calls = []
    monkeypatch.setattr("apps.web.action_worker.subprocess.call", lambda argv: calls.append(argv) or 1)
    terminal = InheritedTerminal()
    request = SimpleNamespace(argv=("bash", "workflow.sh"), title="test", status_file="status", log_file="log")
    assert terminal(request).terminal == "bc250-web"
    assert calls == [["bash", "workflow.sh"]]
    assert terminal.status == 1


def test_http_errors_do_not_log_the_client_address(client, caplog):
    import logging
    with caplog.at_level(logging.DEBUG):
        client.httpd.error_log("Connection from 192.0.2.123", logging.DEBUG)
    assert "192.0.2.123" not in caplog.text


def test_display_translation_never_changes_protocol_values(client):
    client.login()
    _, data = client.call("GET", "/api/i18n?lang=es", headers={"X-BC250-Language": "es"})
    assert data["language"] == "es"
    assert data["strings"]["Boot persistence"] == "Persistencia de arranque"
    _, session = client.call("GET", "/api/session", headers={"X-BC250-Language": "es"})
    assert session["authenticated"] is True
    assert session["csrf"] == client.csrf


@pytest.mark.parametrize("params", [[], "command", 1, True])
def test_actions_reject_non_object_parameters(client, params):
    client.login()
    assert client.post("/api/action", {"action": "gpu.profile", "params": params, "confirm": True})[0].status == 400
    assert client.httpd.service.calls == []


def test_cpu_manual_mode_must_be_a_boolean(client):
    client.login()
    assert client.action("cpu.apply", {"frequency": 3550, "temperature": 90, "vid": 1050, "manual": "yes", "scale": -34}, confirm=True) == 400
    assert client.httpd.service.calls == []


def test_plaintext_network_cannot_log_in_or_reuse_a_session_to_control_hardware(client, monkeypatch):
    client.login()
    monkeypatch.setattr(server, "is_loopback", lambda _address: False)
    assert client.action("gpu.profile", {"min": 500, "max": 1800}, confirm=True) == 403
    other = Client(client.httpd)
    assert other.login()[0].status == 403
    assert client.httpd.service.calls == []


def test_a_custom_port_does_not_overwrite_the_installed_server_pid(tmp_path, monkeypatch):
    from bc250cc.infrastructure import web_control
    monkeypatch.setenv("XDG_RUNTIME_DIR", str(tmp_path))
    monkeypatch.setattr(web_control, "options", lambda: {"port": 8250})
    original = tmp_path / "bc250-web.pid"
    original.write_text("12345")
    web_control.write_pid(18250)
    assert original.read_text() == "12345"
    assert (tmp_path / "bc250-web-18250.pid").is_file()


def test_job_panel_masks_native_sudo_password_and_rejects_control_input():
    from apps.tui.console import Console
    from apps.web.console_session import ConsoleSession
    session = ConsoleSession.__new__(ConsoleSession)
    session.job_console = Console("authorization")
    session._job_id, session._active = 1, True
    session._started, session._log_head, session._log_epoch = "", None, 0
    session._state_lock = threading.Lock()
    session.console = SimpleNamespace(send=lambda _: True)
    session.job_console.write("Continue? ")
    assert session.view()["interactive"] is True
    assert session.view()["waiting"] is False
    session.job_console.write("\nBC250 Linux password: ")
    assert session.view()["waiting"] is True
    assert session.request("input", text="dummy-password")["ok"] is True
    assert not session.view()["interactive"]
    assert not session.request("input", text="duplicate")["ok"]
    session.job_console.write("\nSelection: ")
    assert session.view()["interactive"] and not session.view()["waiting"]
    assert session.request("input", text="bad\ninput")["ok"] is False
    session._active = False
    assert session.request("input", text="dummy-password")["ok"] is False


@pytest.mark.parametrize("end", ["logout", "rotate", "disconnect"])
def test_local_terminal_is_revoked_with_the_browser_session(client, end):
    client.login()
    assert client.action("gpu.status") == 200
    token = client.cookie.split("=", 1)[1]
    terminal = client.httpd.web.local_sessions[token]
    if end == "logout":
        assert client.post("/api/logout", {})[0].status == 200
    elif end == "rotate":
        web_access.access_key(renew=True)
        assert client.call("GET", "/api/live")[0].status == 401
    else:
        web_devices.revoke(web_devices.identity(token))
        assert client.call("GET", "/api/live")[0].status == 401
    assert terminal.closed
    assert token not in client.httpd.web.local_sessions


@pytest.mark.parametrize("text", ["bad\ninput", "\x03", "\x7f", "x" * 257])
def test_terminal_input_cannot_inject_controls_or_be_silently_truncated(client, text):
    client.login()
    assert client.post("/api/job/input", {"text": text})[0].status == 400


def test_worker_completion_invalidates_the_reader_cache_once_per_job(client):
    client.login()
    assert client.action("gpu.status") == 200
    client.wait_idle()
    for _ in range(3):
        client.call("GET", "/api/job")
    calls = client.httpd.service.calls
    assert [name for name, _ in calls].count("invalidar_estado_herramientas") == 1
    assert client.action("gpu.status") == 200
    client.wait_idle()
    assert [name for name, _ in calls].count("invalidar_estado_herramientas") == 2


def test_build_identity_is_public_and_asset_urls_change_with_it(client):
    response, metadata = client.call("GET", "/api/version")
    assert response.status == 200
    assert set(metadata) == {"version"}
    version = metadata["version"]
    assert re.fullmatch(r"[a-f0-9]{16}", version)
    html = client.call("GET", "/")[1].decode()
    assert f'name="bc250-build" content="{version}"' in html
    assert f'webApp.js?v={version}' in html and f'styles.css?v={version}' in html
    assert client.call("GET", f"/webApp.js?v={version}")[0].status == 200


def test_build_updates_are_detected_without_restarting_the_server(client, tmp_path, monkeypatch):
    old_version = client.call("GET", "/api/version")[1]["version"]
    monkeypatch.setattr(server, "DIST", tmp_path)
    (tmp_path / "index.html").write_text('<meta name="bc250-build" content="' + "e" * 16 + '">')
    (tmp_path / "version.json").write_text(json.dumps({"version": "f" * 16}))
    assert old_version != client.call("GET", "/api/version")[1]["version"] == "e" * 16
    (tmp_path / "strings.json").write_text(json.dumps(["Custom"]))
    assert client.call("GET", "/api/i18n?lang=es")[1]["strings"] == {"Custom": "Personalizado"}


def test_own_memory_monitor_is_stopped_before_another_hardware_action(client):
    client.login()
    class Monitor:
        stopped = False
        interrupts = 0
        def request(self, op):
            if op == "interrupt":
                self.stopped = True
                self.interrupts += 1
                return {"ok": True}
            return {"id": 7, "kind": "gddr6.monitor", "done": self.stopped, "ok": True}
    monitor = Monitor()
    client.httpd.web.job_backend = monitor
    client.httpd.web.job_owner = client.cookie.split("=", 1)[1]
    assert client.action("gpu.status") == 200
    assert monitor.interrupts == 1


def test_another_browser_cannot_automatically_stop_the_memory_monitor(client):
    client.login()
    other = Client(client.httpd)
    other.login()
    operations = []
    monitor = SimpleNamespace(request=lambda op: operations.append(op) or {"id": 7, "kind": "gddr6.monitor", "done": False})
    client.httpd.web.job_backend = monitor
    client.httpd.web.job_owner = client.cookie.split("=", 1)[1]
    assert other.action("gpu.status") == 409
    assert "interrupt" not in operations


def test_new_device_can_monitor_but_cannot_self_grant_hardware_control(client):
    assert client.login(control=False)[0].status == 200
    assert client.call("GET", "/api/live")[0].status == 200
    assert client.call("GET", "/api/session")[1]["control"] is False
    for route, body in (("/api/action", {"action": "gpu.status"}),
                        ("/api/action", {"action": "fan.service", "params": {"operation": "enable"}}),
                        ("/api/job/input", {"text": "password"})):
        assert client.post(route, {**body, "control": True, "confirm": True})[0].status == 403
    assert not client.httpd.web.local_sessions
    device = web_devices.devices()[0]
    assert client.call("GET", "/api/session")[1]["device_code"] == device["id"][:8]
    web_devices.set_control(device["id"], True)
    assert client.call("GET", "/api/session")[1]["control"] is True
    assert client.action("gpu.status") == 200
    web_devices.set_control(device["id"], False)
    assert client.action("gpu.status") == 403


def test_desktop_revocation_invalidates_only_the_selected_browser(client):
    client.login()
    other = Client(client.httpd)
    other.login()
    web_devices.revoke(web_devices.identity(client.cookie.split("=", 1)[1]))
    assert client.call("GET", "/api/live")[0].status == 401
    assert other.call("GET", "/api/live")[0].status == 200
    web_devices.revoke_all()
    assert other.call("GET", "/api/live")[0].status == 401


def test_a_revoked_cookie_is_dead_and_a_new_login_is_another_device(client):
    client.login()
    revoked = client.cookie
    web_devices.revoke_all()
    assert client.call("GET", "/api/live")[0].status == 401
    client.cookie = ""
    client.login()
    assert client.cookie != revoked


def test_wrong_origin_scheme_is_rejected_even_on_same_host(client):
    client.login()
    assert client.post("/api/logout", {}, Origin=f"https://127.0.0.1:{client.port}")[0].status == 403


def test_network_policy_ignores_proxy_headers(client, monkeypatch):
    client.login()
    monkeypatch.setattr(server.web_network, "allows", lambda _peer, _networks: False)
    assert client.call("GET", "/api/live", headers={"X-Forwarded-For": "192.168.0.25"})[0].status == 403


def test_rotated_key_allows_a_fresh_monitoring_login_without_old_permissions(client):
    client.login()
    key = web_access.access_key(renew=True)
    assert client.login(key, control=False)[0].status == 200
    assert client.call("GET", "/api/session")[1]["authenticated"] is True
    assert client.action("gpu.status") == 403


def test_selected_duration_survives_the_initial_server_deadline_and_another_login(client):
    client.login()
    token = client.cookie.split("=", 1)[1]
    device = web_devices.identity(token)
    web_devices.set_lifetime(device, 7 * 86400)
    client.httpd.web.sessions[token] = (client.csrf, time.monotonic() - 1)
    assert client.call("GET", "/api/live")[0].status == 200
    other = Client(client.httpd)
    other.login()
    assert client.call("GET", "/api/live")[0].status == 200
    assert web_devices.session(token)["control"] is True


def test_browser_cannot_extend_its_own_session(client):
    client.login()
    token = client.cookie.split("=", 1)[1]
    before = web_devices.session(token)
    assert client.post("/api/session/expiry", {"seconds": 604800})[0].status == 404
    assert client.action("device.expiry", {"seconds": 604800}, confirm=True) == 400
    assert web_devices.session(token)["expires"] == before["expires"]
    assert web_devices.session(token)["duration_seconds"] is None


def test_installation_worker_is_served_with_same_origin_policy(client):
    assert "worker-src 'self'" in server.CSP
    response, body = client.call("GET", "/sw.js")
    assert response.status == 200
    assert "javascript" in response.getheader("Content-Type")
    assert body == (server.DIST / "sw.js").read_bytes()
    assert response.getheader("Cache-Control") == "no-store"


def test_local_name_link_is_shown_only_to_authenticated_lan_sessions(client, monkeypatch):
    monkeypatch.setattr(server.web_network, "local_hostname", lambda: "bc250.local")
    options = web_access.options()
    monkeypatch.setattr(web_access, "options", lambda: {**options, "lan": True})
    assert client.call("GET", "/api/session")[1]["named_url"] is None
    client.login()
    assert client.call("GET", "/api/session")[1]["named_url"] == f"http://bc250.local:{client.port}"
    monkeypatch.setattr(web_access, "options", lambda: {**options, "lan": False})
    assert client.call("GET", "/api/session")[1]["named_url"] is None


def test_scanning_the_qr_pairs_a_device_with_control_that_never_expires(client):
    from bc250cc.infrastructure import web_pairing

    token = web_pairing.issue()
    response, data = client.call("POST", "/api/login", {"key": token})
    cookie = response.getheader("Set-Cookie")
    assert response.status == 200 and f"Max-Age={server.PERMANENT_COOKIE_SECONDS}" in cookie
    client.cookie, client.csrf = cookie.split(";")[0], data["csrf"]
    session = client.call("GET", "/api/session")[1]
    assert session["authenticated"] and session["control"] is True
    assert client.post("/api/performance/reset", {})[0].status == 200
    device = web_devices.session(client.cookie.split("=", 1)[1])
    assert web_devices.is_permanent(device) and device["idle_seconds"] is None
    # The same QR cannot pair a second device.
    other = Client(client.httpd)
    assert other.call("POST", "/api/login", {"key": token})[0].status == 401
    # The in-process eight-hour cap does not apply to a paired device.
    web = client.httpd.web
    for cookie_token in tuple(web.sessions):
        csrf, _expires = web.sessions[cookie_token]
        web.sessions[cookie_token] = (csrf, 0.0)
    assert client.call("GET", "/api/session")[1]["authenticated"] is True


def test_the_typed_key_gives_permanent_control_like_the_qr(client):
    response, _data = client.call("POST", "/api/login", {"key": KEY})
    assert response.status == 200
    assert f"Max-Age={server.PERMANENT_COOKIE_SECONDS}" in response.getheader("Set-Cookie")
    client.cookie = response.getheader("Set-Cookie").split(";")[0]
    assert client.call("GET", "/api/session")[1]["control"] is True
    device = web_devices.session(client.cookie.split("=", 1)[1])
    assert web_devices.is_permanent(device) and device["idle_seconds"] is None


def test_a_session_without_control_from_an_older_version_can_still_be_approved(client):
    client.login(control=False)
    assert client.call("GET", "/api/session")[1]["control"] is False
    assert client.action("gpu.status") == 403
    web_devices.approve(web_devices.identity(client.cookie.split("=", 1)[1]))
    assert client.call("GET", "/api/session")[1]["control"] is True


class _Stopping:
    def __init__(self, backend=None):
        self.web = SimpleNamespace(job_backend=backend)
        self.stopped = 0

    def shutdown(self):
        self.stopped += 1


class _Backend:
    def __init__(self, job):
        self.job_state = job

    def request(self, _op):
        return self.job_state


def _watch(tmp_path, backend=None):
    version = tmp_path / "VERSION"
    version.write_text("1.22.1\n", encoding="utf-8")
    return server.UpdateWatch(_Stopping(backend), interval=0.01, path=version), version


def test_the_server_keeps_running_while_the_version_does_not_change(tmp_path):
    watch, _version = _watch(tmp_path)
    assert watch.running_version == "1.22.1"
    assert not watch.check() and not watch.check()


def test_an_installed_update_stops_the_server_once_it_has_settled(tmp_path):
    watch, version = _watch(tmp_path)
    version.write_text("1.22.2\n", encoding="utf-8")
    assert not watch.check()  # may still be mid-install
    assert watch.check()


def test_a_version_file_gone_during_the_upgrade_is_not_an_update(tmp_path):
    watch, version = _watch(tmp_path)
    version.unlink()
    assert not watch.check() and not watch.check()


def test_a_running_hardware_job_is_never_interrupted_by_an_update(tmp_path):
    backend = _Backend({"id": 3, "done": False})
    watch, version = _watch(tmp_path, backend)
    version.write_text("1.22.2\n", encoding="utf-8")
    assert not watch.check() and not watch.check()
    backend.job_state = {"id": 3, "done": True}
    assert watch.check()


def test_the_watch_stops_the_real_loop_and_asks_for_the_restart(tmp_path):
    watch, version = _watch(tmp_path)
    version.write_text("1.22.2\n", encoding="utf-8")
    watch.start()
    watch.join(timeout=5)
    assert watch.update_found and watch.server.stopped == 1


def test_a_real_server_process_restarts_on_the_new_code(tmp_path):
    """The whole path: serve, see the new version, stop, exec, serve again."""
    import subprocess
    import sys
    import textwrap

    version = tmp_path / "VERSION"
    version.write_text("1.0\n", encoding="utf-8")
    marks = tmp_path / "started"
    program = tmp_path / "program.py"
    program.write_text(textwrap.dedent(f"""
        import os, sys, threading, http.server
        sys.path[:0] = {[str(Path("sdk").resolve()), str(Path(".").resolve())]!r}
        from pathlib import Path
        from apps.web import server
        with open({str(marks)!r}, "a") as out:
            out.write("run\\n")
        if len(open({str(marks)!r}).read().split()) > 1:
            sys.exit(0)
        httpd = http.server.HTTPServer(("127.0.0.1", 0), http.server.BaseHTTPRequestHandler)
        httpd.web = type("W", (), {{"job_backend": None}})()
        watch = server.UpdateWatch(httpd, interval=0.05, path=Path({str(version)!r}))
        watch.start()
        threading.Timer(0.1, lambda: Path({str(version)!r}).write_text("2.0\\n")).start()
        httpd.serve_forever()
        watch.finished.set()
        httpd.server_close()
        assert watch.update_found
        os.execv(sys.executable, [sys.executable, *sys.orig_argv[1:]])
    """), encoding="utf-8")
    result = subprocess.run([sys.executable, str(program)], capture_output=True, text=True, timeout=30, check=False)
    assert result.returncode == 0, result.stderr
    assert marks.read_text().split() == ["run", "run"]


def test_previous_log_is_frozen_before_backend_reuse_and_private_to_its_owner(client):
    client.login()
    assert client.post('/api/action', {'action': 'gpu.status'})[0].status == 200
    backend = client.httpd.web.job_backend
    backend.job.update(label='First job', text='tail', log_pages=1, log_epoch=3, log_overlap=0, time='12:34')
    backend.log_page = lambda page, epoch: f'earlier job {backend.job["id"]}' if page == 0 and epoch == 3 else None
    first = backend.job['id']
    assert client.call('GET', f'/api/job?id={first}&page=0&epoch=3')[1] == {'text': f'earlier job {first}'}
    assert client.post('/api/action', {'action': 'gpu.status'})[0].status == 200
    assert backend.job['id'] != first
    response, job = client.call('GET', f'/api/job?id={first}')
    assert response.status == 200 and job['label'] == 'First job' and job['time'] == '12:34'
    path = f'/api/job?id={first}&page=0&epoch=3'
    assert client.call('GET', path)[1] == {'text': f'earlier job {first}'}
    other = Client(client.httpd)
    assert other.call('GET', path)[0].status == 401
    other.login()
    assert other.call('GET', path)[0].status == 404
    for suffix in ('&page=0&epoch=2', '&page=1&epoch=3', '&page=-2', '&page=invalid', '&epoch=bad'):
        assert client.call('GET', f'/api/job?id={first}' + suffix)[0].status in (400, 404)
    for _ in range(7):
        assert client.post('/api/action', {'action': 'gpu.status'})[0].status == 200
    assert len(client.httpd.web.job_logs) == 5
    assert client.call('GET', path)[0].status == 404


def test_report_uses_the_selected_failed_job_and_never_another_sessions_log(client, monkeypatch):
    from apps.web.modules import soporte

    monkeypatch.setattr("apps.desktop.core.report_facts.read_report_facts", lambda **kwargs: {})
    client.login()
    assert client.post("/api/action", {"action": "gpu.status"})[0].status == 200
    backend = client.httpd.web.job_backend
    first = backend.job["id"]
    path = f"/api/query?name=settings&section=support_report&report_job={first}"
    backend.job.update(
        label="llama.cpp · Vulkan", kind="ai.run", done=True, ok=False,
        log_pages=1, log_epoch=3, log_overlap=1,
        text="overlap\nBC250_TOOL_LLAMA_RUNTIME\nDiagnostic code: BC250-AI-005\n"
             "BC250_WORKFLOW exit_status=66 duration_seconds=2",
    )
    backend.log_page = lambda page, epoch: "compiler output\noverlap"

    for key, value in (("cancelled", True), ("action_needed", True), ("done", False), ("ok", True),
                       ("kind", "support.send"), ("kind", "support.preview")):
        old = backend.job.get(key)
        backend.job[key] = value
        data = client.call("GET", path)[1]["data"]["bloques"][0]
        assert not data["valores"].get("terminal")
        backend.job[key] = old

    assert client.post("/api/action", {"action": "gpu.status"})[0].status == 200
    backend.job.update(label="Unrelated newer log", text="unrelated details")
    response, data = client.call("GET", path)
    block = data["data"]["bloques"][0]
    values = block["valores"]
    assert response.status == 200 and values["summary"] == "llama.cpp · Vulkan"
    assert values["code"] == "BC250-AI-005" and values["area"] == "AI tools"
    assert values["terminal"].startswith("compiler output\noverlap\nBC250_TOOL_LLAMA_RUNTIME")
    assert values["terminal"].count("overlap") == 1
    assert "unrelated details" not in values["terminal"]
    draft = soporte._borrador({"kind": "problem", "values": values, "seen": block["vistos_iniciales"], "attach": False})
    document = soporte.formulario.payload(soporte._documento(draft))
    assert document["error"]["code"] == "BC250-AI-005"
    assert document["app"]["opened_from"] == "web"
    assert document["workflow"]["exit_status"] == 66 and document["workflow"]["duration_seconds"] == 2

    other = Client(client.httpd)
    other.login()
    data = other.call("GET", path)[1]["data"]["bloques"][0]
    assert not data["valores"].get("terminal") and not data["valores"].get("code")


def test_web_report_previews_and_sends_the_saved_draft_from_this_session(client, monkeypatch):
    from apps.web.modules import soporte

    sent = []
    monkeypatch.setattr(soporte.formulario, "submit", lambda report: sent.append(report.summary) or "R-test")
    client.login()

    def save(browser, title, *, referenced=True):
        response, body = browser.post("/api/setting", {
            "action": "support.draft", "draft_ref": referenced,
            "params": {"kind": "problem", "values": {"summary": title}, "attach": False},
        })
        assert response.status == 200
        return body["data"]["draft"]

    first = save(client, "first")
    second = save(client, "second")
    other = Client(client.httpd)
    other.login()
    save(other, "other browser", referenced=False)
    assert other.action("support.preview", {"draft": first}) == 400
    assert other.action("support.preview", {"scope": first}) == 400
    assert client.action("support.preview", {"draft": first}) == 200
    assert client.action("support.send", {"draft": first}, confirm=True) == 200
    assert client.action("support.send", {"draft": second}, confirm=True) == 200
    assert other.action("support.send", {}, confirm=True) == 200
    assert sent == ["first", "second", "other browser"]


@pytest.mark.parametrize('enabled', [False, True])
def test_passwordless_controls_choose_progress_without_changing_action_authorization(client, monkeypatch, enabled):
    monkeypatch.setattr(server.quick_auth, 'enabled', lambda: enabled)
    client.login()
    response, data = client.post('/api/action', {'action': 'gpu.status'})
    assert response.status == 200 and data['show_console'] is (not enabled)
    assert client.call('GET', '/api/job')[1]['id'] == data['job']
    # Preparation and firmware/memory actions are never classified as quiet controls.
    assert {'gddr6.monitor', 'cpu.unlock', 'cu.prepare', 'fans.tools', 'settings.quick_auth'}.isdisjoint(server.QUIET_ACTIONS)
    assert client.post('/api/action', {'action': 'gpu.profile', 'params': {'min': 1000, 'max': 1850}})[0].status == 403
