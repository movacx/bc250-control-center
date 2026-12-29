"""The local web interface: a stdlib HTTP server in front of the services the other frontends use.

Authentication is not optional: every route except the page itself, its
assets, the login, build version and the language catalogue needs a session opened with the
access key the desktop application shows. Mutating requests carry the
session's CSRF token, and only names from ``actions.ACTIONS`` ever run.
"""

from __future__ import annotations

import gzip
import hashlib
import hmac
import http.cookies
import io
import ipaddress
import json
import logging
import mimetypes
import os
import re
import secrets
import signal
import socket
import ssl
import sys
import threading
import time
import urllib.parse
from email.message import Message
from functools import lru_cache
from http import HTTPStatus
from itertools import product
from pathlib import Path

from bc250cc.application import ApplicationContainer
from bc250cc.application.system import quick_auth, web_access, web_network, web_pairing
from bc250cc.application.system import web_announcement as web_mdns
from bc250cc.application.system import web_sessions as web_devices
from bc250cc.application.system.privacy import redact_machine
from bc250cc.application.system.workflow_console import (
    TERMINAL_AUTH_ENV,
    set_translator,
)
from bc250cc.shared.errors import BoundaryError
from bc250cc.shared.version import version_file
from cheroot.ssl.builtin import BuiltinSSLAdapter
from cheroot.wsgi import Server as WsgiServer

from apps.desktop.i18n import (
    LANGUAGE_OPTIONS,
    SUPPORTED_LANGUAGES,
    normalize_language,
    set_language,
    tr,
)
from apps.desktop.theme import ACCENTS, STYLES, THEMES, _blend, theme_palette
from apps.tui.runtime import Context, describe_error
from apps.web.actions import SETTINGS, Invalid, all_actions
from apps.web.arguments import argument_parser
from apps.web.blackbox import BlackBox
from apps.web.console_session import ConsoleSession
from apps.web.data import PAGES, Live, performance
from apps.web.modules import AJUSTES, CONSULTAS, LECTURAS
from apps.web.network import LanMonitor

web_access.require_supported_version()

mimetypes.add_type("application/wasm", ".wasm")
logger = logging.getLogger(__name__)
DIST = Path(__file__).resolve().parent / "dist"
VERSION_FILE = version_file(Path(__file__).resolve().parents[2])
COOKIE = "bc250_session"
REPORT_ACTIONS = frozenset({"support.preview", "support.send"})
SESSION_SECONDS = 8 * 3600
SESSION_COOKIE_SECONDS = web_devices.MAX_SESSION_SECONDS
#: Browsers cap a cookie's life at about 400 days; a paired device is renewed on every visit.
PERMANENT_COOKIE_SECONDS = 400 * 24 * 3600
MAX_FAILS, LOCK_SECONDS = 5, 300
MAX_BODY = 160 * 1024
SMALL_ANSWER = 900  # bytes; less than one packet gains nothing from compression
HARDWARE_PAGES = frozenset({"cpu", "cu", "gpu", "fans"})
#: Presentation only: these operations use the narrowly authorized CPU/CU/GPU/fan helpers.
QUIET_ACTIONS = frozenset({
    "cpu.apply", "cpu.review", "cpu.persist", "cpu.persist_off", "cpu.export_decky",
    "gpu.profile", "gpu.compat", "gpu.service", "gpu.high_points", "gpu.voltage", "gpu.voltage_custom",
    "gpu.save_boot", "gpu.status", "cu.sync", "cu.apply", "cu.save", "cu.action", "cu.raw",
    "fan.channel", "fan.label", "fan.profile", "fan.service", "fans.apply",
})
#: Unprivileged toggles that print nothing unless they fail: never pop open an empty console.
SILENT_ACTIONS = frozenset({"black_box.control"})
CSP = ("default-src 'none'; script-src 'self' 'wasm-unsafe-eval'; style-src 'self' 'sha256-+bHRyQ0Z1/Lb6dgSILtTESBRCIFl8jkBb/dPQA4Pdnw='; img-src 'self' data: blob:; connect-src 'self'; "
       "manifest-src 'self'; worker-src 'self'; font-src 'self'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'")


def clean_key(value: object) -> str:
    return str(value or "").replace("-", "").replace(" ", "").upper()


def same_key(given: object, expected: str) -> bool:
    return bool(clean_key(given)) and hmac.compare_digest(clean_key(given).encode(), clean_key(expected).encode())


def is_loopback(address: str) -> bool:
    try:
        return ipaddress.ip_address(address.split("%")[0]).is_loopback
    except ValueError:
        return False


def host_allowed(header: str) -> bool:
    """Only an address, localhost or this machine's own name: a rebinding page names neither."""
    name = urllib.parse.urlsplit(f"//{header}").hostname or ""
    if name in ("localhost", web_network.LOCAL_ALIAS, socket.gethostname().lower(), f"{socket.gethostname().lower()}.local"):
        return True
    try:
        ipaddress.ip_address(name)
        return True
    except ValueError:
        return False


class Web:
    """Server state: the services, sessions and the failed-login ledger."""

    def __init__(self, container=None, *, terminal_factory=ConsoleSession) -> None:
        container = container or ApplicationContainer.production()
        self.ctx = Context(service=container.system_service, settings=container.settings_service,
                           activity=container.activity_service, platform=container.platform,
                           config=container.settings_service.read_local_config())
        self.live = Live(self.ctx)
        self.blackbox = BlackBox(container.system_service)
        self.terminal_factory = terminal_factory
        self.local_sessions: dict[str, ConsoleSession] = {}
        self.language = normalize_language(self.ctx.config.get("idioma", "auto"))
        self.sessions: dict[str, tuple[str, float]] = {}
        self.job_owner = ""
        self.job_backend = None
        self.live.monitor_job = lambda: self.job_backend.view() if self.job_backend is not None and hasattr(self.job_backend, "view") else {}
        self.job_logs = {}
        self.completed_job = None
        self.job_lock = threading.Lock()
        self.warming = threading.Lock()
        self.key = web_access.access_key()
        self.fails: dict[str, list[float]] = {}
        self.lock = threading.Lock()

    def speak(self, wanted: str | None) -> None:
        """Answer in the language of the page in use: what a reader translates is kept until it changes."""
        wanted = normalize_language(wanted or self.language)
        if wanted in SUPPORTED_LANGUAGES and wanted != self.language:
            self.language = wanted
            set_language(wanted)
            self.live.forget()

    def texts(self, wanted: str | None) -> dict:
        language = normalize_language(wanted or self.language)
        language = language if language in SUPPORTED_LANGUAGES else "en"
        return {"language": language, "languages": [{"key": key, "title": title} for key, title in LANGUAGE_OPTIONS if key != "auto"],
                "strings": {s: tr(s, language) for s in self._strings()}}

    def warm(self, handler) -> None:
        """Keep a console ready for a device that may act: an action then starts at once."""
        token = handler.token()
        if not (handler.can_type_password() and handler.may_control()):
            return
        with self.warming:
            terminal = self.local_sessions.get(token)
            if terminal is not None and not terminal.closed:
                return
            terminal = self.terminal_factory()
            self.local_sessions[token] = terminal
        # The device may have been disconnected while its console was starting.
        if not web_devices.session(token) or not handler.may_control():
            if self.local_sessions.pop(token, None) is terminal:
                terminal.close()

    @staticmethod
    def _strings() -> list[str]:
        try:
            return json.loads((DIST / "strings.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return []

    def locked(self, who: str) -> bool:
        now = time.monotonic()
        self.fails = {key: [t for t in times if now - t < LOCK_SECONDS]
                      for key, times in self.fails.items() if times and now - times[-1] < LOCK_SECONDS}
        if len(self.fails) >= 256 and who not in self.fails:
            return True
        recent = [t for t in self.fails.get(who, []) if now - t < LOCK_SECONDS]
        self.fails[who] = recent
        return len(recent) >= MAX_FAILS

    def login(self, who: str, key: object, agent: str = "") -> tuple[str, str] | None:
        with self.lock:
            if self.locked(who):
                raise PermissionError
            self._sync_key()
            # The key shown on the board and the one-time QR token prove the same
            # thing: this person can see the board. Either trusts the device.
            if not same_key(key, self.key) and not web_pairing.consume(str(key or "")):
                self.fails.setdefault(who, []).append(time.monotonic())
                return None
            self.fails.pop(who, None)
            now = time.monotonic()
            valid_ids = {device["id"] for device in web_devices.devices()}
            for token in tuple(self.sessions):
                if web_devices.identity(token) not in valid_ids:
                    self._drop_session(token)
            session = secrets.token_urlsafe(32)
            csrf = self._csrf(session)
            web_devices.register(session, who, agent, SESSION_SECONDS, key_id=self._key_id(), trusted=True)
            self.sessions[session] = (csrf, now + web_devices.PERMANENT_SECONDS)
            return session, csrf

    def _key_id(self) -> str:
        return hmac.new(self.key.encode(), b"bc250-session-key", "sha256").hexdigest()

    def _csrf(self, token: str) -> str:
        # Stable across restarts without persisting a cookie or CSRF secret.
        return hmac.new(self.key.encode(), b"bc250-csrf\0" + token.encode(), "sha256").hexdigest()

    def _sync_key(self):
        current = web_access.access_key()
        if not same_key(self.key, current):
            self.sessions.clear()
            web_devices.revoke_all()
            for terminal in self.local_sessions.values():
                terminal.close()
            self.local_sessions.clear()
            self.key = current

    def session(self, token: str) -> str | None:
        with self.lock:
            self._sync_key()
            csrf, expires = self.sessions.get(token, ("", 0))
            device = web_devices.session(token) if token else {}
            if device.get("key_id") != self._key_id():
                device = {}
            if not csrf and device:
                csrf = self._csrf(token)
                expires = time.monotonic() + max(0, float(device["expires"]) - time.time())
                self.sessions[token] = (csrf, expires)
            # A desktop-selected duration is authoritative; do not silently
            # reapply the original eight-hour cap held in this process.
            legacy_expired = (expires <= time.monotonic() and device.get("duration_seconds") is None
                              and not web_devices.is_permanent(device))
            if not csrf or not device or legacy_expired:
                self._drop_session(token)
                return None
            return csrf

    def _drop_session(self, token):
        self.sessions.pop(token, None)
        terminal = self.local_sessions.pop(token, None)
        if terminal:
            terminal.close()

    def busy(self) -> bool:
        return self.job_backend is not None and not self.job_backend.request("job").get("done", True)

    def job(self) -> dict:
        result = self.job_backend.request("job") if self.job_backend is not None else {"id": 0}
        identity = (self.job_backend, result.get("id"))
        if result.get("done") and identity != self.completed_job:
            self.completed_job = identity
            # Actions run in another process. Invalidate this reader's caches
            # after completion, including failed or partially applied actions.
            self.ctx.service.invalidar_estado_herramientas()
            self.live.forget()
        return result


class Handler:
    """Request/controller adapter; Cheroot owns HTTP parsing, TLS and workers."""

    def __init__(self, server, environ):
        self.server = server
        self.client_address = (environ.get("REMOTE_ADDR", ""), 0)
        self.path = environ.get("PATH_INFO", "/") + ("?" + environ["QUERY_STRING"] if environ.get("QUERY_STRING") else "")
        self.headers = Message()
        for name, value in environ.items():
            if name.startswith("HTTP_"):
                self.headers[name[5:].replace("_", "-")] = str(value)
        for key in ("CONTENT_TYPE", "CONTENT_LENGTH"):
            if environ.get(key):
                self.headers[key.replace("_", "-")] = str(environ[key])
        self.rfile = environ["wsgi.input"]
        self.wfile = io.BytesIO()
        self.response_status = 200
        self.response_headers = []

    def send_response(self, status):
        self.response_status = status

    def send_header(self, name, value):
        self.response_headers.append((name, value))

    def end_headers(self):
        pass

    @property
    def web(self) -> Web:
        return self.server.web

    # -- replies --------------------------------------------------------------------------------

    def reply(self, body: bytes, kind: str, status: int = 200, extra: dict | None = None) -> None:
        self.send_response(status)
        for name, value in {"Content-Type": kind, "Content-Length": str(len(body)),
                            "Content-Security-Policy": CSP, "X-Content-Type-Options": "nosniff",
                            "Referrer-Policy": "no-referrer", "Cross-Origin-Opener-Policy": "same-origin",
                            "Cross-Origin-Resource-Policy": "same-origin", "X-Frame-Options": "DENY",
                            "Cache-Control": "no-store", **(extra or {})}.items():
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(body)

    def json(self, payload, status: int = 200, extra: dict | None = None) -> None:
        language = normalize_language(self.headers.get("X-BC250-Language") or self.web.language)
        display_fields = {"title", "hint", "label", "name", "detail", "message", "error", "context", "primary", "value",
                          "applied_value", "applied_detail", "live_value", "live_detail", "detection_value", "detection_detail"}

        def localize(value, key=""):
            if isinstance(value, dict):
                return {k: localize(v, k) for k, v in value.items()}
            if isinstance(value, list):
                return [localize(v, key) for v in value]
            return tr(value, language) if isinstance(value, str) and key in display_fields else value

        if language != "en":
            payload = localize(payload)
        body = json.dumps(payload, ensure_ascii=False, separators=(",", ":"), default=str).encode()
        extra = dict(extra or {})
        # Session answers carry the CSRF token beside nothing a page can choose, so compressing them leaks nothing.
        if len(body) > SMALL_ANSWER and "gzip" in self.headers.get("Accept-Encoding", ""):
            body = gzip.compress(body, 3)
            extra.update({"Content-Encoding": "gzip", "Vary": "Accept-Encoding"})
        self.reply(body, "application/json", status, extra)

    def fail(self, message: str, status: int = 400, **more) -> None:
        self.json({"ok": False, "error": redact_machine(message), **more}, status)

    def body(self) -> dict:
        try:
            length = int(self.headers.get("Content-Length") or 0)
            data = json.loads(self.rfile.read(length)) if 0 < length <= MAX_BODY else {}
        except ValueError:
            return {}
        return data if isinstance(data, dict) else {}

    # -- guards ---------------------------------------------------------------------------------

    def token(self) -> str:
        jar = http.cookies.SimpleCookie()
        try:
            jar.load(self.headers.get("Cookie", ""))
        except http.cookies.CookieError:
            return ""
        return jar[COOKIE].value if COOKIE in jar else ""

    def origin_ok(self) -> bool:
        origin = self.headers.get("Origin")
        return origin is None or (urllib.parse.urlsplit(origin).netloc == self.headers.get("Host")
                                  and urllib.parse.urlsplit(origin).scheme == ("https" if self.server.secure else "http"))

    def may_control(self) -> bool:
        return bool(web_devices.session(self.token()).get("control"))

    def can_type_password(self) -> bool:
        return bool(getattr(self.server, "secure", False)) or is_loopback(self.client_address[0])

    # -- routing --------------------------------------------------------------------------------

    def route(self, method: str) -> None:
        if method not in {"GET", "POST"}:
            return self.fail("Method not allowed", 405)
        if not web_network.allows(self.client_address[0], self.server.allowed_networks):
            return self.fail("Access is limited to this computer and its home network.", 403)
        if int(self.headers.get("Content-Length", "0") or 0) > MAX_BODY:
            return self.fail("Request body too large", 413)
        if not host_allowed(self.headers.get("Host", "")):
            return self.fail("Bad host", 400)
        url = urllib.parse.urlsplit(self.path)
        path, query = url.path, {k: v[-1] for k, v in urllib.parse.parse_qs(url.query).items()}
        if not path.startswith("/api/"):
            return self.static(path) if method == "GET" else self.fail("Method not allowed", 405)
        if method == "POST" and not self.origin_ok():
            return self.fail("Origin not allowed", 403)
        if (method, path) == ("POST", "/api/login"):
            return self.login()
        if path == "/api/i18n":
            return self.json(self.web.texts(query.get("lang")))
        if method == "GET" and path == "/api/theme":
            return self.json(theme_data(self.web.ctx.settings.read_local_config()))
        if method == "GET" and path == "/api/version":
            # index.html is the document actually served on navigation. A stale
            # sidecar during an upgrade must not trigger an endless update offer.
            try:
                html = (DIST / "index.html").read_text(encoding="utf-8")
                match = re.search(r'<meta name="bc250-build" content="([a-f0-9]{16})">', html)
                version = match[1] if match else ""
            except OSError:
                version = ""
            return self.json({"version": version})
        csrf = self.web.session(self.token())
        if path == "/api/start":
            return self.json(self.start(csrf))
        if path == "/api/session":
            return self.json(self.session_data(csrf))
        if csrf is None:
            return self.fail("Authentication required", 401, authenticated=False)
        self.guarded(method, path, query, csrf)

    def session_data(self, csrf: str | None) -> dict:
        local_name = web_network.local_hostname() if csrf and web_access.options()["lan"] else ""
        scheme = "https" if getattr(self.server, "secure", False) else "http"
        return {"authenticated": csrf is not None, "csrf": csrf,
                          "password": self.can_type_password(), "encrypted": bool(getattr(self.server, "secure", False)),
                          "control": bool(csrf and web_devices.session(self.token()).get("control")),
                          "device_code": web_devices.identity(self.token())[:8] if csrf else None,
                          "named_url": f"{scheme}://{local_name}:{self.server.server_address[1]}" if local_name else None}

    def start(self, csrf: str | None) -> dict:
        """Everything the interface needs to draw its first page, in one round trip."""
        answer = {"session": self.session_data(csrf), "theme": theme_data(self.web.ctx.settings.read_local_config())}
        wanted = ""
        if csrf is not None:
            answer["preferences"] = self.web.live.reading("preferences")
            wanted = answer["preferences"]["valores"].get("language") or ""
            self.web.live.touch()
            self.web.warm(self)
        answer["texts"] = self.web.texts("" if wanted == "auto" else wanted)
        return answer

    def guarded(self, method: str, path: str, query: dict, csrf: str) -> None:
        if method == "POST" and not hmac.compare_digest(self.headers.get("X-CSRF-Token", ""), csrf):
            return self.fail("Invalid CSRF token", 403)
        if method == "POST" and path not in {"/api/logout", "/api/performance/reset", "/api/job/interrupt"}:
            if not web_devices.session(self.token()).get("control"):
                return self.fail("This device has monitoring access. Enable hardware control in Remote access on the desktop.", 403)
        if method == "GET" and path in {"/api/page", "/api/query", "/api/performance"}:
            self.web.speak(self.headers.get("X-BC250-Language"))
        handler = {"GET": self.GET, "POST": self.POST}[method].get(path)
        if handler is None:
            return self.fail("Not found", 404)
        try:
            handler(query if method == "GET" else self.body())
        except BoundaryError as error:
            self.fail(error.detail.message, 409, code=error.detail.code)
        except Exception as error:  # the page shows the sentence; the log keeps no personal data
            logger.debug("request failed", exc_info=True)
            self.fail(describe_error(error), 500)

    @property
    def GET(self) -> dict:
        return {"/api/live": self.live, "/api/page": self.page, "/api/query": self.query, "/api/performance": self.performance,
                "/api/job": self.job, "/api/blackbox": self.blackbox_read}

    @property
    def POST(self) -> dict:
        return {"/api/blackbox/control": self.blackbox_control, "/api/logout": self.logout, "/api/performance/reset": self.reset_statistics, "/api/action": self.action, "/api/setting": self.setting, "/api/job/input": self.job_input,
                "/api/job/interrupt": self.job_interrupt}

    # -- endpoints ------------------------------------------------------------------------------

    def login(self) -> None:
        if not self.can_type_password():
            return self.fail("HTTPS required", 403)
        try:
            result = self.web.login(self.client_address[0], self.body().get("key"), self.headers.get("User-Agent", ""))
        except PermissionError:
            return self.fail("Too many attempts. Try again in a few minutes.", 429)
        if result is None:
            return self.fail("That key is not right.", 401)
        session, csrf = result
        lifetime = PERMANENT_COOKIE_SECONDS if web_devices.is_permanent(web_devices.session(session)) else SESSION_COOKIE_SECONDS
        cookie = f"{COOKIE}={session}; Path=/; HttpOnly; SameSite=Strict; Max-Age={lifetime}"
        if getattr(self.server, "secure", False):
            cookie += "; Secure"
        self.json({"ok": True, "csrf": csrf}, extra={"Set-Cookie": cookie})

    def logout(self, _body: dict) -> None:
        with self.web.lock:
            self.web.sessions.pop(self.token(), None)
            web_devices.revoke(web_devices.identity(self.token()))
            terminal = self.web.local_sessions.pop(self.token(), None)
            if terminal:
                terminal.close()
        self.json({"ok": True}, extra={"Set-Cookie": f"{COOKIE}=; Path=/; HttpOnly; SameSite=Strict; Max-Age=0"})

    def live(self, _query: dict) -> None:
        self.web.live.touch()
        job = self.web.job() if self.web.job_owner == self.token() else None
        self.json({**self.web.live.live(), "job": {"id": job["id"], "done": job.get("done", True)} if job else None})

    def page(self, query: dict) -> None:
        name = query.get("name", "")
        if name not in PAGES and name not in LECTURAS:
            return self.fail("Not found", 404)
        self.web.live.touch()
        if name in HARDWARE_PAGES and not self.web.busy():
            self.web.warm(self)
        if name == "remote" and not self.may_control():
            # It carries the access key: a device that may only watch must not read it.
            return self.fail("This device has monitoring access. Enable hardware control in Remote access on the desktop.", 403)
        if name in LECTURAS:
            return self.json({"ok": True, "data": self.web.live.reading(name)})
        self.json({"ok": True, "data": self.web.live.page(name)})

    def query(self, query: dict) -> None:
        name = query.get("name", "")
        ask = CONSULTAS.get(name)
        if ask is None:
            return self.fail("Not found", 404)
        if query.get("name") == "remote.qr" and not self.may_control():
            return self.fail("This device has monitoring access. Enable hardware control in Remote access on the desktop.", 403)
        self.web.live.touch()
        if name == "settings" and query.get("section") == "support_report" and "report_job" in query:
            try:
                job_id = int(query["report_job"])
            except ValueError:
                return self.fail("Invalid parameter", 400)
            data = ask(self.web, query, report_job=self.report_job(job_id))
        else:
            data = ask(self.web, query)
        if query.get("name") in {"supervision.download", "remote.certificate"}:
            # Nombre cerrado elegido por el módulo, sin rutas ni nombres del cliente.
            return self.reply(data["text"].encode("utf-8"), "text/plain; charset=utf-8",
                              extra={"Content-Disposition": f'attachment; filename="{data["filename"]}"'})
        self.json({"ok": True, "data": data})

    def report_job(self, job_id: int) -> tuple[str, str] | None:
        """Read only the failed job that belongs to the browser requesting the report."""
        owner = self.token()
        with self.web.job_lock:
            record = self.web.job_logs.get((owner, job_id))
            backend = None
            if record is not None:
                job, pages = record
            elif self.web.job_owner == owner:
                job, pages = self.web.job(), ()
                backend = self.web.job_backend
            else:
                return None
            if (job_id <= 0 or job.get("id") != job_id or not job.get("done") or job.get("ok")
                    or job.get("cancelled") or job.get("action_needed")
                    or job.get("kind") in REPORT_ACTIONS):
                return None
            if backend is not None:
                pages = tuple(backend.log_page(page, job["log_epoch"]) for page in range(job.get("log_pages", 0)))
        tail = job.get("text", "")
        if pages and all(page is not None for page in pages):
            lines = tail.split("\n")
            tail = "\n".join((*pages, *lines[job.get("log_overlap", 0):]))
        return job.get("label", ""), tail

    def performance(self, query: dict) -> None:
        self.web.live.touch()
        self.json(performance(self.web.live, query))

    def blackbox_control(self, body: dict) -> None:
        if not self.can_type_password():
            return self.fail("HTTPS required", 403)
        try:
            result = self.web.blackbox.control(body)
        except ValueError as error:
            return self.fail(f"Invalid parameter: {error}", 400)
        self.json(result)

    def blackbox_read(self, query: dict) -> None:
        view = query.get("view", "recording")
        if view not in {"recording", "diagnosis"}:
            return self.fail("Not found", 404)
        data = self.web.blackbox.diagnosis(refresh=query.get("refresh") == "1") if view == "diagnosis" else self.web.blackbox.recording()
        self.json(data)

    def reset_statistics(self, _body: dict) -> None:
        self.web.live.recorder.log.reset_statistics()
        self.json({"ok": True})

    def action(self, body: dict) -> None:
        if not self.can_type_password():
            return self.fail("HTTPS required", 403)
        build = all_actions().get(str(body.get("action")))
        if build is None:
            return self.fail("Unknown action", 400)
        if not isinstance(body.get("params", {}), dict):
            return self.fail("Invalid parameter: params", 400)
        params = body.get("params") or {}
        if body["action"] in REPORT_ACTIONS:
            draft = params.get("draft", "")
            if set(params) - {"draft"} or not isinstance(draft, str) or (draft and not re.fullmatch(r"[a-f0-9]{32}", draft)):
                return self.fail("Invalid parameter: draft", 400)
            params = {"scope": self.report_scope(draft)}

        def shell(_command):
            return None  # Validation only; the tty worker executes it.

        try:
            level, _work = build(self.web.ctx, params, shell)
        except Invalid as error:
            return self.fail(f"Invalid parameter: {error}", 400)
        if level and body.get("confirm") is not True:
            return self.fail("This action needs confirmation.", 403, confirm=True)
        with self.web.job_lock:
            current = self.web.job()
            if (current.get("kind") == "gddr6.monitor" and not current.get("done", True)
                    and self.web.job_owner == self.token() and body["action"] != "gddr6.monitor"):
                self.web.job_backend.request("interrupt")
                deadline = time.monotonic() + 5
                while not current.get("done", True) and time.monotonic() < deadline:
                    time.sleep(.05)
                    current = self.web.job()
            if current.get("id") and not current.get("done", True):
                return self.fail("Another hardware action is still running.", 409)
            with self.web.warming:
                terminal = self.web.local_sessions.get(self.token())
                if terminal is None or terminal.closed:
                    terminal = self.web.terminal_factory()
                    self.web.local_sessions[self.token()] = terminal
            deadline = time.monotonic() + 5
            while not terminal.ready and not terminal.closed and time.monotonic() < deadline:
                time.sleep(.02)
            if not terminal.ready:
                return self.fail("The control terminal is unavailable. Retry the action.", 409)
            # Freeze the old terminal before a reusable backend starts its next job.
            pages = tuple(self.web.job_backend.log_page(page, current["log_epoch"])
                          for page in range(current.get("log_pages", 0))) if current.get("id") else ()
            result = terminal.request("action", action=body["action"], params=params,
                                      title=str(body.get("title") or body["action"])[:80], confirmed=bool(body.get("confirm")),
                                      language=normalize_language(self.headers.get("X-BC250-Language") or self.web.language))
            if not result.get("ok"):
                return self.fail(result.get("error", "Terminal disconnected"), 409)
            if current.get("id"):
                logs = self.web.job_logs
                logs[self.web.job_owner, current["id"]] = (dict(current), pages)
                if len(logs) > 5:
                    del logs[next(iter(logs))]
            self.web.job_owner, self.web.job_backend = self.token(), terminal
            job = result["job"]
        self.web.live.forget()
        self.json({"ok": True, "job": job,
                   "show_console": body["action"] not in SILENT_ACTIONS and not (body["action"] in QUIET_ACTIONS and quick_auth.enabled())})

    def setting(self, body: dict) -> None:
        """Save a preference: it touches no hardware, so it needs no console."""
        save = {**SETTINGS, **AJUSTES}.get(str(body.get("action")))
        if save is None or not isinstance(body.get("params", {}), dict):
            return self.fail("Unknown action", 400)
        try:
            params = body.get("params") or {}
            if body["action"] == "support.draft":
                draft = secrets.token_hex(16) if body.get("draft_ref") is True else ""
                save(self.web.ctx, params, scope=self.report_scope(draft))
                answer = {"draft": draft}
            else:
                answer = save(self.web.ctx, params)
        except Invalid as error:
            return self.fail(f"Invalid parameter: {error}", 400)
        self.web.live.forget()
        self.json({"ok": True, **({"data": answer} if isinstance(answer, dict) else {})})

    def report_scope(self, draft: str) -> str:
        """A filename derived on the server from the session and the saved form's reference."""
        return hmac.digest(self.token().encode(), ("report:" + draft).encode(), "sha256").hex()

    def job_input(self, body: dict) -> None:
        if not self.can_type_password():
            return self.fail("The password is only accepted on this computer, or after turning that option on.", 403)
        text = str(body.get("text", ""))
        if len(text) > 256 or any(ord(c) < 32 or ord(c) == 127 for c in text):
            return self.fail("Invalid parameter: terminal input", 400)
        with self.web.job_lock:
            if self.web.job_owner and self.web.job_owner != self.token():
                return self.fail("This operation belongs to another session.", 403)
            terminal = self.web.job_backend
            if "id" in body and self.web.job().get("id") != body["id"]:
                return self.fail("This operation has ended.", 409)
        self.json(terminal.request("input", text=text) if terminal is not None else {"ok": False})

    def job(self, query: dict) -> None:
        owner = self.token()
        with self.web.job_lock:
            if "id" not in query:
                return self.json(self.web.job() if self.web.job_owner == owner else {"id": 0})
            try:
                job_id = int(query["id"])
                page = int(query.get("page", -1))
                epoch = int(query.get("epoch", 0))
            except ValueError:
                return self.fail("Invalid parameter", 400)
            record = self.web.job_logs.get((owner, job_id))
            if record is not None:
                job, pages = record
                part = pages[page] if 0 <= page < len(pages) and epoch == job.get("log_epoch") else None
            elif self.web.job_owner == owner:
                job = self.web.job()
                if job.get("id") != job_id:
                    return self.fail("Not found", 404)
                part = self.web.job_backend.log_page(page, epoch) if 0 <= page < job.get("log_pages", 0) else None
            else:
                return self.fail("Not found", 404)
        if page == -1:
            return self.json(job)
        if part is None:
            return self.fail("Not found", 404)
        self.json({"text": part})

    def job_interrupt(self, body: dict) -> None:
        with self.web.job_lock:
            if self.web.job_owner != self.token():
                return self.fail("This operation belongs to another session.", 403)
            terminal = self.web.job_backend
            if "id" in body and self.web.job().get("id") != body["id"]:
                return self.fail("This operation has ended.", 409)
        self.json(terminal.request("interrupt") if terminal is not None else {"ok": False})

    def static(self, path: str) -> None:
        target = (DIST / path.lstrip("/")).resolve()
        if path in ("", "/") or not target.is_file() or DIST.resolve() not in target.parents:
            if "." in path.rsplit("/", 1)[-1]:
                return self.fail("Not found", 404)
            target = DIST / "index.html"
        kind = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
        stamp = target.stat()
        digest = asset_digest(target, stamp.st_ino, stamp.st_mtime_ns, stamp.st_size)
        tag = f'"{digest}"'
        headers = {**self.file_headers(target), "ETag": tag}
        if self.headers.get("If-None-Match") == tag:
            return self.reply(b"", kind, 304, headers)
        self.reply(self.packed(target, digest), kind + ("; charset=utf-8" if kind.startswith("text") or "javascript" in kind
                                                        else ""), extra=headers)

    _COMPRESSIBLE_SUFFIXES = {".wasm", ".js", ".mjs", ".json", ".css", ".ttf", ".otf", ".xml", ".svg"}

    def packs(self, target: Path) -> bool:
        return target.suffix in self._COMPRESSIBLE_SUFFIXES and "gzip" in self.headers.get("Accept-Encoding", "")

    def packed(self, target: Path, digest: str | None = None) -> bytes:
        if not self.packs(target):
            return target.read_bytes()
        if digest is None:
            stamp = target.stat()
            digest = asset_digest(target, stamp.st_ino, stamp.st_mtime_ns, stamp.st_size)
        return gzipped(target, digest)

    def file_headers(self, target: Path) -> dict:
        headers = {"Cache-Control": "no-store" if target.name in {"index.html", "sw.js"} else "no-cache"}
        if target.suffix == ".wasm":  # its name carries its own hash
            headers["Cache-Control"] = "public, max-age=31536000, immutable"
        if target.suffix in self._COMPRESSIBLE_SUFFIXES:
            headers["Vary"] = "Accept-Encoding"
        if self.packs(target):
            headers["Content-Encoding"] = "gzip"
        return headers


@lru_cache(maxsize=128)
def asset_digest(target: Path, _ino: int, _mtime_ns: int, _size: int) -> str:
    return hashlib.sha256(target.read_bytes()).hexdigest()[:20]


@lru_cache(maxsize=96)
def gzipped(target: Path, _digest: str) -> bytes:
    return gzip.compress(target.read_bytes(), 6)


def pack_assets() -> None:
    """Compress the program before the first phone asks for it: 15 MB take the board about a second."""
    for target in sorted(DIST.rglob("*")):
        if target.is_file() and target.suffix in {".wasm", ".js", ".ttf"}:
            resolved = target.resolve()
            stamp = resolved.stat()
            digest = asset_digest(resolved, stamp.st_ino, stamp.st_mtime_ns, stamp.st_size)
            gzipped(resolved, digest)


@lru_cache(maxsize=1)
def _palettes() -> dict:
    """Every desktop palette in the formal style, by "theme/accent"."""
    palettes = {}
    for style, theme, accent in product(STYLES, THEMES, ACCENTS):
        palette = {name: value for name, value in theme_palette(theme, accent, style).items() if isinstance(value, str)}
        fill, line = palette["panel_raised"], palette["border"]
        # The core-unlock panel: a muted brick, as the desktop draws it.
        palette["risk_fill"] = _blend(fill, palette["red"], 0.10)
        palette["risk_line"] = _blend(line, palette["red"], 0.11)
        palettes[f"{style}/{theme}/{accent}"] = palette
    return palettes


def theme_data(config: dict) -> dict:
    """The palettes and the pair chosen for the web, or the desktop's default."""
    theme = config.get("web_theme") if config.get("web_theme") in (*THEMES, "system") else "dark"
    style = config.get("web_style") if config.get("web_style") in STYLES else "formal"
    accent = config.get("web_accent") if config.get("web_accent") in ACCENTS else "green"
    return {"style": style, "theme": theme, "accent": accent, "themes": list(THEMES), "accents": list(ACCENTS), "palettes": _palettes()}


class Server(WsgiServer):
    """Bounded WSGI server with native TLS; no development HTTP server."""

    def __init__(self, address: tuple[str, int], web: Web, *, certificate=None, networks=None):
        self.web = web
        self.secure = certificate is not None
        self.allowed_networks = list(networks or [])
        super().__init__(address, self.application, numthreads=4, max=12, request_queue_size=16,
                         accepted_queue_size=16, accepted_queue_timeout=1, timeout=30, shutdown_timeout=2)
        self.keep_alive_conn_limit = 12
        self.max_request_header_size = 16 * 1024
        self.max_request_body_size = MAX_BODY
        self.software = "bc250-web"
        if certificate:
            self.update_certificate(certificate)
        self.prepare()
        self.server_address = self.bind_addr
        # Browser permissions and expiry remain in the private registry. A
        # restart never clears them; Web.session binds them to the current key.
        for device in web_devices.devices():
            if device.get("key_id") != web._key_id():
                web_devices.revoke(device["id"])

    def update_certificate(self, certificate):
        cert, key = certificate
        adapter = BuiltinSSLAdapter(str(cert), str(key))
        adapter.context.minimum_version = ssl.TLSVersion.TLSv1_2
        # The leaf is renewed often; sending the authority with it lets the phone
        # app remember the authority, whose fingerprint Remote access shows.
        authority = Path(cert).with_name("authority.crt")
        if authority.is_file():
            adapter.context.load_verify_locations(str(authority))
        # Swap a fully initialized adapter. Existing TLS connections keep their
        # own context; new connections receive the renewed certificate.
        self.ssl_adapter = adapter

    def error_log(self, msg="", level=logging.INFO, traceback=False):
        # Cheroot messages may contain request bytes or addresses. Keep the
        # event only; never log credentials, URLs or terminal input.
        logger.log(level, "HTTPS connection failed")

    def application(self, environ, start_response):
        handler = Handler(self, environ)
        try:
            handler.route(environ["REQUEST_METHOD"])
        except Exception:
            handler.response_headers.clear()
            handler.wfile = io.BytesIO()
            handler.fail("Request could not be processed", 400)
        start_response(f"{handler.response_status} {HTTPStatus(handler.response_status).phrase}", handler.response_headers)
        return [handler.wfile.getvalue()]

    def serve_forever(self):
        self.serve()

    def shutdown(self):
        self.stop()

    def server_close(self):
        for terminal in self.web.local_sessions.values():
            terminal.close()
        self.stop()


def installed_version(path: Path = VERSION_FILE) -> str:
    try:
        return path.read_text(encoding="utf-8").strip()
    except OSError:
        return ""


class UpdateWatch(threading.Thread):
    """Stop the server when a newer package replaces the code it is running.

    A package upgrade only swaps files: this process kept serving the old code
    in memory, so the desktop and the web disagreed until someone stopped web
    access by hand. A version seen twice has finished installing, and a running
    hardware job is left to finish. ``main`` then starts the new code over this
    process; sessions live on disk, so browsers stay signed in.
    """

    def __init__(self, server, *, interval: float = 30.0, path: Path = VERSION_FILE) -> None:
        super().__init__(daemon=True, name="bc250-web-update-watch")
        self.server = server
        self.interval = interval
        self.path = path
        self.running_version = installed_version(path)
        self.candidate = ""
        self.update_found = False
        self.finished = threading.Event()

    def busy(self) -> bool:
        backend = self.server.web.job_backend
        if backend is None:
            return False
        try:
            view = getattr(backend, "view", None)
            job = view() if view else backend.request("job")
        except Exception:  # noqa: BLE001 - a dead terminal is not a running job
            return False
        return bool(job and job.get("id")) and not job.get("done", True)

    def check(self) -> bool:
        """One look at the disk. True when the server should stop now."""
        current = installed_version(self.path)
        if not current or current == self.running_version:
            self.candidate = ""
            return False
        settled = current == self.candidate
        self.candidate = current
        return settled and not self.busy()

    def run(self) -> None:
        while not self.finished.wait(self.interval):
            if self.check():
                self.update_found = True
                self.server.shutdown()
                return


def main(argv: list[str] | None = None) -> int:
    parser = argument_parser()
    args = parser.parse_args(argv)
    if os.geteuid() == 0:
        parser.error("Run the web interface as your ordinary Linux user, never as root.")
    options = web_access.options()
    host = args.host or ("0.0.0.0" if options["lan"] else "127.0.0.1")  # nosec B104 - only when the owner turned it on
    port = args.port or options["port"]
    os.environ[TERMINAL_AUTH_ENV] = "1"  # passwords are asked on the job's console, never in a window
    os.environ["SSH_ASKPASS_REQUIRE"] = "never"
    logging.basicConfig(level=logging.WARNING)
    key = web_access.access_key()
    web = Web()
    set_language(web.language)
    set_translator(tr)
    encrypted = options["tls"] and not args.http
    if not encrypted and not is_loopback(host):
        parser.error("Home-network access requires HTTPS. HTTP is available only on loopback.")
    networks = web_network.home_networks() if not is_loopback(host) else []
    server = Server((host, port), web, certificate=web_access.tls_certificate() if encrypted else None, networks=networks)
    watch = None
    try:
        # Advertise the alias only after acquiring the port. Failed duplicate
        # startups must neither publish a competing alias nor clear sessions.
        lan_enabled = not is_loopback(host)
        with LanMonitor(server, enabled=lan_enabled), web_mdns.LanAlias(enabled=lan_enabled):
            web_access.write_pid(port)
            print(f"BC250 Control Center web: {'https' if server.secure else 'http'}://{host}:{port}", flush=True)
            if sys.stdout.isatty():  # never into a journal: the key opens hardware controls
                print(f"Access key: {key}", flush=True)
            for name in (signal.SIGINT, signal.SIGTERM):
                signal.signal(name, lambda *_: threading.Thread(target=server.shutdown, daemon=True).start())
            watch = UpdateWatch(server)
            watch.start()
            threading.Thread(target=pack_assets, name="bc250-web-pack", daemon=True).start()
            server.serve_forever()
            watch.finished.set()
    finally:
        server.server_close()
    if watch is not None and watch.update_found:
        logger.warning("A new version was installed; restarting the web interface.")
        # orig_argv keeps "-m apps.web" and any option this server started with.
        os.execv(sys.executable, [sys.executable, *sys.orig_argv[1:]])  # nosec B606 - this same program
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
