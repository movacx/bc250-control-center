import subprocess

import pytest
from bc250cc.infrastructure.distros.bazzite.bazzite_memory_tuning import (
    build_bazzite_memory_tuning_command,
)


@pytest.mark.parametrize("ttm", [8, 10, 12, 14])
def test_zswap_policy_builds_a_btrfs_backed_reboot_transaction(ttm):
    command = build_bazzite_memory_tuning_command("zswap-16", ttm)

    assert "btrfs filesystem mkswapfile" in command
    assert "systemd-escape --path --suffix=swap" in command
    assert 'swap_unit_path="/etc/systemd/system/$swap_unit"' in command
    assert 'enable --now "$swap_unit"' in command
    assert "Options=pri=-2" in command
    assert "if sudo test -e \"$swap_path\" || sudo test -L \"$swap_path\"; then" in command
    assert "not enough free space on /var" in command
    assert "GiB in all, and /var has" in command
    assert "reserve_bytes=$((filesystem_bytes / 20))" in command
    # The pool is tuned the same way the mutable adapter tunes it.
    assert "--append-if-missing=zswap.compressor=lz4" in command
    assert "--append-if-missing=zswap.max_pool_percent=25" in command
    assert "refusing a symlink or non-regular swapfile" in command
    assert "unclaimed swapfile" in command
    assert "zswap.enabled=1" in command
    assert "getconf PAGESIZE" in command
    assert "ttm.pages_limit=$bc250_ttm_pages" in command
    assert "selected TTM target exceeds visible physical RAM" in command
    assert "ttm-kargs.original" in command
    assert "zswap-kargs.original" in command
    assert "zram remains active for this session" in command
    assert subprocess.run(["bash", "-n", "-c", command]).returncode == 0


@pytest.mark.parametrize("policy", ["zswap-16", "zram-swap-16"])
def test_swap_policies_accept_btrfs_and_ext4_but_name_any_other_filesystem(policy):
    """R-10c45cc3: Bazzite installed on Ext4 was refused with "supports only Btrfs"."""
    command = build_bazzite_memory_tuning_command(policy, 8)

    assert "case \"$bc250_var_fs\" in btrfs|ext4)" in command
    assert "supports only Btrfs" not in command
    assert "fallocate -l" in command
    assert "mkswap" in command
    assert subprocess.run(["bash", "-n", "-c", command]).returncode == 0


def test_the_creation_branch_uses_fallocate_on_ext4_and_mkswapfile_on_btrfs():
    command = build_bazzite_memory_tuning_command("zram-swap-16", 0)
    lines = command.splitlines()
    start = next(i for i, line in enumerate(lines) if "backing swapfile on $bc250_var_fs" in line)
    block = "\n".join(lines[start:start + 9])

    assert block.index("btrfs filesystem mkswapfile") < block.index("fallocate -l")
    assert 'sudo install -m 0600 /dev/null "$swap_path"' in block
    # A half-made file is removed, so the next run does not see an "unclaimed swapfile".
    assert 'sudo rm -f "$swap_path"; echo \'ERROR: the swapfile could not be allocated' in block


@pytest.mark.parametrize("case,expected", [
    ("legacy", 0), ("unknown", 0), ("unknown_size", 66), ("foreign", 66),
    ("wrong_target", 66), ("symlink", 66), ("wrong_size", 66),
    ("invalid_signature", 66), ("swap_symlink", 66),
])
def test_legacy_swap_recovery_preserves_the_file(tmp_path, case, expected):
    """Exercise the actual shell branch, without touching system swap."""
    command = build_bazzite_memory_tuning_command("zswap-16", 0)
    lines = command.splitlines()
    start = lines.index('if sudo test -e "$swap_path" || sudo test -L "$swap_path"; then')
    end = next(i for i, line in enumerate(lines) if line.startswith('legacy_swap_unit='))
    legacy = tmp_path / 'legacy.swap'
    unit = tmp_path / 'current.swap'
    swap = tmp_path / 'bc250-zswap.swap'
    swap.write_bytes(b'original contents')
    if case == 'swap_symlink':
        actual_swap = tmp_path / 'foreign-file'
        swap.rename(actual_swap)
        swap.symlink_to(actual_swap)
    target = '/var/swap/bc250-zswap.swap' if case != 'wrong_target' else '/var/swap/other.swap'
    if case not in {'unknown', 'unknown_size'}:
        legacy.write_text('# Managed by BC250 Control Center\n[Swap]\nWhat=' + target + '\n')
    if case == 'foreign':
        unit.write_text('[Swap]\nWhat=/var/swap/other.swap\n')
    if case == 'symlink':
        original = tmp_path / 'elsewhere'
        legacy.rename(original)
        legacy.symlink_to(original)
    bindir = tmp_path / 'bin'
    bindir.mkdir()
    sudo = bindir / 'sudo'
    sudo.write_text('#!/bin/bash\ncase "$1 $2 $3" in\n'
                    '  "stat -c %u") echo 0; exit 0;;\n'
                    '  "stat -c %a") echo 600; exit 0;;\n'
                    'esac\nif [ "$1" = blkid ]; then echo '
                    + ('ext4' if case == 'invalid_signature' else 'swap')
                    + '; exit 0; fi\nexec "$@"\n')
    sudo.chmod(0o755)
    size = swap.stat().st_size
    fragment = '\n'.join(lines[start:end]).replace('/etc/systemd/system/bc250-swapfile.swap', str(legacy))
    prefix = (f'set -Eeuo pipefail\nswap_path={swap}\nswap_unit_path={unit}\n'
              f'existing_bytes={size}\nswap_bytes={size + (case in {"wrong_size", "unknown_size"})}\nbc250_var_fs=btrfs\n')
    result = subprocess.run(['bash', '-c', prefix + fragment], capture_output=True, text=True,
                            env={'PATH': f'{bindir}:/usr/bin:/bin'})
    assert result.returncode == expected, result.stdout + result.stderr
    assert swap.read_bytes() == b'original contents'
    if case == 'legacy':
        assert 'Recognized an earlier BC250 swap unit' in result.stdout


def test_preserve_policy_does_not_change_zswap_when_only_ttm_is_requested():
    command = build_bazzite_memory_tuning_command("preserve", 12)

    assert "zswap.enabled=1" not in command
    assert "^zswap\\.enabled=" not in command
    assert "bc250_ttm_bytes=$((12 * 1024 * 1024 * 1024))" in command


def test_restore_uses_only_the_exact_ttm_state_owned_by_bc250():
    command = build_bazzite_memory_tuning_command("current", -1)

    assert 'if sudo test -f "$bc250_ttm_state"; then' in command
    assert "for bc250_arg in \"${bc250_original_ttm[@]}\"" in command
    assert "pre-existing TTM arguments were preserved" in command
    assert "ttm.pages_limit=$bc250_ttm_pages" not in command


def test_current_policy_restores_saved_zswap_and_preserves_foreign_state():
    command = build_bazzite_memory_tuning_command("current", 0)

    assert 'if sudo test -f "$bc250_zswap_state"; then' in command
    assert "${bc250_original_zswap[@]}" in command
    assert "pre-existing arguments were preserved" in command
    assert "foreign zram marker was preserved" in command
    assert "unsafe /var/swap directory" in command
    assert "unsafe swapfile; managed data was preserved" in command
    assert subprocess.run(["bash", "-n", "-c", command]).returncode == 0


@pytest.mark.parametrize("policy, ttm", [("zram", 8), ("zswap-16", 9), ("zswap-64", 8), ("preserve", -2)])
def test_memory_transaction_rejects_unreviewed_choices(policy, ttm):
    with pytest.raises(ValueError):
        build_bazzite_memory_tuning_command(policy, ttm)


def test_restore_captures_and_returns_the_whole_zswap_argument_family():
    """A restore must put back tuning arguments the image had, not only enabled=."""
    from bc250cc.infrastructure.distros.bazzite.bazzite_memory_tuning import (
        ZSWAP_KARG_VALID,
    )

    command = build_bazzite_memory_tuning_command("current", 0)
    assert "zswap\\.(enabled|compressor|max_pool_percent|shrinker_enabled|accept_threshold_percent)=" in command
    script = (
        'for a in zswap.compressor=zstd "zswap.compressor=lz4;reboot" '
        'zswap.shrinker_enabled={0,1,Y,N,y,n} zswap.accept_threshold_percent=90 '
        'zswap.shrinker_enabled=2 zswap.accept_threshold_percent=-1; do '
        f'if [[ "$a" =~ {ZSWAP_KARG_VALID} ]]; then echo "ok $a"; else echo "no $a"; fi; done'
    )
    result = subprocess.run(["bash", "-c", script], capture_output=True, text=True)
    assert result.stdout.splitlines() == [
        "ok zswap.compressor=zstd", "no zswap.compressor=lz4;reboot",
        *(f"ok zswap.shrinker_enabled={value}" for value in "01YNyn"),
        "ok zswap.accept_threshold_percent=90",
        "no zswap.shrinker_enabled=2", "no zswap.accept_threshold_percent=-1",
    ]


def test_kernel_default_ttm_is_selectable_on_bazzite_after_a_generic_refresh(qtbot):
    """GitHub issue #14: the option stayed greyed out until a restart.

    A refresh that ran before the inventory had recognised Bazzite went
    through the generic adapter, which greys "Kernel default" out until it has
    a TTM change of its own to undo. The Bazzite refresh after it reused the
    same item list and never enabled the entry again.
    """
    from apps.desktop.components.system_setup_controls import (
        update_memory_controls,
    )
    from apps.desktop.pages.dashboard import DashboardPage

    page = DashboardPage(object())
    qtbot.addWidget(page)
    owner = next(
        widget for widget in (page, *page.findChildren(object))
        if hasattr(widget, "ttm_limit_combo") and hasattr(widget, "memory_policy_combo")
    )
    generic = {"os_family": "arch", "system_setup": {"helper_available": True, "memory": {
        "supported": True, "policies": ["preserve"], "ttm_available": True,
        "ttm_restore_available": False,
    }}}
    update_memory_controls(owner, generic)
    assert not owner.ttm_limit_combo.model().item(1).isEnabled()

    update_memory_controls(owner, {"os_family": "bazzite", "memory_runtime": {"physical_ram_bytes": 16 * 1024 ** 3}})

    assert owner.ttm_limit_combo.itemData(1) == -1
    assert owner.ttm_limit_combo.model().item(1).isEnabled()


# ------------------------------------------ the GPU memory limit, everywhere


def _owner(qtbot):
    from apps.desktop.pages.dashboard import DashboardPage

    page = DashboardPage(object())
    qtbot.addWidget(page)
    return next(
        widget for widget in (page, *page.findChildren(object))
        if hasattr(widget, "ttm_limit_combo") and hasattr(widget, "memory_policy_combo")
    )


TTM = {
    "supported": True, "backend": "limine", "reason": "", "page_size": 4096,
    "presets_gib": [8, 10], "configured_pages": 2_097_152, "managed": True,
    "managed_pages": 2_097_152, "external": False, "gtt_override": None,
    "legacy_pages": None, "reboot_required": True,
}


def test_the_card_shows_what_the_next_boot_uses_from_the_state_game_mode_shares(qtbot):
    from apps.desktop.components.system_setup_controls import (
        update_memory_controls,
    )

    owner = _owner(qtbot)
    tools = {"os_family": "arch", "system_setup": {"helper_available": True, "ttm": TTM, "memory": {
        "supported": True, "policies": ["preserve"], "ttm_available": True,
        "ttm_restore_available": False,
    }}}
    update_memory_controls(owner, tools)
    assert "8 GiB" in owner.memory_ttm_state.text() and "Reboot required" in owner.memory_ttm_state.text()
    # Ours, so it can be restored; 12 GiB does not fit the next boot.
    assert owner.ttm_limit_combo.model().item(1).isEnabled()
    twelve = owner.ttm_limit_combo.findData(12)
    assert not owner.ttm_limit_combo.model().item(twelve).isEnabled()
    owner.ttm_limit_combo.setCurrentIndex(twelve)
    update_memory_controls(owner, tools)
    assert not owner.memory_ttm_apply_button.isEnabled()


def test_a_system_that_cannot_keep_the_limit_says_why(qtbot):
    from apps.desktop.components.system_setup_controls import (
        update_memory_controls,
    )

    owner = _owner(qtbot)
    reason = "No Limine, GRUB or grubby boot configuration was found"
    update_memory_controls(owner, {"os_family": "arch", "system_setup": {"helper_available": True, "ttm": {
        **TTM, "supported": False, "reason": reason, "managed": False,
    }, "memory": {"supported": True, "policies": ["preserve"], "ttm_available": True}}})
    assert not owner.ttm_limit_combo.isEnabled()
    assert reason in owner.memory_ttm_state.text()
    assert reason in owner.memory_ttm_apply_button.toolTip()


def test_the_limit_alone_runs_the_shared_helper_on_every_family_including_bazzite(monkeypatch):
    from bc250cc.infrastructure import dependencias_repository as repository

    opened = []

    class Repository(repository.DependenciasRepository):
        def __init__(self, family):
            self.family = family

        def _os_repository(self):
            return type("Os", (), {"family": self.family})()

        def _abrir_terminal(self, command, title="BC250 Control Center"):
            opened.append((command, title))

    for family in ("bazzite", "arch", "fedora"):
        Repository(family).preparar_memoria("preserve", 10)
    assert all("bc250-system-setup-helper ttm-apply --ttm 10" in command for command, _ in opened)
    opened.clear()
    Repository("bazzite").preparar_memoria("current", -1)
    assert "ttm-apply --ttm -1" in opened[0][0]
    # A swap profile on Bazzite still goes through its own reviewed workflow.
    opened.clear()
    Repository("bazzite").preparar_memoria("zswap-16", 0)
    assert "rpm-ostree" in opened[0][0] and "ttm-apply" not in opened[0][0]


def test_steamos_memory_and_ttm_changes_use_the_short_writable_root_window(monkeypatch):
    from bc250cc.infrastructure import dependencias_repository as repository

    opened = []

    class Repository(repository.DependenciasRepository):
        def _os_repository(self):
            return type("Os", (), {"family": "steamos"})()

        def _abrir_terminal(self, command, title="BC250 Control Center"):
            opened.append((command, title))

    instance = Repository()
    instance.preparar_memoria("zswap-16", 0)
    instance.preparar_memoria("preserve", 10)

    assert all("with-steamos-writable-root.sh" in command for command, _ in opened)
    assert "memory-apply --policy zswap-16" in opened[0][0]
    assert "ttm-apply --ttm 10" in opened[1][0]


def test_the_desktop_never_asks_the_helper_for_a_limit_of_zero():
    from bc250cc.infrastructure.ipc.system_setup import command

    with pytest.raises(ValueError):
        command("ttm-apply", ttm_gib=0)
    assert command("ttm-apply", ttm_gib=12).endswith("ttm-apply --ttm 12\n")


def test_the_bazzite_swapfile_is_labeled_for_systemd_logind():
    """restorecon leaves it var_t; logind reads swap only as swapfile_t."""
    command = build_bazzite_memory_tuning_command("zswap-16", 0)

    relabel = command.index("restorecon -RF /etc/systemd/system")
    assert relabel < command.index("chcon -t swapfile_t /var/swap/bc250-zswap.swap")


@pytest.mark.parametrize('case', ['ready', 'active', 'foreign', 'linked', 'writable'])
def test_deferred_restore_preserves_active_swap_and_finishes_after_boot(tmp_path, monkeypatch, case):
    import json
    import os
    from pathlib import Path

    from bc250cc.infrastructure.distros.bazzite.bazzite_memory_tuning import (
        deferred_restore_unit,
    )

    unit = deferred_restore_unit()
    argument = next(line for line in unit.splitlines() if line.startswith('ExecStart=')).split(' -c ', 1)[1]
    code = json.loads(argument)
    swap = tmp_path / 'var/swap/bc250-zswap.swap'
    swap.parent.mkdir(parents=True)
    swap.write_bytes(b'owned swapfile')
    swap.chmod(0o600)
    system = tmp_path / 'etc/systemd/system'
    system.mkdir(parents=True)
    swap_unit = system / 'var-swap-bc250\\x2dzswap.swap.swap'
    swap_unit.write_text('# Managed by BC250 Control Center\n')
    service = system / 'bc250-memory-restore.service'
    service.write_text(unit)
    if case == 'foreign':
        service.write_text('# Another tool owns this file\n')
    elif case == 'writable':
        service.chmod(0o666)
    elif case == 'linked':
        outside = tmp_path / 'keep'
        outside.write_text('not a swapfile')
        swap.unlink()
        swap.symlink_to(outside)
    proc = tmp_path / 'proc/swaps'
    proc.parent.mkdir()
    proc.write_text('Filename Type Size Used Priority\n' + (f'{swap} file 100 10 -2\n' if case == 'active' else ''))
    code = code.replace('/var/swap/', str(tmp_path / 'var/swap') + '/')
    code = code.replace('/etc/systemd/system/', str(system) + '/')
    code = code.replace('/proc/swaps', str(proc))
    original_stat = Path.stat

    def owned_stat(path, *args, **kwargs):
        result = original_stat(path, *args, **kwargs)
        values = list(result)
        values[4] = 0
        return os.stat_result(values)

    monkeypatch.setattr(Path, 'stat', owned_stat)
    monkeypatch.setattr(Path, 'lstat', lambda p: owned_stat(p, follow_symlinks=False))
    calls = []
    monkeypatch.setattr(subprocess, 'run', lambda argv, **kwargs: calls.append(argv))
    if case != 'ready':
        with pytest.raises(SystemExit):
            exec(compile(code, '<isolated boot cleanup>', 'exec'), {})
        assert swap.exists() and swap_unit.exists() and service.exists()
        assert not calls
    else:
        exec(compile(code, '<isolated boot cleanup>', 'exec'), {})
        assert not swap.exists() and not swap_unit.exists() and not service.exists()
        assert calls == [['systemctl', 'disable', 'bc250-memory-restore.service'],
                         ['systemctl', 'daemon-reload']]
