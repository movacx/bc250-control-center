"""Read-only fixtures and script inspection: never invoke upstream workflows."""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from bc250cc.infrastructure.accessories import real_sleep


def write(root: Path, name: str, content: str = "") -> Path:
    path = root / name.lstrip("/")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)
    return path


@pytest.fixture
def board(tmp_path):
    write(tmp_path, "sys/class/dmi/id/board_name", "AMD BC-250\n")
    write(tmp_path, "sys/class/dmi/id/bios_version", "P3.00\n")
    write(tmp_path, "sys/devices/system/cpu/present", "0-11\n")
    write(tmp_path, "proc/swaps", "Filename\tType\tSize\tUsed\tPriority\n")
    return tmp_path


def installed(root):
    for path in (real_sleep.BOOT_UNIT, real_sleep.DROPIN):
        write(root, path)
    for path in ("bc250-sleep", "bc250-update", "system.sh", "setvar.py", "src/bc250_pm.ko"):
        write(root, f"{real_sleep.DIRECTORY}/{path}")
    write(root, f"{real_sleep.DIRECTORY}/VERSION", "1.2.3\n")
    write(root, f"{real_sleep.DIRECTORY}/mode", "s3\n")


@pytest.mark.parametrize("family", ["steamos", " SteamOS "])
def test_supported_board_without_installation(board, family):
    assert real_sleep.inventory(family, root=board) == {
        "state": "not-installed", "reason": "", "version": "1.2.3", "mode": "",
        "s3_supported": True, "spare_cores_blocked": False, "conflicts": (), "needs_swap": True, "power_off": "default",
        "hibernate_ready": True, "installable": True,
    }


def test_a_broken_older_install_elsewhere_offers_only_remove(board):
    from frontends.tui.pages import compat

    installed(board)
    (board / real_sleep.DIRECTORY.lstrip("/") / "system.sh").unlink()
    info = real_sleep.inventory("bazzite", root=board)
    assert info["state"] == "broken" and info["installable"] is False
    seen = {}
    monkeypatch_component = lambda *args, **kwargs: seen.setdefault("actions", args[4])  # noqa: E731
    original, compat.component = compat.component, monkeypatch_component
    try:
        compat.real_sleep(object(), info)
    finally:
        compat.component = original
    labels = [action.label for action in seen["actions"]]
    assert labels == ["Remove"]


@pytest.mark.parametrize("family", ["bazzite", "cachyos", "arch", "fedora", "ubuntu", "debian"])
def test_other_systems_see_it_disabled_until_tested(board, family):
    """Its author has tried it on SteamOS only: elsewhere the row stays, Install does not."""
    info = real_sleep.inventory(family, root=board)
    assert info["state"] == "not-installed" and info["reason"] == real_sleep.REASON_STEAMOS
    with pytest.raises(RuntimeError):
        real_sleep.install_command(family)


def test_unsupported_family_and_board(board):
    write(board, "sys/class/dmi/id/board_name", "Another board")
    info = real_sleep.inventory("steamos", root=board)
    assert info["state"] == "unsupported" and info["reason"]


def test_missing_files_are_safe(tmp_path):
    info = real_sleep.inventory("steamos", root=tmp_path)
    assert info["state"] == "unsupported"
    assert not info["s3_supported"] and info["needs_swap"]


@pytest.mark.parametrize("mode", ["s3", "hibernate"])
def test_complete_installation(board, mode):
    installed(board)
    write(board, f"{real_sleep.DIRECTORY}/mode", mode)
    info = real_sleep.inventory("bazzite", root=board)
    assert info["state"] == "installed" and info["mode"] == mode


@pytest.mark.parametrize("path,content", [
    ("VERSION", "0.1"), ("mode", "fast"), ("src/bc250_pm.ko", None), ("system.sh", None),
])
def test_incomplete_installation_is_broken(board, path, content):
    installed(board)
    target = board / real_sleep.DIRECTORY.lstrip("/") / path
    if content is None:
        target.unlink()
    else:
        target.write_text(content)
    info = real_sleep.inventory("cachyos", root=board)
    assert info["state"] == "broken" and info["reason"]


def test_partial_units_and_uninstall_leftovers(board):
    installed(board)
    (board / real_sleep.BOOT_UNIT.lstrip("/")).unlink()
    assert real_sleep.inventory("steamos", root=board)["state"] == "broken"
    (board / real_sleep.DROPIN.lstrip("/")).unlink()
    # Upstream deliberately retains /etc/bc250-sleep after uninstalling.
    assert real_sleep.inventory("steamos", root=board)["state"] == "not-installed"


@pytest.mark.parametrize("mask,blocked", [(None, True), (0x77, False), (0xFF, True), (0, True)])
def test_sixteen_threads_require_known_mask(board, mask, blocked):
    write(board, "sys/devices/system/cpu/present", "0-15")
    info = real_sleep.inventory("steamos", root=board, core_mask=mask)
    assert info["state"] == "not-installed"
    assert info["spare_cores_blocked"] is blocked
    assert bool(info["reason"]) is blocked
    if blocked:
        assert info["reason"] == real_sleep.REASON_CORES


def test_count_injection_and_sparse_present_cpus(board):
    assert real_sleep.inventory("steamos", root=board, logical_cpus=13)["spare_cores_blocked"]
    write(board, "sys/devices/system/cpu/present", "0-5,8-13")
    assert not real_sleep.inventory("steamos", root=board)["spare_cores_blocked"]
    (board / "sys/devices/system/cpu/present").unlink()
    write(board, "proc/cpuinfo", "processor : 0\n" * 16)
    assert real_sleep.inventory("steamos", root=board)["spare_cores_blocked"]


@pytest.mark.parametrize("home", ["home/deck", "var/home/player", "srv/player", "root"])
def test_lethe_conflict_in_any_home(board, home):
    write(board, "etc/passwd", f"player:x:1001:1001::/{home}:/bin/bash\n")
    write(board, f"{home}/homebrew/plugins/bc250-sleep/plugin.json",
          '{"name":"BC-250 Sleep","author":"lethe-bc250 contributors"}')
    info = real_sleep.inventory("cachyos", root=board)
    assert info["conflicts"] == ("lethe",)
    assert info["state"] == "not-installed" and info["reason"]


@pytest.mark.parametrize("metadata", ["{", "[]", '{"name":"BC-250 Sleep","author":"someone else"}'])
def test_unrelated_or_invalid_plugin_is_not_lethe(board, metadata):
    write(board, "home/deck/homebrew/plugins/bc250-sleep/plugin.json", metadata)
    assert real_sleep.inventory("steamos", root=board)["conflicts"] == ()


@pytest.mark.parametrize("path", ["boot/bc250-acpi.cpio", "etc/default/grub.d/92-bc250-acpi.cfg"])
def test_acpi_conflicts_only_on_steamos(board, path):
    write(board, path)
    assert real_sleep.inventory("steamos", root=board)["conflicts"] == ("acpi",)
    assert real_sleep.inventory("bazzite", root=board)["conflicts"] == ()


@pytest.mark.parametrize("swap,needed", [
    ("", True), ("/dev/zram0 partition 100 0 100", True),
    ("/swapfile file 100 0 -2", False),
    ("/dev/zram0 partition 100 0 100\n/dev/nvme0n1p3 partition 100 0 -2", False),
])
def test_only_persistent_swap_counts(board, swap, needed):
    write(board, "proc/swaps", "Filename Type Size Used Priority\n" + swap)
    assert real_sleep.inventory("steamos", root=board)["needs_swap"] is needed


def test_bios_support_is_exact(board):
    write(board, "sys/class/dmi/id/bios_version", "P2.00")
    assert not real_sleep.inventory("steamos", root=board)["s3_supported"]


def test_pinned_checkout_precedes_privileged_actions():
    for builder in (real_sleep.install_command, real_sleep.remove_command):
        script = builder("steamos")
        assert real_sleep.UPSTREAM in script
        assert f"checkout --detach {real_sleep.REVIEWED_REVISION}" in script
        verification = f'$(git rev-parse HEAD)" = {real_sleep.REVIEWED_REVISION}'
        assert verification in script
        assert script.index(verification) < script.index("sudo ")
        assert 'chmod 700 "$bc250_stage"' in script
        assert '${HOME}/.bc250-real-sleep.XXXXXX' in script
        assert "ERROR:" in script and "trap " in script


def test_bios_record_and_restore_order_and_validation():
    install = real_sleep.install_command("steamos")
    remove = real_sleep.remove_command("steamos")
    assert install.index("sudo python3 - record") < install.index("sudo ./install.sh")
    assert remove.index("sudo ./install.sh --uninstall") < remove.index("sudo python3 - restore")
    assert real_sleep.BACKUP in install and real_sleep.BACKUP in remove
    assert 'if backup.exists() or backup.is_symlink():' in install
    assert 'subprocess.check_output(["python3", "tools/setvar.py"]' in install
    assert "Never guess" in remove and "0x6f6=0x0f" not in remove
    assert "if read_bytes() != values:" in remove
    assert "os.O_EXCL" in install and "0o600" in install and "os.fsync" in install
    assert "flock" in install and "re.fullmatch" in remove


def test_bios_and_mask_guards_and_explicit_subcommands():
    script = real_sleep.install_command("steamos", core_mask=0x77)
    assert script.index("S3 requires BIOS P3.00") < script.index("git -c")
    assert "core_mask=119" in script and 'info["spare_cores_blocked"]' in script
    assert 'info["conflicts"]' in script
    assert "S3 requires BIOS P3.00" not in real_sleep.install_command("steamos", mode="hibernate")
    assert "S3 requires BIOS P3.00" in real_sleep.set_mode_command("s3")
    assert f"sudo {real_sleep.DIRECTORY}/bc250-sleep mode hibernate" in real_sleep.set_mode_command("hibernate")
    assert real_sleep.status_command().endswith("/bc250-sleep status")


def test_invalid_inputs_are_refused():
    for builder in (real_sleep.install_command, real_sleep.remove_command):
        with pytest.raises(RuntimeError):
            builder("fedora")
    with pytest.raises(ValueError):
        real_sleep.install_command("steamos", mode="reboot")
    with pytest.raises(ValueError):
        real_sleep.set_mode_command("sleep")


@pytest.mark.parametrize("family", sorted(real_sleep.FAMILIES))
def test_scripts_parse_without_executing_workflows(tmp_path, family):
    scripts = [real_sleep.remove_command(family), real_sleep.status_command()]
    for mode in ("s3", "hibernate"):
        scripts += [real_sleep.set_mode_command(mode)]
        if family in real_sleep.OFFERED:
            scripts += [real_sleep.install_command(family, mode=mode)]
    for index, script in enumerate(scripts):
        path = tmp_path / f"{index}.sh"
        path.write_text(script)
        subprocess.run(["bash", "-n", str(path)], check=True)
        assert "systemctl reboot" not in script
        assert "systemctl suspend" not in script
        assert "systemctl hibernate" not in script


def _run_bios(tmp_path, action, current, *, bios="P3.00", saved=None):
    """The real embedded script, with its paths and the reviewed reader replaced by fixtures."""
    (tmp_path / "tools").mkdir(exist_ok=True)
    values = tmp_path / "values"
    values.write_text("\n".join(current))
    (tmp_path / "tools/setvar.py").write_text(
        "import sys; from pathlib import Path\n"
        "v = Path('values')\n"
        "if sys.argv[1:]: v.write_text('\\n'.join(sys.argv[1:]))\n"
        "for line in v.read_text().splitlines():\n"
        "    offset, value = line.split('=')\n"
        "    print(f'setvar: {offset} = {value}  name')\n"
    )
    (tmp_path / "bios_version").write_text(bios)
    backup = tmp_path / "state/bios-before"
    if saved:
        backup.parent.mkdir()
        backup.write_text("\n".join(saved) + "\n")
        backup.chmod(0o600)
    script = (real_sleep._BIOS.replace(real_sleep.BACKUP, str(backup))
              .replace("/sys/class/dmi/id/bios_version", str(tmp_path / "bios_version"))
              .replace("os.chown(backup.parent, 0, 0)", "pass").replace("st_uid != 0", "st_uid != os.getuid()"))
    result = __import__("subprocess").run(
        [__import__("sys").executable, "-c", script, action], cwd=tmp_path, capture_output=True, text=True, check=False)
    return result, values.read_text().split(), backup


AUTO = ["0x6f6=0x0f", "0x6f7=0x00", "0x6f8=0x00"]
SET = ["0x6f6=0x01", "0x6f7=0xb2", "0x6f8=0x02"]


def test_the_recorded_bios_option_comes_back(tmp_path):
    result, values, backup = _run_bios(tmp_path, "restore", SET, saved=AUTO)
    assert result.returncode == 0 and values == AUTO and not backup.exists()


@pytest.mark.parametrize("current, bios", [
    (SET, "P5.00"),                                          # another BIOS version
    (["0x6f6=0x01", "0x6f7=0xc0", "0x6f8=0x02"], "P3.00"),   # another P3.00, or the owner's choice
])
def test_a_bios_that_changed_meanwhile_is_left_alone(tmp_path, current, bios):
    result, values, backup = _run_bios(tmp_path, "restore", current, bios=bios, saved=AUTO)
    assert result.returncode == 0 and values == current and not backup.exists()
    kept = list(backup.parent.glob("bios-before.kept-*"))
    assert len(kept) == 1 and kept[0].read_text().split() == AUTO
    assert "kept as" in result.stdout
    # A later install starts from what the BIOS holds now, never from the old record.
    if bios == "P3.00":
        other = tmp_path / "again"
        other.mkdir()
        _result, _values, fresh = _run_bios(other, "record", current)
        assert fresh.read_text().split() == current


def test_the_value_sleep_itself_wrote_is_never_recorded_as_the_owners(tmp_path):
    _result, _values, backup = _run_bios(tmp_path, "record", SET)
    assert not backup.exists()
    result, _values, backup = _run_bios(tmp_path, "record", AUTO)
    assert result.returncode == 0 and backup.read_text().split() == AUTO


def test_without_a_record_nothing_is_written(tmp_path):
    result, values, _backup = _run_bios(tmp_path, "restore", SET)
    assert result.returncode == 0 and values == SET


def test_a_record_the_owner_changed_over_is_set_aside_not_reused(tmp_path):
    mine = ["0x6f6=0x01", "0x6f7=0xc0", "0x6f8=0x02"]
    result, _values, backup = _run_bios(tmp_path, "record", mine, saved=AUTO)
    assert result.returncode == 0 and backup.read_text().split() == mine
    assert next(backup.parent.glob("bios-before.kept-*")).read_text().split() == AUTO


def test_reinstalling_over_a_working_install_keeps_the_record(tmp_path):
    result, _values, backup = _run_bios(tmp_path, "record", SET, saved=AUTO)
    assert result.returncode == 0 and backup.read_text().split() == AUTO
    assert not list(backup.parent.glob("bios-before.kept-*"))


def _unlock_service(root, arguments="", **state):
    write(root, real_sleep.UNLOCK_UNIT, f"[Service]\nExecStart=/usr/bin/python3 -I /var/lib/x apply --boot{arguments}\n")
    link = root / real_sleep.UNLOCK_LINK.lstrip("/")
    link.parent.mkdir(parents=True)
    link.symlink_to(real_sleep.UNLOCK_UNIT)
    write(root, real_sleep.UNLOCK_STATE, __import__("json").dumps({"status": "unlocked", "last_attempt_boot_id": "b", "last_run_boot_id": "now", **state}))
    write(root, "proc/sys/kernel/random/boot_id", "now\n")


@pytest.mark.parametrize("arguments, state, mask", [
    ("", {}, 0x77),
    (" --accept-mask 0xB7", {}, None),        # it writes on 0x77 too
    (" --force-mask", {}, None),
    ("", {"last_attempt_boot_id": ""}, None),  # unlocked by something else
    ("", {"status": "refused"}, None),
    ("", {"last_run_boot_id": "another boot"}, None),
])
def test_the_mask_is_taken_only_from_a_service_that_proves_it(tmp_path, arguments, state, mask):
    _unlock_service(tmp_path, arguments, **state)
    assert real_sleep.unlocked_from_mask(tmp_path) == mask


def test_the_power_off_mode_goes_through_upstreams_own_switch(board):
    assert real_sleep.inventory("steamos", root=board)["power_off"] == "default"
    write(board, real_sleep.POWEROFF_DROPIN)
    assert real_sleep.inventory("steamos", root=board)["power_off"] == "wake"
    assert "bc250-sleep shutdown default" in real_sleep.set_power_off_command("default")
    with pytest.raises(ValueError):
        real_sleep.set_power_off_command("now")


def test_a_bios_or_an_override_that_unlocks_too_proves_nothing(tmp_path):
    _unlock_service(tmp_path)
    variable = tmp_path / "sys/firmware/efi/efivars/MeiMeiDXEv3CoreVar-49cc168d"
    write(tmp_path, str(variable.relative_to(tmp_path)))
    assert real_sleep.unlocked_from_mask(tmp_path) is None
    variable.unlink()
    assert real_sleep.unlocked_from_mask(tmp_path) == 0x77
    write(tmp_path, real_sleep.UNLOCK_UNIT + ".d/override.conf")
    assert real_sleep.unlocked_from_mask(tmp_path) is None


def arch(root, *, build=True, distro="arch"):
    write(root, "etc/os-release", f'NAME="x"\nID={distro}\n')
    write(root, "proc/sys/kernel/osrelease", "7.3.5-arch1-1\n")
    write(root, "proc/version", "Linux version 7.3.5 (gcc)\n")
    write(root, "etc/mkinitcpio.conf", "HOOKS=(base udev filesystems fsck)\n")
    if build:
        write(root, "usr/lib/modules/7.3.5-arch1-1/build/Makefile")
        for program in ("gcc", "make", "objdump"):
            write(root, f"usr/bin/{program}")


def test_an_earlier_install_on_another_system_can_still_be_removed(board):
    installed(board)
    write(board, f"{real_sleep.DIRECTORY}/mode", "s3")
    assert real_sleep.inventory("bazzite", root=board)["state"] == "installed"
    assert "bc250-sleep" in real_sleep.remove_command("bazzite")


def test_the_install_preflight_keeps_the_build_check(board):
    script = real_sleep.install_command("steamos")
    assert 'info["reason"] == REASON_TOOLS' in script and "def build_ready" in script
    assert "REASON_STEAMOS=" in script and "OFFERED=" in script


@pytest.mark.parametrize("conf,extra,cmdline,ready", [
    ("HOOKS=(base udev fsck)", "", "root=x", False),
    ("HOOKS=(base systemd fsck)", "", "root=x", True),
    ("HOOKS=(base udev resume)", "", "root=x", False),
    ("HOOKS=(base udev resume)", "", "root=x resume=/dev/x", True),
    ("HOOKS=(base udev)", "HOOKS+=(resume)", "resume=/dev/x", True),
    ("#HOOKS=(systemd)\nHOOKS=(base udev)", "", "", False),
])
def test_hibernation_needs_an_initramfs_that_resumes(board, conf, extra, cmdline, ready):
    write(board, "etc/mkinitcpio.conf", conf + "\n")
    write(board, "etc/mkinitcpio.conf.d/x.conf", extra + "\n")
    write(board, "proc/cmdline", cmdline + "\n")
    assert real_sleep.resume_ready(board) is ready
    assert "resume_ready" in real_sleep.set_mode_command("hibernate")
    assert "resume_ready" not in real_sleep.set_mode_command("s3")
