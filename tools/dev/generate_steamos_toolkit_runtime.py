#!/usr/bin/env python3
"""Build the small, stdlib-only Python payload used by installed root helpers."""
from __future__ import annotations

import argparse
import io
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DESTINATION = ROOT / 'platform/provisioners/steamos/bc250_steamos_toolkit_runtime.zip'
MODULES = (
    'infrastructure/distros/common/hardware_identity.py',
    'infrastructure/distros/steamos/steamos_readonly.py',
    'infrastructure/distros/steamos/steamos_root_guard.py',
    'infrastructure/distros/steamos/steamos_real_toolkit.py',
    'infrastructure/distros/steamos/steamos_real_toolkit_runtime.py',
    'infrastructure/distros/steamos/steamos_real_toolkit_recovery.py',
    'infrastructure/distros/steamos/steamos_toolkit_conflicts.py',
    'infrastructure/distros/steamos/steamos_graphics_ownership.py',
    'shared/errors.py',
)


def build_payload() -> bytes:
    files = {'bc250cc/' + name: (ROOT / 'sdk/bc250cc' / name).read_bytes() for name in MODULES}
    # Do not import the desktop application's facade or optional dependencies
    # under sudo. These namespace initializers intentionally have no imports.
    for package in (
        'bc250cc',
        'bc250cc/infrastructure',
        'bc250cc/infrastructure/distros',
        'bc250cc/infrastructure/distros/common',
        'bc250cc/infrastructure/distros/steamos',
        'bc250cc/shared',
    ):
        files[package + '/__init__.py'] = b'"""Isolated Control Center privileged runtime."""\n'
    output = io.BytesIO()
    with zipfile.ZipFile(output, 'w', compression=zipfile.ZIP_STORED) as archive:
        for name, payload in sorted(files.items()):
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.compress_type = zipfile.ZIP_STORED
            info.external_attr = 0o100644 << 16
            archive.writestr(info, payload)
    return output.getvalue()


def describe_mismatch(current: bytes, expected: bytes) -> str:
    try:
        with (zipfile.ZipFile(io.BytesIO(current)) as installed,
              zipfile.ZipFile(io.BytesIO(expected)) as generated):
            old = set(installed.namelist())
            new = set(generated.namelist())
            differences = [f'added: {name}' for name in sorted(new - old)]
            differences.extend(f'removed: {name}' for name in sorted(old - new))
            differences.extend(
                f'changed: {name}' for name in sorted(old & new)
                if installed.read(name) != generated.read(name)
            )
    except zipfile.BadZipFile:
        return 'the existing ZIP is invalid'
    return '; '.join(differences) if differences else 'the ZIP layout or metadata differs'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    payload = build_payload()
    if args.check:
        try:
            current = DESTINATION.read_bytes()
        except FileNotFoundError:
            detail = f'missing: {DESTINATION.relative_to(ROOT)}'
        else:
            detail = describe_mismatch(current, payload) if current != payload else ''
        if detail:
            raise SystemExit(
                f'Stale privileged Toolkit runtime ({detail}).\n'
                'From the repository root, run: python3 tools/dev/generate_steamos_toolkit_runtime.py'
            )
    else:
        DESTINATION.write_bytes(payload)
