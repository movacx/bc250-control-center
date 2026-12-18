"""Daemon transport must not replay a hardware command with an unknown result."""

import socket
import threading

import pytest
from bc250cc.infrastructure.ipc.native_daemon import (
    DaemonOutcomeUnknown,
    NativeDaemonClient,
    get_daemon_client,
)


def test_lost_write_response_is_not_replayed(tmp_path):
    path = str(tmp_path / "daemon.sock")
    server = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    server.bind(path)
    server.listen(2)
    received = []

    def serve():
        connection, _ = server.accept()
        with connection:
            received.append(connection.recv(4096))

    thread = threading.Thread(target=serve)
    thread.start()
    try:
        with pytest.raises(DaemonOutcomeUnknown):
            NativeDaemonClient(socket_path=path).request("service", action="restart")
        thread.join(timeout=2)
        assert len(received) == 1
        server.settimeout(0.1)
        with pytest.raises(TimeoutError):
            server.accept()
    finally:
        server.close()
        thread.join(timeout=2)


def test_shared_clients_respect_requested_timeout(tmp_path):
    path = str(tmp_path / "daemon.sock")
    short = get_daemon_client(path, timeout=5)
    long = get_daemon_client(path, timeout=15)
    assert short is get_daemon_client(path, timeout=5)
    assert short is not long
    assert long._timeout == 15
