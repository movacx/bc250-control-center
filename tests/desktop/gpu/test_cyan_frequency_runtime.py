import subprocess
from pathlib import Path
from types import SimpleNamespace

import pytest
from bc250cc.infrastructure.distros.common.dependencies_repository import (
    DependenciasRepository,
)
from bc250cc.infrastructure.distros.common.preparation_workflow import (
    build_preparation_command,
)
from bc250cc.infrastructure.gpu.governors.cyan_governor_runtime import (
    CYAN_FREQUENCY_FIX_MARKER,
    CYAN_METRICS_FIX_FAILURE_MARKER,
    binary_supports_frequency_fix,
    detect_cyan_frequency_fix_runtime,
    detect_cyan_metrics_fix_runtime,
    detect_cyan_runtime_identity,
    parse_openrc_command_args,
    parse_openrc_command_path,
    parse_systemd_exec_argv,
    parse_systemd_exec_path,
)


def test_binary_capability_checks_the_real_execution_branch(tmp_path):
    old = tmp_path / "old-governor"
    fixed = tmp_path / "fixed-governor"
    old.write_bytes(b"ELF\x00unrelated governor data")
    fixed.write_bytes(b"x" * (64 * 1024 - 8) + CYAN_FREQUENCY_FIX_MARKER)

    assert binary_supports_frequency_fix(old) is False
    assert binary_supports_frequency_fix(fixed) is True


def test_systemd_exec_path_is_authoritative_over_other_installed_candidates(
    tmp_path, monkeypatch
):
    monkeypatch.setattr(
        "bc250cc.infrastructure.gpu.governors.cyan_governor_runtime.detect_init_manager",
        lambda: SimpleNamespace(kind="systemd"),
    )
    old = tmp_path / "package-governor"
    fixed = tmp_path / "managed-governor"
    old.write_bytes(b"old")
    fixed.write_bytes(CYAN_FREQUENCY_FIX_MARKER)

    class Repository:
        @staticmethod
        def _ejecutar(command, timeout=4):
            assert command[:3] == [
                "systemctl",
                "show",
                "cyan-skillfish-governor-smu.service",
            ]
            return 0, f"{{ path={old} ; argv[]={old} config.toml ; }}", ""

        @staticmethod
        def _command_path(_name):
            return str(fixed)

    monkeypatch.setattr(
        "bc250cc.infrastructure.gpu.governors.cyan_governor_runtime.CYAN_MANAGED_BINARY", fixed
    )
    monkeypatch.setattr(
        "bc250cc.infrastructure.gpu.governors.cyan_governor_runtime.CYAN_PACKAGED_BINARY", old
    )
    state = detect_cyan_frequency_fix_runtime(Repository())

    assert state["service_path"] == str(old)
    assert state["supports_frequency_fix"] is False
    assert any(item["supports_frequency_fix"] for item in state["candidates"])


def test_parse_systemd_exec_path_rejects_unstructured_text():
    assert parse_systemd_exec_path("{ path=/usr/local/bin/cyan ; argv[]=... ; }") == (
        "/usr/local/bin/cyan"
    )
    assert parse_systemd_exec_path("/usr/local/bin/cyan --not-systemd-format") == ""


def test_openrc_command_path_accepts_only_the_openrc_command_assignment():
    assert (
        parse_openrc_command_path(
            '#!/sbin/openrc-run\ncommand="/usr/local/bin/cyan-skillfish-governor-smu"\n'
        )
        == "/usr/local/bin/cyan-skillfish-governor-smu"
    )
    assert parse_openrc_command_path("command_args=/etc/cyan.toml") == ""


def test_metrics_runtime_probe_only_accepts_recent_stable_failure_marker(monkeypatch):
    monkeypatch.setattr(
        "bc250cc.infrastructure.gpu.governors.cyan_governor_runtime.detect_init_manager",
        lambda: SimpleNamespace(kind="systemd"),
    )
    calls = []

    class Repository:
        @staticmethod
        def _ejecutar(command, timeout=4):
            calls.append((command, timeout))
            return 0, f"noise\n{CYAN_METRICS_FIX_FAILURE_MARKER}: ERANGE\n", ""

    state = detect_cyan_metrics_fix_runtime(Repository(), lookback_seconds=999)

    assert state["metrics_fix_runtime_error"] is True
    assert state["metrics_fix_journal_checked"] is True
    assert calls == [
        (
            [
                "journalctl",
                "-b",
                "-u",
                "cyan-skillfish-governor-smu.service",
                "--since",
                "60 seconds ago",
                "--no-pager",
                "-o",
                "cat",
            ],
            4,
        )
    ]


def test_metrics_runtime_probe_fails_open_when_journal_is_unavailable(monkeypatch):
    monkeypatch.setattr(
        "bc250cc.infrastructure.gpu.governors.cyan_governor_runtime.detect_init_manager",
        lambda: SimpleNamespace(kind="systemd"),
    )

    class Repository:
        @staticmethod
        def _ejecutar(_command, timeout=4):
            return 1, "", "permission denied"

    state = detect_cyan_metrics_fix_runtime(Repository())

    assert state == {
        "metrics_fix_runtime_error": False,
        "metrics_fix_error": "",
        "metrics_fix_journal_checked": False,
        "metrics_fix_log_supported": True,
    }


def test_prepare_command_clones_smu_and_uses_checksummed_upstream_installer(tmp_path):
    scripts_root = Path("platform/distros").resolve()
    os_repository = SimpleNamespace(
        scripts_root=scripts_root,
        info=SimpleNamespace(family="fedora"),
    )
    repository = DependenciasRepository()
    repository._tool_dir = lambda: tmp_path

    command = repository._cyan_upstream_runtime_command(os_repository)
    installer = (scripts_root / "common/install-cyan-upstream-release.sh").read_text(
        encoding="utf-8"
    )

    assert "filippor/cyan-skillfish-governor" in command
    assert "34cea69cdf617d1ad05edc71c4c61df501a13c8e" in command
    assert "--branch smu" not in command
    assert "src/gpu_frequency_fix.rs" in command
    assert "DryhoppedIPA" not in command
    assert "REVIEWED_ARCHIVE_SHA256" in installer
    assert "latest_release_tag" not in installer
    assert "90-bc250-control-center-upstream.conf" in installer
    assert "GPU frequency fix enabled" in installer
    assert '[[ ! -f "$CONFIG" ]]' in installer
    assert 'default-config.toml" "$CONFIG"' in installer
    assert "Installing the missing official Cyan systemd service" in installer
    assert 'systemctl unmask "$SERVICE"' in installer
    assert "/usr/local/lib/systemd/system/${SERVICE}" in installer
    assert 'systemctl cat "$SERVICE"' in installer
    assert "managed-fallback-unit" in installer
    assert "preserving the selected Cyan compatibility switches" in installer
    assert "validate_compatibility_switches" in installer
    assert "ensure_frequency_fix_enabled" not in installer
    assert "rm -f /etc/cyan-skillfish-governor-smu/config.toml" not in installer


def test_debian_governor_repairs_stale_package_registration():
    script = Path(
        "platform/distros/debian/prepare-dependencies.sh"
    ).read_text(encoding="utf-8")

    assert "package_current=0 installation_complete=0" in script
    assert "install ok installed ${version}-" in script
    assert "systemctl cat cyan-skillfish-governor-smu.service" in script
    assert 'apt-get install --reinstall -y "$GOVERNOR_DEB_PATH"' in script


def test_cyan_uninstall_only_removes_app_managed_fallback_unit():
    source = Path("sdk/bc250cc/infrastructure/distros/common/dependencies_repository.py").read_text(
        encoding="utf-8"
    )

    assert "cyan-governor/managed-fallback-unit" in source
    assert (
        "sudo rm -f /usr/local/lib/systemd/system/cyan-skillfish-governor-smu.service;"
        in source
    )


def test_runtime_verification_restarts_only_an_already_active_service():
    command = DependenciasRepository._cyan_runtime_verification_command()

    assert "systemctl is-active --quiet cyan-skillfish-governor-smu.service" in command
    assert "sudo systemctl restart cyan-skillfish-governor-smu.service" in command
    assert "GPU frequency fix enabled" in command
    assert "selected compatibility switches" in command
    assert "bc250_cyan_previous_min" in command
    assert "bc250_cyan_previous_max" in command
    assert "SetRange uu" in command
    assert "for bc250_cyan_attempt in {1..25}" in command
    assert "bc250_cyan_read_min" in command
    assert "bc250_cyan_restore_ok" in command
    assert "previous runtime range could not be restored" in command
    assert "systemctl enable" not in command


def test_prepare_everything_keeps_cyan_frequency_fix_ready_in_automatic_path():
    import inspect

    facade = inspect.getsource(DependenciasRepository.instalar_dependencias_bc250)
    source = inspect.getsource(build_preparation_command)
    assert "build_preparation_command(context)" in facade
    assert "context.selected_governor == CYAN_GOVERNOR" in source
    assert "commands.append(repo._cyan_upstream_runtime_command(os_repo))" in source
    assert "commands.append(repo._cyan_runtime_verification_command(atomic=True))" in source


def test_cyan_upstream_installer_preserves_switches_across_core_unlock():
    script = Path(
        "platform/distros/common/install-cyan-upstream-release.sh"
    ).read_text(encoding="utf-8")

    assert "if (( logical_cpus < 16 )); then" not in script
    assert "preserving the selected Cyan compatibility switches" in script
    assert "install_release" in script
    assert 'REVIEWED_RELEASE_TAG="v0.4.15"' in script
    assert 'release_tag="$REVIEWED_RELEASE_TAG"' in script


def _installer_python(function):
    script = Path(
        "platform/distros/common/install-cyan-upstream-release.sh"
    ).read_text(encoding="utf-8")
    body = script.split(f"{function}() {{", 1)[1]
    return body.split("<<'PY'\n", 1)[1].split("\nPY\n", 1)[0]


def test_cyan_installer_completes_an_old_config_without_any_switch_section(tmp_path):
    # A Bazzite owner's config from an older package: no [gpu-usage], [gpu]
    # or [dbus]. Adding two keys to [gpu-usage] declared it twice.
    config = tmp_path / "config.toml"
    config.write_text(
        "# us\n[timing.intervals]\nsample = 500\nadjust = 200_000\n\n"
        "[timing]\nburst-samples = 20\ndown-events = 5\n\n"
        "[[safe-points]]\nfrequency = 1000\nvoltage = 800\n",
        encoding="utf-8",
    )
    completed = tmp_path / "completed.toml"

    added = subprocess.run(
        ["python3", "-", str(config), str(completed)],
        input=_installer_python("complete_missing_switches"), text=True, capture_output=True,
    )
    assert added.returncode == 0, added.stderr
    checked = subprocess.run(
        ["python3", "-", str(completed)],
        input=_installer_python("validate_compatibility_switches"), text=True, capture_output=True,
    )

    assert checked.returncode == 0, checked.stderr
    text = completed.read_text(encoding="utf-8")
    assert text.count("[gpu-usage]") == 1
    assert "fix-metrics = true" in text and "fix-freq = false" in text
    assert 'set-method = "smu"' in text and "enabled = true" in text
    assert "voltage = 800" in text


def test_cyan_installer_names_an_unusable_config_as_an_error_line(tmp_path):
    """R-df49405e: the bare message was no [ERROR] line, so a D-Bus rule was guessed from the log."""
    script = Path("platform/distros/common/install-cyan-upstream-release.sh").read_text(encoding="utf-8")
    functions = "validate_compatibility_switches() {" + script.split("validate_compatibility_switches() {", 1)[1].split(
        "require_source_checkout() {", 1
    )[0]
    config = tmp_path / "config.toml"
    config.write_text("[timing]\nburst-samples = 20\n", encoding="utf-8")
    result = subprocess.run(
        ["bash", "-c", "error() { printf '[ERROR] %s\\n' \"$*\" >&2; }\n" + functions + "\nvalidate_compatibility_switches"],
        env={"PATH": "/usr/bin:/bin", "CONFIG": str(config)}, text=True, capture_output=True,
    )

    assert result.returncode == 1
    assert result.stderr.startswith("[ERROR] Cyan configuration is not usable: Cyan config requires [gpu-usage]")


def test_cyan_runtime_verification_is_core_count_independent_and_validates_switches():
    command = DependenciasRepository._cyan_runtime_verification_command()

    assert "_NPROCESSORS_ONLN" not in command
    assert "fix-freq|fix_freq" in command
    assert "fix-freq is missing or invalid" in command
    assert "fix-metrics is missing or invalid" in command
    assert "gpu-usage.method is invalid" in command
    assert '"(busy-flag|process|kernel)"' in command
    assert "gpu.set-method is missing or invalid" in command


def test_prepare_paths_preserve_user_selected_cyan_policy():
    import inspect

    install_source = inspect.getsource(DependenciasRepository.instalar_governor)
    prepare_source = inspect.getsource(build_preparation_command)
    assert "ensure-cyan-telemetry" not in install_source
    assert "ensure-cyan-telemetry" not in prepare_source
    assert "_cyan_runtime_verification_command" in install_source
    assert "_cyan_runtime_verification_command" in prepare_source


def test_generated_cyan_runtime_verification_is_valid_bash():
    command = DependenciasRepository._cyan_runtime_verification_command()
    result = subprocess.run(
        ["bash", "-n", "-c", command],
        check=False,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr


def test_bazzite_runtime_build_rejects_dirty_or_untracked_reviewed_source():
    installer = (
        Path(__file__).resolve().parents[3]
        / "platform/distros/common/install-cyan-upstream-release.sh"
    ).read_text(encoding="utf-8")

    assert "status --porcelain --untracked-files=all" in installer
    assert "contains local/untracked files before the reviewed patch" in installer


def test_systemd_runtime_identity_extracts_exact_binary_and_config(
    monkeypatch, tmp_path
):
    binary = tmp_path / "cyan"
    binary.write_bytes(b"cyan-runtime")
    config = tmp_path / "config.toml"
    config.write_text("[dbus]\nenabled = true\n", encoding="utf-8")
    monkeypatch.setattr(
        "bc250cc.infrastructure.gpu.governors.cyan_governor_runtime.detect_init_manager",
        lambda: SimpleNamespace(kind="systemd"),
    )

    class Repository:
        @staticmethod
        def _ejecutar(command, timeout=4):
            if command[0] == "systemctl":
                return (
                    0,
                    (
                        f"{{ path={binary} ; argv[]={binary} {config} ; ignore_errors=no ; }}"
                    ),
                    "",
                )
            if command == [str(binary), "--version"]:
                return 0, "cyan-skillfish-governor-smu v0.4.12\n", ""
            raise AssertionError(command)

        @staticmethod
        def _command_path(_name):
            return str(binary)

    identity = detect_cyan_runtime_identity(Repository())

    assert identity["binary_path"] == str(binary)
    assert identity["config_path"] == str(config)
    assert identity["version"].endswith("v0.4.12")
    assert len(identity["binary_sha256"]) == 64
    assert identity["config_matches_managed_path"] is False


def test_exec_argument_parsers_do_not_guess_unstructured_config_paths():
    systemd = "{ path=/usr/bin/cyan ; argv[]=/usr/bin/cyan /etc/cyan/config.toml ; }"
    assert parse_systemd_exec_argv(systemd) == (
        "/usr/bin/cyan",
        "/etc/cyan/config.toml",
    )
    assert parse_systemd_exec_argv("/usr/bin/cyan /tmp/config.toml") == ()
    assert parse_openrc_command_args('command_args="/etc/cyan/config.toml"') == (
        "/etc/cyan/config.toml",
    )


def test_the_fast_path_only_skips_the_reviewed_upstream_release():
    installer = (
        Path(__file__).resolve().parents[3]
        / "platform/distros/common/install-cyan-upstream-release.sh"
    ).read_text(encoding="utf-8")

    assert 'managed_version="$("$MANAGED_BINARY" --version' in installer
    assert '[[ "$managed_version" == *"$release_tag"* ]]' in installer
    assert '[[ "$(<"$STATE_DIR/release")" == "$release_tag" ]]' in installer
    assert "patcher-sha256\" ]]" not in installer


def _identity_for(monkeypatch, tmp_path, *, version, release=None, legacy=False, managed=True):
    binary = tmp_path / "cyan-skillfish-governor-smu"
    binary.write_bytes(b"reviewed-binary")
    packaged = tmp_path / "usr-bin-cyan-skillfish-governor-smu"
    packaged.write_bytes(b"distribution-binary")
    config = tmp_path / "config.toml"
    config.write_text("[dbus]\nenabled = true\n", encoding="utf-8")
    state_dir = tmp_path / "state"
    state_dir.mkdir(exist_ok=True)
    if release is not None:
        (state_dir / "release").write_text(release + "\n", encoding="utf-8")
    if legacy:
        (state_dir / "runtime-revision").write_text("bc250cc.2\n", encoding="utf-8")
        (state_dir / "patcher-sha256").write_text("0" * 64 + "\n", encoding="utf-8")
    running = binary if managed else packaged
    monkeypatch.setattr(
        "bc250cc.infrastructure.gpu.governors.cyan_governor_runtime.detect_init_manager",
        lambda: SimpleNamespace(kind="systemd"),
    )
    monkeypatch.setattr("bc250cc.infrastructure.gpu.governors.cyan_governor_runtime.CYAN_MANAGED_BINARY", binary)
    monkeypatch.setattr("bc250cc.infrastructure.gpu.governors.cyan_governor_runtime.CYAN_CONFIG", config)
    monkeypatch.setattr("bc250cc.infrastructure.gpu.governors.cyan_governor_runtime.CYAN_STATE_DIR", state_dir)

    class Repository:
        @staticmethod
        def _ejecutar(command, timeout=4):
            if command[0] == "systemctl":
                return 0, f"{{ path={running} ; argv[]={running} {config} ; ignore_errors=no ; }}", ""
            if command == [str(running), "--version"]:
                return 0, f"cyan-skillfish-governor-smu {version}\n", ""
            raise AssertionError(command)

        @staticmethod
        def _command_path(_name):
            return str(running)

    return detect_cyan_runtime_identity(Repository())


def test_the_reviewed_upstream_release_needs_nothing(monkeypatch, tmp_path):
    identity = _identity_for(monkeypatch, tmp_path, version="v0.4.15", release="v0.4.15")
    assert identity["runtime_managed"] is True
    assert identity["runtime_release"] == "v0.4.15"
    assert identity["runtime_update_available"] is False


def test_a_patched_runtime_from_before_1_21_2_is_offered_the_upstream_release(monkeypatch, tmp_path):
    identity = _identity_for(monkeypatch, tmp_path, version="v0.4.13-bc250cc.2", legacy=True)
    assert identity["runtime_legacy_patched"] is True
    assert identity["runtime_update_available"] is True


def test_an_older_managed_release_is_offered_the_reviewed_one(monkeypatch, tmp_path):
    identity = _identity_for(monkeypatch, tmp_path, version="v0.4.13", release="v0.4.13")
    assert identity["runtime_update_available"] is True


def test_a_distribution_or_upstream_install_is_left_alone(monkeypatch, tmp_path):
    """Bazzite's COPR package, the AUR, upstream's own installer: used as is."""
    identity = _identity_for(monkeypatch, tmp_path, version="v0.4.14", managed=False)
    assert identity["runtime_managed"] is False
    assert identity["runtime_update_available"] is False


def test_the_snapshot_flag_reads_only_the_files_prepare_leaves(tmp_path):
    from bc250cc.infrastructure.gpu.governors.cyan_governor_runtime import (
        managed_runtime_update_available,
    )

    binary = tmp_path / "cyan"
    state = tmp_path / "state"
    state.mkdir()
    assert managed_runtime_update_available(state, binary) is False
    binary.write_bytes(b"x")
    (state / "release").write_text("v0.4.15\n", encoding="utf-8")
    assert managed_runtime_update_available(state, binary) is False
    (state / "release").write_text("v0.4.14\n", encoding="utf-8")
    assert managed_runtime_update_available(state, binary) is True
    # A newer release built by hand is never "updated" back to the reviewed one.
    (state / "release").write_text("v0.5.0\n", encoding="utf-8")
    assert managed_runtime_update_available(state, binary) is False
    (state / "release").write_text("v0.4.15\n", encoding="utf-8")
    (state / "runtime-revision").write_text("bc250cc.2\n", encoding="utf-8")
    assert managed_runtime_update_available(state, binary) is True


def test_installer_recovers_tables_left_by_old_missing_switch_completion(tmp_path):
    import tomllib

    original = ('[[safe-points]]\nfrequency = 1850\nvoltage = 930\n'
                '\n[gpu-usage]\nfix-metrics = false\n'
                '\n[gpu-usage]\nfix-freq = false\n'
                '\n[gpu]\nset-method = "kernel"\n')
    config = tmp_path / "config.toml"
    target = tmp_path / "completed.toml"
    config.write_text(original)
    result = subprocess.run(["python3", "-", str(config), str(target)],
                            input=_installer_python("complete_missing_switches"),
                            text=True, capture_output=True)
    assert result.returncode == 0, result.stderr
    parsed = tomllib.loads(target.read_text())
    assert parsed["gpu-usage"] == {"fix-metrics": False, "fix-freq": False}
    assert parsed["gpu"]["set-method"] == "kernel"
    assert parsed["safe-points"] == [{"frequency": 1850, "voltage": 930}]
    assert config.read_text() == original


def test_installer_refuses_conflicting_legacy_tables_without_writing(tmp_path):
    original = '[gpu-usage]\nfix-metrics = false\n[gpu-usage]\nfix-metrics = true\n'
    config = tmp_path / "config.toml"
    target = tmp_path / "completed.toml"
    config.write_text(original)
    result = subprocess.run(["python3", "-", str(config), str(target)],
                            input=_installer_python("complete_missing_switches"),
                            text=True, capture_output=True)
    assert result.returncode != 0
    assert "Conflicting [gpu-usage] fix-metrics" in result.stderr
    assert not target.exists()
    assert config.read_text() == original


@pytest.mark.parametrize(
    ("toml", "problem"),
    [
        ('[gpu-usage]\nfix-freq = false\nfix-metrics = true\n[gpu]\nset-method = "smu"\n', ""),
        # R-3a3bc0dc: valid TOML the line grep rejected after the installer accepted it.
        ('[gpu-usage]\n"fix-freq" = false\nfix-metrics = true\n[gpu]\nset-method = "smu"\n', ""),
        ('gpu-usage = { fix-freq = true, fix-metrics = false }\n[gpu]\nset-method = "kernel"\n', ""),
        ('[gpu-usage]\nfix-metrics = true\n[gpu]\nset-method = "smu"\n', "fix-freq is missing or invalid"),
        ('[gpu-usage]\nfix-freq = "yes"\nfix-metrics = true\n[gpu]\nset-method = "smu"\n', "fix-freq is missing or invalid"),
        ('[gpu-usage]\nfix-freq = false\nfix-metrics = true\nmethod = "magic"\n[gpu]\nset-method = "smu"\n',
         "gpu-usage.method is invalid"),
        ('[gpu-usage]\nfix-freq = false\nfix-metrics = true\n[gpu]\n', "gpu.set-method is missing or invalid"),
        ('[timing]\nburst-samples = 20\n', "requires [gpu-usage] and [gpu]"),
    ],
)
def test_cyan_runtime_verification_reads_the_toml_like_the_installer(tmp_path, toml, problem):
    from bc250cc.infrastructure.gpu.governors.governor_install_shell import (
        _CYAN_TOML_CHECK,
    )

    config = tmp_path / "config.toml"
    config.write_text(toml, encoding="utf-8")
    result = subprocess.run(
        ["python3", "-I", "-c", _CYAN_TOML_CHECK, str(config)],
        check=False, capture_output=True, text=True,
    )
    assert result.returncode == 0, result.stderr
    if problem:
        assert problem in result.stdout
    else:
        assert result.stdout.strip() == ""


def test_cyan_runtime_verification_reports_broken_toml_instead_of_a_traceback(tmp_path):
    from bc250cc.infrastructure.gpu.governors.governor_install_shell import (
        _CYAN_TOML_CHECK,
    )

    config = tmp_path / "config.toml"
    config.write_text("[gpu-usage\nfix-freq = \n", encoding="utf-8")
    result = subprocess.run(["python3", "-I", "-c", _CYAN_TOML_CHECK, str(config)], capture_output=True, text=True)
    assert result.returncode != 0  # the shell turns this into "not valid TOML"
    command = DependenciasRepository._cyan_runtime_verification_command()
    assert 'bc250_cyan_toml_check="Cyan configuration is not valid TOML"' in command


def test_atomic_managed_binary_is_discovered_and_offered_updates(tmp_path, monkeypatch):
    from bc250cc.infrastructure.gpu.governors import cyan_governor_runtime as runtime

    binary = tmp_path / 'usrlocal' / 'cyan-skillfish-governor-smu'
    binary.parent.mkdir()
    binary.write_bytes(CYAN_FREQUENCY_FIX_MARKER)
    state = tmp_path / 'state'
    state.mkdir()
    (state / 'release').write_text('v0.4.14\n')
    monkeypatch.setattr(runtime, 'CYAN_ATOMIC_MANAGED_BINARY', binary)
    monkeypatch.setattr(runtime, 'CYAN_MANAGED_BINARY', tmp_path / 'absent')
    monkeypatch.setattr(runtime, 'detect_init_manager', lambda: SimpleNamespace(kind='systemd'))

    class Repository:
        def _ejecutar(self, command, timeout=4):
            return 0, f'{{ path={binary} ; argv[]={binary} config.toml ; }}', ''

    detected = runtime.detect_cyan_frequency_fix_runtime(Repository())
    assert detected['managed_override'] is True
    assert detected['supports_frequency_fix'] is True
    assert runtime.managed_runtime_update_available(state) is True
