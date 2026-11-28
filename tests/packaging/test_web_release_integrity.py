"""The release and manual publisher verify the bytes of an existing web asset."""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]


def _step(name):
    text = (ROOT / '.github/workflows/release.yml').read_text()
    rest = text.split(f'- name: {name}\n', 1)[1].split('run: |\n', 1)[1]
    lines = []
    for line in rest.splitlines():
        if line.strip() and not line.startswith('          '):
            break
        lines.append(line[10:])
    return '\n'.join(lines)


def _environment(tmp_path, published, same):
    bin_dir = tmp_path / 'bin'
    bin_dir.mkdir()
    name = 'bc250-web-test.tar.gz'
    expected = b'the pinned build'
    remote = tmp_path / 'remote'
    remote.write_bytes(expected if same else b'wrong bytes under the right name')
    log = tmp_path / 'gh.log'
    gh = bin_dir / 'gh'
    gh.write_text('#!/usr/bin/env python3\n' + '''import os,sys,pathlib,shutil
args=sys.argv[1:]
with open(os.environ['GH_LOG'], 'a') as log: log.write(' '.join(args)+'\\n')
if args[:2] == ['release','view']:
    if '--json' in args and os.environ['PUBLISHED'] == 'yes': print(os.environ['PINNED_NAME'])
elif args[:2] == ['release','download']:
    dest=pathlib.Path(args[args.index('--dir')+1]);dest.mkdir(parents=True,exist_ok=True)
    shutil.copy(os.environ['REMOTE'], dest/os.environ['PINNED_NAME'])
elif args[:2] != ['release','upload']: raise SystemExit(99)
''')
    gh.chmod(0o755)
    pin = {'url': 'https://example.invalid/'+name, 'sha256': hashlib.sha256(expected).hexdigest()}
    return {**os.environ, 'PATH': f'{bin_dir}:'+os.environ['PATH'], 'RUNNER_TEMP': str(tmp_path),
            'PINNED_NAME': name, 'PINNED_SHA': pin['sha256'], 'TAG': 'v1.23.0',
            'SAME': 'yes' if same else 'no', 'PUBLISHED': 'yes' if published else 'no',
            'REMOTE': str(remote), 'GH_LOG': str(log), 'PIN_JSON': json.dumps(pin)}, pin, log


@pytest.mark.parametrize(('published', 'same', 'success'), [(True, True, True), (True, False, False),
                                                          (False, True, True), (False, False, False)])
def test_release_checks_published_bytes_and_only_uploads_an_identical_build(tmp_path, published, same, success):
    env, _, log = _environment(tmp_path, published, same)
    result = subprocess.run(['bash', '-euo', 'pipefail', '-c', _step('Publish the pinned build for git clones')],
                            cwd=tmp_path, env=env, text=True, capture_output=True)
    assert (result.returncode == 0) is success, result.stdout + result.stderr
    assert ('release upload' in log.read_text()) is (not published and same)


@pytest.mark.parametrize('same', [True, False])
def test_manual_publisher_reads_the_requested_git_ref_and_verifies_remote_bytes(tmp_path, same):
    env, pin, log = _environment(tmp_path, True, same)
    script = tmp_path / 'scripts/release/publish-web.sh'
    script.parent.mkdir(parents=True)
    script.write_bytes((ROOT / 'scripts/release/publish-web.sh').read_bytes())
    dist = tmp_path / 'dist'
    dist.mkdir()
    (dist / env['PINNED_NAME']).write_bytes(b'the pinned build')
    git = tmp_path / 'bin/git'
    git.write_text('#!/bin/sh\nprintf "%s\\n" "$*" > git-call\nprintf "%s\\n" "$PIN_JSON"\n')
    git.chmod(0o755)
    # A different worktree pin must not influence publishing the requested ref.
    (tmp_path / 'frontends/web').mkdir(parents=True)
    (tmp_path / 'frontends/web/web-build.json').write_text('{}')
    result = subprocess.run(['bash', str(script), 'reviewed-commit'], env=env, text=True, capture_output=True)
    assert (result.returncode == 0) is same, result.stdout + result.stderr
    assert (tmp_path / 'git-call').read_text().strip() == 'show reviewed-commit:frontends/web/web-build.json'
    assert 'release upload' not in log.read_text()


@pytest.mark.parametrize('count', range(5))
def test_android_signing_requires_all_four_secrets_or_none(tmp_path, count):
    env = {**os.environ, **{key: str(index < count).lower() for index, key in enumerate(
        ('HAS_KEYSTORE', 'HAS_STORE_PASSWORD', 'HAS_KEY_ALIAS', 'HAS_KEY_PASSWORD'))}}
    result = subprocess.run(['bash', '-euo', 'pipefail', '-c', _step('Check the Android signing secrets')],
                            env=env, cwd=tmp_path, text=True, capture_output=True)
    assert (result.returncode == 0) is (count in (0, 4))
