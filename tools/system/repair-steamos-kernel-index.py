#!/usr/bin/env python3
"""Recover the disposable toolkit kernel index before upstream clean.sh.

Only the index is replaced; HEAD, objects, sources and download caches survive.
Run as the build user, immediately before the explicit tree-drift cleanup.
"""

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def _safe_user_dir(path: Path) -> bool:
    return path.exists() and not path.is_symlink() and path.is_dir() and path.stat(follow_symlinks=False).st_uid == os.getuid()


def _discard_broken_checkout(tree: Path, live: Path, parked: Path) -> None:
    print('[INFO] Removing incomplete SteamOS kernel checkout before re-fetching.', flush=True)
    for target in (parked, live, tree):
        if target.is_symlink():
            raise RuntimeError(f'refusing to remove symlinked kernel path: {target}')
        if target.exists():
            if target.stat(follow_symlinks=False).st_uid != os.getuid():
                raise RuntimeError(f'kernel path is not owned by the build user: {target}')
            shutil.rmtree(target)


def repair(tree: Path, *, preflight: bool = False) -> None:
    if os.getuid() == 0:
        raise RuntimeError('kernel index recovery must run as the build user')
    live, parked = tree / '.git', Path(f'{tree}-dot-git')
    candidates = [path for path in (live, parked) if path.is_dir()]
    if preflight and not candidates:
        return
    env = os.environ.copy()
    for key in tuple(env):
        if key.startswith('GIT_'):
            del env[key]
    if preflight and len(candidates) > 1:
        _discard_broken_checkout(tree, live, parked)
        return
    if len(candidates) != 1:
        raise RuntimeError('expected exactly one live or parked kernel Git directory')
    gitdir = candidates[0]
    index = gitdir / 'index'
    if gitdir.is_symlink() or index.is_symlink():
        raise RuntimeError('refusing a symlinked kernel Git directory or index')
    if (gitdir / 'index.lock').exists():
        raise RuntimeError('kernel Git index is locked; finish the other build first')
    if preflight:
        head_check = subprocess.run(
            ['git', f'--git-dir={gitdir}', 'rev-parse', '--verify', 'HEAD'],
            env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        if head_check.returncode != 0:
            _discard_broken_checkout(tree, live, parked)
            return
    command = ['git', f'--git-dir={gitdir}', f'--work-tree={tree}']
    checked = subprocess.run(command + ['ls-files', '--stage'], env=env,
                             stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    if index.is_file() and checked.returncode == 0:
        return
    print('[INFO] Recovering the SteamOS kernel Git index from HEAD.', flush=True)
    fd, name = tempfile.mkstemp(prefix='bc250-index-', dir=gitdir)
    os.close(fd)
    temporary = Path(name)
    temporary.unlink()  # read-tree must create a valid index, not read an empty one
    try:
        subprocess.run(command + ['read-tree', 'HEAD'],
                       env=env | {'GIT_INDEX_FILE': str(temporary)}, check=True)
        if (gitdir / 'index.lock').exists():
            raise RuntimeError('kernel Git index became locked during recovery')
        os.replace(temporary, index)
    finally:
        temporary.unlink(missing_ok=True)
    print('[OK] Kernel Git index recovered; upstream can reset the build tree.', flush=True)


if __name__ == '__main__':
    try:
        args = sys.argv[1:]
        preflight = False
        if args and args[0] == '--preflight':
            preflight = True
            args = args[1:]
        repair(Path(args[0]).resolve(), preflight=preflight)
    except (OSError, RuntimeError, subprocess.CalledProcessError, IndexError) as exc:
        sys.exit(f'ERROR: SteamOS kernel index recovery failed: {exc}')
