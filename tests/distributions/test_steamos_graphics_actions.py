import os
import subprocess
from pathlib import Path

import pytest
from bc250cc.infrastructure.distros.steamos.steamos_graphics_runtime import (
    STEAMOS_GRAPHICS_ACTIONS,
    _graphics_status_report_command,
    build_steamos_graphics_command,
)


@pytest.mark.parametrize(
    ("action", "fragment"),
    (
        ("status", "status-json"),
        ("install", " setup"),
        ("install-fsr4", "retired the per-game FSR4 V3 profile"),
        ("uninstall", " uninstall"),
        ("uninstall-fsr4", "uninstall --fsr4-legacy"),
    ),
)
def test_steamos_graphics_actions_use_only_the_protected_backend(action, fragment):
    protected = Path(
        "/usr/libexec/bc250-control-center/steamos-amdgpu-backend/bc250-mesh-shader.sh"
    )
    command = build_steamos_graphics_command(
        action,
        checkout_command="echo STAGE_REVIEWED_TREE",
        backend_guard="test -x PROTECTED_BACKEND",
        script=protected,
    )

    assert fragment in command
    assert str(protected) in command
    assert "test -x PROTECTED_BACKEND" in command
    assert "[ERROR] the reviewed root-owned SteamOS graphics backend is unavailable or changed" in command
    assert "steamos|steamdeck|holo" in command
    assert "/ResourceTools/" not in command
    if action == "status":
        assert "STAGE_REVIEWED_TREE" not in command
        assert command.count(f"/usr/bin/bash {protected} status-json") == 1
        assert "graphics backend is not staged yet" in command
    else:
        assert "STAGE_REVIEWED_TREE" in command
        assert command.count(f"/usr/bin/bash {protected} status-json") == 1


def test_the_retired_fsr4_profile_is_refused_but_can_still_be_removed():
    # Toolkit v0.29 replaced "setup --fsr4" with per-DLL installs and kept
    # only "--fsr4-legacy" to remove the old profile.
    install = build_steamos_graphics_command("install-fsr4", backend_guard="true")
    assert "setup --fsr4" not in install
    assert "exit 2" in install
    remove = build_steamos_graphics_command("uninstall-fsr4", backend_guard="true")
    assert remove.count("uninstall --fsr4-legacy") == 1
    assert "uninstall --fsr4;" not in remove


def test_steamos_graphics_action_surface_is_finite_and_rejects_empty_guards():
    assert STEAMOS_GRAPHICS_ACTIONS == {
        "status", "install", "install-fsr4", "uninstall", "uninstall-fsr4"
    }
    with pytest.raises(ValueError):
        build_steamos_graphics_command("shell", backend_guard="true")
    with pytest.raises(ValueError):
        build_steamos_graphics_command("install", backend_guard="")


def test_graphics_status_is_rendered_as_a_readable_summary(tmp_path):
    backend = tmp_path / "graphics-status.sh"
    backend.write_text(
        "#!/usr/bin/bash\n"
        "printf '%s\\n' '{\"scriptAvailable\":true,\"runtimeState\":\"ready\","
        "\"mesaVersion\":\"mesa-26.2.0\",\"configValid\":true,"
        "\"icdPath\":\"/home/deck/radeon_icd.json\",\"kernelReady\":true,"
        "\"schedulerConfigured\":true,\"schedulerActive\":true,\"globalEnabled\":false,"
        "\"restartRequired\":true,\"fsr4State\":\"not-installed\",\"games\":[],\"error\":null}'\n",
        encoding="utf-8",
    )
    backend.chmod(0o755)

    result = subprocess.run(
        ["bash", "-c", _graphics_status_report_command(backend, system_helper=None)],
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0, result.stderr
    assert "Backend script         Available" in result.stdout
    assert "Graphics runtime       Ready" in result.stdout
    assert "Mesa version           mesa-26.2.0" in result.stdout
    assert "ICD configuration      Valid" in result.stdout
    assert "Scheduler active       Active" in result.stdout
    assert "Restart required       Yes" in result.stdout
    assert "FSR4                   Not Installed" in result.stdout
    assert "ICD manifest\n  /home/deck/radeon_icd.json" in result.stdout
    assert "[WARN] Restart is required" in result.stdout
    assert result.stdout.startswith("== Graphics stack ==")
    assert "== Verified fixes ==" in result.stdout
    assert "AMDGPU DP audio compatibility quirk" in result.stdout
    assert "RADV GFX1013 mesh/task shaders (restart required)" in result.stdout
    assert "{\"runtimeState\"" not in result.stdout


def test_graphics_status_includes_extended_bc250_telemetry(tmp_path):
    graphics = tmp_path / "graphics.sh"
    graphics.write_text(
        "#!/usr/bin/bash\n"
        "printf '%s\\n' '{\"scriptAvailable\":true,\"runtimeState\":\"ready\","
        "\"mesaVersion\":\"mesa-26.2.0\",\"configValid\":true,\"kernelReady\":true,"
        "\"schedulerConfigured\":true,\"schedulerActive\":true,\"globalEnabled\":true,"
        "\"restartRequired\":false,\"fsr4State\":\"not-installed\",\"games\":[],\"error\":null}'\n",
        encoding="utf-8",
    )
    graphics.chmod(0o755)
    helper = tmp_path / "helper"
    helper.write_text(
        "#!/usr/bin/bash\n"
        "printf '%s\\n' '{\"ok\":true,\"protocol\":13,\"cu_active_cus\":24,"
        "\"cu_total_cus\":40,\"cu_masks\":[7,7,7,7],\"cu_service_enabled\":false,"
        "\"gpu_governor_label\":\"Cyan Skillfish\",\"gpu_range\":[1000,1850],"
        "\"gpu_governor_active\":true,\"gpu_performance_enabled\":true,"
        "\"gpu_core_mhz\":1000,\"gpu_voltage_mv\":799,\"gpu_memory_clock_mhz\":800,"
        "\"gpu_vram_used_mib\":2048,\"gpu_vram_total_mib\":16384,"
        "\"gpu_busy_percent\":42,\"gpu_temperature_c\":61.5,\"cpu_frequency_mhz\":3489,"
        "\"cpu_temperature_c\":55.5,\"cpu_active_profile\":{\"mode\":\"automatic\","
        "\"frequency\":3500,\"estimated_vid\":1100,\"scale\":-20,\"temperature\":90},"
        "\"cpu_service_enabled\":true,"
        "\"system_fan_preset\":\"balanced\",\"system_fan_duty\":153,"
        "\"system_fan_channels\":[2,3,4,5],\"fan_channel_options\":["
        "{\"channel\":2,\"rpm\":1800},{\"channel\":3,\"rpm\":1450}]}'\n",
        encoding="utf-8",
    )
    helper.chmod(0o755)
    fake_bin = tmp_path / "bin"
    fake_bin.mkdir()
    sudo = fake_bin / "sudo"
    sudo.write_text(
        "#!/usr/bin/bash\n"
        "if [ \"${1:-}\" = stat ]; then echo '0:755'; exit 0; fi\n"
        "exec \"$@\"\n",
        encoding="utf-8",
    )
    sudo.chmod(0o755)

    result = subprocess.run(
        [
            "bash", "-c",
            _graphics_status_report_command(graphics, system_helper=helper),
        ],
        capture_output=True,
        text=True,
        check=False,
        env={**os.environ, "PATH": f"{fake_bin}:{os.environ['PATH']}"},
    )

    assert result.returncode == 0, result.stderr
    assert "Active CUs             24 / 40" in result.stdout
    assert "Active WGP masks       0x07 0x07 0x07 0x07" in result.stdout
    assert "Governor               Cyan Skillfish" in result.stdout
    assert "Governor active        Active" in result.stdout
    assert "Performance mode       Enabled" in result.stdout
    assert "Core clock             1000 MHz" in result.stdout
    assert "VRAM usage             2048 / 16384 MiB" in result.stdout
    assert "CPU OC active          Active" in result.stdout
    assert "Target clock           3500 MHz" in result.stdout
    assert "Estimated VID          1100 mV" in result.stdout
    assert "Scale                  -20" in result.stdout
    assert "Boot service           Enabled" in result.stdout
    assert "Fan preset             Balanced" in result.stdout
    assert "Fan output             60% (PWM 153)" in result.stdout
    assert "Fan speeds             PWM 2: 1800 RPM, PWM 3: 1450 RPM" in result.stdout


def _run_uninstall(tmp_path, toolkit_body, action="uninstall"):
    import subprocess

    stub = tmp_path / "toolkit.sh"
    stub.write_text(f'#!/bin/bash\ncase "$1" in uninstall) {toolkit_body};; *) echo "{{}}";; esac\n')
    command = build_steamos_graphics_command(action, backend_guard="true", script=stub)
    # The distribution check reads this machine's /etc/os-release; the tests run anywhere.
    command = command.replace('grep -Eiq "steamos|steamdeck|holo" /etc/os-release', "true")
    # The status report probes the system helper through sudo, which would wait for a password.
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir(exist_ok=True)
    (bin_dir / "sudo").write_text("#!/bin/bash\nexit 1\n")
    (bin_dir / "sudo").chmod(0o755)
    return subprocess.run(
        ["bash", "-Eeuo", "pipefail", "-c", command], capture_output=True, text=True, check=False, timeout=60,
        env={"PATH": f"{bin_dir}:/usr/bin:/bin"}, stdin=subprocess.DEVNULL,
    )


def test_an_uninstall_that_waits_for_a_reboot_is_not_a_failure(tmp_path):
    """R-7191a2f0: the toolkit stops on purpose until the scheduler policy is off."""
    result = _run_uninstall(tmp_path, (
        'echo "[bc250-mesh] amdgpu.sched_policy=2 remains active for this boot. '
        'Reboot to deactivate it, then rerun uninstall; the patched RADV runtime was left intact."; exit 1'
    ))
    assert result.returncode == 0, result.stdout + result.stderr
    assert "BC250_REBOOT_REQUIRED=1" in result.stdout
    assert "Reboot to deactivate it" in result.stdout


def test_any_other_uninstall_failure_keeps_its_status(tmp_path):
    result = _run_uninstall(tmp_path, 'echo "[bc250-mesh] could not remove the runtime"; exit 7')
    assert result.returncode == 7
    assert "BC250_REBOOT_REQUIRED" not in result.stdout


def test_a_successful_uninstall_does_not_ask_for_a_reboot(tmp_path):
    result = _run_uninstall(tmp_path, 'echo done; exit 0')
    assert result.returncode == 0
    assert "BC250_REBOOT_REQUIRED" not in result.stdout


def test_toolkit_setup_runs_inside_the_writable_root_guard_with_a_pacman_db_probe():
    """R-fc1cfbe2: pacman found its database read-only during setup."""
    from bc250cc.infrastructure import steamos_graphics_runtime as runtime

    command = runtime._install_inside_writable_root("/opt/bc250.sh")
    assert "with-steamos-writable-root.sh" in command
    probe = command.index("/usr/lib/holo/pacmandb")
    setup = command.index("/opt/bc250.sh setup")
    assert probe < setup
    # The probe's error carries the OS wording IMMUTABLE-002 requires.
    assert "pacman database is still read-only: Read-only file system" in command
    assert "findmnt" in command and "steamos-readonly status" in command


def test_failed_mesa_setup_restores_readonly_and_preserves_the_error(tmp_path, monkeypatch):
    from bc250cc.infrastructure import steamos_graphics_runtime as runtime

    from tests.distributions.test_steamos_readonly_guard import _fake_environment

    env, state = _fake_environment(tmp_path, "enabled")
    # Login bash reads its PATH from the distribution profile.
    shell_env = tmp_path / "bash-env"
    shell_env.write_text('export PATH="$TEST_BIN:$PATH"\n')
    env.update(BASH_ENV=str(shell_env), TEST_BIN=str(tmp_path / "bin"))
    db = tmp_path / "pacmandb"
    db.mkdir()
    monkeypatch.setattr(runtime, "_PACMAN_DB", str(db))
    script = tmp_path / "toolkit"
    script.write_text('test "$1" = setup || exit 99\n'
                      'test "$(steamos-readonly status)" = disabled || exit 98\n'
                      'echo "setup started"; exit 23\n')
    module_status = tmp_path / "bc250-audio-fix" / "patch-driver.sh"
    module_status.parent.mkdir()
    module_status.write_text('test "$1" = status-json || exit 1\nprintf \'{"state":"ready"}\\n\'\n')
    os_release = tmp_path / "os-release"
    os_release.write_text("ID=steamos\n")
    command = runtime.build_steamos_graphics_command("install", backend_guard="true", script=script)
    result = subprocess.run(["bash", "-c", command.replace("/etc/os-release", str(os_release))],
                            env=env, capture_output=True, text=True, timeout=15)
    assert "setup started" in result.stdout
    assert result.returncode == 23
    assert state.read_text().strip() == "enabled"


def test_install_explains_the_global_directmesh_default_before_setup():
    command = build_steamos_graphics_command("install", backend_guard="true")
    note = command.index("Upstream enables DirectMesh for every game")
    assert "mesa-26.3.0" in command and "DirectMesh v1.4" in command
    assert "RADV_DIRECTMESH=0 %command%" in command
    assert note < command.index(" setup")


def test_graphics_status_shows_the_directmesh_release(tmp_path):
    backend = tmp_path / "graphics-status.sh"
    backend.write_text(
        "#!/usr/bin/bash\n"
        "printf '%s\\n' '{\"scriptAvailable\":true,\"runtimeState\":\"ready\","
        "\"mesaVersion\":\"mesa-26.3.0\",\"directMeshVersion\":\"directmesh-v1.4\","
        "\"configValid\":true,\"kernelReady\":true,\"schedulerConfigured\":true,"
        "\"schedulerActive\":true,\"globalEnabled\":true,\"restartRequired\":false,"
        "\"fsr4State\":\"not-installed\",\"fsr4DllState\":\"invalid\",\"games\":[],\"error\":null}'\n",
        encoding="utf-8",
    )
    backend.chmod(0o755)
    result = subprocess.run(
        ["bash", "-c", _graphics_status_report_command(backend, system_helper=None)],
        capture_output=True, text=True, check=False,
    )
    assert result.returncode == 0, result.stderr
    assert "DirectMesh             directmesh-v1.4" in result.stdout
    assert "[ACTIVE    ] RADV GFX1013 mesh/task shaders (directmesh-v1.4)" in result.stdout


@pytest.mark.parametrize("retry_status", [0, 29])
def test_setup_repairs_only_the_reported_pgp_archives_once(tmp_path, retry_status):
    import shutil
    if not shutil.which("script"):
        pytest.skip("the util-linux script command is required to record the PTY")
    from bc250cc.infrastructure.distros.steamos.steamos_graphics_runtime import (
        _setup_with_keyring_repair,
    )

    cache = "/var/cache/pacman/pkg"
    names = ["ninja-1.13.2-3-x86_64.pkg.tar.zst", "meson-1.0-1-any.pkg.tar.zst"]
    files = [f"{cache}/{name}" for name in names]
    script = tmp_path / "setup.sh"
    script.write_text(
        'read -r answer; echo "answer=$answer" >> answers\n'
        'echo setup >> calls\n'
        f'if [[ $(wc -l < calls) -gt 1 ]]; then exit {retry_status}; fi\n'
        + "".join(f"echo ':: File {path} is corrupted (invalid or corrupted package (PGP signature)).'\n"
                  for path in [files[0], f"{cache}/../outside.pkg.tar.zst", "/tmp/other.pkg.tar.zst"])
        + f"echo 'Do you want to delete it? [Y/n] :: File {files[1]} is corrupted (invalid or corrupted package (PGP signature)).'\n"
        + f"echo ':: File {cache}/keep.pkg.tar.zst is corrupted (invalid or corrupted package (checksum)).'\n"
          "exit 7\n"
    )
    # Record privileged operations without executing any of them.
    command = 'sudo() { echo "$*" >> privileged; }; ' + _setup_with_keyring_repair(str(script))
    # The setup keeps its terminal: a question it asks still gets the answer.
    result = subprocess.run(["bash", "-c", command], cwd=tmp_path, input="y\n", text=True,
                            capture_output=True, timeout=10)
    assert result.returncode == retry_status, result.stderr
    assert (tmp_path / "calls").read_text().splitlines() == ["setup", "setup"]
    assert (tmp_path / "privileged").read_text().splitlines() == [
        "pacman-key --init", "pacman-key --populate archlinux holo", "rm -f -- " + " ".join(sorted(files)),
    ]
    assert (tmp_path / "answers").read_text().splitlines()[0] == "answer=y"


@pytest.mark.parametrize('available', [True, False])
@pytest.mark.parametrize('exit_code', [0, 17])
def test_setup_keeps_quoted_paths_answers_and_child_status_with_or_without_script(tmp_path, available, exit_code):
    import shlex

    from bc250cc.infrastructure.distros.steamos.steamos_graphics_runtime import (
        _setup_with_keyring_repair,
    )
    setup = tmp_path / "setup with 'quotes'.sh"
    setup.write_text(f'read -r answer; printf "%s" "$answer" > answer\nexit {exit_code}\n')
    hide = '' if available else 'command() { if [[ "$*" == "-v script" ]]; then return 1; fi; builtin command "$@"; }; '
    command = "set -Eeuo pipefail; " + hide + _setup_with_keyring_repair(shlex.quote(str(setup)))
    result = subprocess.run(['bash', '-c', command], cwd=tmp_path, input='yes\n', text=True,
                            capture_output=True, timeout=10)
    assert result.returncode == exit_code, result.stderr
    assert (tmp_path / 'answer').read_text() == 'yes'
