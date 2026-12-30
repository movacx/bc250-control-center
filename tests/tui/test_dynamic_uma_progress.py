"""UMA progress is read while loading the page and shared with the renderer."""

from pathlib import Path
from types import SimpleNamespace

from bc250cc.infrastructure.distros.common.dynamic_uma_progress import (
    dynamic_uma_progress,
)


def test_staged_ostree_package_is_reported_without_running_a_workflow(tmp_path, monkeypatch):
    import json
    import subprocess

    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    monkeypatch.setattr("os.uname", lambda: SimpleNamespace(release="test-kernel"))
    original_exists = Path.exists
    monkeypatch.setattr(
        Path, "exists",
        lambda self: False if str(self).startswith("/sys/module/amdgpu/") else original_exists(self),
    )
    calls = []

    def run(command, **kwargs):
        calls.append(command)
        if command[0] == "rpm":
            return SimpleNamespace(returncode=1)
        return SimpleNamespace(
            returncode=0,
            stdout=json.dumps({"deployments": [
                {"booted": False, "requested-local-packages": ["kmod-amdgpu-bc250-512mb-1"]},
                {"booted": True},
            ]}),
        )

    monkeypatch.setattr(subprocess, "run", run)
    assert dynamic_uma_progress("rpm-ostree") == (False, True, False)
    assert [command[0] for command in calls] == ["rpm", "rpm-ostree"]
