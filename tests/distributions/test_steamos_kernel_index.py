import importlib.util
import os
import subprocess
from pathlib import Path

import pytest

SCRIPT = Path('tools/system/repair-steamos-kernel-index.py')
spec = importlib.util.spec_from_file_location('kernel_index_repair', SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def git(tree, *args):
    return subprocess.run(['git', '-C', str(tree), *args], check=True,
                          capture_output=True, text=True).stdout


@pytest.mark.parametrize('parked', [False, True])
@pytest.mark.parametrize('damage', ['empty', 'truncated', 'missing', 'healthy'])
def test_index_recovery_preserves_sources_and_supports_upstream_cleanup(tmp_path, monkeypatch, parked, damage):
    monkeypatch.setattr(module.os, 'getuid', lambda: 1000)
    tree = tmp_path / 'valve-kernel'
    tree.mkdir()
    git(tree, 'init')
    source = tree / 'Makefile'
    source.write_text('VERSION = 7\n')
    git(tree, 'add', '.')
    git(tree, '-c', 'user.name=Test', '-c', 'user.email=test@example.org', 'commit', '-m', 'kernel')
    gitdir = tree / '.git'
    if parked:
        target = Path(f'{tree}-dot-git')
        gitdir.rename(target)
        gitdir = target
    index = gitdir / 'index'
    original = index.read_bytes()
    if damage == 'missing':
        index.unlink()
    elif damage != 'healthy':
        index.write_bytes(b'' if damage == 'empty' else original[:17])
    source.write_text('modified by previous build\n')
    cache = tmp_path / 'headers.pkg.tar.zst'
    cache.write_bytes(b'cached download')
    module.repair(tree)
    assert source.read_text() == 'modified by previous build\n'
    assert cache.read_bytes() == b'cached download'
    if damage == 'healthy':
        assert index.read_bytes() == original
    subprocess.run(['git', f'--git-dir={gitdir}', f'--work-tree={tree}',
                    'checkout', '-qf', '--', '.'], check=True)
    assert source.read_text() == 'VERSION = 7\n'


def test_failed_reconstruction_keeps_existing_index(tmp_path, monkeypatch):
    monkeypatch.setattr(module.os, 'getuid', lambda: 1000)
    tree = tmp_path / 'valve-kernel'
    tree.mkdir()
    git(tree, 'init')
    index = tree / '.git/index'
    index.write_bytes(b'broken')
    with pytest.raises(subprocess.CalledProcessError):
        module.repair(tree)
    assert index.read_bytes() == b'broken'
    assert not list(index.parent.glob('bc250-index-*'))


def test_generated_workflow_recovers_corrupt_index_and_retries_drift(tmp_path):
    """Execute the application's generated build segment, without privileged actions."""
    from bc250cc.infrastructure.distros.steamos.dependencies_steamos import (
        SteamosDependenciesMixin,
    )

    class Repository(SteamosDependenciesMixin):
        def _tool_dir(self):
            return tmp_path

        def _clone_or_update_commit_command(self, *args):
            return ':'

    audio = tmp_path / 'bc250-steamos/bc250-audio-fix'
    tree = audio / 'valve-kernel'
    tree.mkdir(parents=True)
    git(tree, 'init')
    (tree / 'Makefile').write_text('VERSION = 7\n')
    git(tree, 'add', '.')
    git(tree, '-c', 'user.name=Test', '-c', 'user.email=test@example.org',
        'commit', '-m', 'kernel')
    parked = Path(f'{tree}-dot-git')
    (tree / '.git').rename(parked)
    (parked / 'index').write_bytes(b'')
    (tree / 'Makefile').write_text('old toolkit patch\n')
    (audio / 'fetch-sources.sh').write_text('exit 0\n')
    (audio / 'build.sh').write_text(
        'cd "$(dirname "$0")"\n'
        'if ! grep -q "^VERSION = 7$" valve-kernel/Makefile; then exit 75; fi\n'
        'echo BUILD_OK\n'
    )
    (audio / 'clean.sh').write_text(
        'cd "$(dirname "$0")"\n'
        'git --git-dir="$PWD/valve-kernel-dot-git" '
        '--work-tree="$PWD/valve-kernel" checkout -qf -- .\n'
    )
    command = Repository()._steamos_compatibility_stage_command(install=True)
    preflight = command.index(f' --preflight {tree}')
    start = command.rfind('python3 ', 0, preflight)
    end = command.index('if [ "$bc250_build_rc" != 0 ]', start)
    segment = command[start:end]
    # Exercise recovery and retry with a tiny build stub. The adapter's own
    # reviewed-script checks are covered separately by its integration tests.
    import re
    segment, replaced = re.subn(
        rf'python3 \S*/run-steamos-nofrl-compat\.py build {re.escape(str(audio))} [^\s;]+',
        f'/usr/bin/bash {audio}/build.sh', segment,
    )
    assert replaced == 2
    result = subprocess.run(['bash', '-Eeuo', 'pipefail', '-c', segment],
                            capture_output=True, text=True, env=os.environ.copy())
    assert result.returncode == 0, result.stdout + result.stderr
    assert 'Recovering the SteamOS kernel Git index' in result.stdout
    assert 'cleaning it and building again' in result.stdout
    assert 'BUILD_OK' in result.stdout
