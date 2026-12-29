"""SteamOS 3.9.8: alternate Valve header names without changing upstream."""
from __future__ import annotations

import os
import runpy
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
RUNNER = ROOT / 'tools/system/run-steamos-nofrl-compat.py'
adapted_script = runpy.run_path(str(RUNNER))['adapted_script']

FETCH_SOURCE = r'''set -euo pipefail
KVER=7.2.15-valve1-nofrl
FLAVOR=72
PKGREL=1
PKGVER=${KVER//-/.}
HDRPKG=linux-neptune-$FLAVOR-headers-$PKGVER-$PKGREL-x86_64.pkg.tar.zst
HERE=$WORK
HEADER_FETCHER=$WORK/fetcher.sh
MIRROR=https://mirror.invalid
MIRROR="$MIRROR" HDR_REPOS="${HDR_REPOS:-}" \
    bash "$HEADER_FETCHER" "$HDRPKG" "$HERE/$HDRPKG" && HEADER_STATUS=0 \
    || HEADER_STATUS=$?
if [ "$HEADER_STATUS" = 0 ]; then
    printf 'SELECTED=%s\n' "$HDRPKG"
else
    exit "$HEADER_STATUS"
fi
'''

BUILD_SOURCE = r'''set -euo pipefail
REL=7.2.15-valve1-nofrl-1-neptune-72-g904927b2f2ed
HERE=$WORK
[[ "$REL" =~ ^(.+)-([^-]+)-neptune-([0-9]+)-g[0-9a-f]+$ ]]
    PKGVER=${BASH_REMATCH[1]//-/.}
    HDRPKG=linux-neptune-${BASH_REMATCH[3]}-headers-$PKGVER-${BASH_REMATCH[2]}-x86_64.pkg.tar.zst
    [ -f "$HERE/$HDRPKG" ] || die "missing $HDRPKG — run fetch-sources.sh first"
TREE=$WORK/tree
PARKED=$TREE-dot-git
mkdir -p "$TREE/.git"
GITDIR=$TREE/.git
if [ -d "$TREE/.git" ]; then
    mv "$TREE/.git" "$PARKED"
    echo "parked $TREE/.git -> $PARKED"
fi
[ -d "$GITDIR" ]
printf 'SELECTED=%s\n' "$HDRPKG"
'''


def test_fetch_tries_alternate_only_after_a_definitive_missing_package(tmp_path):
    fetcher = tmp_path / 'fetcher.sh'
    fetcher.write_text('#!/bin/bash\necho "$1" >> "$WORK/attempts"\ncase "$1" in *valve1.nofrl*) exit "$FIRST_STATUS";; *) : > "$2"; exit 0;; esac\n')
    script = adapted_script('fetch', FETCH_SOURCE)
    env = {**os.environ, 'WORK': str(tmp_path), 'FIRST_STATUS': '3'}
    result = subprocess.run(['bash', '-c', script], env=env, text=True, capture_output=True)
    assert result.returncode == 0, result.stderr
    assert 'SELECTED=linux-neptune-72-headers-7.2.15.valve1nofrl-1-x86_64.pkg.tar.zst' in result.stdout
    assert len((tmp_path / 'attempts').read_text().splitlines()) == 2
    (tmp_path / 'attempts').unlink()
    env['FIRST_STATUS'] = '1'
    result = subprocess.run(['bash', '-c', script], env=env, text=True, capture_output=True)
    assert result.returncode == 1
    assert len((tmp_path / 'attempts').read_text().splitlines()) == 1


def test_build_finds_alternate_headers_and_uses_parked_git(tmp_path):
    (tmp_path / 'linux-neptune-72-headers-7.2.15.valve1nofrl-1-x86_64.pkg.tar.zst').touch()
    result = subprocess.run(['bash', '-c', adapted_script('build', BUILD_SOURCE)],
                            env={**os.environ, 'WORK': str(tmp_path)}, text=True, capture_output=True)
    assert result.returncode == 0, result.stderr
    assert 'SELECTED=linux-neptune-72-headers-7.2.15.valve1nofrl-1-x86_64.pkg.tar.zst' in result.stdout


@pytest.mark.parametrize('kind', ['fetch', 'build'])
def test_unrecognized_upstream_code_is_rejected(kind):
    with pytest.raises(ValueError, match='changed'):
        adapted_script(kind, '# unknown upstream version\n')


def test_runner_refuses_source_that_differs_from_protected_copy(tmp_path):
    user, protected = tmp_path / 'user', tmp_path / 'protected'
    user.mkdir()
    protected.mkdir()
    (user / 'fetch-sources.sh').write_text(FETCH_SOURCE + '# local change\n')
    (protected / 'fetch-sources.sh').write_text(FETCH_SOURCE)
    result = subprocess.run(['python3', str(RUNNER), 'fetch', str(user), str(protected)],
                            text=True, capture_output=True)
    assert result.returncode == 38
    assert 'differs from the protected reviewed copy' in result.stderr
    assert not list(user.glob('.bc250cc-nofrl-*'))


def test_runner_executes_reviewed_temporary_copy_and_removes_it(tmp_path):
    user, protected = tmp_path / 'user', tmp_path / 'protected'
    user.mkdir()
    protected.mkdir()
    (user / 'fetch-sources.sh').write_text(FETCH_SOURCE)
    (protected / 'fetch-sources.sh').write_text(FETCH_SOURCE)
    (tmp_path / 'fetcher.sh').write_text('#!/bin/bash\ncase "$1" in *valve1.nofrl*) exit 3;; *) : > "$2"; exit 0;; esac\n')
    result = subprocess.run(['python3', str(RUNNER), 'fetch', str(user), str(protected)],
                            env={**os.environ, 'WORK': str(tmp_path)}, text=True, capture_output=True)
    assert result.returncode == 0, result.stderr
    assert 'SELECTED=linux-neptune-72-headers-7.2.15.valve1nofrl-1-x86_64.pkg.tar.zst' in result.stdout
    assert (user / 'fetch-sources.sh').read_text() == FETCH_SOURCE
    assert (protected / 'fetch-sources.sh').read_text() == FETCH_SOURCE
    assert not list(user.glob('.bc250cc-nofrl-*'))


def test_fetch_keeps_the_standard_package_when_it_exists(tmp_path):
    (tmp_path / 'fetcher.sh').write_text('#!/bin/bash\necho "$1" >> "$WORK/attempts"\nexit 0\n')
    result = subprocess.run(['bash', '-c', adapted_script('fetch', FETCH_SOURCE)],
                            env={**os.environ, 'WORK': str(tmp_path)}, text=True, capture_output=True)
    assert result.returncode == 0, result.stderr
    assert 'SELECTED=linux-neptune-72-headers-7.2.15.valve1.nofrl-1-x86_64.pkg.tar.zst' in result.stdout
    assert len((tmp_path / 'attempts').read_text().splitlines()) == 1


def test_build_keeps_standard_header_names_for_older_steamos_kernels(tmp_path):
    source = BUILD_SOURCE.replace('7.2.15-valve1-nofrl-1-neptune-72-g904927b2f2ed',
                                  '7.2.7-valve2-2-neptune-72-g31504582a073')
    expected = 'linux-neptune-72-headers-7.2.7.valve2-2-x86_64.pkg.tar.zst'
    (tmp_path / expected).touch()
    result = subprocess.run(['bash', '-c', adapted_script('build', source)],
                            env={**os.environ, 'WORK': str(tmp_path)}, text=True, capture_output=True)
    assert result.returncode == 0, result.stderr
    assert 'SELECTED=' + expected in result.stdout


def test_pwm_fallback_can_find_the_same_nofrl_headers_as_the_graphics_route():
    source = (ROOT / "platform/distros/steamos/prepare-fan-pwm.sh").read_text()
    resolver = source.split("steam_headers_pkg_names() {", 1)[1].split("\n}\n", 1)[0]
    result = subprocess.run(
        ["bash", "-c", "steam_headers_pkg_names() {" + resolver + '\n}\nsteam_headers_pkg_names "$1"',
         "headers", "7.2.15-valve1-nofrl-1-neptune-72-g904927b2f2ed"],
        check=True, capture_output=True, text=True,
    )
    assert result.stdout.splitlines() == [
        "linux-neptune-72-headers-7.2.15.valve1.nofrl-1-x86_64.pkg.tar.zst",
        "linux-neptune-72-headers-7.2.15.valve1nofrl-1-x86_64.pkg.tar.zst",
    ]
