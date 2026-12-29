"""The boot coordination file must keep the inode held by live readers."""

import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "platform/systemd/tmpfiles.d/bc250-control-center.conf"


def test_tmpfiles_keeps_existing_lock_inode_and_content(tmp_path):
    tool = shutil.which("systemd-tmpfiles")
    if not tool:
        pytest.skip("systemd-tmpfiles is unavailable")
    config = CONFIG.read_text(encoding="utf-8")
    assert "f /run/bc250-smu-run.lock 0644 root root - -" in config
    # A non-root test cannot chown to root inside its isolated --root tree.
    config = config.replace("0644 root root", "0644 - -")
    destination = tmp_path / "etc/tmpfiles.d"
    destination.mkdir(parents=True)
    (destination / "bc250.conf").write_text(config, encoding="utf-8")
    run = tmp_path / "run"
    run.mkdir()
    lock = run / "bc250-smu-run.lock"
    lock.write_text("existing lock", encoding="utf-8")
    before = lock.stat().st_ino
    result = subprocess.run([tool, f"--root={tmp_path}", "--create"], text=True, capture_output=True)
    assert result.returncode == 0, result.stderr
    assert lock.stat().st_ino == before
    assert lock.read_text(encoding="utf-8") == "existing lock"
