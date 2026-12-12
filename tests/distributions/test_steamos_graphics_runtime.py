from __future__ import annotations

import hashlib
from pathlib import Path

import pytest

from bc250cc.infrastructure.distros.steamos.steamos_graphics_runtime import (
    CURRENT_FSR4_PATCH_SHA256,
    CURRENT_MESA_TAG,
    CURRENT_RADV_PROFILE_REVISION,
    CURRENT_UPSTREAM_COMMIT,
    FSR4_MESA_TAG,
    LEGACY_UPSTREAM_COMMIT,
    STEAMOS_FSR4_LAUNCH_OPTION,
    probe_steamos_graphics_runtime,
)


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _write(path: Path, payload: bytes | str, *, executable: bool = False) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(payload if isinstance(payload, bytes) else payload.encode())
    if executable:
        path.chmod(0o700)
    return path


def _install_current_runtime(tmp_path: Path, *, fsr4: bool = False) -> tuple[Path, Path, Path]:
    home = tmp_path / "home"
    state = home / ".local/share/bc250-mesh-shader"
    driver = _write(tmp_path / "system/libvulkan_radeon_driconf.so", b"radv")
    icd = _write(home / "radeon_driconf_icd.x86_64.json", b'{"ICD": "radv"}')
    generator = _write(tmp_path / "system/60-bc250-gfx1013", "#!/bin/sh\n", executable=True)
    # Toolkit v0.29+ manifest: driver, ICD, Mesa, upstream, profile, generator.
    _write(
        state / "install.conf",
        f"{_digest(driver)} {_digest(icd)} {CURRENT_MESA_TAG} {CURRENT_UPSTREAM_COMMIT} "
        f"{CURRENT_RADV_PROFILE_REVISION} {_digest(generator)}\n",
    )
    if fsr4:
        fsr4_dir = state / "fsr4"
        fsr4_driver = _write(fsr4_dir / "libvulkan_radeon.so", b"fsr4-radv")
        fsr4_icd = _write(fsr4_dir / "radeon_fsr4_icd.x86_64.json", b'{"ICD": "fsr4"}')
        runner = _write(fsr4_dir / "bc250-fsr4-run", "#!/bin/sh\n", executable=True)
        _write(
            fsr4_dir / "install.conf",
            " ".join((
                _digest(fsr4_driver), _digest(fsr4_icd), _digest(runner),
                FSR4_MESA_TAG, CURRENT_FSR4_PATCH_SHA256,
            )) + "\n",
        )
    return home, driver, icd


def test_probe_reports_absent_external_runtime_without_creating_files(tmp_path):
    home = tmp_path / "home"

    state = probe_steamos_graphics_runtime(home=home)

    assert state["radv"]["state"] == "not-installed"
    assert state["fsr4"]["state"] == "not-installed"
    assert not home.exists()


def test_probe_verifies_current_radv_and_per_game_fsr4_profile(tmp_path):
    home, driver, icd = _install_current_runtime(tmp_path, fsr4=True)

    state = probe_steamos_graphics_runtime(
        home=home, driver_path=driver, icd_path=icd,
        generator_path=tmp_path / "system/60-bc250-gfx1013",
    )

    assert state["radv"] == {
        "state": "ready", "present": True, "ready": True, "current": True,
        "legacy": False, "mesa_tag": CURRENT_MESA_TAG,
        "upstream_commit": CURRENT_UPSTREAM_COMMIT,
    }
    assert state["fsr4"]["state"] == "ready"
    assert state["fsr4"]["current"] is True
    assert state["fsr4"]["runner_path"].endswith("/fsr4/bc250-fsr4-run")
    assert state["fsr4"]["steam_launch_option"] == STEAMOS_FSR4_LAUNCH_OPTION
    assert state["incomplete"] is False


def test_probe_marks_tampered_profile_as_invalid_without_following_symlinks(tmp_path):
    home, driver, icd = _install_current_runtime(tmp_path, fsr4=True)
    profile = home / ".local/share/bc250-mesh-shader/fsr4"
    (profile / "bc250-fsr4-run").unlink()
    (profile / "bc250-fsr4-run").symlink_to(tmp_path / "other-runner")

    state = probe_steamos_graphics_runtime(
        home=home, driver_path=driver, icd_path=icd,
        generator_path=tmp_path / "system/60-bc250-gfx1013",
    )

    assert state["radv"]["state"] == "ready"
    assert state["fsr4"]["state"] == "invalid"
    assert state["incomplete"] is True


def test_probe_distinguishes_a_verified_legacy_manifest_from_current_runtime(tmp_path):
    home, driver, icd = _install_current_runtime(tmp_path)
    manifest = home / ".local/share/bc250-mesh-shader/install.conf"
    manifest.write_text(
        f"{_digest(driver)} {_digest(icd)} {CURRENT_MESA_TAG} {LEGACY_UPSTREAM_COMMIT}\n",
        encoding="utf-8",
    )

    state = probe_steamos_graphics_runtime(
        home=home, driver_path=driver, icd_path=icd,
        generator_path=tmp_path / "system/60-bc250-gfx1013",
    )

    assert state["radv"]["state"] == "ready"
    assert state["radv"]["legacy"] is True
    assert state["legacy_radv_detected"] is True


def test_probe_reads_a_pre_v029_manifest_as_ready_but_not_current(tmp_path):
    # Built by toolkit v0.21.2: four fields and Mesa 26.2.0. It still works,
    # and the matched Mesa stage offers the rebuild.
    home, driver, icd = _install_current_runtime(tmp_path)
    manifest = home / ".local/share/bc250-mesh-shader/install.conf"
    manifest.write_text(
        f"{_digest(driver)} {_digest(icd)} mesa-26.2.0 {CURRENT_UPSTREAM_COMMIT}\n",
        encoding="utf-8",
    )

    state = probe_steamos_graphics_runtime(
        home=home, driver_path=driver, icd_path=icd,
        generator_path=tmp_path / "system/60-bc250-gfx1013",
    )

    assert state["radv"]["state"] == "ready"
    assert state["radv"]["current"] is False
    assert state["radv"]["mesa_tag"] == "mesa-26.2.0"
    assert state["incomplete"] is False


def test_probe_rejects_a_changed_generator_and_an_unknown_profile(tmp_path):
    home, driver, icd = _install_current_runtime(tmp_path)
    generator = tmp_path / "system/60-bc250-gfx1013"
    probe = lambda: probe_steamos_graphics_runtime(  # noqa: E731
        home=home, driver_path=driver, icd_path=icd, generator_path=generator
    )
    generator.write_text("#!/bin/sh\necho changed\n", encoding="utf-8")
    assert probe()["radv"]["state"] == "invalid"

    manifest = home / ".local/share/bc250-mesh-shader/install.conf"
    manifest.write_text(
        f"{_digest(driver)} {_digest(icd)} {CURRENT_MESA_TAG} {CURRENT_UPSTREAM_COMMIT} "
        "mesh-task-v1\n",
        encoding="utf-8",
    )
    assert probe()["radv"]["state"] == "invalid"


def test_current_runtime_constants_match_the_reviewed_v040_mesh_shader():
    # bc250-mesh-shader.sh at keyboardspecialist 0d567d3 (v0.40.1): RADV_PROFILE_REVISION,
    # DEFAULT_MESA_TAG, UPSTREAM_COMMIT and LEGACY_UPSTREAM_COMMIT.
    from bc250cc.infrastructure.distros.steamos.steamos_graphics_runtime import (
        CURRENT_DIRECTMESH_RELEASE,
    )

    assert CURRENT_RADV_PROFILE_REVISION == "directmesh-1.4-mesa-26.3-fsr4-v7"
    assert CURRENT_MESA_TAG == "mesa-26.3.0"
    assert CURRENT_DIRECTMESH_RELEASE == "directmesh-v1.4"
    assert CURRENT_UPSTREAM_COMMIT == "d3e6dc062c34d2523db0abe5741d1f5b0dea00d9"
    assert LEGACY_UPSTREAM_COMMIT == "b66203e012594204e5e3049856b28a2681112985"



@pytest.mark.parametrize(("mesa", "profile"), [
    ("mesa-26.2.2", "production-fsr4-v4"),        # v0.29-v0.34, what the v0.30 pin built
    ("mesa-26.2.5", "directmesh-1.3.1-fsr4-v5"),  # v0.35-v0.37
    ("mesa-26.2.5", "directmesh-1.4-fsr4-v6"),    # v0.38-v0.39
])
def test_an_intact_install_of_an_earlier_release_is_ready_but_not_current(tmp_path, mesa, profile):
    home, driver, icd = _install_current_runtime(tmp_path)
    generator = tmp_path / "system/60-bc250-gfx1013"
    manifest = home / ".local/share/bc250-mesh-shader/install.conf"
    manifest.write_text(
        f"{_digest(driver)} {_digest(icd)} {mesa} {CURRENT_UPSTREAM_COMMIT} {profile} "
        f"{_digest(generator)}\n",
        encoding="utf-8",
    )

    state = probe_steamos_graphics_runtime(
        home=home, driver_path=driver, icd_path=icd, generator_path=generator
    )

    assert state["radv"]["state"] == "ready"
    assert state["radv"]["current"] is False
    assert state["radv"]["mesa_tag"] == mesa
    assert state["incomplete"] is False


def test_the_v040_install_is_current(tmp_path):
    home, driver, icd = _install_current_runtime(tmp_path)
    state = probe_steamos_graphics_runtime(
        home=home, driver_path=driver, icd_path=icd,
        generator_path=tmp_path / "system/60-bc250-gfx1013",
    )
    assert state["radv"]["current"] is True
    assert state["radv"]["mesa_tag"] == "mesa-26.3.0"
