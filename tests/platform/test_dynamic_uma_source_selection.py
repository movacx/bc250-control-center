"""Exercise the source selection used by both UMA build entry points."""
import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
UMA = ROOT / 'platform/kernel-patches/dynamic-uma'


@pytest.mark.parametrize('script', ['builder', 'dkms'])
@pytest.mark.parametrize(('kernel', 'repo', 'tag', 'expected'), [
    ('7.0.0-56-generic', '', '', 'v7.0'),
    ('6.8.0-100-generic', '', '', 'v6.8'),
    ('7.3.6-1-cachyos', '', '', 'v7.3.6'),
    ('7.3.6-200.fc45.x86_64', '', '', 'v7.3.6'),
    ('7.3.6-ogc4.1.fc45.x86_64', '', '', 'v7.3.6-ogc4'),
    ('7.0.0-ogc4', '', '', 'v7.0.0-ogc4'),
    ('7.0.0-56-generic', 'https://example.com/linux.git', '', 'v7.0.0'),
    ('7.0.0-56-generic', '', 'custom-tag', 'custom-tag'),
])
def test_clone_uses_expected_ref(tmp_path, script, kernel, repo, tag, expected):
    src = UMA / ('build-and-test-bc250.sh' if script == 'builder' else 'dkms/dkms-build.sh')
    local_script = tmp_path / src.name
    helper = tmp_path / ("dkms" if script == "builder" else ".") / "ubuntu-source.sh"
    helper.parent.mkdir(exist_ok=True)
    shutil.copy(UMA / "dkms/ubuntu-source.sh", helper)
    release = "ID=fedora"
    if "cachyos" in kernel:
        release = "ID=cachyos\nID_LIKE=arch"
    elif "ogc" in kernel:
        release = "ID=bazzite\nID_LIKE=fedora"
    elif repo or tag:
        release = "ID=ubuntu"
    (tmp_path / "os-release").write_text(release + "\n")
    helper.write_text(helper.read_text().replace("/etc/os-release", str(tmp_path / "os-release")))
    local_script.write_text(src.read_text().replace('/lib/modules/${KVER}/build', str(tmp_path / 'headers')))
    (tmp_path / 'headers').mkdir()
    (tmp_path / '0001-drm-amdgpu-cyan-skillfish-fix-512mb-dynamic-uma-scanout.patch').touch()
    bindir = tmp_path / 'bin'
    bindir.mkdir()
    git = bindir / 'git'
    git.write_text('#!/bin/sh\nprintf "%s\\n" "$@" > "$GIT_ARGS"\nexit 42\n')
    git.chmod(0o755)
    # The builder checks for modinfo before reaching git.
    modinfo = bindir / 'modinfo'
    modinfo.write_text('#!/bin/sh\nexit 0\n')
    modinfo.chmod(0o755)
    env = dict(os.environ, PATH=f'{bindir}:{os.environ["PATH"]}', GIT_ARGS=str(tmp_path / 'args'),
               WORK_DIR=str(tmp_path / 'work'), OUT_DIR=str(tmp_path / 'out'),
               BC250_KERNEL_REPO=repo, BC250_KERNEL_TAG=tag)
    if script == 'builder':
        args = ['--kver', kernel]
        if repo:
            args += ['--repo', repo]
        if tag:
            args += ['--tag', tag]
    else:
        args = [kernel]
    result = subprocess.run(['bash', str(local_script), *args], env=env, capture_output=True, text=True)
    assert result.returncode == 42, result.stderr
    git_args = (tmp_path / 'args').read_text().splitlines()
    assert git_args[git_args.index('--branch') + 1] == expected


@pytest.mark.parametrize(("response", "expected"), [
    ("echo 'error: Loading sysroot: exit status: 1' >&2; return 1", "Cannot read rpm-ostree deployments"),
    ("echo invalid", "invalid deployment data"),
    ("echo null", "invalid deployment data"),
    ("""echo '{"deployments":[null]}'""", "invalid deployment data"),
    ("""echo '{"deployments":{}}'""", "invalid deployment data"),
    ('echo \'{"deployments":[{"booted":true,"regenerate-initramfs":true}]}\'', "yes"),
])
def test_atomic_deployment_probe_preserves_service_errors(response, expected):
    from pathlib import Path

    source = Path("tools/system/bc250-dynamic-uma.sh").read_text()
    probe = source[source.index('deployment_status="$(rpm-ostree'):].split('if [[ "$action" == remove ]]', 1)[0]
    script = f'set -euo pipefail\ndie() {{ echo "$1" >&2; exit 1; }}\nrpm-ostree() {{ {response}; }}\n'
    result = subprocess.run(["bash", "-c", script + probe + 'echo "$regenerate"'], capture_output=True, text=True)
    assert expected in result.stderr + result.stdout
    assert "Traceback" not in result.stderr
    assert result.returncode == (0 if expected == "yes" else 1)
