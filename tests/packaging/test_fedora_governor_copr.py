import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest


@pytest.mark.parametrize(("failure", "use_fallback"), [
    ("Curl error (7): Could not connect to server for https://copr.fedorainfracloud.org/api_3", True),
    ("GPG check FAILED", False),
])
def test_governor_uses_reviewed_release_only_when_copr_is_unreachable(tmp_path, failure, use_fallback):
    source = Path("packaging/common/os-scripts")
    for name in ("fedora/prepare-dependencies.sh", "common/common.sh"):
        target = tmp_path / name
        target.parent.mkdir()
        shutil.copyfile(source / name, target)
    fallback = tmp_path / "common/install-cyan-upstream-release.sh"
    fallback.write_text('[[ "$1" == --fetch-reviewed-source && "$BC250_CYAN_TARGET_FAMILY" == fedora ]] || exit 99\n'
                        'touch fallback-ran\n')
    for name, body in {"sudo": 'exec "$@"', "dnf": 'echo "$FAILURE"; exit 23',
                       "cyan-skillfish-governor-smu": "exit 0"}.items():
        path = tmp_path / name
        path.write_text("#!/bin/bash\n" + body + "\n")
        path.chmod(0o755)
    result = subprocess.run(["bash", "fedora/prepare-dependencies.sh", "--component", "governor"],
                            cwd=tmp_path, capture_output=True, text=True,
                            env={**os.environ, "PATH": f"{tmp_path}:/usr/bin", "FAILURE": failure})
    assert result.returncode == (0 if use_fallback else 23), result.stderr
    assert (tmp_path / "fallback-ran").exists() == use_fallback


def test_fallback_stops_before_install_if_the_reviewed_commit_cannot_be_fetched(tmp_path):
    installer = Path("packaging/common/os-scripts/common/install-cyan-upstream-release.sh").resolve()
    git = tmp_path / "git"
    git.write_text('#!/bin/bash\necho "$*" >> "$TMPDIR/git-calls"\n[[ "$3" == init ]]\n')
    git.chmod(0o755)
    result = subprocess.run(["bash", str(installer), "--fetch-reviewed-source"], capture_output=True, text=True,
                            env={**os.environ, "TMPDIR": str(tmp_path), "PATH": f"{tmp_path}:/usr/bin"})
    assert result.returncode != 0
    assert "Unable to download the reviewed Cyan source from github.com" in result.stderr
    init, fetch = (tmp_path / "git-calls").read_text().splitlines()
    checkout = Path(init.split()[1])
    assert checkout.parent == tmp_path and not checkout.exists()
    commit = re.search(r'^REVIEWED_COMMIT="([0-9a-f]{40})"$', installer.read_text(), re.MULTILINE)[1]
    assert fetch.split()[2:] == ["fetch", "--depth=1", "https://github.com/filippor/cyan-skillfish-governor", commit]
