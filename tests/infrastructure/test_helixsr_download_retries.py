"""Exercise the actual download function against an interrupted local GET."""
import shutil
import socket
import subprocess
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from bc250cc.infrastructure.gpu.stack.helixsr import _fetch_check


@pytest.mark.skipif(shutil.which('curl') is None, reason='curl is required')
def test_download_retries_a_dropped_connection_and_truncates_partial_output(tmp_path):
    attempts = []
    payload = b'reviewed download\n'
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            attempts.append(self.path)
            self.send_response(200)
            self.send_header('Content-Length', str(len(payload)))
            self.end_headers()
            self.wfile.write(payload[:4] if len(attempts) == 1 else payload)
            self.wfile.flush()
            if len(attempts) == 1:
                self.connection.shutdown(socket.SHUT_RDWR)
        def log_message(self, *args):
            pass
    server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    target = tmp_path / 'download'
    try:
        command = _fetch_check() + '\nbc250_fetch "$1" "$2"'
        result = subprocess.run(['bash', '-c', command, 'download', str(target),
            f'http://127.0.0.1:{server.server_port}/asset'], capture_output=True, text=True, timeout=15)
    finally:
        server.shutdown()
        thread.join()
        server.server_close()
    assert result.returncode == 0, result.stderr
    assert len(attempts) == 2
    assert target.read_bytes() == payload
