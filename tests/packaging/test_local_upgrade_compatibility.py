import os
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]


def _run(script: Path, *args: str, env: dict[str, str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["bash", str(script), *args],
        cwd=ROOT,
        env=env,
        text=True,
        capture_output=True,
        timeout=120,
        check=False,
    )


def _environment(home: Path) -> dict[str, str]:
    return dict(
        os.environ,
        HOME=str(home),
        PREFIX=str(home / ".local"),
        XDG_CONFIG_HOME=str(home / "xdg-config"),
        XDG_DATA_HOME=str(home / ".local" / "share"),
        XDG_STATE_HOME=str(home / "xdg-state"),
        XDG_CACHE_HOME=str(home / "xdg-cache"),
        BC250_SKIP_DEPENDENCY_INSTALL="1",
        BC250_SKIP_PRIVILEGED_HELPER="1",
    )


@pytest.mark.parametrize('name', ['uninstall-local', 'install-tui', 'install-web', 'install-decky-quick-access'])
def test_legacy_and_new_entry_points_offer_the_same_help(name, tmp_path):
    env = _environment(tmp_path / 'home')
    legacy = _run(ROOT / f'tools/{name}.sh', '--help', env=env)
    current = _run(ROOT / f'tools/install/{name}.sh', '--help', env=env)
    assert legacy.returncode == current.returncode == 0
    assert legacy.stdout == current.stdout


def test_upgrade_from_118_removes_mvc_but_preserves_user_state(tmp_path: Path):
    home = tmp_path / "home"
    env = _environment(home)
    app = home / ".local/share/bc250-control-center"
    config = home / "xdg-config/bc250-control-center"
    state = home / "xdg-state/bc250-control-center"
    (app / "mvc").mkdir(parents=True)
    (app / "mvc/old-118.py").write_text("legacy", encoding="utf-8")
    (app / "Data/history").mkdir(parents=True)
    (app / "Data/history/metrics.csv").write_text("preserve", encoding="utf-8")
    (app / "ResourceTools/tool").mkdir(parents=True)
    config.mkdir(parents=True)
    (config / "config.json").write_text('{"version": 1, "idioma": "es"}\n', encoding="utf-8")

    installed = _run(ROOT / "tools/install-local.sh", env=env)
    assert installed.returncode == 0, installed.stdout + installed.stderr
    assert not (app / "mvc").exists()
    assert (app / "sdk/bc250cc/__init__.py").is_file()
    assert (app / "Data/history/metrics.csv").read_text(encoding="utf-8") == "preserve"
    assert (app / "ResourceTools/tool").is_dir()
    assert (config / "config.json").is_file()
    backups = list((state / "migration-backups").glob("1.18-to-1.19-*/config.json"))
    assert len(backups) == 1

    removed = _run(app / "tools/uninstall-local.sh", "--yes", "--keep-privileged", env=env)
    assert removed.returncode == 0, removed.stdout + removed.stderr
    assert not (home / ".local/bin/bc250-control-center").exists()
    assert not (app / "sdk").exists()
    assert (app / "Data/history/metrics.csv").is_file()
    assert (app / "ResourceTools/tool").is_dir()
    assert (config / "config.json").is_file()
    assert state.is_dir()


def test_missing_cargo_restores_the_previous_application_without_sudo(tmp_path: Path):
    if Path('/run/ostree-booted').exists():
        pytest.skip('immutable systems use their native package installer')
    home = tmp_path / 'home'
    app = home / '.local/share/bc250-control-center'
    (app / 'mvc').mkdir(parents=True)
    (app / 'mvc/old.py').write_text('old release', encoding='utf-8')
    (app / 'VERSION').write_text('old-version', encoding='utf-8')
    fakebin = tmp_path / 'bin'
    fakebin.mkdir()
    sudo_log = tmp_path / 'sudo-called'
    sudo = fakebin / 'sudo'
    sudo.write_text(f'#!/bin/sh\ntouch "{sudo_log}"\nexit 1\n', encoding='utf-8')
    sudo.chmod(0o755)
    startup = tmp_path / 'bash-env'
    startup.write_text('command() { if [[ "${1-}" == -v && "${2-}" == cargo ]]; then return 1; fi; builtin command "$@"; }\n', encoding='utf-8')
    env = _environment(home) | {
        'BC250_SKIP_PRIVILEGED_HELPER': '0',
        'BASH_ENV': str(startup),
        'PATH': f'{fakebin}:{os.environ["PATH"]}',
    }
    result = _run(ROOT / 'tools/install-local.sh', env=env)
    assert result.returncode == 69, result.stdout + result.stderr
    assert 'cargo' in result.stderr
    assert (app / 'mvc/old.py').read_text(encoding='utf-8') == 'old release'
    assert (app / 'VERSION').read_text(encoding='utf-8') == 'old-version'
    assert not (app / 'sdk').exists()
    assert not sudo_log.exists()


def test_installed_legacy_uninstaller_finds_a_custom_prefix(tmp_path: Path):
    home = tmp_path / 'home'
    env = _environment(home)
    prefix = tmp_path / 'custom-prefix'
    env['PREFIX'] = str(prefix)
    installed = _run(ROOT / 'tools/install-local.sh', env=env)
    assert installed.returncode == 0, installed.stdout + installed.stderr
    app = prefix / 'share/bc250-control-center'
    without_prefix = dict(env)
    without_prefix.pop('PREFIX')
    result = _run(app / 'tools/uninstall-local.sh', '--yes', '--keep-privileged', env=without_prefix)
    assert result.returncode == 0, result.stdout + result.stderr
    assert not (prefix / 'bin/bc250-control-center').exists()


def test_explicit_purge_uses_xdg_paths_and_removes_verified_managed_data(tmp_path: Path):
    home = tmp_path / "home"
    env = _environment(home)
    app = home / ".local/share/bc250-control-center"
    config = home / "xdg-config/bc250-control-center"
    state = home / "xdg-state/bc250-control-center"
    cache = home / "xdg-cache/bc250-control-center"
    for directory in (app, config, state, cache):
        directory.mkdir(parents=True)
        (directory / "sentinel").write_text("managed", encoding="utf-8")
    fsr4 = home / ".local/share/bc250-fsr4"
    fsr4.mkdir(parents=True)
    (fsr4 / ".bc250-upstream-revision").write_text("reviewed", encoding="utf-8")

    removed = _run(
        ROOT / "tools/uninstall-local.sh",
        "--yes",
        "--keep-privileged",
        "--purge-user-data",
        env=env,
    )
    assert removed.returncode == 0, removed.stdout + removed.stderr
    assert not app.exists()
    assert not config.exists()
    assert not state.exists()
    assert not cache.exists()
    assert not fsr4.exists()


@pytest.mark.parametrize('script', [ROOT / 'tools/install-local.sh', ROOT / 'tools/install/install-local.sh'])
@pytest.mark.parametrize(('argument', 'returncode'), [('--help', 0), ('--unknown', 2)])
def test_install_help_and_invalid_options_do_not_install(tmp_path, script, argument, returncode):
    home = tmp_path / 'home'
    home.mkdir()
    result = _run(script, argument, env=_environment(home))
    assert result.returncode == returncode
    assert not (home / '.local').exists()
