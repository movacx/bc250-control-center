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
