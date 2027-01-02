
import pytest
from bc250cc.application.firmware import secure_boot
from bc250cc.infrastructure.firmware.board import BoardFirmware
from bc250cc.infrastructure.firmware.store import FirmwareStore, sha256_of


def test_mastag_cannot_reuse_ciphay_kit(tmp_path):
    for relative, size, _ in secure_boot.FILES:
        target = tmp_path / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(bytes(size))
    (tmp_path / secure_boot.MASTAG_FILES[0][0]).write_bytes(b"wrong image")
    with pytest.raises(ValueError):
        secure_boot.verify_kit(tmp_path, secure_boot.MASTAG)
    with pytest.raises(ValueError, match="Unknown Linux firmware"):
        secure_boot.sources("unknown")


def test_mastag_preflight_blocks_active_iommu():
    status = secure_boot.BootStatus("2", False, "identity", "amdgpu", False)
    assert "IOMMU" in secure_boot.mastag_preflight(status, check_service=False)


def test_private_kit_preserves_backups_and_rejects_corruption(tmp_path, monkeypatch):
    source = tmp_path / "source"
    source.write_bytes(b"sample")
    files = [("bios/test.rom", 6, sha256_of(source)), ("tools/flash.sh", 6, sha256_of(source))]
    monkeypatch.setattr(secure_boot, "FILES", files)
    monkeypatch.setattr(FirmwareStore, "ensure", lambda self, item: source)
    kit = secure_boot.prepare(tmp_path, FirmwareStore())
    backup = kit / "bios-backup.rom"
    backup.write_bytes(b"backup")
    assert kit.stat().st_mode & 0o077 == 0
    assert (kit / "tools/flash.sh").stat().st_mode & 0o700 == 0o700
    assert (kit / "bios/SHA256SUMS").read_text() == f"{sha256_of(source)}  test.rom\n"
    source.write_bytes(b"broken")
    with pytest.raises(ValueError, match="SHA-256"):
        secure_boot.prepare(tmp_path, FirmwareStore())
    assert list(tmp_path.glob("BC250-fTPM-*")) == [kit]
    assert backup.read_bytes() == b"backup"


@pytest.mark.parametrize(("board", "version", "allowed"), [
    ("AMD BC-250", "P3.00", True),
    ("AMD BC-250", "P5.00", False),
    ("Other", "P3.00", False),
])
def test_only_compatible_boards_get_read_only_command(monkeypatch, board, version, allowed):
    monkeypatch.setattr(secure_boot.os, "geteuid", lambda: 1000)
    monkeypatch.setattr(secure_boot.shutil, "which", lambda name: name)
    status = secure_boot.BootStatus("absent", False, "no-group", "amdgpu", False)
    assert secure_boot.can_check(BoardFirmware(board=board, version=version), status) is allowed


@pytest.mark.parametrize(("family", "command"), [
    ("cachyos", "sudo pacman -S --needed flashrom python procps-ng coreutils"),
    ("ubuntu", "sudo apt-get install flashrom python3 procps coreutils"),
    ("fedora", "sudo dnf install flashrom python3 procps-ng coreutils"),
    ("bazzite", "sudo rpm-ostree install --idempotent flashrom python3 procps-ng coreutils"),
    ("steamos", None),
])
def test_package_plan_only_targets_missing_tools(monkeypatch, family, command):
    from types import SimpleNamespace

    monkeypatch.setattr(secure_boot, "detect_os_info", lambda **kwargs: SimpleNamespace(family=family))
    monkeypatch.setattr(secure_boot, "regular_user", lambda: True)
    monkeypatch.setattr(secure_boot.shutil, "which", lambda name: name)
    plan = secure_boot.package_plan(("flashrom", "python3", "pgrep", "sha256sum", "date"))
    assert (plan.command if plan else None) == command
    assert secure_boot.package_plan(("sudo",)) is None


def test_firmware_tools_follow_the_frontend_authorization_method(monkeypatch):
    from bc250cc.infrastructure.security.polkit_session import (
        TERMINAL_AUTH_ENV,
        WEB_SUDO_AUTH_ENV,
    )

    monkeypatch.delenv(TERMINAL_AUTH_ENV, raising=False)
    monkeypatch.delenv(WEB_SUDO_AUTH_ENV, raising=False)
    monkeypatch.setattr(secure_boot.shutil, "which", lambda name: None if name == "pkexec" else name)
    assert secure_boot.missing_tools() == ("pkexec",)
    monkeypatch.setenv(TERMINAL_AUTH_ENV, "1")
    assert secure_boot.missing_tools() == ()
    monkeypatch.setenv(WEB_SUDO_AUTH_ENV, "1")
    assert secure_boot.missing_tools() == ()


def test_boot_status_reads_efi_value_and_gpu_group(tmp_path):
    def put(name, value):
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(value)

    put("class/tpm/tpm0/tpm_version_major", b"2\n")
    put("kernel/security/lockdown", b"none [integrity] confidentiality")
    put("firmware/efi/efivars/SecureBoot-8be4df61-93ca-11d2-aa0d-00e098032b8c", b"\x07\0\0\0\x01")
    put("kernel/iommu_groups/4/type", b"identity\n")
    gpu = tmp_path / "bus/pci/devices/0000:01:00.0"
    put("bus/pci/devices/0000:01:00.0/vendor", b"0x1002")
    put("bus/pci/devices/0000:01:00.0/device", b"0x13fe")
    (gpu / "iommu_group").symlink_to(tmp_path / "kernel/iommu_groups/4")
    (gpu / "driver").symlink_to("/sys/bus/pci/drivers/amdgpu")
    assert secure_boot.boot_status(tmp_path) == secure_boot.BootStatus("2", True, "identity", "amdgpu", True)
    assert secure_boot.boot_status(tmp_path / "absent").secure_boot is None


@pytest.mark.parametrize("different", [False, True])
def test_reader_requires_two_identical_reads(tmp_path, different):
    import subprocess
    import sys

    dmi = tmp_path / "dmi"
    dmi.mkdir()
    (dmi / "board_name").write_text("AMD BC-250")
    (dmi / "bios_version").write_text("P3.00")
    probe = tmp_path / "probe"
    probe.write_text("#!/bin/sh\nexit 1\n")
    probe.chmod(0o700)
    reader = tmp_path / "reader"
    reader.write_text(
        '#!/bin/bash\n'
        'if [[ $# == 2 ]]; then echo \'Found Winbond flash chip "W25Q128.V" (16384 kB, SPI)\'; exit 0; fi\n'
        '[[ "$5" == -r && "$4" == W25Q128.V ]] || exit 8\n'
        'truncate -s 16777216 "$6"\n'
        + ('if [[ "$6" == */second ]]; then echo x | dd of="$6" conv=notrunc status=none; fi\n' if different else "")
    )
    reader.chmod(0o700)
    (tmp_path / "lockdown").write_text("[none] integrity confidentiality")
    (tmp_path / "secure").write_bytes(bytes(5))
    script = ("RESTORE = False\n" + secure_boot._READER.replace("/sys/class/dmi/id", str(dmi))
              .replace("/sys/firmware/efi/efivars/SecureBoot-8be4df61-93ca-11d2-aa0d-00e098032b8c", str(tmp_path / "secure"))
              .replace("/sys/kernel/security/lockdown", str(tmp_path / "lockdown"))
              .replace("/usr/bin/pgrep", str(probe)).replace("/usr/bin/flashrom", str(reader))
              .replace("/run", str(tmp_path)))
    result = subprocess.run([sys.executable, "-I", "-c", script], capture_output=True, check=False)
    if different:
        assert result.returncode != 0 and not result.stdout
    else:
        assert result.returncode == 0 and len(result.stdout) == 16777216 + len(b"W25Q128.V\n")


def test_writer_checks_backup_before_first_write(tmp_path):
    import subprocess
    import sys

    dmi = tmp_path / "dmi"
    dmi.mkdir()
    (dmi / "board_name").write_text("AMD BC-250")
    (dmi / "bios_version").write_text("P3.00")
    fake = tmp_path / "flashrom"
    fake.write_text(
        '#!/bin/bash\n'
        'if [[ $# == 2 ]]; then echo \'Found Winbond flash chip "W25Q128.V" (16384 kB, SPI)\'; exit 0; fi\n'
        'if [[ "$5" == -r ]]; then truncate -s 16777216 "$6"; exit 0; fi\n'
        f'touch "{tmp_path}/attempt"\n'
    )
    fake.chmod(0o700)
    (tmp_path / "lockdown").write_text("[none] integrity confidentiality")
    (tmp_path / "secure").write_bytes(bytes(5))
    script = (secure_boot._FLASH.replace("/sys/class/dmi/id", str(dmi))
              .replace("/sys/firmware/efi/efivars/SecureBoot-8be4df61-93ca-11d2-aa0d-00e098032b8c", str(tmp_path / "secure"))
              .replace("/sys/kernel/security/lockdown", str(tmp_path / "lockdown"))
              .replace("/usr/bin/pgrep", "/usr/bin/false").replace("/usr/bin/flashrom", str(fake))
              .replace("/run", str(tmp_path)))
    result = subprocess.run([sys.executable, "-I", "-c", script, "stale", "W25Q128.V"],
                            capture_output=True, check=False)
    assert result.returncode and b"changed since the backup" in result.stderr
    assert not (tmp_path / "attempt").exists()


def test_recovery_refuses_modified_backup_before_authorization(tmp_path, monkeypatch):
    backup = tmp_path / "original.rom"
    backup.write_bytes(bytes(16777216))
    checked = secure_boot.ChipResult("W25Q128.V", backup, True, "", sha256_of(backup))
    with backup.open("r+b") as data:
        data.write(b"changed")
    monkeypatch.setattr(secure_boot, "verify_kit", lambda kit, revision: None)
    monkeypatch.setattr(secure_boot, "can_restore", lambda *args: True)
    monkeypatch.setattr(secure_boot, "read_chip", lambda **kwargs: pytest.fail("Unexpected chip access"))
    with pytest.raises(ValueError, match="backup has changed"):
        secure_boot.restore_firmware(checked, lambda step: None)


def test_recovery_snapshots_do_not_replace_previous_backups(tmp_path):
    data = bytes(16777216)
    original, digest = secure_boot.save_backup(tmp_path, data, "bios-backup")
    first, _ = secure_boot.save_backup(tmp_path, data, "bios-before-restore")
    second, _ = secure_boot.save_backup(tmp_path, data, "bios-before-restore")
    assert len({original, first, second}) == 3
    assert sha256_of(original) == digest
    assert all(path.stat().st_mode & 0o077 == 0 for path in (original, first, second))


@pytest.mark.parametrize("case", ["interrupted", "success", "cancelled"])
def test_writer_journals_before_launch_and_recovers_only_incomplete_operations(tmp_path, monkeypatch, case):
    import sys

    monkeypatch.setenv("XDG_STATE_HOME", str(tmp_path))
    monkeypatch.setattr(secure_boot, "read_board_firmware", lambda: BoardFirmware(board="AMD BC-250", version="P3.00"))
    monkeypatch.setattr(secure_boot, "can_check", lambda *args: True)
    monkeypatch.setattr(secure_boot, "verify_kit", lambda kit, revision: None)
    monkeypatch.setattr(secure_boot, "compare_kit", lambda kit, backup, revision: (True, ""))
    image = tmp_path / secure_boot.FILES[0][0]
    image.parent.mkdir()
    image.write_bytes(b"image")
    backup, digest = secure_boot.save_backup(tmp_path, bytes(16777216), "bios-backup")
    checked = secure_boot.ChipResult("W25Q128.V", backup, True, digest=digest)
    marker = secure_boot.recovery_path()
    steps = [*secure_boot.FLASH_STEPS[1:], "complete"]
    calls = []

    def fake_writer(*args):
        calls.append(args)
        output = ["compare", "write-trustlet", "log:Writing region"] if case == "interrupted" else steps
        if case == "cancelled":
            output = []
        code = {"interrupted": 1, "success": 0, "cancelled": 126}[case]
        return [sys.executable, "-c", (
            f"import sys,os; assert os.path.isfile({str(marker)!r}); "
            f"print(*{output!r}, sep='\\n'); sys.exit({code})"
        )]

    monkeypatch.setattr(secure_boot, "pkexec_argv", fake_writer)
    progress = []
    result = secure_boot.install_firmware(checked, progress.append)
    assert result.success == (case == "success")
    assert marker.exists() == (case == "interrupted")
    if case == "interrupted":
        assert secure_boot.pending_recovery() == checked
        assert "Writing region" in secure_boot.recovery_log()
        assert "log:Writing region" in progress
        assert result.writing_started
        with pytest.raises(RuntimeError, match="pending"):
            secure_boot.install_firmware(checked, progress.append)
        with backup.open("r+b") as stream:
            stream.write(b"bad")
        with pytest.raises(ValueError, match="backup has changed"):
            secure_boot.pending_recovery()
    else:
        assert secure_boot.pending_recovery() is None
    assert len(calls) == 1


def test_uncertain_exit_keeps_recovery_state(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_STATE_HOME", str(tmp_path))
    monkeypatch.setattr(secure_boot, "can_check", lambda *args: True)
    monkeypatch.setattr(secure_boot, "_verify_backup", lambda checked: None)
    image = tmp_path / secure_boot.FILES[0][0]
    image.parent.mkdir()
    image.write_bytes(b"image")
    checked = secure_boot.ChipResult("W25Q128.V", tmp_path / "backup.rom", True, digest="a" * 64)
    monkeypatch.setattr(secure_boot, "pkexec_argv", lambda *args: ["/bin/false"])
    monkeypatch.setattr(secure_boot.subprocess, "Popen", lambda *args, **kwargs: (_ for _ in ()).throw(OSError("lost")))
    with pytest.raises(OSError, match="lost"):
        secure_boot.install_firmware(checked, lambda step: None)
    assert secure_boot.recovery_path().is_file()


def test_iommu_fix_status_and_remove_guard(tmp_path, monkeypatch):
    status_off = secure_boot.BootStatus("2", False, "no-group", "amdgpu", False)
    status_on = secure_boot.BootStatus("2", False, "identity", "amdgpu", False)
    assert secure_boot.iommu_fix_status(tmp_path, status_off).state == "not-installed"
    for rel in ("usr/local/bin/bc250-iommu-gpu-passthrough",
                "etc/systemd/system/bc250-iommu-gpu-passthrough.service",
                "etc/modprobe.d/bc250-iommu-gpu-passthrough.conf"):
        p = tmp_path / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("ok")
    assert secure_boot.iommu_fix_status(tmp_path, status_off).state == "installed"
    assert secure_boot.iommu_fix_status(tmp_path, status_on).state == "active"
    assert secure_boot.iommu_fix_status(tmp_path, status_off).can_remove
    unknown = secure_boot.BootStatus("2", False, "unknown", "", False)
    uncertain = secure_boot.iommu_fix_status(tmp_path, unknown)
    assert not uncertain.can_remove

    monkeypatch.setattr(secure_boot, "read_board_firmware", lambda: BoardFirmware(board="AMD BC-250", version="P3.00"))
    monkeypatch.setattr(secure_boot, "regular_user", lambda: True)
    monkeypatch.setattr(secure_boot, "iommu_fix_status", lambda: uncertain)
    with pytest.raises(RuntimeError, match="verify the GPU"):
        secure_boot.run_iommu_action("remove", FirmwareStore(tmp_path / "cache"))
    monkeypatch.setattr(secure_boot, "iommu_fix_status", lambda: secure_boot.IommuFixStatus("active", False, True))
    with pytest.raises(RuntimeError, match="Disable IOMMU in the BIOS"):
        secure_boot.run_iommu_action("remove", FirmwareStore(tmp_path / "cache"))


@pytest.mark.parametrize("marker", ["etc/fedora-release", "run/ostree-booted"])
def test_iommu_requires_running_service_and_gpu_identity(tmp_path, monkeypatch, marker):
    from types import SimpleNamespace

    for name in (marker, "proc/cmdline", str(secure_boot.IOMMU_UNIT).lstrip("/")):
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.touch()
    monkeypatch.setattr(secure_boot.shutil, "which", lambda name: name)
    running = False
    monkeypatch.setattr(secure_boot.subprocess, "run", lambda *args, **kw: SimpleNamespace(returncode=int(not running)))

    def state(group, driver="amdgpu"):
        boot = secure_boot.BootStatus("2", False, group, driver, False)
        return secure_boot.iommu_fix_status(tmp_path, boot).state

    assert state("no-group") == "pending-reboot"
    (tmp_path / "proc/cmdline").write_text("quiet modprobe.blacklist=amdgpu")
    assert state("no-group") == "failed"
    running = True
    assert state("no-group") == "active"
    assert state("identity") == "active"
    assert state("identity", "none") == "failed"
    assert state("no-group", "") == "failed"
    assert state("DMA") == "failed"
    assert state("unknown") == "failed"


def test_web_confirmation_is_bound_to_the_latest_checked_backup(tmp_path, monkeypatch):
    from bc250cc.application.firmware import linux_session

    from apps.web.actions import Invalid
    from apps.web.modules.firmware import linux_action

    monkeypatch.setattr(secure_boot, "recovery_path", lambda: tmp_path / "pending.json")
    monkeypatch.setattr(secure_boot, "_boot_id", lambda: "boot-one")
    calls = []
    monkeypatch.setattr(secure_boot, "install_firmware", lambda result, progress: calls.append(result)
                        or secure_boot.FlashResult(True, True, ""))
    first = secure_boot.ChipResult("SPI", tmp_path / "bios-backup-first.rom", True, digest="a" * 64)
    second = secure_boot.ChipResult("SPI", tmp_path / "bios-backup-second.rom", True, digest="a" * 64)
    linux_session._save(first)
    params = {"operation": "install", "confirmation": "FLASH", "reference": linux_session._reference(first)}
    with pytest.raises(Invalid):
        linux_action(None, {**params, "confirmation": "RESTORE"}, None)
    with pytest.raises(Invalid):
        linux_action(None, {**params, "path": "/tmp/other.rom"}, None)
    level, work = linux_action(None, params, None)
    assert level == 2
    linux_session._save(second)
    with pytest.raises(ValueError, match="changed"):
        work()
    assert calls == []
    _, current = linux_action(None, {**params, "reference": linux_session._reference(second)}, None)
    monkeypatch.setattr(secure_boot, "read_board_firmware", lambda: BoardFirmware(board="AMD BC-250", version="P3.00"))
    monkeypatch.setattr(secure_boot, "missing_tools", lambda: ())
    monkeypatch.setattr(secure_boot, "regular_user", lambda: True)
    monkeypatch.setattr(secure_boot, "boot_status", lambda: secure_boot.BootStatus("2", None, "identity", "amdgpu", False))
    with pytest.raises(RuntimeError, match="boot status"):
        current()
    assert calls == []
    monkeypatch.setattr(secure_boot, "boot_status", lambda: secure_boot.BootStatus("2", False, "identity", "amdgpu", False))
    current()
    assert calls == [second]
    with pytest.raises(ValueError, match="changed"):
        current()


def test_web_only_reads_the_fixed_recovery_log(tmp_path, monkeypatch):
    from apps.web.actions import Invalid
    from apps.web.modules.firmware import linux_action

    monkeypatch.setattr(secure_boot, "recovery_path", lambda: tmp_path / "pending.json")
    (tmp_path / "pending.log").write_text("write-region\nfailed\n")
    with pytest.raises(Invalid):
        linux_action(None, {"operation": "log", "path": "/tmp/other.log"}, None)
    level, read = linux_action(None, {"operation": "log"}, None)
    assert level == 0
    assert read() == "write-region\nfailed"


def test_secure_boot_setup_status_reads_setup_mode_and_limine(tmp_path, monkeypatch):
    efivar = tmp_path / "sys/firmware/efi/efivars/SetupMode-8be4df61-93ca-11d2-aa0d-00e098032b8c"
    efivar.parent.mkdir(parents=True, exist_ok=True)
    efivar.write_bytes(b"\x07\x00\x00\x00\x01")
    limine = tmp_path / "etc/default/limine"
    limine.parent.mkdir(parents=True, exist_ok=True)
    limine.write_text("TIMEOUT=3\n")
    monkeypatch.setattr(secure_boot.shutil, "which", lambda name: "/usr/bin/" + name if name == "limine-enroll-config" else None)
    monkeypatch.setattr(secure_boot, "_sbctl_package_plan", lambda: secure_boot.PackagePlan(("sbctl",), "sudo pacman -S --needed sbctl"))
    sb = secure_boot.secure_boot_setup_status(tmp_path)
    assert sb.setup_mode is True
    assert sb.bootloader == "limine"
    assert sb.has_limine_enroll is True
    assert sb.sbctl_available is False
    assert sb.sbctl_plan is not None

@pytest.mark.parametrize(("secure", "lockdown"), [(None, False), (False, None), (None, None), (True, False), (False, True)])
def test_unconfirmed_boot_blocks_new_flash_but_preserves_pending_recovery(monkeypatch, secure, lockdown):
    board = BoardFirmware(board="AMD BC-250", version="P3.00")
    status = secure_boot.BootStatus("2", secure, "identity", "amdgpu", lockdown)
    monkeypatch.setattr(secure_boot, "regular_user", lambda: True)
    monkeypatch.setattr(secure_boot, "missing_tools", lambda: ())
    assert not secure_boot.can_check(board, status)
    assert secure_boot.can_restore(board, status) is (secure is None or lockdown is None)


@pytest.mark.parametrize("script", [secure_boot._FLASH, "RESTORE = False\n" + secure_boot._READER])
def test_privileged_probe_refuses_missing_efi_before_flashrom(tmp_path, script):
    import subprocess
    import sys

    (tmp_path / "board_name").write_text("AMD BC-250")
    (tmp_path / "bios_version").write_text("P3.00")
    (tmp_path / "lockdown").write_text("[none] integrity confidentiality")
    script = (script.replace("/sys/class/dmi/id", str(tmp_path))
              .replace("/sys/kernel/security/lockdown", str(tmp_path / "lockdown"))
              .replace("/sys/firmware/efi/efivars", str(tmp_path / "missing"))
              .replace("/usr/bin/flashrom", "/usr/bin/false")
              .replace("/run", str(tmp_path)))
    result = subprocess.run([sys.executable, "-I", "-c", script], capture_output=True, check=False)
    assert result.returncode and b"Cannot verify Secure Boot" in result.stderr


@pytest.mark.parametrize(("release", "builtin"), [
    ("7.4.0-6-cachyos", True),
    ("7.4.1-arch1-1", True),
    ("7.5.0-1-default", True),
    ("7.3.12-1-cachyos", False),
    ("7.2.15-ogc1.1.fc45.x86_64", False),
    ("6.18.68-1-cachyos-lts", False),
])
def test_linux_7_4_or_native_identity_satisfies_iommu_gate_for_secure_boot(release, builtin):
    assert secure_boot.kernel_has_builtin_iommu_identity(release) is builtin
    not_installed = secure_boot.IommuFixStatus("not-installed", False, False, True)
    boot_off = secure_boot.BootStatus("2", False, "no-group", "amdgpu", False)
    assert secure_boot.iommu_ready_for_secure_boot(not_installed, boot_off, release=release) is builtin
    native_identity = secure_boot.BootStatus("2", False, "identity", "amdgpu", False)
    assert secure_boot.iommu_ready_for_secure_boot(not_installed, native_identity, release="7.2.15") is True
    for mode, driver in (("unknown", "amdgpu"), ("DMA", "amdgpu"), ("identity", "none")):
        unsafe = secure_boot.BootStatus("2", False, mode, driver, False)
        assert not secure_boot.iommu_ready_for_secure_boot(not_installed, unsafe, release="7.4.0")
    failed = secure_boot.IommuFixStatus("failed", True, True, True)
    assert not secure_boot.iommu_ready_for_secure_boot(failed, native_identity, release="7.4.0")
