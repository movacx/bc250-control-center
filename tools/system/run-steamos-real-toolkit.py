#!/usr/bin/env python3
"""Packaged sudo entrypoint for explicit SteamOS Real Toolkit actions."""
import os
import stat
import sys
from pathlib import Path

# The same protected runtime is installed by packages and local/source installs.
# -I prevents a caller's PYTHONPATH or user site from supplying privileged code.
runtime = Path(__file__).resolve().parent / 'lib/bc250_steamos_toolkit_runtime.zip'
try:
    metadata = runtime.stat(follow_symlinks=False)
except OSError:
    raise SystemExit('ERROR: Privileged Toolkit runtime is missing. Reinstall Control Center helpers.') from None
if (not stat.S_ISREG(metadata.st_mode) or metadata.st_mode & 0o022
        or os.geteuid() == 0 and metadata.st_uid != 0):
    raise SystemExit('ERROR: Privileged Toolkit runtime is not protected.')
sys.path.insert(0, str(runtime))

from bc250cc.infrastructure.distros.steamos.steamos_real_toolkit_runtime import (  # noqa: E402
    run_action,
)

if __name__ == '__main__':
    if len(sys.argv) not in (2, 3) or (len(sys.argv) == 3 and sys.argv[2] != '--line-input'):
        raise SystemExit('Usage: run-steamos-real-toolkit.py ACTION [--line-input]')
    if len(sys.argv) == 3:
        os.environ['BC250_TOOLKIT_LINE_INPUT'] = '1'
    else:
        os.environ.pop('BC250_TOOLKIT_LINE_INPUT', None)
    try:
        raise SystemExit(run_action(sys.argv[1]))
    except (OSError, ValueError, RuntimeError) as error:
        print('ERROR: ' + str(error), file=sys.stderr)
        raise SystemExit(1)
