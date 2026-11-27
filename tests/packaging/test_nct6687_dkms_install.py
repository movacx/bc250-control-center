"""nct6687d through DKMS with steps DKMS 2 and 3 both have.

Upstream's ``make dkms/install`` calls ``dkms install <path>``, which DKMS 2
(Ubuntu 22.04) lacks, and since 3e48610 obj-m lives in Kbuild. The shared
function copies the tree, removes an earlier registration, and installs by name.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
COMMON = ROOT / "packaging/common/os-scripts/common/common.sh"
PIN = "3e4861052c5d7931e66b6cb6a6484e733ff8a419"


def _function(target: Path) -> str:
    text = COMMON.read_text(encoding="utf-8")
    start = text.index("bc250_nct6687_dkms_install() {")
    body = text[start:text.index("\n}\n", start) + 3]
    return body.replace('"/usr/src/$name-$version"', f'"{target}/$name-$version"')


def _run(tmp_path: Path, *, registered: bool, files=("dkms.conf", "Kbuild", "Makefile", "nct6687.c")):
    stage = tmp_path / "stage"
    stage.mkdir()
    for name in files:
        (stage / name).write_text(name)
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    log = tmp_path / "dkms.log"
    (bin_dir / "dkms").write_text(
        "#!/bin/bash\n"
        f'echo "$*" >> "{log}"\n'
        + ('[[ $1 == status ]] && echo "nct6687d/1, 7.0: installed"\n' if registered else "")
        + "exit 0\n"
    )
    (bin_dir / "dkms").chmod(0o755)
    src = tmp_path / "usr-src"
    src.mkdir()
    script = tmp_path / "run.sh"
    script.write_text(
        'error() { echo "ERR $*"; }\nas_root() { "$@"; }\n'
        + _function(src)
        + f'\nPATH="{bin_dir}:$PATH" bc250_nct6687_dkms_install "{stage}" 7.3.5-test\n'
    )
    result = subprocess.run(["bash", str(script)], capture_output=True, text=True)
    lines = log.read_text().splitlines() if log.exists() else []
    return result, lines, src / "nct6687d-1"


def test_installs_by_name_with_kbuild_and_removes_an_earlier_registration(tmp_path):
    result, calls, target = _run(tmp_path, registered=True)
    assert result.returncode == 0, result.stdout + result.stderr
    assert calls == ["status nct6687d/1", "remove nct6687d/1 --all", "install nct6687d/1 -k 7.3.5-test"]
    assert sorted(p.name for p in target.iterdir()) == ["Kbuild", "Makefile", "dkms.conf", "nct6687.c"]


def test_a_first_install_does_not_remove_anything(tmp_path):
    result, calls, _target = _run(tmp_path, registered=False)
    assert result.returncode == 0
    assert calls == ["status nct6687d/1", "install nct6687d/1 -k 7.3.5-test"]


def test_an_incomplete_tree_is_refused_before_dkms(tmp_path):
    result, calls, _target = _run(tmp_path, registered=False, files=("Makefile", "nct6687.c"))
    assert result.returncode == 22 and "dkms.conf" in result.stdout
    assert calls == []


def test_every_route_uses_the_new_pin_and_none_calls_upstreams_dkms_target():
    scripts = ROOT / "packaging/common/os-scripts"
    for family in ("arch", "debian", "fedora", "steamos", "bazzite"):
        text = (scripts / family / "prepare-fan-pwm.sh").read_text(encoding="utf-8")
        assert PIN in text and "make dkms/install" not in text, family
    loader = (scripts / "bazzite/install-fan-persistence.sh").read_text(encoding="utf-8")
    assert 'kver="$KVER" build' not in loader and "obj-m += nct6687.o" in loader
    steamos = (scripts / "steamos/prepare-fan-pwm.sh").read_text(encoding="utf-8")
    assert 'make kver=' not in steamos and 'KDIR="$BUILD_DIR"' in steamos
