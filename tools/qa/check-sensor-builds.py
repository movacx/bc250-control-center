"""Build the three reviewed sensor modules without loading them or running installers.

Run with PYTHONPATH=sdk:. and pass the folder containing github.com/owner/repository
checkouts. Fetch the reviewed revisions in those checkouts before running offline.
"""

from __future__ import annotations

import argparse
import hashlib
import os
import subprocess
import tempfile
from pathlib import Path

from bc250cc.infrastructure.accessories import _dkms, vram_sensor, vrm_sensor
from bc250cc.infrastructure.steam.external_tools.catalog import EXTERNAL_TOOLS


def materialize(root: Path, output: Path, driver: _dkms.Driver | None) -> str:
    if driver is None:
        spec = EXTERNAL_TOOLS["nct6687"]
        url, revision = spec.upstream, spec.reviewed_revision
        files = {"nct6687.c": None}
        module, kbuild = "nct6687", "obj-m += nct6687.o\n"
    else:
        url, revision = driver.repository, driver.revision
        files = driver.sources
        module, kbuild = driver.module, driver.kbuild
    repo = root / url.removeprefix("https://").removesuffix(".git")
    for name, digest in files.items():
        blob = subprocess.check_output(
            ["git", "--no-replace-objects", "-C", str(repo), "cat-file", "blob", f"{revision}:{name}"],
            env={**os.environ, "GIT_NO_LAZY_FETCH": "1"},
        )
        if digest and hashlib.sha256(blob).hexdigest() != digest:
            raise ValueError(f"Unexpected checksum for {module}/{name}")
        (output / name).write_bytes(blob)
    if driver:
        for patch in driver.patches:
            subprocess.run(["bash", "-ec", _dkms._patch_line(*patch)], check=True,
                           env={**os.environ, "bc250_src": str(output)})
    (output / "Kbuild").write_text(kbuild)
    (output / "Makefile").write_text(_dkms.MAKEFILE)
    return module


def check(root: Path, headers: Path, driver: _dkms.Driver | None) -> None:
    release = (headers / "include/config/kernel.release").read_text().strip()
    with tempfile.TemporaryDirectory(prefix="bc250-build-") as stage:
        module = materialize(root, Path(stage), driver)
        subprocess.run(["make", "-s", f"KDIR={headers.resolve()}"], cwd=stage, check=True)
        actual = subprocess.check_output(
            ["modinfo", "-F", "vermagic", f"{stage}/{module}.ko"], text=True
        ).split()
        if not actual or actual[0] != release:
            raise ValueError(f"{module} expected {release}, got {actual}")
        print(f"OK  {release}  {module}", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("headers", type=Path, nargs="+")
    args = parser.parse_args()
    if os.geteuid() == 0:
        parser.error("Run as a regular user")
    failed = 0
    for headers in args.headers:
        for driver in (None, vrm_sensor.DRIVER, vram_sensor.DRIVER):
            try:
                check(args.root, headers, driver)
            except (OSError, ValueError, subprocess.CalledProcessError) as error:
                print(f"FAIL  {headers}  {driver.module if driver else 'nct6687'}  {error}")
                failed += 1
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
