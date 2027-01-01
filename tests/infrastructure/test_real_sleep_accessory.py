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
    write(tmp_path, "proc/sys/kernel/osrelease", "7.3.8-300.fc45.x86_64\n")
    write(tmp_path, "usr/lib/modules/7.3.8-300.fc45.x86_64/build/Makefile", "")
    write(tmp_path, "usr/bin/make", "")
    write(tmp_path, "usr/bin/gcc", "")
    return tmp_path


def installed(root: Path, mode: str = "s3") -> None:
    for path in (real_sleep.BINARY, real_sleep.BOOT_UNIT, real_sleep.DROPIN):
        write(root, path)
    write(root, f"{real_sleep.DIRECTORY}/mode", f"{mode}\n")


@pytest.mark.parametrize("family", sorted(real_sleep.FAMILIES))
def test_supported_board_without_installation(board, family):
    info = real_sleep.inventory(family, root=board)
    assert info["state"] == "not-installed"
    assert info["reason"] == ""
    assert info["version"] == real_sleep.VERSION
    assert info["installable"] is True
    assert info["s3_supported"] is True
    assert info["spare_cores_blocked"] is False


def test_installed_and_broken_detection(board):
    installed(board, mode="s3")
    assert real_sleep.inventory("fedora", root=board)["state"] == "installed"
    assert real_sleep.inventory("fedora", root=board)["mode"] == "s3"
    assert real_sleep.inventory("fedora", root=board)["hibernate_supported"] is False
    assert real_sleep.inventory("steamos", root=board)["hibernate_supported"] is True

    (board / real_sleep.DROPIN.lstrip("/")).unlink()
    info = real_sleep.inventory("fedora", root=board)
    assert info["state"] == "broken"
    assert info["installable"] is True


def test_unsupported_board_or_distro(board):
    write(board, "sys/class/dmi/id/board_name", "Other Board\n")
    assert real_sleep.inventory("fedora", root=board)["state"] == "unsupported"

    write(board, "sys/class/dmi/id/board_name", "AMD BC-250\n")
    assert real_sleep.inventory("gentoo", root=board)["state"] == "unsupported"


def test_conflicts_detection(board):
    write(board, real_sleep.LEGACY_BOOT_UNIT)
    assert "legacy-bc250-sleep" in real_sleep.inventory("fedora", root=board)["conflicts"]

    (board / real_sleep.LEGACY_BOOT_UNIT.lstrip("/")).unlink()
    write(board, "boot/bc250-acpi.cpio")
    assert "acpi" in real_sleep.inventory("steamos", root=board)["conflicts"]


def test_power_off_and_resume_ready(board):
    installed(board)
    assert real_sleep.inventory("debian", root=board)["power_off"] == "default"
    write(board, real_sleep.POWEROFF_DROPIN)
    assert real_sleep.inventory("debian", root=board)["power_off"] == "wake"

    write(board, "etc/mkinitcpio.conf", "HOOKS=(base systemd autodetect)\n")
    assert real_sleep.resume_ready(board) is True


@pytest.mark.parametrize("family", sorted(real_sleep.FAMILIES))
def test_generated_scripts_are_valid_shell(family):
    scripts = [
        real_sleep.install_command(family, mode="s3"),
        real_sleep.install_command(family, mode="hibernate"),
        real_sleep.remove_command(family),
        real_sleep.set_mode_command("s3"),
        real_sleep.set_mode_command("hibernate"),
        real_sleep.set_power_off_command("default"),
        real_sleep.set_power_off_command("wake"),
        real_sleep.status_command(),
    ]
    for script in scripts:
        proc = subprocess.run(["bash", "-n"], input=script, text=True, capture_output=True)
        assert proc.returncode == 0, proc.stderr
    assert real_sleep.UPSTREAM in scripts[0]
    assert "bc250-native-sleep" in scripts[0]


@pytest.mark.parametrize("saved_mode", ("s3", "hibernate", "pause", ""))
def test_reinstall_only_sets_a_default_when_no_mode_was_saved(tmp_path, saved_mode):
    mode_file = tmp_path / "mode"
    if saved_mode:
        mode_file.write_text(saved_mode + "\n")
    command = real_sleep.install_command("steamos")
    apply_mode = next(line for line in command.splitlines() if f"then sudo {real_sleep.BINARY} mode " in line)
    probe = apply_mode.replace(f"{real_sleep.DIRECTORY}/mode", str(mode_file))
    result = subprocess.run(["bash", "-ec", 'sudo() { printf "%s\\n" "$*"; }; ' + probe],
                            text=True, capture_output=True, check=True)
    assert result.stdout.strip() == ("" if saved_mode else f"{real_sleep.BINARY} mode s3")


@pytest.mark.parametrize("family", sorted(real_sleep.FAMILIES))
def test_alternative_is_restricted_to_the_three_supported_distributions(board, family):
    from bc250cc.infrastructure.accessories import accessory_command

    info = real_sleep.sleep_inventory(family, root=board)
    supported = family in {"steamos", "bazzite", "cachyos"}
    assert bool(info.get("superkeka_available")) == supported
    if not supported:
        with pytest.raises(RuntimeError):
            accessory_command("real_sleep", "superkeka-install", family=family, tool_dir=board)
        return
    for action in ("install", "remove", "status", "mode-s3", "mode-hibernate", "poweroff-default", "poweroff-wake"):
        command = accessory_command("real_sleep", "superkeka-" + action, family=family, tool_dir=board)
        subprocess.run(["bash", "-n"], input=command, text=True, check=True)
        if action in {"install", "remove"}:
            assert real_sleep.SUPERKEKA_REVISION in command
            assert ("sudo ./install.sh --uninstall" in command) == (action == "remove")
        else:
            assert real_sleep.LEGACY_BIN in command


def test_atomic_fedora_is_not_bazzite(board):
    from bc250cc.infrastructure.accessories import accessory_command

    info = real_sleep.sleep_inventory("bazzite", distro_id="fedora", root=board)
    assert not info.get("superkeka_available")
    with pytest.raises(RuntimeError):
        accessory_command("real_sleep", "superkeka-install", family="bazzite", distro_id="fedora", tool_dir=board)


def test_superkeka_lifecycle_and_conflicts(board):
    def current():
        return real_sleep.sleep_inventory("steamos", root=board)

    write(board, real_sleep.LEGACY_BIN)
    write(board, "etc/bc250-sleep/mode", "hibernate")
    assert current()["superkeka_available"]
    assert not current()["conflicts"]
    units = [real_sleep.LEGACY_BOOT_UNIT, real_sleep.SUPERKEKA_UPDATE, real_sleep.SUPERKEKA_DROPIN]
    write(board, units[0])
    assert current()["state"] == "broken"
    for path in units[1:]:
        write(board, path)
    assert current()["provider"] == "superkeka"
    assert current()["state"] == "installed"
    assert current()["mode"] == "hibernate"
    assert not current()["hibernate_ready"]
    write(board, "run/bc250-sleep/hib")
    assert current()["hibernate_ready"]
    assert real_sleep.inventory("steamos", root=board)["conflicts"]
    for path in units:
        (board / path.lstrip("/")).unlink()
    assert current()["superkeka_available"]
    installed(board)
    assert not current()["superkeka_available"]
    write(board, real_sleep.SUPERKEKA_DROPIN)
    assert not current()["installable"]


def test_alternative_preflight_blocks_native_before_privileged_work(board):
    installed(board)
    command = real_sleep.superkeka_command("steamos", "install")
    probe = command.split("<<'BC250_PREFLIGHT'\n", 1)[1].split("\nBC250_PREFLIGHT", 1)[0]
    probe = probe.replace('Path("/")', f'Path({str(board)!r})')
    result = subprocess.run(["python3", "-c", probe], capture_output=True, text=True)
    assert result.returncode == 1
    assert "Resolve sleep conflicts" in result.stderr


def test_lethe_and_residual_systemd_masks_block_both_installers(board):
    plugin = write(board, "home/deck/homebrew/plugins/bc250-sleep/plugin.json",
                   '{"name":"BC-250 Sleep","author":"lethe-bc250 contributors"}')
    info = real_sleep.sleep_inventory("bazzite", root=board)
    assert info["reason"] == real_sleep.REASON_LETHE
    assert not info["installable"] and not info["superkeka_available"]
    plugin.unlink()
    mask = board / "etc/systemd/system/suspend.target"
    mask.parent.mkdir(parents=True)
    mask.symlink_to("/dev/null")
    info = real_sleep.sleep_inventory("bazzite", root=board)
    assert info["reason"] == real_sleep.REASON_MASKED
    assert not info["installable"] and not info["superkeka_available"]
    mask.unlink()
    assert real_sleep.sleep_inventory("bazzite", root=board)["superkeka_available"]


@pytest.mark.parametrize("family", sorted(real_sleep.SUPERKEKA_FAMILIES))
def test_superkeka_failure_before_units_can_retry_and_uninstall(board, family):
    import os

    write(board, "etc/os-release", f"ID={family}\n")
    units = (real_sleep.LEGACY_BOOT_UNIT, real_sleep.SUPERKEKA_UPDATE, real_sleep.SUPERKEKA_DROPIN)
    pending = board / real_sleep.SUPERKEKA_PENDING.lstrip("/")
    config = write(board, "etc/bc250-sleep/config", "keep me")
    # The simulated installer stops at the build step, after copying the executable.
    script = write(board, "installer", f"""#!/bin/bash
set -e
if [[ ${{1:-}} == --uninstall ]]; then
    rm -f -- {' '.join(str(board / path.lstrip('/')) for path in units)}
    exit 0
fi
install -D -m 755 /bin/true {board}/etc/bc250-sleep/bc250-sleep
if [[ "$FAIL_BUILD" == yes ]]; then exit 42; fi
for unit in {' '.join(str(board / path.lstrip('/')) for path in units)}; do
    install -D -m 644 /dev/null "$unit"
done
""")
    script.chmod(0o755)
    mock = write(board, "bin/git", '#!/bin/bash\nif [[ "$3" == clone ]]; then mkdir -p "${!#}"; cp "$HOME/installer" "${!#}/install.sh"; fi\n')
    mock.chmod(0o755)
    mock = write(board, "bin/sudo", '#!/bin/bash\nexec "$@"\n')
    mock.chmod(0o755)

    def run(action, fail=False):
        command = real_sleep.superkeka_command(family, action)
        command = command.replace('Path("/")', f'Path({str(board)!r})')
        # Leave the embedded inventory paths relative to its redirected root.
        parts = command.split("BC250_PREFLIGHT")
        for path in ("/sys/class/dmi/id/board_name", "/etc/os-release", real_sleep.SUPERKEKA_PENDING,
                     real_sleep.LEGACY_BIN, real_sleep.SUPERKEKA_POWER, *units):
            for index in range(0, len(parts), 2):
                parts[index] = parts[index].replace(path, str(board) + path)
        command = "BC250_PREFLIGHT".join(parts)
        env = dict(os.environ, HOME=str(board), PATH=f"{board}/bin:/usr/bin:/bin", FAIL_BUILD="yes" if fail else "no")
        return subprocess.run(["bash"], input=command, env=env, text=True, capture_output=True)

    def current():
        return real_sleep.sleep_inventory(family, root=board)

    result = run("install", fail=True)
    assert result.returncode == 42, result.stderr
    assert pending.is_file()
    assert current()["provider"] == "superkeka" and current()["state"] == "broken"
    assert current()["installable"]
    assert real_sleep.inventory(family, root=board)["conflicts"]
    result = run("install")
    assert result.returncode == 0, result.stderr
    assert not pending.exists() and current()["state"] == "installed"
    result = run("remove")
    assert result.returncode == 0, result.stderr
    assert config.read_text() == "keep me"
    assert (board / real_sleep.LEGACY_BIN.lstrip("/")).exists()
    assert not current()["conflicts"] and current()["installable"]
    assert current()["superkeka_available"]
    result = run("install", fail=True)
    assert result.returncode == 42, result.stderr
    result = run("remove")
    assert result.returncode == 0, result.stderr
    assert not pending.exists() and not current()["conflicts"]
    assert current()["installable"]
    native = real_sleep.install_command(family)
    probe = native.split("<<'BC250_PREFLIGHT'\n", 1)[1].split("\nBC250_PREFLIGHT", 1)[0]
    probe = probe.replace('Path("/")', f'Path({str(board)!r})')
    result = subprocess.run(["python3", "-c", probe], capture_output=True, text=True)
    assert result.returncode == 0, result.stderr


@pytest.mark.parametrize(("initial", "separate", "failure", "expected", "calls"), [
    ("rw", True, "", 0, ["install"]),
    ("ro", True, "", 0, ["rw", "install", "ro"]),
    ("ro", True, "install", 7, ["rw", "install", "ro"]),
    ("ro", True, "rw", 1, ["rw"]),
    ("ro", True, "ro", 1, ["rw", "install", "ro"]),
    ("ro", False, "", 1, []),
])
def test_bazzite_boot_mount_lifecycle(tmp_path, initial, separate, failure, expected, calls):
    # Run the privileged wrapper in a child with simulated mount and installer calls.
    simulation = f"""
import os, subprocess, sys
from types import SimpleNamespace
state = {initial!r}
os.statvfs = lambda path: SimpleNamespace(f_flag=os.ST_RDONLY if state == "ro" else 0)
subprocess.call = lambda *a, **kw: int(not {separate!r})
def mount(args, **kwargs):
    global state
    mode = args[2].split(",")[1]
    print("call:" + mode)
    if mode == {failure!r}:
        raise OSError("mount refused")
    state = mode
def install(args):
    print("call:install")
    return SimpleNamespace(wait=lambda: 7 if {failure!r} == "install" else 0)
subprocess.run = mount
subprocess.Popen = install
"""
    wrapper = real_sleep._BAZZITE_BOOT_OPERATION.replace("/run/bc250-native-sleep.lock", str(tmp_path / "lock"))
    result = subprocess.run(["python3", "-I", "-c", simulation + wrapper, "install"], capture_output=True, text=True)
    assert result.returncode == expected, result.stderr
    assert [line[5:] for line in result.stdout.splitlines() if line.startswith("call:")] == calls
    for family in real_sleep.FAMILIES:
        for command in (real_sleep.install_command(family), real_sleep.remove_command(family)):
            assert ("remount," in command) == (family == "bazzite")
