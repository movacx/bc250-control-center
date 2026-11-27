"""nct6687d through DKMS with steps DKMS 2 and 3 both have.

Upstream's ``make dkms/install`` calls ``dkms install <path>``, which DKMS 2
(Ubuntu 22.04) lacks, and since 3e48610 obj-m lives in Kbuild. The reviewed
revision is its own DKMS version: it is built first, and only this kernel's
module of an older version is replaced, so other kernels keep theirs and a
failed build leaves the working module alone.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
COMMON = ROOT / "packaging/common/os-scripts/common/common.sh"
PIN = "3e4861052c5d7931e66b6cb6a6484e733ff8a419"
KERNEL = "7.3.5-test"


def _function(target: Path) -> str:
    text = COMMON.read_text(encoding="utf-8")
    start = text.index(': "${BC250_NCT6687_DKMS_VERSION:=')
    end = text.index("\n}\n", text.index("bc250_nct6687_dkms_install() {")) + 3
    return text[start:end].replace('"/usr/src/$name-$version"', f'"{target}/$name-$version"')


def _run(tmp_path: Path, status: str, *, build_ok=True, files=("dkms.conf", "Kbuild", "Makefile", "nct6687.c")):
    stage = tmp_path / "stage"
    stage.mkdir()
    for name in files:
        (stage / name).write_text('PACKAGE_NAME="nct6687d"\nPACKAGE_VERSION="1"\n' if name == "dkms.conf" else name)
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    log = tmp_path / "dkms.log"
    (tmp_path / "status").write_text(status)
    (bin_dir / "dkms").write_text(
        "#!/bin/bash\n"
        f'echo "$*" >> "{log}"\n'
        f'if [[ $1 == status ]]; then cat "{tmp_path / "status"}"; exit 0; fi\n'
        + ("" if build_ok else '[[ $1 == build ]] && exit 10\n')
        + "exit 0\n"
    )
    (bin_dir / "dkms").chmod(0o755)
    src = tmp_path / "usr-src"
    src.mkdir()
    script = tmp_path / "run.sh"
    script.write_text(
        'error() { echo "ERR $*"; }\nas_root() { "$@"; }\n'
        + _function(src)
        + f'\nPATH="{bin_dir}:$PATH" bc250_nct6687_dkms_install "{stage}" {KERNEL}\n'
    )
    result = subprocess.run(["bash", str(script)], capture_output=True, text=True)
    lines = log.read_text().splitlines() if log.exists() else []
    calls = [line for line in lines if not line.startswith("status")]
    return result, calls, src / "nct6687d-20261115"


def test_a_new_revision_is_built_first_and_replaces_only_this_kernels_module(tmp_path):
    # DKMS 3: version 1 installed for this kernel and for a fallback kernel.
    status = f"nct6687d/1, {KERNEL}, x86_64: installed\nnct6687d/1, 6.12.9-lts, x86_64: installed\n"
    result, calls, target = _run(tmp_path, status)
    assert result.returncode == 0, result.stdout + result.stderr
    assert calls == [
        "add nct6687d/20261115",
        f"build nct6687d/20261115 -k {KERNEL}",
        f"uninstall nct6687d/1 -k {KERNEL}",
        f"install nct6687d/20261115 -k {KERNEL}",
    ]
    assert not any("--all" in call or "remove" in call for call in calls)
    assert sorted(p.name for p in target.iterdir()) == ["Kbuild", "Makefile", "dkms.conf", "nct6687.c"]
    assert 'PACKAGE_VERSION="20261115"' in (target / "dkms.conf").read_text()


def test_dkms_2_status_lines_are_understood(tmp_path):
    status = f"nct6687d, 1, {KERNEL}, x86_64: installed\n"
    result, calls, _target = _run(tmp_path, status)
    assert result.returncode == 0
    assert f"uninstall nct6687d/1 -k {KERNEL}" in calls


def test_a_failed_build_leaves_the_installed_module_alone(tmp_path):
    result, calls, _target = _run(tmp_path, f"nct6687d/1, {KERNEL}, x86_64: installed\n", build_ok=False)
    assert result.returncode == 22 and "left in place" in result.stdout
    assert not any(call.startswith(("uninstall", "install", "remove")) for call in calls)


def test_an_incomplete_tree_is_refused_before_dkms(tmp_path):
    result, calls, _target = _run(tmp_path, "", files=("Makefile", "nct6687.c"))
    assert result.returncode == 22 and "dkms.conf" in result.stdout
    assert calls == []


def test_every_route_uses_the_new_pin_and_none_calls_upstreams_dkms_target():
    scripts = ROOT / "packaging/common/os-scripts"
    for family in ("arch", "debian", "fedora", "steamos", "bazzite"):
        text = (scripts / family / "prepare-fan-pwm.sh").read_text(encoding="utf-8")
        assert PIN in text and "make dkms/install" not in text, family
    loader = (scripts / "bazzite/install-fan-persistence.sh").read_text(encoding="utf-8")
    assert 'kver="$KVER" build' not in loader and "obj-m += nct6687.o" in loader
    bazzite = (scripts / "bazzite/prepare-fan-pwm.sh").read_text(encoding="utf-8")
    assert "kver=" not in bazzite and 'M="$BUILD_WORK"' in bazzite and 'find "$BUILD_WORK"' in bazzite
    steamos = (scripts / "steamos/prepare-fan-pwm.sh").read_text(encoding="utf-8")
    assert 'make kver=' not in steamos and 'KDIR="$BUILD_DIR"' in steamos
