#!/usr/bin/env python3
"""Run a narrowly adapted, reviewed SteamOS build step.

The v0.41 upstream scripts assume every hyphen in a kernel package version is
replaced with a dot. Valve's 7.2.15-valve1-nofrl headers use 7.2.15.valve1nofrl
instead. The build also uses the parked Git path during a full rebuild.
Leave the checkout and the protected backend untouched: adapt an exact
copy beside the original so upstream's relative paths keep their meaning.
"""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from pathlib import Path


def replace_once(text: str, old: str, new: str) -> str:
    if text.count(old) != 1:
        raise ValueError('Reviewed SteamOS build script changed; refusing compatibility adaptation.')
    return text.replace(old, new, 1)


def adapted_script(kind: str, text: str) -> str:
    if kind == 'fetch':
        anchor = 'HDRPKG=linux-neptune-$FLAVOR-headers-$PKGVER-$PKGREL-x86_64.pkg.tar.zst\n'
        text = replace_once(text, anchor, anchor + '''PKGVER_ALT=${KVER/-/.}; PKGVER_ALT=${PKGVER_ALT//-/}
HDRPKG_ALT=linux-neptune-$FLAVOR-headers-$PKGVER_ALT-$PKGREL-x86_64.pkg.tar.zst
''')
        anchor = '''    || HEADER_STATUS=$?
if [ "$HEADER_STATUS" = 0 ]; then
'''
        text = replace_once(text, anchor, '''    || HEADER_STATUS=$?
if [ "$HEADER_STATUS" = 3 ] && [ "$HDRPKG_ALT" != "$HDRPKG" ]; then
    echo "Trying the alternate Valve headers name: $HDRPKG_ALT"
    MIRROR="$MIRROR" HDR_REPOS="${HDR_REPOS:-}" \\
        bash "$HEADER_FETCHER" "$HDRPKG_ALT" "$HERE/$HDRPKG_ALT" && HEADER_STATUS=0 \\
        || HEADER_STATUS=$?
    [ "$HEADER_STATUS" = 0 ] && HDRPKG=$HDRPKG_ALT
fi
if [ "$HEADER_STATUS" = 0 ]; then
''')
        return text
    if kind == 'build':
        anchor = '    [ -f "$HERE/$HDRPKG" ] || die "missing $HDRPKG — run fetch-sources.sh first"\n'
        text = replace_once(text, anchor, '''    if [ ! -f "$HERE/$HDRPKG" ]; then
        PKGVER=${BASH_REMATCH[1]/-/.}; PKGVER=${PKGVER//-/}
        HDRPKG=linux-neptune-${BASH_REMATCH[3]}-headers-$PKGVER-${BASH_REMATCH[2]}-x86_64.pkg.tar.zst
    fi
''' + anchor)
        anchor = '    mv "$TREE/.git" "$PARKED"\n    echo "parked $TREE/.git -> $PARKED"'
        return replace_once(text, anchor, '    mv "$TREE/.git" "$PARKED"\n    GITDIR=$PARKED\n    echo "parked $TREE/.git -> $PARKED"')
    raise ValueError('Unsupported SteamOS build step.')


def main() -> int:
    if len(sys.argv) != 4 or sys.argv[1] not in ('fetch', 'build'):
        print('Usage: run-steamos-nofrl-compat.py {fetch|build} USER_AUDIO_ROOT PROTECTED_AUDIO_ROOT', file=sys.stderr)
        return 2
    kind, user_root, protected_root = sys.argv[1:]
    name = 'fetch-sources.sh' if kind == 'fetch' else 'build.sh'
    source, reviewed = Path(user_root) / name, Path(protected_root) / name
    try:
        if source.is_symlink() or not source.is_file() or reviewed.is_symlink() or not reviewed.is_file():
            raise ValueError('The reviewed SteamOS build step is missing or is a symlink.')
        if source.stat().st_size > 2 * 1024 * 1024 or reviewed.stat().st_size > 2 * 1024 * 1024:
            raise ValueError('The reviewed SteamOS build step is unexpectedly large.')
        original = source.read_bytes()
        if original != reviewed.read_bytes():
            raise ValueError('The SteamOS build step differs from the protected reviewed copy.')
        adapted = adapted_script(kind, original.decode('utf-8'))
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=source.parent,
                                         prefix='.bc250cc-nofrl-', suffix='.sh', delete=False) as out:
            temporary = Path(out.name)
            out.write(adapted)
        try:
            os.chmod(temporary, 0o700)
            return subprocess.run(['/usr/bin/bash', str(temporary)], check=False).returncode
        finally:
            temporary.unlink(missing_ok=True)
    except (OSError, UnicodeError, ValueError) as error:
        print(f'ERROR: SteamOS nofrl compatibility step failed: {error}', file=sys.stderr)
        return 38


if __name__ == '__main__':
    raise SystemExit(main())
