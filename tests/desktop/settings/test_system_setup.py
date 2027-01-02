"""Optional setup tested against a private filesystem and command simulator.

Nothing in this suite invokes systemctl, swapon, bootctl, GRUB or real sysfs.
"""
from __future__ import annotations

import gzip
import hashlib
import json
import os
import runpy
import struct
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

LIB = Path(__file__).resolve().parents[3] / "platform/provisioners/system"
sys.path.insert(0, str(LIB))
import system_setup_acpi as acpi  # noqa: E402
import system_setup_kernel_args as kernel_args  # noqa: E402
import system_setup_memory as memory  # noqa: E402
import system_setup_telemetry as telemetry  # noqa: E402
import system_setup_vram as vram  # noqa: E402
from acpi_payload import SHA256, archive  # noqa: E402
from system_setup_common import MARKER, STATE, Host, SetupError  # noqa: E402


class Sandbox:
    def __init__(self, root):
        self.calls = []
        self.fail = None
        self.fs = "ext4"
        self.kargs = "quiet splash"
        self.host = Host(root, runner=self.run)
        self.put("/etc/os-release", 'ID="arch"\n')
        self.host.path("/run/systemd/system").mkdir(parents=True)
        self.put("/sys/bus/pci/devices/0000:01:00.0/vendor", "0x1002")
        self.put("/sys/bus/pci/devices/0000:01:00.0/device", "0x13fe")
        self.put("/proc/meminfo", "MemTotal: 16000000 kB\nMemAvailable: 12000000 kB\n")
        self.put("/proc/swaps", "Filename Type Size Used Priority\n/dev/user-swap partition 10000 0 -1\n")
        self.put("/proc/sys/kernel/random/boot_id", "boot-one")
        self.put(memory.TTM, "12345")
        self.put(memory.ZSWAP, "N")
        self.host.path("/var/lib").mkdir(parents=True)
        self.put("/proc/config.gz", gzip.compress(b"CONFIG_ACPI_TABLE_UPGRADE=y\n"))
        self.put("/sys/firmware/acpi/tables/SSDT1", self.table())
        self.put("/dev/port", b"")
        self.extra_mounts = []

    def table(self, name="AMD CPU", revision=1, oem="AMD"):
        header = bytearray(36)
        header[:4] = b"SSDT"
        struct.pack_into("<I", header, 4, 36)
        header[10:16] = oem.ljust(6, "\0").encode()
        header[16:24] = name.ljust(8, "\0").encode()
        struct.pack_into("<I", header, 24, revision)
        return bytes(header)

    def load_acpi_tables(self):
        self.host.path("/sys/firmware/acpi/tables/SSDT1").unlink()
        raw = archive()
        offset, index = 0, 2
        while offset + 110 <= len(raw):
            header = raw[offset:offset + 110]
            length, namesize = int(header[54:62], 16), int(header[94:102], 16)
            if raw[offset + 110:offset + 110 + namesize - 1] == b"TRAILER!!!":
                break
            start = (offset + 110 + namesize + 3) & ~3
            data = raw[start:start + length]
            offset = (start + length + 3) & ~3
            if length:
                self.put(f"/sys/firmware/acpi/tables/SSDT{index}", data)
                index += 1

    def put(self, name, data):
        path = self.host.path(name)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data.encode() if isinstance(data, str) else data)
        return path

    def run(self, *args, check=True):
        self.calls.append(args)
        if self.fail and self.fail(args):
            raise SetupError("Simulated command failure")
        if args[0] == "findmnt":
            if "--json" in args:
                if "--target" in args:
                    return json.dumps({"filesystems": [{"target": "/", "fsroot": "/", "uuid": "aaa-bbb", "fstype": self.fs}]})
                return json.dumps({"filesystems": [
                    {"target": "/var/lib", "fstype": self.fs}, *self.extra_mounts,
                ]})
            return self.fs
        if args[0] == "swapon":
            size = self.host.path(args[-1]).stat().st_size // 1024 if self.host.path(args[-1]).is_file() else 16777216
            self.put("/proc/swaps", self.host.read("/proc/swaps") + f"\n{args[-1]} file {size} 0 -2\n")
        if args[0] == "swapoff":
            self.put("/proc/swaps", "\n".join(line for line in self.host.read("/proc/swaps").splitlines()
                                              if not line.startswith(args[-1])) + "\n")
        if args[:3] == ("btrfs", "subvolume", "create"):
            self.host.path(args[3]).mkdir()
        if args[:3] == ("btrfs", "filesystem", "mkswapfile"):
            with self.host.path(args[-1]).open("wb") as stream:
                stream.truncate(int(args[-2]))
        if args[0] == "bootctl":
            self.efi("LoaderEntryDefault", args[-1])
        if args[0] == "rpm-ostree":
            for value in args[2:]:
                if value.startswith("--append-if-missing="):
                    argument = value.split("=", 1)[1]
                    if argument not in self.kargs.split():
                        self.kargs += " " + argument
                elif value.startswith("--delete-if-present="):
                    argument = value.split("=", 1)[1]
                    self.kargs = " ".join(
                        item for item in self.kargs.split() if item != argument
                    )
            return self.kargs
        if args[0] == "grub-mkconfig":
            self.put(acpi.GRUB_OUTPUT, self.grub_original + "\n" + self.host.read(acpi.GRUB_SCRIPT))
        return ""

    def efi(self, key, value):
        self.put(f"/sys/firmware/efi/efivars/{key}-{acpi.EFI_GUID}", b"\0" * 4 + (value + "\0").encode("utf-16-le"))

    def systemd_boot(self):
        self.put("/sys/firmware/efi/efivars/SecureBoot-test", b"\0" * 5)
        self.efi("LoaderEntrySelected", "arch.conf")
        self.efi("LoaderEntryDefault", "arch.conf")
        self.put("/boot/vmlinuz-linux", b"kernel")
        self.put("/boot/initramfs-linux.img", b"original initramfs")
        self.put("/boot/amd-ucode.img", b"microcode")
        self.put("/boot/loader/entries/arch.conf", "title Arch\nlinux /vmlinuz-linux\ninitrd /amd-ucode.img\ninitrd /initramfs-linux.img\noptions root=UUID=aaa-bbb rw\n")

    def grub(self):
        self.grub_original = "menuentry 'Arch' {\n linux /boot/vmlinuz-linux root=UUID=aaa-bbb rw\n initrd /boot/amd-ucode.img /boot/initramfs-linux.img\n}\n"
        self.put(acpi.GRUB_OUTPUT, self.grub_original)
        self.put(acpi.GRUB_CONFIG, "# User settings\nGRUB_DEFAULT=0\nGRUB_TIMEOUT=5\n")
        self.put("/proc/cmdline", "BOOT_IMAGE=/boot/vmlinuz-linux root=UUID=aaa-bbb rw")
        for image in ("vmlinuz-linux", "amd-ucode.img", "initramfs-linux.img"):
            self.put("/boot/" + image, b"original")

    def eight_cores(self):
        for cpu in range(16):
            self.put(
                f"/sys/devices/system/cpu/cpu{cpu}/topology/core_id",
                str(cpu // 2),
            )
            self.put(
                f"/sys/devices/system/cpu/cpu{cpu}/topology/physical_package_id",
                "0",
            )
        self.put(telemetry.PARAMETER, "N")
        self.put(telemetry.CMDLINE, "quiet splash")


@pytest.fixture
def sandbox(tmp_path, monkeypatch):
    box = Sandbox(tmp_path)
    # Sparse files are ONLY a simulation in the test root, never production.
    monkeypatch.setattr(memory.os, "posix_fallocate", lambda fd, offset, size: os.ftruncate(fd, size))
    monkeypatch.setattr(memory.shutil, "disk_usage", lambda path: SimpleNamespace(free=64 * memory.GIB))
    return box


@pytest.mark.parametrize("distro", ["arch", "cachyos", "manjaro", "ubuntu", "debian", "fedora", "nobara"])
def test_mutable_distributions_offer_capability_checked_memory(sandbox, distro):
    sandbox.grub()
    sandbox.put("/etc/os-release", f"ID={distro}\n")
    data = memory.status(sandbox.host)
    assert data["supported"] and data["ttm_available"]
    assert {"swap-16", "swap-32", "zswap-16"} <= set(data["policies"])
    assert "restore" not in data["policies"]
    assert "zram" not in data["policies"]  # Do not guess an installed generator.
    assert sandbox.calls == []


@pytest.mark.parametrize("release,family", [
    ("ID=endeavouros\nID_LIKE=arch\n", "arch"),
    ("ID=garuda\nID_LIKE='arch'\n", "arch"),
    ("ID=linuxmint\nID_LIKE='ubuntu debian'\n", "debian"),
    ("ID=pop\nID_LIKE=ubuntu\n", "debian"),
    ("ID=ultramarine\nID_LIKE='fedora'\n", "fedora"),
])
def test_mutable_derivatives_are_routed_by_os_release_family(sandbox, release, family):
    sandbox.put("/etc/os-release", release)
    data = memory.status(sandbox.host)
    assert data["supported"]
    assert data["distro_family"] == family
    assert not data["immutable_image"]
    assert sandbox.calls == []


@pytest.mark.parametrize("distro", ["bazzite", "alpine", "unknown"])
def test_unsupported_images_are_read_only(sandbox, distro):
    sandbox.put("/etc/os-release", f"ID={distro}")
    assert not memory.status(sandbox.host)["supported"]
    with pytest.raises(SetupError):
        memory.apply(sandbox.host, "swap-16")
    assert sandbox.calls == []


@pytest.mark.parametrize("release", [
    "ID=bazzite\nID_LIKE=fedora\nVARIANT_ID=bazzite-deck\n",
    "ID=fedora\nID_LIKE=fedora\nVARIANT_ID=silverblue\n",
    "ID=fedora\nID_LIKE=fedora\nVARIANT_ID=kinoite\n",
])
def test_image_based_derivatives_never_fall_through_to_mutable_adapter(sandbox, release):
    sandbox.put("/etc/os-release", release)
    data = memory.status(sandbox.host)
    assert not data["supported"] and data["immutable_image"]
    assert "dedicated adapter" in data["reason"]


STEAMOS_RELEASE = "ID=steamos\nID_LIKE=arch\nVARIANT_ID=steamdeck\n"


def test_steamos_memory_is_offered_with_the_swapfile_on_home(sandbox):
    sandbox.put("/etc/os-release", STEAMOS_RELEASE)
    data = memory.status(sandbox.host)
    assert data["supported"] and data["steamos"]
    assert data["default_swap_mount"] == "/home"
    assert {"swap-16", "zswap-16"} <= set(data["policies"])
    assert sandbox.calls == []


def test_steamos_swap_is_kept_across_updates_and_restored(sandbox):
    host = sandbox.host
    sandbox.put("/etc/os-release", STEAMOS_RELEASE)
    result = memory.apply(host, "swap-16")
    swapfile = "/home/bc250-control-center-swap/swapfile"
    assert result["swap_active"]
    assert host.path(swapfile).stat().st_size == 16 * memory.GIB
    keep = host.read(memory.STEAMOS_KEEP)
    assert keep.startswith(MARKER.strip())
    assert "/etc/systemd/system/*bc250*swapfile.swap" in keep
    assert "/etc/systemd/system/swap.target.wants/*bc250*swapfile.swap" in keep
    _, _, unit, unit_path = memory.swap_paths(host, host.state("memory"))
    assert unit.startswith("home-bc250")
    assert host.path(unit_path).exists()
    assert not host.path(memory.STEAMOS_ZSWAP_TMPFILES).exists()

    memory.apply(host, "restore")
    assert not host.path(swapfile).exists()
    assert not host.path(memory.STEAMOS_KEEP).exists()


def test_steamos_zswap_replaces_its_zram_and_survives_without_the_helper(sandbox):
    host = sandbox.host
    sandbox.put("/etc/os-release", STEAMOS_RELEASE)
    _cachyos_default_zram(sandbox)
    for name in ("compressor", "max_pool_percent", "shrinker_enabled"):
        sandbox.put(f"{memory.ZSWAP_PARAMETERS}/{name}", "x")
    memory.apply(host, "zswap-16", takeover_zram=True)
    tmpfiles = host.read(memory.STEAMOS_ZSWAP_TMPFILES)
    assert f"w! {memory.ZSWAP} - - - - Y" in tmpfiles
    # The values of keyboardspecialist/bc250-steamos (v0.34): lz4, a 10 % pool, the shrinker.
    assert f"w! {memory.ZSWAP_PARAMETERS}/compressor - - - - lz4" in tmpfiles
    assert f"w! {memory.ZSWAP_PARAMETERS}/max_pool_percent - - - - 10" in tmpfiles
    assert f"w! {memory.ZSWAP_PARAMETERS}/shrinker_enabled - - - - Y" in tmpfiles
    assert "zpool" not in tmpfiles
    assert memory.FOREIGN_ZRAM_MARKER in host.read(memory.STEAMOS_KEEP)

    memory.apply(host, "restore")
    assert not host.path(memory.STEAMOS_ZSWAP_TMPFILES).exists()
    assert not host.path(memory.STEAMOS_KEEP).exists()


def _steamos_menu(extra=""):
    """SteamOS's generated menu: both A/B slots boot through steamenv_boot."""
    entries = []
    for slot in ("A", "B"):
        entries.append(
            f"menuentry 'SteamOS {slot}' {{\n"
            f"  steamenv_boot linux /boot/vmlinuz-linux-neptune-{slot} quiet splash{extra}\n"
            "}\n"
        )
    return "function steamenv_boot {\n  echo booting\n}\n" + "".join(entries)


def _steamos_grub(sandbox, *, carry=True, twice=False):
    """SteamOS's GRUB: grub-mkconfig reads the drop-in into every entry."""
    sandbox.put("/etc/os-release", STEAMOS_RELEASE)
    sandbox.put("/usr/bin/grub-mkconfig", 'for x in ${sysconfdir}/default/grub.d/*.cfg; do . "$x"; done')
    sandbox.put(kernel_args.GRUB_CONFIG, 'GRUB_CMDLINE_LINUX_DEFAULT="quiet splash"\n')
    original = _steamos_menu()
    sandbox.put(kernel_args.STEAMOS_GRUB_OUTPUT, original)
    sandbox.put("/proc/cmdline", "BOOT_IMAGE=/boot/vmlinuz-linux-neptune-A quiet splash")
    run = sandbox.run

    def runner(*args, check=True):
        if args[0] == "grub-mkconfig" and args[-1] == kernel_args.STEAMOS_GRUB_STAGED:
            sandbox.calls.append(args)
            dropin = sandbox.host.read(kernel_args.GRUB_DROPIN)
            extra = " ".join(
                word for word in dropin.split() if word.startswith(("ttm.", "mitigations=", "nosmt", "modules-load=", "modprobe.blacklist="))
            ).rstrip('"')
            if twice and extra:
                extra = "ttm.pages_limit=1 " + extra
            sandbox.put(args[-1], _steamos_menu(f" {extra}" if carry and extra else ""))
            return ""
        return run(*args, check=check)

    sandbox.host.runner = runner
    return original


def test_steamos_gpu_memory_limit_goes_through_its_grub(sandbox):
    host = sandbox.host
    _steamos_grub(sandbox)
    pages = 12 * memory.GIB // os.sysconf("SC_PAGE_SIZE")
    assert kernel_args.backend(host) == "steamos-grub"
    # SteamOS is offered mitigations=off, nosmt and loglevel=0, not the CU unlock.
    assert kernel_args.status(host)["allowed"] == list(kernel_args.STEAMOS_ARGUMENTS)
    data = memory.apply(host, "preserve", 12)
    assert data["configured_ttm_pages"] == pages
    assert f"ttm.pages_limit={pages}" in host.read(kernel_args.GRUB_DROPIN)
    assert f"ttm.pages_limit={pages}" in host.read(kernel_args.STEAMOS_GRUB_OUTPUT)
    assert kernel_args.GRUB_DROPIN in host.read(kernel_args.STEAMOS_KEEP)
    assert not host.path(kernel_args.STEAMOS_GRUB_STAGED).exists()
    with pytest.raises(SetupError, match="only mitigations=off, nosmt"):
        kernel_args.apply(host, [kernel_args.CU_UNLOCK])

    memory.apply(host, "preserve", -1)
    assert "ttm.pages_limit" not in host.read(kernel_args.STEAMOS_GRUB_OUTPUT)
    assert not host.path(kernel_args.GRUB_DROPIN).exists()
    assert not host.path(kernel_args.STEAMOS_KEEP).exists()


def test_steamos_mitigations_go_through_its_grub_and_come_back(sandbox):
    host = sandbox.host
    _steamos_grub(sandbox)
    assert kernel_args.status(host)["available"]
    data = kernel_args.apply(host, ["mitigations=off"])
    assert data["arguments"]["mitigations=off"]["managed"]
    assert data["arguments"]["mitigations=off"]["configured"]
    assert data["reboot_required"]
    assert "mitigations=off" in host.read(kernel_args.GRUB_DROPIN)
    assert "mitigations=off" in host.read(kernel_args.STEAMOS_GRUB_OUTPUT)
    # SteamOS's own /etc/default/grub belongs to the image and is not touched.
    assert "mitigations" not in host.read(kernel_args.GRUB_CONFIG)
    assert kernel_args.GRUB_DROPIN in host.read(kernel_args.STEAMOS_KEEP)
    assert not host.path(kernel_args.STEAMOS_GRUB_STAGED).exists()

    data = kernel_args.apply(host, ["mitigations=off", "nosmt"])
    assert data["arguments"]["nosmt"]["configured"]
    assert " nosmt" in host.read(kernel_args.STEAMOS_GRUB_OUTPUT)

    data = kernel_args.apply(host, [])
    assert not data["arguments"]["mitigations=off"]["configured"]
    assert "mitigations" not in host.read(kernel_args.STEAMOS_GRUB_OUTPUT)
    assert "nosmt" not in host.read(kernel_args.STEAMOS_GRUB_OUTPUT)
    assert not host.path(kernel_args.GRUB_DROPIN).exists()
    assert not host.path(kernel_args.STEAMOS_KEEP).exists()


def test_steamos_mitigations_from_the_other_toolkit_are_left_alone(sandbox):
    """keyboardspecialist/bc250-steamos writes its own grub.d file."""
    host = sandbox.host
    _steamos_grub(sandbox)
    sandbox.put(kernel_args.STEAMOS_GRUB_OUTPUT, _steamos_menu(" mitigations=off"))
    item = kernel_args.status(host)["arguments"]["mitigations=off"]
    assert item["external"] and not item["managed"]
    with pytest.raises(SetupError, match="already set outside"):
        kernel_args.apply(host, ["mitigations=off"])


def test_steamos_mitigations_and_gpu_memory_limit_coexist(sandbox):
    host = sandbox.host
    _steamos_grub(sandbox)
    kernel_args.apply(host, ["mitigations=off"])
    memory.apply(host, "preserve", 12)
    menu = host.read(kernel_args.STEAMOS_GRUB_OUTPUT)
    assert "mitigations=off" in menu and "ttm.pages_limit=" in menu
    memory.apply(host, "preserve", -1)
    menu = host.read(kernel_args.STEAMOS_GRUB_OUTPUT)
    assert "mitigations=off" in menu and "ttm.pages_limit" not in menu


def test_steamos_boot_menu_is_left_alone_when_grub_drops_the_argument(sandbox):
    host = sandbox.host
    original = _steamos_grub(sandbox, carry=False)
    with pytest.raises(SetupError, match="left as it was"):
        memory.apply(host, "preserve", 12)
    assert host.read(kernel_args.STEAMOS_GRUB_OUTPUT) == original.strip()
    assert not host.path(kernel_args.GRUB_DROPIN).exists()
    assert not host.path(kernel_args.STEAMOS_KEEP).exists()
    assert not host.path(kernel_args.STEAMOS_GRUB_STAGED).exists()


def test_steamos_refuses_a_menu_where_the_limit_appears_twice(sandbox):
    host = sandbox.host
    original = _steamos_grub(sandbox, twice=True)
    with pytest.raises(SetupError, match="left as it was"):
        memory.apply(host, "preserve", 12)
    assert host.read(kernel_args.STEAMOS_GRUB_OUTPUT) == original.strip()


def test_supported_family_without_running_systemd_is_read_only(sandbox):
    sandbox.host.path("/run/systemd/system").rmdir()
    data = memory.status(sandbox.host)
    assert not data["supported"]
    assert "requires systemd" in data["reason"]


def test_ostree_fedora_and_non_bc250_are_not_mutable_targets(sandbox):
    sandbox.put("/run/ostree-booted", "")
    assert not memory.status(sandbox.host)["supported"]
    sandbox.host.path("/run/ostree-booted").unlink()
    sandbox.put("/sys/bus/pci/devices/0000:01:00.0/device", "0x1234")
    assert not memory.status(sandbox.host)["supported"]


@pytest.mark.parametrize("ttm", [8, 10, 12, 14])
def test_ttm_is_a_boot_argument_restored_on_its_own(sandbox, ttm):
    """amdgpu sizes GTT once, at driver init: only a boot argument reaches it."""
    sandbox.grub()
    host = sandbox.host
    original_swaps = host.read("/proc/swaps")
    pages = ttm * memory.GIB // os.sysconf("SC_PAGE_SIZE")
    data = memory.apply(host, "preserve", ttm)
    assert f"ttm.pages_limit={pages}" in host.read(kernel_args.GRUB_DROPIN)
    assert host.read(memory.TTM) == "12345"  # the live knob is not the GTT size
    assert data["configured_ttm_pages"] == pages
    assert data["ttm_restore_available"]
    assert not host.path(memory.SERVICE_PATH).exists()  # nothing to run at boot
    memory.apply(host, "preserve", -1)
    assert not host.path(kernel_args.GRUB_DROPIN).exists()
    assert host.read("/proc/swaps") == original_swaps
    assert not memory.status(host)["ttm_restore_available"]


@pytest.mark.parametrize("policy,ttm", [("shell;id", 0), ("preserve", True), ("swap-16", 20), ("preserve", -1)])
def test_invalid_requests_do_not_write(sandbox, policy, ttm):
    with pytest.raises(SetupError):
        memory.apply(sandbox.host, policy, ttm)
    assert not sandbox.host.path(STATE).exists()


def test_a_ttm_limit_larger_than_ram_is_refused(sandbox):
    sandbox.grub()
    sandbox.put("/proc/meminfo", "MemTotal: 4000000 kB\n")
    with pytest.raises(SetupError, match="more than"):
        memory.apply(sandbox.host, "preserve", 8)
    assert not sandbox.host.path(kernel_args.GRUB_DROPIN).exists()




def test_zswap_and_ttm_restore_independently(sandbox):
    sandbox.grub()
    host = sandbox.host
    memory.apply(host, "zswap-16", 8)
    assert host.read(memory.ZSWAP) == "1"
    memory.apply(host, "restore")
    assert host.read(memory.ZSWAP) == "N"
    assert memory.status(host)["configured_ttm_pages"] is not None
    memory.apply(host, "preserve", -1)
    assert memory.status(host)["configured_ttm_pages"] is None
    assert host.read(memory.TTM) == "12345"


def test_existing_zram_is_preserved_and_blocks_redundant_compression(sandbox):
    host = sandbox.host
    sandbox.put("/usr/lib/systemd/system-generators/zram-generator", "generator")
    sandbox.put("/usr/lib/systemd/zram-generator.conf", "[zram0]\n")
    data = memory.status(host)
    assert "zram" not in data["policies"] and "zswap-16" not in data["policies"]
    assert "swap-16" in data["policies"]
    assert "preserved" in data["policy_reasons"]["zram"]
    with pytest.raises(SetupError, match="unavailable"):
        memory.apply(host, "zram")
    assert host.read("/usr/lib/systemd/zram-generator.conf") == "[zram0]"


@pytest.mark.parametrize("manager", [
    "/etc/default/zramswap",
    "/lib/systemd/system/zramswap.service",
    "/etc/conf.d/zram-init",
    "/etc/udev/rules.d/99-zram.rules",
])
def test_cross_distribution_zram_managers_are_preserved(sandbox, manager):
    sandbox.put("/usr/lib/systemd/system-generators/zram-generator", "generator")
    sandbox.put(manager, "foreign zram manager")
    data = memory.status(sandbox.host)
    assert "zram" not in data["policies"]
    assert "zswap-16" not in data["policies"]
    assert "swap-16" in data["policies"]


def test_zram_install_requires_reboot_and_restore_leaves_active_device(sandbox):
    host = sandbox.host
    sandbox.put("/usr/lib/systemd/system-generators/zram-generator", "generator")
    assert memory.apply(host, "zram")["zram_pending"]
    sandbox.put("/sys/block/zram0/size", "123")
    assert not memory.boot(host)["zram_pending"]
    result = memory.apply(host, "restore")
    assert result["zram_restore_pending"]
    assert not host.path(memory.ZRAM).exists()
    assert not any(args[0] == "swapoff" for args in sandbox.calls)


def _cachyos_default_zram(sandbox):
    """A generator-managed ZRAM active as swap, the way CachyOS ships it."""
    host = sandbox.host
    sandbox.put("/usr/lib/systemd/system-generators/zram-generator", "generator")
    sandbox.put("/usr/lib/systemd/zram-generator.conf", "[zram0]\n")
    sandbox.put("/sys/block/zram0/size", "123")
    sandbox.put("/proc/swaps", host.read("/proc/swaps") + "\n/dev/zram0 partition 2097152 0 100\n")


def test_zswap_is_blocked_without_takeover_on_cachyos_style_zram(sandbox):
    host = sandbox.host
    _cachyos_default_zram(sandbox)
    data = memory.status(host)
    assert "zswap-16" not in data["policies"]
    assert data["zram_takeover_available"]
    assert "disable the existing ZRAM" in data["policy_reasons"]["zswap-16"]
    with pytest.raises(SetupError, match="unavailable"):
        memory.apply(host, "zswap-16")
    with pytest.raises(SetupError, match="unavailable"):
        memory.apply(host, "zswap-16", takeover_zram=False)


def test_zswap_takeover_disables_foreign_zram_and_restores(sandbox):
    host = sandbox.host
    _cachyos_default_zram(sandbox)
    dropin = "/etc/systemd/system/systemd-zram-setup@zram0.service.d/90-bc250-zswap.conf"

    result = memory.apply(host, "zswap-16", takeover_zram=True)

    assert "/dev/zram0" not in memory.swaps(host)
    assert host.read(memory.FOREIGN_ZRAM_MARKER).startswith(MARKER.strip())
    assert host.read(dropin).startswith(MARKER.strip())
    assert f"ConditionPathExists=!{memory.FOREIGN_ZRAM_MARKER}" in host.read(dropin)
    # The device itself is only gone after the reboot the drop-in waits for.
    assert result["zswap_pending"]
    assert host.read(memory.ZSWAP) == "N"

    restored = memory.apply(host, "restore")
    assert not restored["zswap_pending"]
    assert host.read(memory.ZSWAP) == "N"
    assert not host.path(dropin).exists()
    assert not host.path(memory.FOREIGN_ZRAM_MARKER).exists()


def test_legacy_zram_manager_never_offers_takeover(sandbox):
    host = sandbox.host
    _cachyos_default_zram(sandbox)
    sandbox.put("/etc/default/zramswap", "foreign legacy manager")
    data = memory.status(host)
    assert not data["zram_takeover_available"]
    with pytest.raises(SetupError, match="unavailable"):
        memory.apply(host, "zswap-16", takeover_zram=True)


def test_candidate_swap_targets_filters_by_space_and_filesystem(sandbox, monkeypatch):
    host = sandbox.host
    sandbox.extra_mounts = [
        {"target": "/mnt/games", "fstype": "ext4"},
        {"target": "/mnt/tight", "fstype": "ext4"},
        {"target": "/mnt/other-fs", "fstype": "xfs"},
    ]
    free_by_path = {
        "/var/lib": 64 * memory.GIB,
        "/mnt/games": 64 * memory.GIB,
        "/mnt/tight": 512,
        "/mnt/other-fs": 64 * memory.GIB,
    }
    monkeypatch.setattr(
        memory.shutil, "disk_usage",
        lambda path: SimpleNamespace(free=free_by_path.get(str(path).replace(str(host.root), "") or "/", 0)),
    )
    targets = memory.candidate_swap_targets(host)
    assert set(targets) == {"/var/lib", "/mnt/games"}
    assert targets["/mnt/games"] == 64 * memory.GIB


def test_create_swap_on_a_custom_target_mount(sandbox):
    host = sandbox.host
    sandbox.extra_mounts = [{"target": "/mnt/games", "fstype": "ext4"}]
    result = memory.apply(host, "swap-16", target_mount="/mnt/games")
    assert result["swap_active"]
    assert host.path("/mnt/games/bc250-control-center-swap/swapfile").stat().st_size == 16 * memory.GIB
    memory.apply(host, "restore")
    assert not host.path("/mnt/games/bc250-control-center-swap/swapfile").exists()


def test_payload_integrity_and_exact_postboot_table_verification(sandbox):
    raw = archive()
    assert hashlib.sha256(raw).hexdigest() == SHA256
    sandbox.load_acpi_tables()
    for path in sandbox.host.path("/sys/firmware/acpi/tables").glob("SSDT*"):
        assert sum(path.read_bytes()) % 256 == 0
    assert acpi.table_status(sandbox.host)[0] == "active"
    sandbox.put("/sys/firmware/acpi/tables/SSDT2", sandbox.table(revision=2))
    assert acpi.table_status(sandbox.host)[0] == "foreign"


@pytest.mark.parametrize("backend", ["systemd_boot", "grub"])
def test_acpi_separate_entry_and_exact_restore(sandbox, backend):
    getattr(sandbox, backend)()
    host = sandbox.host
    original = host.path("/boot/initramfs-linux.img").read_bytes()
    config = host.path(acpi.GRUB_CONFIG).read_bytes() if backend == "grub" else host.path("/boot/loader/entries/arch.conf").read_bytes()
    assert acpi.status(host)["available"]
    result = acpi.install(host)
    assert result["status"] == "pending-reboot"
    assert host.path("/boot/initramfs-linux.img").read_bytes() == original
    if backend == "systemd_boot":
        content = host.read("/boot/loader/entries/bc250-acpi.conf")
        assert content.index("initrd /bc250-acpi.cpio") < content.index("initrd /amd-ucode.img")
        assert host.path("/boot/loader/entries/arch.conf").read_bytes() == config
    else:
        assert sandbox.grub_original.strip() in host.read(acpi.GRUB_OUTPUT)
        assert "GRUB_DEFAULT=bc250-acpi" in host.read(acpi.GRUB_CONFIG)
    assert acpi.uninstall(host)["status"] == "removed-pending-reboot"
    assert not host.path("/boot/bc250-acpi.cpio").exists()
    if backend == "grub":
        assert host.path(acpi.GRUB_CONFIG).read_bytes() == config
    else:
        assert acpi.efi_string(host, "LoaderEntryDefault") == "arch.conf"


BAZZITE_RELEASE = 'ID=bazzite\nID_LIKE="fedora"\nVARIANT_ID=bazzite-deck\nIMAGE_ID="bazzite-deck-44"\n'


def _bazzite_boot(sandbox, *, grubenv=None, menu=None, boot_ro=False):
    """Bazzite: ostree BLS entries read by bootupd's static GRUB (blscfg)."""
    host = sandbox.host
    sandbox.put("/etc/os-release", BAZZITE_RELEASE)
    sandbox.put("/run/ostree-booted", "")
    for index in (0, 1):
        sandbox.put(
            f"/boot/loader/entries/ostree-{index + 1}.conf",
            f"title Bazzite (ostree:{index})\nversion {index + 1}\noptions rhgb quiet\n"
            f"linux /ostree/default-abc{index}/vmlinuz-7.2.4-ogc3.1.fc44.x86_64\n"
            f"initrd /ostree/default-abc{index}/initramfs-7.2.4-ogc3.1.fc44.x86_64.img\n",
        )
    sandbox.put(acpi.BAZZITE_GRUBCFG, menu if menu is not None else (
        "load_env\nblscfg\nif [ -f $prefix/custom.cfg ]; then\n  source $prefix/custom.cfg\nfi\n"))
    sandbox.put("/proc/mounts", f"/dev/sda2 /boot ext4 {'ro' if boot_ro else 'rw'},relatime 0 0\n")
    sandbox.grubenv = dict(grubenv or {"saved_entry": "0"})
    run = sandbox.run

    def runner(*args, check=True):
        if args[0] == "grub2-editenv":
            sandbox.calls.append(args)
            if args[2] == "list":
                return "\n".join(f"{key}={value}" for key, value in sandbox.grubenv.items())
            if args[2] == "set":
                key, value = args[3].split("=", 1)
                sandbox.grubenv[key] = value
            if args[2] == "unset":
                sandbox.grubenv.pop(args[3], None)
            return ""
        if args[0] == "mount":
            sandbox.calls.append(args)
            return ""
        return run(*args, check=check)

    host.runner = runner
    return host


def test_bazzite_loads_the_tables_through_grubenv_and_keeps_a_recovery_menu(sandbox):
    host = _bazzite_boot(sandbox)
    sandbox.put(acpi.BAZZITE_CUSTOM, "menuentry 'My own entry' {\n  true\n}\n")
    data = acpi.status(host, cached=False)
    assert data["available"] and data["backend"] == "bazzite-bls", data["reason"]
    passed = {item["id"]: item["passed"] for item in data["requirements"]}
    assert passed["host"] and passed["distribution"] and passed["boot"]

    acpi.install(host)
    assert host.path("/boot/bc250-acpi.cpio").read_bytes() == archive()
    assert sandbox.grubenv["early_initrd"] == "../../bc250-acpi.cpio"
    custom = host.read(acpi.BAZZITE_CUSTOM)
    assert custom.startswith("menuentry 'My own entry'"), "the user's own entries stay"
    recovery = custom[custom.index("submenu"):]
    assert recovery.index("unset early_initrd") < recovery.index("blscfg")
    assert host.state("acpi")["backend"] == "bazzite-bls"
    # Nothing of the image's own boot files changes.
    assert "early_initrd" not in host.read(acpi.BAZZITE_GRUBCFG)
    assert "bc250" not in host.read("/boot/loader/entries/ostree-1.conf")

    assert acpi.uninstall(host)["status"] == "removed-pending-reboot"
    assert "early_initrd" not in sandbox.grubenv and sandbox.grubenv["saved_entry"] == "0"
    assert host.read(acpi.BAZZITE_CUSTOM) == "menuentry 'My own entry' {\n  true\n}"
    assert not host.path("/boot/bc250-acpi.cpio").exists()


def test_bazzite_removes_a_custom_cfg_it_created(sandbox):
    host = _bazzite_boot(sandbox)
    acpi.install(host)
    acpi.uninstall(host)
    assert not host.path(acpi.BAZZITE_CUSTOM).exists()


def test_bazzite_remounts_a_read_only_boot_and_puts_it_back(sandbox):
    host = _bazzite_boot(sandbox, boot_ro=True)
    acpi.install(host)
    mounts = [call for call in sandbox.calls if call[0] == "mount"]
    assert mounts == [("mount", "-o", "remount,rw", "/boot"), ("mount", "-o", "remount,ro", "/boot")]


@pytest.mark.parametrize("obstacle,reason", [
    ("grubenv", "already loads an early initrd"),
    ("upstream", "acpi_override.cpio"),
    ("no-blscfg", "blscfg"),
    ("menu-sets-it", "sets early_initrd itself"),
])
def test_bazzite_refuses_what_would_stack_or_be_overridden(sandbox, obstacle, reason):
    menu = {"no-blscfg": "load_env\nsource $prefix/custom.cfg\n",
            "menu-sets-it": "set early_initrd=x\nblscfg\nsource $prefix/custom.cfg\n"}.get(obstacle)
    grubenv = {"early_initrd": "../../acpi_override.cpio"} if obstacle == "grubenv" else None
    host = _bazzite_boot(sandbox, grubenv=grubenv, menu=menu)
    if obstacle == "upstream":
        sandbox.put(acpi.BAZZITE_UPSTREAM_PAYLOAD, b"cpio")
    data = acpi.status(host, cached=False)
    assert not data["available"] and reason in data["reason"]
    with pytest.raises(SetupError):
        acpi.install(host)
    assert not host.path("/boot/bc250-acpi.cpio").exists()


def test_other_image_based_systems_still_cannot_install_acpi(sandbox):
    _bazzite_boot(sandbox)
    sandbox.put("/etc/os-release", 'ID=fedora\nVARIANT_ID=silverblue\n')
    assert not acpi.status(sandbox.host, cached=False)["available"]
    with pytest.raises(SetupError):
        acpi.install(sandbox.host)


def _steamos_acpi_menu(early=False):
    """SteamOS's classic GRUB menu: both entries boot through steamenv_boot."""
    entries = []
    for title, image in (("SteamOS", "initramfs-linux-neptune.img"),
                         ("SteamOS (fallback)", "initramfs-linux-neptune-fallback.img")):
        cpio = " /boot/bc250-acpi.cpio" if early else ""
        entries.append(
            f"menuentry '{title}' {{\n"
            "  search --no-floppy --fs-uuid --set=root aaa-bbb\n"
            "  steamenv_boot linux /boot/vmlinuz-linux-neptune quiet splash\n"
            f"  initrd /boot/amd-ucode.img{cpio} /boot/{image}\n"
            "}\n"
        )
    return "function steamenv_boot {\n  true\n}\n" + "".join(entries)


def _steamos_acpi(sandbox, *, honours_early_initrd=True):
    """SteamOS: grub-mkconfig reads grub.d and, like 10_linux, lists an early
    initrd image only when it sits beside the kernel."""
    host = sandbox.host
    sandbox.put("/etc/os-release", STEAMOS_RELEASE)
    sandbox.put("/usr/bin/grub-mkconfig", 'for x in ${sysconfdir}/default/grub.d/*.cfg; do . "$x"; done')
    sandbox.put(acpi.GRUB_CONFIG, 'GRUB_CMDLINE_LINUX_DEFAULT="quiet splash"\n')
    for image in ("vmlinuz-linux-neptune", "amd-ucode.img", "initramfs-linux-neptune.img",
                  "initramfs-linux-neptune-fallback.img"):
        sandbox.put("/boot/" + image, b"original")
    original = _steamos_acpi_menu()
    sandbox.put(kernel_args.STEAMOS_GRUB_OUTPUT, original)
    run = sandbox.run

    def runner(*args, check=True):
        if args[0] == "grub-mkconfig" and args[-1] == kernel_args.STEAMOS_GRUB_STAGED:
            sandbox.calls.append(args)
            early = (honours_early_initrd and "bc250-acpi.cpio" in host.read(acpi.STEAMOS_DROPIN)
                     and host.path(acpi.STEAMOS_PAYLOAD).exists())
            sandbox.put(args[-1], _steamos_acpi_menu(early))
            return ""
        return run(*args, check=check)

    host.runner = runner
    return original


def test_steamos_loads_the_tables_through_grubs_early_initrd_and_takes_them_back(sandbox):
    host = sandbox.host
    _steamos_acpi(sandbox)
    data = acpi.status(host, cached=False)
    assert data["available"] and data["backend"] == "steamos-grub", data["reason"]
    passed = {item["id"]: item for item in data["requirements"]}
    assert passed["host"]["passed"] and passed["distribution"]["passed"]
    assert "SteamOS GRUB" in passed["boot"]["detected"]

    assert acpi.install(host)["status"] == "pending-reboot"
    assert host.path(acpi.STEAMOS_PAYLOAD).read_bytes() == archive()
    assert host.read(acpi.STEAMOS_DROPIN).startswith(MARKER.strip())
    assert 'GRUB_EARLY_INITRD_LINUX_CUSTOM="bc250-acpi.cpio"' in host.read(acpi.STEAMOS_DROPIN)
    assert acpi.STEAMOS_DROPIN in host.read(acpi.STEAMOS_KEEP)
    menu = host.read(kernel_args.STEAMOS_GRUB_OUTPUT)
    for line in (line for line in menu.splitlines() if "initrd" in line):
        assert line.index("bc250-acpi.cpio") < line.index("initramfs")
    assert not host.path(kernel_args.STEAMOS_GRUB_STAGED).exists()
    # SteamOS's own /etc/default/grub belongs to the image.
    assert "bc250" not in host.read(acpi.GRUB_CONFIG)

    assert acpi.uninstall(host)["status"] == "removed-pending-reboot"
    assert "bc250-acpi.cpio" not in host.read(kernel_args.STEAMOS_GRUB_OUTPUT)
    for name in (acpi.STEAMOS_PAYLOAD, acpi.STEAMOS_DROPIN, acpi.STEAMOS_KEEP, f"{STATE}/acpi.json"):
        assert not host.path(name).exists(), name


def test_steamos_menu_is_left_alone_when_grub_ignores_the_early_initrd(sandbox):
    host = sandbox.host
    original = _steamos_acpi(sandbox, honours_early_initrd=False)
    with pytest.raises(SetupError, match="left as it was"):
        acpi.install(host)
    assert host.read(kernel_args.STEAMOS_GRUB_OUTPUT) == original.strip()
    for name in (acpi.STEAMOS_PAYLOAD, acpi.STEAMOS_DROPIN, acpi.STEAMOS_KEEP,
                 kernel_args.STEAMOS_GRUB_STAGED, f"{STATE}/acpi.json"):
        assert not host.path(name).exists(), name


def test_steamos_update_that_replaced_boot_is_repaired(sandbox):
    host = sandbox.host
    _steamos_acpi(sandbox)
    acpi.install(host)
    # A SteamOS update: a new /boot without the archive, a menu regenerated
    # from the kept drop-in, and a new boot.
    host.path(acpi.STEAMOS_PAYLOAD).unlink()
    sandbox.put(kernel_args.STEAMOS_GRUB_OUTPUT, _steamos_acpi_menu())
    sandbox.put("/proc/sys/kernel/random/boot_id", "boot-two")
    assert acpi.status(host, cached=False)["status"] == "needs-repair"
    summary = acpi.installation_summary({"status": "needs-repair", "installed": True})
    assert summary[0] == "REPAIR REQUIRED"

    assert acpi.update(host)["status"] == "pending-reboot"
    assert host.path(acpi.STEAMOS_PAYLOAD).read_bytes() == archive()
    assert "/boot/bc250-acpi.cpio" in host.read(kernel_args.STEAMOS_GRUB_OUTPUT)


def test_steamos_installation_whose_journal_was_lost_is_still_ours(sandbox):
    host = sandbox.host
    _steamos_acpi(sandbox)
    acpi.install(host)
    host.path(f"{STATE}/acpi.json").unlink()
    data = acpi.status(host, cached=False)
    # Without the journal there is no telling whether this boot predates it.
    assert data["installed"] and data["status"] == "not-active"
    acpi.uninstall(host)
    assert not host.path(acpi.STEAMOS_DROPIN).exists()
    assert not host.path(acpi.STEAMOS_PAYLOAD).exists()


@pytest.mark.parametrize("foreign", [
    "/etc/default/grub.d/bc250-acpi.cfg", "/boot/acpi_override.cpio", "early-initrd",
])
def test_steamos_never_stacks_on_another_toolkits_tables(sandbox, foreign):
    host = sandbox.host
    _steamos_acpi(sandbox)
    if foreign == "early-initrd":
        sandbox.put("/etc/default/grub.d/50-mine.cfg", 'GRUB_EARLY_INITRD_LINUX_CUSTOM="x.cpio"\n')
    else:
        sandbox.put(foreign, "keyboardspecialist")
    data = acpi.status(host, cached=False)
    assert not data["available"]
    with pytest.raises(SetupError):
        acpi.install(host)
    assert not host.path(acpi.STEAMOS_PAYLOAD).exists()


def test_acpi_accepts_tab_separated_grub_commands(sandbox):
    sandbox.grub()
    grub = sandbox.grub_original.replace(" linux ", " linux\t").replace(" initrd ", " initrd\t")
    sandbox.put(acpi.GRUB_OUTPUT, grub)

    result = acpi.status(sandbox.host)

    assert result["available"]
    assert result["backend"] == "grub"


@pytest.mark.parametrize("obstacle", ["secureboot", "lockdown", "uki", "foreign", "kernel", "fedora", "unknown"])
def test_acpi_rejects_unqualified_hosts_without_writes(sandbox, obstacle):
    sandbox.systemd_boot()
    host = sandbox.host
    if obstacle == "secureboot":
        sandbox.put("/sys/firmware/efi/efivars/SecureBoot-test", b"\0\0\0\0\1")
    elif obstacle == "lockdown":
        sandbox.put("/sys/kernel/security/lockdown", "none [integrity] confidentiality")
    elif obstacle == "uki":
        sandbox.efi("LoaderEntrySelected", "arch.efi")
    elif obstacle == "foreign":
        sandbox.put("/etc/initcpio/acpi_override/other.aml", b"custom")
    elif obstacle == "kernel":
        sandbox.put("/proc/config.gz", gzip.compress(b"# CONFIG_ACPI_TABLE_UPGRADE is not set"))
    elif obstacle == "fedora":
        sandbox.put("/etc/os-release", "ID=fedora")
    else:
        sandbox.put("/sys/firmware/acpi/tables/SSDT1", sandbox.table(revision=2))
    assert not acpi.status(host)["available"]
    with pytest.raises(SetupError):
        acpi.install(host)
    assert not host.path(STATE).exists()


def test_acpi_failed_bootctl_rolls_back_its_files(sandbox):
    sandbox.systemd_boot()
    sandbox.fail = lambda args: args[0] == "bootctl"
    with pytest.raises(SetupError):
        acpi.install(sandbox.host)
    assert not sandbox.host.path("/boot/bc250-acpi.cpio").exists()
    assert sandbox.host.path("/boot/loader/entries/arch.conf").exists()
    assert not sandbox.host.state("acpi")


def test_acpi_accepts_firmware_that_does_not_implement_secure_boot(sandbox):
    sandbox.systemd_boot()
    for path in sandbox.host.path("/sys/firmware/efi/efivars").glob("SecureBoot-*"):
        path.unlink()
    assert acpi.status(sandbox.host)["available"]


def test_acpi_reports_chainloaded_uki_instead_of_secure_boot(sandbox):
    sandbox.grub()
    sandbox.host.path("/sys/firmware/efi/efivars").mkdir(parents=True)
    sandbox.efi("StubInfo", "systemd-stub 261")
    sandbox.efi("LoaderImageIdentifier", r"\EFI\Linux\arch-linux.efi")
    result = acpi.status(sandbox.host)
    assert not result["available"]
    assert "EFI/UKI" in result["reason"]
    assert "Secure Boot" not in result["reason"]
    requirements = {item["id"]: item for item in result["requirements"]}
    assert not requirements["boot"]["passed"]
    assert "external initramfs" in requirements["boot"]["resolution"]
    assert requirements["secure-boot"]["passed"]


def test_acpi_requirement_report_explains_every_result_and_links_upstream(sandbox):
    sandbox.systemd_boot()
    result = acpi.status(sandbox.host)
    report = acpi.requirements_report(result)
    assert "BC250 ACPI FIX · COMPATIBILITY CHECK" in report
    assert "✓ Hardware and system:" in report
    assert "READY · 8/8 requirements passed" in report
    assert "The ACPI fix is not installed. Installation is available." in report
    assert "Read-only inspection" in report
    assert acpi.UPSTREAM_URL in report


def test_acpi_requirement_report_gives_novice_fixes_for_blocked_host(sandbox):
    sandbox.grub()
    sandbox.host.path("/sys/firmware/efi/efivars").mkdir(parents=True)
    sandbox.efi("StubInfo", "systemd-stub 261")
    sandbox.efi("LoaderImageIdentifier", r"\EFI\Linux\arch-linux.efi")
    result = acpi.status(sandbox.host)
    report = acpi.requirements_report(result)
    assert "BLOCKED · 7/8 requirements passed" in report
    assert "✕ Boot layout:" in report
    assert "WHAT YOU NEED TO FIX" in report
    assert "Keep the current UKI as a recovery option" in report
    assert "Resolve the compatibility issues before installing." in " ".join(report.replace("│", " ").split())


@pytest.mark.parametrize("state,verdict,detail", [
    ("active", "ACTIVE", "installed and active. No installation is needed."),
    ("pending-reboot", "REBOOT REQUIRED", "Reboot to activate it"),
    ("not-active", "NOT ACTIVE", "Boot the BC250 ACPI entry"),
    ("incomplete", "INCOMPLETE", "uninstall before retrying"),
])
def test_acpi_report_distinguishes_installed_states(sandbox, state, verdict, detail):
    sandbox.grub()
    acpi.install(sandbox.host)
    if state == "active":
        sandbox.load_acpi_tables()
    elif state == "not-active":
        sandbox.put("/proc/sys/kernel/random/boot_id", "boot-two")
    elif state == "incomplete":
        sandbox.host.save("acpi", sandbox.host.state("acpi") | {"phase": "incomplete"})

    result = acpi.check(sandbox.host)
    report = acpi.requirements_report(result)

    assert result["installed"] and result["status"] == state
    assert f"{verdict} · 8/8 requirements passed" in report
    assert detail in " ".join(report.replace("│", " ").split())
    assert "READY" not in report
    assert "Installation is available" not in report


def test_acpi_report_keeps_active_state_when_compatibility_changes(sandbox):
    sandbox.grub()
    acpi.install(sandbox.host)
    sandbox.load_acpi_tables()
    sandbox.put("/proc/config.gz", gzip.compress(b"CONFIG_ACPI_TABLE_UPGRADE=n\n"))

    result = acpi.check(sandbox.host)
    report = acpi.requirements_report(result)

    assert not result["available"]
    assert "ACTIVE · 7/8 requirements passed" in report
    assert "installed and active" in report
    assert "✕ Kernel ACPI support:" in report


def test_acpi_report_does_not_offer_installation_over_external_fix(sandbox):
    sandbox.grub()
    sandbox.load_acpi_tables()

    result = acpi.check(sandbox.host)
    report = acpi.requirements_report(result)

    assert not result["installed"] and result["status"] == "managed-elsewhere"
    assert "MANAGED EXTERNALLY" in report
    assert "Do not install a second fix." in " ".join(report.replace("│", " ").split())
    assert "The ACPI fix is not installed" not in report


def test_acpi_check_terminal_ends_with_installed_state(sandbox, monkeypatch, capsys):
    sandbox.grub()
    acpi.install(sandbox.host)
    sandbox.load_acpi_tables()
    helper = runpy.run_path(str(LIB / "bc250-system-setup-helper"))

    class TrustedPath(type(LIB)):
        def stat(self, **kwargs):
            info = super().stat(**kwargs)
            return SimpleNamespace(st_uid=0, st_mode=info.st_mode & ~0o022)

    monkeypatch.setitem(helper["main"].__globals__, "Path", TrustedPath)
    monkeypatch.setattr(os, "geteuid", lambda: 0)
    monkeypatch.setattr(sys.modules["system_setup_common"], "Host", lambda: sandbox.host)
    monkeypatch.setattr(sys, "argv", ["bc250-system-setup-helper", "acpi-check"])

    assert helper["main"]() == 0
    output = capsys.readouterr().out
    assert "ACTIVE · 8/8 requirements passed" in output
    assert output.rstrip().endswith("The ACPI fix is installed and active. No installation is needed.")
    assert "ACPI installation is available" not in output


def test_acpi_modified_payload_is_preserved(sandbox):
    sandbox.systemd_boot()
    acpi.install(sandbox.host)
    sandbox.put("/boot/bc250-acpi.cpio", b"changed")
    with pytest.raises(SetupError, match="Modified"):
        acpi.uninstall(sandbox.host)
    assert sandbox.host.read("/boot/bc250-acpi.cpio") == "changed"
    assert sandbox.host.state("acpi")


def _payload_tables() -> dict[str, bytes]:
    raw, offset, tables = archive(), 0, {}
    while offset + 110 <= len(raw):
        header = raw[offset:offset + 110]
        length, namesize = int(header[54:62], 16), int(header[94:102], 16)
        if raw[offset + 110:offset + 110 + namesize - 1] == b"TRAILER!!!":
            break
        start = (offset + 110 + namesize + 3) & ~3
        data = raw[start:start + length]
        offset = (start + length + 3) & ~3
        if length:
            tables[data[16:24].decode("ascii").strip("\0 ")] = data
    return tables


def test_payload_is_v111_without_the_c3_idle_state():
    import acpi_payload

    assert acpi_payload.VERSION == "1.1.1"
    tables = _payload_tables()
    assert set(tables) == {"AMD CPU", "PSTATES", "STUBS"}
    # v1.1.0 published C3 at the idle register 0x415 and froze the board.
    assert b"\x15\x04\x00\x00\x00\x00\x00\x00" not in tables["AMD CPU"]
    assert b"\x14\x04\x00\x00\x00\x00\x00\x00" in tables["AMD CPU"], "C2 stays"
    assert SHA256 not in acpi_payload.SUPERSEDED
    assert hashlib.sha256(tables["AMD CPU"]).hexdigest() not in acpi_payload.SUPERSEDED_CPU_TABLES


OLD_PAYLOAD = b"07070100 an earlier pinned ACPI payload"


def _older_install(sandbox, monkeypatch) -> str:
    """A GRUB installation made by an earlier release that pinned OLD_PAYLOAD."""
    sandbox.grub()
    acpi.install(sandbox.host)
    old = hashlib.sha256(OLD_PAYLOAD).hexdigest()
    monkeypatch.setattr(acpi, "SUPERSEDED", {old: "1.1.0"})
    sandbox.put("/boot/bc250-acpi.cpio", OLD_PAYLOAD)
    sandbox.host.save("acpi", sandbox.host.state("acpi") | {"sha256": old})
    return old


def test_acpi_installation_of_an_earlier_release_offers_the_update(sandbox, monkeypatch):
    _older_install(sandbox, monkeypatch)

    result = acpi.check(sandbox.host)
    report = acpi.requirements_report(result)

    assert result["installed"] and result["status"] == "outdated"
    assert result["update_available"] and result["installed_version"] == "1.1.0"
    assert "UPDATE AVAILABLE" in report
    assert "Use Update correction to install v1.1.1" in " ".join(report.replace("│", " ").split())


def test_acpi_update_replaces_only_the_payload(sandbox, monkeypatch):
    _older_install(sandbox, monkeypatch)
    host = sandbox.host
    entry = host.path(acpi.GRUB_SCRIPT).read_bytes()
    config = host.path(acpi.GRUB_CONFIG).read_bytes()
    calls = len(sandbox.calls)

    result = acpi.update(host)

    assert host.path("/boot/bc250-acpi.cpio").read_bytes() == archive()
    assert host.state("acpi")["sha256"] == SHA256
    assert result["status"] == "pending-reboot"
    assert host.path(acpi.GRUB_SCRIPT).read_bytes() == entry
    assert host.path(acpi.GRUB_CONFIG).read_bytes() == config
    assert not [call for call in sandbox.calls[calls:] if call[0] in {"grub-mkconfig", "bootctl"}], \
        "no bootloader command runs"
    sandbox.load_acpi_tables()
    assert acpi.check(host)["status"] == "active"
    assert acpi.uninstall(host)["status"] == "removed-pending-reboot"


def test_acpi_update_refuses_a_modified_payload_and_a_current_one(sandbox, monkeypatch):
    _older_install(sandbox, monkeypatch)
    sandbox.put("/boot/bc250-acpi.cpio", b"changed")
    with pytest.raises(SetupError, match="Modified or missing"):
        acpi.update(sandbox.host)
    assert sandbox.host.read("/boot/bc250-acpi.cpio") == "changed"
    sandbox.put("/boot/bc250-acpi.cpio", OLD_PAYLOAD)
    acpi.update(sandbox.host)
    with pytest.raises(SetupError, match="already at v1.1.1"):
        acpi.update(sandbox.host)


def test_acpi_uninstall_accepts_an_earlier_pinned_payload(sandbox, monkeypatch):
    _older_install(sandbox, monkeypatch)
    assert acpi.uninstall(sandbox.host)["status"] == "removed-pending-reboot"
    assert not sandbox.host.path("/boot/bc250-acpi.cpio").exists()


def test_live_tables_of_an_earlier_release_are_recognised(sandbox, monkeypatch):
    sandbox.load_acpi_tables()
    old_cpu = sandbox.table(revision=2)
    for path in sandbox.host.path("/sys/firmware/acpi/tables").glob("SSDT*"):
        if path.read_bytes()[16:24].startswith(b"AMD CPU"):
            path.write_bytes(old_cpu)
    assert acpi.table_status(sandbox.host)[0] == "foreign"
    monkeypatch.setattr(acpi, "SUPERSEDED_CPU_TABLES", {hashlib.sha256(old_cpu).hexdigest(): "1.1.0"})
    assert acpi.table_status(sandbox.host)[0] == "outdated"
    # Not installed by Control Center: it is left to the tool that put it there.
    assert acpi.status(sandbox.host)["status"] == "managed-elsewhere"


def test_bridge_offers_the_acpi_update():
    from bc250cc.infrastructure.ipc.system_setup import command
    assert "bc250-system-setup-helper acpi-update" in command("acpi-update")


def test_desktop_acpi_check_cache_expires_after_reboot_and_never_authorizes_install(sandbox, monkeypatch):
    sandbox.systemd_boot()
    assert acpi.check(sandbox.host)["available"]
    monkeypatch.setattr(acpi.os, "geteuid", lambda: 1000)
    sandbox.put("/proc/config.gz", gzip.compress(b"CONFIG_ACPI_TABLE_UPGRADE=n"))
    assert acpi.status(sandbox.host)["cached_probe"]
    with pytest.raises(SetupError, match="ACPI_TABLE_UPGRADE"):
        acpi.install(sandbox.host)
    sandbox.put("/proc/sys/kernel/random/boot_id", "boot-two")
    assert not acpi.status(sandbox.host)["available"]


def test_bridge_rejects_arbitrary_arguments_and_uses_one_finite_helper():
    from bc250cc.infrastructure.ipc.system_setup import command
    assert command("memory-apply", "swap-16", 8).count("sudo ") == 1
    for action, policy, ttm in (("sh", "preserve", 0), ("memory-apply", "$(id)", 0), ("memory-apply", "preserve", True)):
        with pytest.raises(ValueError):
            command(action, policy, ttm)


def test_eight_core_telemetry_repair_is_persistent_and_reversible_on_limine(
    sandbox,
):
    sandbox.eight_cores()
    original = 'KERNEL_CMDLINE[default]+="quiet splash"\n'
    sandbox.put(telemetry.LIMINE_CONFIG, original)

    before = telemetry.status(sandbox.host)
    assert before["required"] and before["available"]
    assert before["backend"] == "limine"

    applied = telemetry.apply(sandbox.host)
    assert applied["status"] == "pending-reboot"
    assert telemetry.ARGUMENT in sandbox.host.read(telemetry.LIMINE_CONFIG)
    assert ("limine-mkinitcpio",) in sandbox.calls

    # A user may edit another Limine setting before deciding to undo the
    # repair.  Restore must remove only this application's managed block.
    sandbox.put(
        telemetry.LIMINE_CONFIG,
        sandbox.host.read(telemetry.LIMINE_CONFIG) + 'TIMEOUT=5\n',
    )
    restored = telemetry.restore(sandbox.host)
    assert restored["status"] == "removed-pending-reboot"
    assert sandbox.host.read(telemetry.LIMINE_CONFIG) == original.rstrip() + "\nTIMEOUT=5"
    assert not sandbox.host.path(f"{STATE}/telemetry.json").exists()


def test_eight_core_telemetry_repair_uses_a_managed_grub_dropin(sandbox):
    sandbox.eight_cores()
    sandbox.grub()

    applied = telemetry.apply(sandbox.host)
    assert applied["backend"] == "grub"
    dropin = sandbox.host.read(telemetry.GRUB_DROPIN)
    assert dropin.startswith(MARKER.strip())
    assert telemetry.ARGUMENT in dropin

    telemetry.restore(sandbox.host)
    assert not sandbox.host.path(telemetry.GRUB_DROPIN).exists()
    assert "GRUB_DEFAULT=0" in sandbox.host.read(telemetry.GRUB_CONFIG)


def test_eight_core_repair_refuses_other_core_topologies(sandbox):
    sandbox.eight_cores()
    for cpu in range(8, 16):
        sandbox.put(
            f"/sys/devices/system/cpu/cpu{cpu}/topology/core_id",
            str((cpu - 8) // 2),
        )
    sandbox.put(telemetry.LIMINE_CONFIG, 'KERNEL_CMDLINE[default]+="quiet"\n')

    with pytest.raises(SetupError, match="Eight physical"):
        telemetry.apply(sandbox.host)


def test_a_kernel_without_the_legacy_parameter_is_never_offered_the_repair(sandbox):
    """linux-cachyos-bc250 removed cs_legacy_8core_metrics on 2026-09-17."""
    sandbox.eight_cores()
    sandbox.host.path(telemetry.PARAMETER).unlink()
    sandbox.put(telemetry.LIMINE_CONFIG, 'KERNEL_CMDLINE[default]+="quiet"\n')

    status = telemetry.status(sandbox.host)
    assert not status["parameter_available"]
    assert not status["required"] and not status["available"]
    with pytest.raises(SetupError, match="SMU Reporting Patch"):
        telemetry.apply(sandbox.host)
    assert telemetry.ARGUMENT not in sandbox.host.read(telemetry.LIMINE_CONFIG)


def test_a_journal_whose_boot_change_was_wiped_by_a_system_update_does_not_block_the_repair(sandbox):
    """SteamOS 3.9.10 rewrote the boot entries: the journal outlived the argument."""
    sandbox.eight_cores()
    sandbox.put(telemetry.LIMINE_CONFIG, 'KERNEL_CMDLINE[default]+="quiet"\n')
    telemetry.apply(sandbox.host)
    # An image update regenerates the boot configuration without the argument.
    sandbox.put(telemetry.LIMINE_CONFIG, 'KERNEL_CMDLINE[default]+="quiet"\n')
    assert sandbox.host.path(f"{STATE}/telemetry.json").exists()
    assert not telemetry.status(sandbox.host)["configured"]

    applied = telemetry.apply(sandbox.host)

    assert applied["configured"] and applied["reboot_required"]
    assert telemetry.ARGUMENT in sandbox.host.read(telemetry.LIMINE_CONFIG)
    assert sandbox.host.state("telemetry")["backend"] == "limine"


def test_a_stale_journal_on_grub_does_not_block_the_repair(sandbox):
    """SteamOS boots through GRUB: the real case behind the 3.9.10 report."""
    sandbox.eight_cores()
    sandbox.grub()
    telemetry.apply(sandbox.host)
    # The update dropped the managed drop-in; the journal stayed behind.
    sandbox.host.remove_managed(telemetry.GRUB_DROPIN)
    assert sandbox.host.path(f"{STATE}/telemetry.json").exists()
    status = telemetry.status(sandbox.host)
    assert not status["configured"] and status["available"]

    applied = telemetry.apply(sandbox.host)

    assert applied["status"] == "pending-reboot" and applied["reboot_required"]
    assert telemetry.ARGUMENT in sandbox.host.read(telemetry.GRUB_DROPIN)
    assert sandbox.host.state("telemetry") == {"backend": "grub"}
    # The fresh journal still lets the owner undo it.
    telemetry.restore(sandbox.host)
    assert not sandbox.host.path(telemetry.GRUB_DROPIN).exists()
    assert not sandbox.host.path(f"{STATE}/telemetry.json").exists()


def test_an_unreadable_journal_does_not_block_the_repair_either(sandbox):
    sandbox.eight_cores()
    sandbox.grub()
    sandbox.put(f"{STATE}/telemetry.json", "{not json")

    applied = telemetry.apply(sandbox.host)

    assert applied["reboot_required"]
    assert sandbox.host.state("telemetry") == {"backend": "grub"}


def test_a_change_waiting_for_its_reboot_keeps_its_journal(sandbox):
    sandbox.eight_cores()
    sandbox.grub()
    telemetry.apply(sandbox.host)
    journal = sandbox.host.read(f"{STATE}/telemetry.json")
    calls = len(sandbox.calls)

    again = telemetry.apply(sandbox.host)

    assert again["status"] == "pending-reboot"
    assert sandbox.host.read(f"{STATE}/telemetry.json") == journal
    assert len(sandbox.calls) == calls  # nothing was regenerated a second time


def test_a_repair_left_from_an_older_kernel_does_not_wait_for_a_reboot_forever(sandbox):
    sandbox.eight_cores()
    sandbox.put(telemetry.LIMINE_CONFIG, 'KERNEL_CMDLINE[default]+="quiet"\n')
    telemetry.apply(sandbox.host)
    assert telemetry.status(sandbox.host)["reboot_required"]

    # The kernel was updated to one without the parameter.
    sandbox.host.path(telemetry.PARAMETER).unlink()
    status = telemetry.status(sandbox.host)
    assert status["status"] == "obsolete"
    assert not status["reboot_required"]
    # Restore still removes the managed block it left behind.
    telemetry.restore(sandbox.host)
    assert telemetry.ARGUMENT not in sandbox.host.read(telemetry.LIMINE_CONFIG)


def test_eight_core_telemetry_repair_uses_rpm_ostree_kargs(sandbox):
    sandbox.eight_cores()
    sandbox.put("/etc/os-release", "ID=bazzite\nID_LIKE=fedora\n")
    sandbox.put("/run/ostree-booted", "")

    applied = telemetry.apply(sandbox.host)
    assert applied["backend"] == "rpm-ostree"
    assert telemetry.ARGUMENT in sandbox.kargs.split()

    telemetry.restore(sandbox.host)
    assert telemetry.ARGUMENT not in sandbox.kargs.split()


class FakeCmosPort:
    """Simulates /dev/port index/data seek+read/write semantics for CMOS."""

    def __init__(self, bank: bytes):
        self.memory = bytearray(256)
        self.memory[vram.BANK_OFFSET:vram.BANK_OFFSET + len(bank)] = bank
        self.position = None
        self.index = None
        self.closed = False

    def seek(self, position):
        self.position = position

    def write(self, data):
        if self.position == vram.INDEX_PORT:
            self.index = data[0]
        elif self.position == vram.DATA_PORT:
            self.memory[self.index] = data[0]
        else:
            raise AssertionError(f"unexpected write to port {self.position}")

    def read(self, size):
        if self.position != vram.DATA_PORT:
            raise AssertionError(f"unexpected read from port {self.position}")
        return bytes((self.memory[self.index],))

    def close(self):
        self.closed = True

    def bank(self) -> bytes:
        return bytes(self.memory[vram.BANK_OFFSET:vram.BANK_OFFSET + vram.BANK_SIZE])


def _stock_bank(uma_size_mb=512):
    # Signature/checksum placeholders (ABL-written), realistic timing straps,
    # and the UMA_SIZE word this suite overwrites.
    bank = bytearray(vram.BANK_SIZE)
    bank[0:4] = (0x4C424124).to_bytes(4, "little")  # ABL_SIGNATURE
    bank[6] = 0xC2  # ClockSpeed low byte, left untouched by VRAM writes
    bank[8:20] = bytes(range(8, 20))  # distinct timing bytes to prove they survive
    bank[vram.UMA_SIZE_OFFSET:vram.UMA_SIZE_OFFSET + 2] = uma_size_mb.to_bytes(2, "little")
    return bytes(bank)


def test_vram_unsupported_without_bc250_or_devport(sandbox):
    sandbox.host.path("/dev/port").unlink()
    data = vram.status(sandbox.host)
    assert not data["supported"]
    assert "/dev/port" in data["reason"]

    sandbox.put("/dev/port", b"")
    sandbox.put("/sys/bus/pci/devices/0000:01:00.0/device", "0x1234")
    data = vram.status(sandbox.host)
    assert not data["supported"]
    assert "BC-250" in data["reason"]


def test_vram_read_reports_current_size_without_writing(sandbox):
    port = FakeCmosPort(_stock_bank(uma_size_mb=640))
    result = vram.read(sandbox.host, port_open=lambda: port)
    assert result == {"supported": True, "uma_size_mb": 640}
    assert port.bank() == _stock_bank(uma_size_mb=640)
    assert port.closed


def test_vram_apply_aligns_size_and_preserves_every_other_byte(sandbox):
    original = _stock_bank(uma_size_mb=256)
    port = FakeCmosPort(original)

    result = vram.apply(sandbox.host, 517, port_open=lambda: port)

    assert result == {"supported": True, "applied_uma_size_mb": 512}
    written = port.bank()
    assert written[vram.UMA_SIZE_OFFSET:vram.UMA_SIZE_OFFSET + 2] == (512).to_bytes(2, "little")
    # Every timing/clock byte outside the touched header is byte-for-byte identical.
    assert written[vram.CHECKSUM_FIELD_OFFSET:vram.UMA_SIZE_OFFSET] == original[vram.CHECKSUM_FIELD_OFFSET:vram.UMA_SIZE_OFFSET]
    assert written[0:4] == vram.SIGNATURE.to_bytes(4, "little")
    expected_checksum = sum(written[vram.CHECKSUM_FIELD_OFFSET:]) & 0xFFFF
    assert written[4:6] == expected_checksum.to_bytes(2, "little")


# 2048 (and anything that aligns down to it) can stop Linux from booting on a
# BC-250; 12288 is the largest split the documentation lists.
@pytest.mark.parametrize("uma_size_mb", [0, 255, 2048, 2055, 12289, 16384, 100000, "512"])
def test_vram_apply_rejects_out_of_range_requests_without_opening_port(sandbox, uma_size_mb):
    def fail_open():
        raise AssertionError("must not touch hardware for an invalid request")

    with pytest.raises(SetupError):
        vram.apply(sandbox.host, uma_size_mb, port_open=fail_open)


def test_vram_apply_refuses_when_unsupported(sandbox):
    sandbox.host.path("/dev/port").unlink()
    with pytest.raises(SetupError, match="/dev/port"):
        vram.apply(sandbox.host, 512, port_open=lambda: FakeCmosPort(_stock_bank()))


def test_bridge_rejects_vram_out_of_range_and_builds_the_uma_size_flag():
    from bc250cc.infrastructure.ipc.system_setup import command
    script = command("vram-apply", uma_size_mb=512)
    assert "--uma-size 512" in script
    assert script.count("sudo ") == 1
    for uma_size_mb in (0, 255, 2048, 2055, 12289, 16384, "512"):
        with pytest.raises(ValueError):
            command("vram-apply", uma_size_mb=uma_size_mb)
    assert "--uma-size 12288" in command("vram-apply", uma_size_mb=12288)


# ------------------------------------------------ memory profiles, hardened


def _zswap_knobs(sandbox, compressor="lzo", pool="20", zpool="zbud", shrinker="N"):
    base = memory.ZSWAP_PARAMETERS
    sandbox.put(f"{base}/compressor", compressor)
    sandbox.put(f"{base}/max_pool_percent", pool)
    sandbox.put(f"{base}/zpool", zpool)
    sandbox.put(f"{base}/shrinker_enabled", shrinker)
    for key, value in (("swappiness", "60"), ("page-cluster", "3"),
                       ("watermark_boost_factor", "15000"), ("watermark_scale_factor", "10")):
        sandbox.put(f"{memory.VM}/{key}", value)


@pytest.mark.parametrize(("key", "value"), [
    ("vm../etc/passwd", "1"), ("vm.swappiness", "201"), ("vm.swappiness", "09"),
    ("vm.swappiness", True), ("vm.page-cluster", "4"), ("vm.watermark_boost_factor", "-1"),
    ("vm.watermark_scale_factor", "0"), ("zswap.shrinker_enabled", "0"),
    ("zswap.compressor", "lz4;id"), ("zswap.max_pool_percent", "9"),
    ("zswap.accept_threshold_percent", "101"), ("zswap.accept_threshold_percent", "５０"),
    ("restore", "1"),
])
def test_invalid_memory_parameters_are_rejected_at_both_boundaries(sandbox, key, value):
    from bc250cc.infrastructure.ipc.system_setup import command

    _zswap_knobs(sandbox)
    memory.apply(sandbox.host, "zswap-16")
    before = sandbox.host.state("memory")
    with pytest.raises(ValueError):
        command("memory-tune", parameter=key, value=value)
    with pytest.raises(SetupError):
        memory.tune(sandbox.host, key, value)
    assert sandbox.host.state("memory") == before


@pytest.mark.parametrize("system", ["systemd", "openrc", "steamos"])
def test_memory_overrides_survive_boot_and_both_resets(sandbox, system):
    host = sandbox.host
    if system == "openrc":
        sandbox.put("/run/openrc/softlevel", "default")
    elif system == "steamos":
        sandbox.put("/etc/os-release", STEAMOS_RELEASE)
    _zswap_knobs(sandbox)
    sandbox.put(f"{memory.ZSWAP_PARAMETERS}/accept_threshold_percent", "90")
    memory.apply(host, "zswap-32")
    changes = {
        "zswap.shrinker_enabled": "N", "zswap.compressor": "zstd",
        "zswap.max_pool_percent": "30", "zswap.accept_threshold_percent": "75",
        "vm.swappiness": "120", "vm.page-cluster": "2",
        "vm.watermark_boost_factor": "0", "vm.watermark_scale_factor": "50",
    }
    for key, value in changes.items():
        memory.tune(host, key, value)
    assert "vm.swappiness = 120" in host.read(memory.SYSCTL)
    if system == "steamos":
        assert "shrinker_enabled - - - - N" in host.read(memory.STEAMOS_ZSWAP_TMPFILES)
    _zswap_knobs(sandbox, shrinker="Y")
    sandbox.put(f"{memory.ZSWAP_PARAMETERS}/accept_threshold_percent", "90")
    memory.boot(host)
    rows = {row["key"]: row for row in memory.status(host)["advanced"]["rows"]}
    for key, value in changes.items():
        assert rows[key]["live"] == rows[key]["configured"] == value
    memory.tune(host, "restore")
    assert host.read(f"{memory.ZSWAP_PARAMETERS}/shrinker_enabled") == "Y"
    assert host.read(f"{memory.ZSWAP_PARAMETERS}/max_pool_percent") == ("10" if system == "steamos" else "25")
    assert host.read(f"{memory.VM}/swappiness") == "100"
    assert not memory.status(host)["advanced"]["overridden"]
    memory.apply(host, "restore")
    assert host.read(f"{memory.VM}/swappiness") == "60"
    assert host.read(f"{memory.ZSWAP_PARAMETERS}/shrinker_enabled") == "N"


def test_disk_swap_allows_only_vm_tuning_and_keeps_foreign_settings(sandbox):
    _zswap_knobs(sandbox)
    host = sandbox.host
    memory.apply(host, "swap-16")
    with pytest.raises(SetupError):
        memory.tune(host, "zswap.shrinker_enabled", "N")
    sandbox.put(memory.SYSCTL, "vm.swappiness = 30")
    with pytest.raises(SetupError):
        memory.tune(host, "vm.swappiness", "120")
    assert host.read(memory.SYSCTL) == "vm.swappiness = 30"
    assert host.read(f"{memory.VM}/swappiness") == "60"
    host.path(memory.SYSCTL).unlink()
    memory.tune(host, "vm.swappiness", "120")
    assert host.read(f"{memory.VM}/swappiness") == "120"
    memory.tune(host, "restore")
    assert host.read(f"{memory.VM}/swappiness") == "60"
    assert not host.path(memory.SYSCTL).exists()


def test_memory_tuning_failure_restores_state_and_live_values(sandbox, monkeypatch):
    host = sandbox.host
    _zswap_knobs(sandbox)
    memory.apply(host, "zswap-16")
    before = host.state("memory")
    original = host.parameter

    def fail_after_write(path, value):
        original(path, value)
        if value == "130":
            raise SetupError("Simulated failure")

    monkeypatch.setattr(host, "parameter", fail_after_write)
    with pytest.raises(SetupError):
        memory.tune(host, "vm.swappiness", "130")
    assert host.state("memory") == before
    assert host.read(f"{memory.VM}/swappiness") == "100"
    assert "vm.swappiness = 100" in host.read(memory.SYSCTL)


def test_bazzite_tuning_keeps_original_kargs_and_restores_vm(sandbox):
    host = sandbox.host
    _zswap_knobs(sandbox, shrinker="Y")
    sandbox.put("/etc/os-release", "ID=bazzite\nID_LIKE=fedora\n")
    sandbox.put("/run/ostree-booted", "")
    host.managed(memory.FOREIGN_ZRAM_MARKER, "")
    host.managed(memory.BAZZITE_ZSWAP_STATE, "zswap.shrinker_enabled=0\n")
    sandbox.kargs = "quiet zswap.enabled=1 zswap.shrinker_enabled=y"
    memory.tune(host, "zswap.shrinker_enabled", "N")
    assert "zswap.shrinker_enabled=N" in sandbox.kargs
    assert host.read(f"{memory.ZSWAP_PARAMETERS}/shrinker_enabled") == "Y"
    memory.tune(host, "vm.swappiness", "130")
    assert host.read(f"{memory.VM}/swappiness") == "130"
    memory.tune(host, "restore")
    assert sandbox.kargs == "quiet zswap.enabled=1 zswap.shrinker_enabled=y"
    assert host.read(f"{memory.VM}/swappiness") == "60"
    assert not host.path(memory.SYSCTL).exists()
    assert "zswap.shrinker_enabled=0" in host.read(memory.BAZZITE_ZSWAP_STATE)


def test_memory_page_shows_profile_and_stages_only_requested_changes(sandbox, qtbot):
    from apps.desktop.pages.additional_settings import AdditionalSettingsPage

    _zswap_knobs(sandbox)
    page = AdditionalSettingsPage(memory_only=True)
    qtbot.addWidget(page)
    panel = page.panel
    table = panel.memory_workspace.parameters
    requests = []
    page.dependency_action_requested.connect(requests.append)

    def refresh():
        panel._update_memory_controls({"system_setup": {
            "helper_available": True, "memory": memory.status(sandbox.host),
        }})

    refresh()
    assert not table.table.isHidden()
    current, profile, editor, apply = table.controls["zswap.shrinker_enabled"]
    assert not editor.isEnabled() and not apply.isEnabled()
    memory.apply(sandbox.host, "zswap-16")
    refresh()
    assert current.text() == profile.text() == editor.currentText() == "Y"
    editor.setCurrentText("N")
    refresh()
    assert editor.currentText() == "N"
    assert not requests
    apply.click()
    assert requests == [{"action": "memory_parameter", "parameter": "zswap.shrinker_enabled",
                         "value": "N", "reboot": False}]
    memory.tune(sandbox.host, "zswap.shrinker_enabled", "N")
    refresh()
    assert current.text() == "N" and profile.text() == "Y"
    table.restore.click()
    assert requests[-1]["parameter"] == "restore"


def test_zswap_is_tuned_before_it_is_enabled_and_restored_exactly(sandbox):
    _zswap_knobs(sandbox)
    memory.apply(sandbox.host, "zswap-16")

    base = memory.ZSWAP_PARAMETERS
    assert sandbox.host.read(f"{base}/compressor") == "lz4"
    assert sandbox.host.read(f"{base}/max_pool_percent") == "25"
    assert sandbox.host.read(f"{base}/zpool") == "zsmalloc"
    assert sandbox.host.read(f"{base}/shrinker_enabled") == "Y"
    assert sandbox.host.read(memory.ZSWAP) == "1"
    assert sandbox.host.read(f"{memory.VM}/swappiness") == "100"
    assert "vm.swappiness = 100" in sandbox.host.read(memory.SYSCTL)
    status = memory.status(sandbox.host)
    assert status["zswap_tuning"]["compressor"] == "lz4"
    assert status["sysctl_profile"] == "zswap"

    memory.apply(sandbox.host, "restore")

    assert sandbox.host.read(f"{base}/compressor") == "lzo"
    assert sandbox.host.read(f"{base}/max_pool_percent") == "20"
    assert sandbox.host.read(f"{base}/zpool") == "zbud"
    assert sandbox.host.read(f"{base}/shrinker_enabled") == "N"
    assert sandbox.host.read(memory.ZSWAP) == "N"
    assert sandbox.host.read(f"{memory.VM}/swappiness") == "60"
    assert not sandbox.host.path(memory.SYSCTL).exists()


def test_a_refused_compressor_falls_through_to_the_next_candidate(sandbox, monkeypatch):
    _zswap_knobs(sandbox)
    real = sandbox.host.parameter

    def kernel(name, value):
        if name.endswith("/compressor") and value == "lz4":
            raise SetupError("Kernel did not accept compressor")
        return real(name, value)

    monkeypatch.setattr(sandbox.host, "parameter", kernel)
    memory.apply(sandbox.host, "zswap-16")
    assert sandbox.host.read(f"{memory.ZSWAP_PARAMETERS}/compressor") == "zstd"


def test_boot_puts_the_zswap_tuning_back_after_the_module_reset(sandbox):
    _zswap_knobs(sandbox)
    memory.apply(sandbox.host, "zswap-16")
    # A reboot resets module parameters to the kernel's defaults.
    _zswap_knobs(sandbox)
    sandbox.put(memory.ZSWAP, "N")

    memory.boot(sandbox.host)

    assert sandbox.host.read(f"{memory.ZSWAP_PARAMETERS}/compressor") == "lz4"
    assert sandbox.host.read(f"{memory.ZSWAP_PARAMETERS}/max_pool_percent") == "25"
    assert sandbox.host.read(memory.ZSWAP) == "1"


def _reboot_after_zram_takeover(sandbox, initstate):
    """The zram module still creates zram0 once the foreign setup stands down."""
    _zswap_knobs(sandbox, compressor="zstd")
    sandbox.put(memory.ZSWAP, "N")
    sandbox.host.path("/sys/block/zram0/size").unlink()
    sandbox.put("/sys/block/zram0/initstate", initstate)


def test_boot_enables_zswap_beside_the_empty_zram0_the_module_leaves(sandbox):
    """CachyOS BC-250, 2026-09: bc250-memory-setup failed on every boot."""
    host = sandbox.host
    _cachyos_default_zram(sandbox)
    _zswap_knobs(sandbox)
    assert memory.apply(host, "zswap-16", takeover_zram=True)["zswap_pending"]
    _reboot_after_zram_takeover(sandbox, initstate="0")

    result = memory.boot(host)

    assert not result["zswap_pending"]
    assert host.read(memory.ZSWAP) == "1"
    assert host.read(f"{memory.ZSWAP_PARAMETERS}/compressor") == "lz4"
    assert host.read(f"{memory.ZSWAP_PARAMETERS}/max_pool_percent") == "25"


def test_boot_still_refuses_zswap_while_a_configured_zram_holds_a_disk(sandbox):
    host = sandbox.host
    _cachyos_default_zram(sandbox)
    _zswap_knobs(sandbox)
    memory.apply(host, "zswap-16", takeover_zram=True)
    _reboot_after_zram_takeover(sandbox, initstate="1")

    with pytest.raises(SetupError, match="ZRAM is active"):
        memory.boot(host)
    assert host.read(memory.ZSWAP) == "N"


def test_zram_profile_names_its_algorithm_and_tunes_in_memory_swap(sandbox):
    _zswap_knobs(sandbox)
    sandbox.put("/usr/lib/systemd/system-generators/zram-generator", "#!/bin/sh\n")
    sandbox.put("/proc/crypto", "name         : lzo-rle\n\nname         : zstd\n")
    memory.apply(sandbox.host, "zram")

    config = sandbox.host.read(memory.ZRAM)
    assert "zram-size = min(ram / 2, 4096)" in config
    assert "compression-algorithm = zstd" in config
    assert "fs-type = swap" in config
    assert sandbox.host.read(f"{memory.VM}/swappiness") == "180"
    assert sandbox.host.read(f"{memory.VM}/page-cluster") == "0"

    memory.apply(sandbox.host, "restore")
    assert sandbox.host.read(f"{memory.VM}/swappiness") == "60"
    assert sandbox.host.read(f"{memory.VM}/page-cluster") == "3"
    assert not sandbox.host.path(memory.SYSCTL).exists()


def test_steamos_zram_keeps_the_half_of_ram_its_image_uses(sandbox):
    _zswap_knobs(sandbox)
    sandbox.put("/etc/os-release", STEAMOS_RELEASE)
    sandbox.put("/usr/lib/systemd/system-generators/zram-generator", "#!/bin/sh\n")
    sandbox.put("/proc/crypto", "name         : lzo-rle\n\nname         : zstd\n")
    memory.apply(sandbox.host, "zram")

    config = sandbox.host.read(memory.ZRAM)
    # Capping it at 4 GiB would shrink SteamOS's own half-RAM zram.
    assert "zram-size = ram / 2\n" in config
    assert "compression-algorithm = zstd" in config
    assert "swap-priority = 100" in config


def test_zram_without_a_known_algorithm_keeps_the_kernel_default(sandbox):
    sandbox.put("/usr/lib/systemd/system-generators/zram-generator", "#!/bin/sh\n")
    memory.apply(sandbox.host, "zram")
    assert "compression-algorithm" not in sandbox.host.read(memory.ZRAM)


def test_swap_and_zswap_of_one_size_switch_directly_on_the_same_file(sandbox):
    _zswap_knobs(sandbox)
    memory.apply(sandbox.host, "swap-16")
    swapfile = memory.swap_paths(sandbox.host, sandbox.host.state("memory"))[1]
    assert memory.status(sandbox.host)["direct_switches"] == ["zswap-16"]
    before = len([call for call in sandbox.calls if call[0] == "mkswap"])

    memory.apply(sandbox.host, "zswap-16")
    assert sandbox.host.read(memory.ZSWAP) == "1"
    memory.apply(sandbox.host, "swap-16")
    assert sandbox.host.read(memory.ZSWAP) == "N"
    assert sandbox.host.read(f"{memory.VM}/swappiness") == "60"

    # Neither switch created, formatted or deactivated a swapfile.
    assert len([call for call in sandbox.calls if call[0] == "mkswap"]) == before
    assert not any(call[0] == "swapoff" for call in sandbox.calls)
    assert swapfile in memory.swaps(sandbox.host)
    with pytest.raises(SetupError, match="Restore the current"):
        memory.apply(sandbox.host, "swap-32")


def test_a_swapfile_the_kernel_refuses_is_removed_again(sandbox):
    sandbox.fail = lambda args: args[0] == "swapon"
    with pytest.raises(SetupError):
        memory.apply(sandbox.host, "swap-16")

    state = sandbox.host.state("memory")
    assert not state.get("owns_swap")
    assert not sandbox.host.path(memory.SWAP).exists()
    assert not sandbox.host.path(memory.SWAP_DIR).exists()
    assert state.get("phase") == "incomplete"


def test_btrfs_rebuilds_only_inactive_owned_cow_swap(sandbox, monkeypatch):
    sandbox.fs = "btrfs"
    memory.apply(sandbox.host, "swap-16")
    path = sandbox.host.path(memory.SWAP)
    original = path.stat().st_ino
    run = sandbox.host.runner

    def flags(*args, **kwargs):
        if args[0] == "lsattr":
            return "-------------" if args[-1] == memory.SWAP else "-------C-----"
        return run(*args, **kwargs)

    monkeypatch.setattr(sandbox.host, "runner", flags)
    state = sandbox.host.state("memory")
    memory.create_swap(sandbox.host, 16 * memory.GIB, state)
    assert path.stat().st_ino == original
    sandbox.host.run("swapoff", memory.SWAP)
    memory.create_swap(sandbox.host, 16 * memory.GIB, state)
    assert path.stat().st_ino != original
    assert memory.SWAP in memory.swaps(sandbox.host)


def test_btrfs_without_mkswapfile_uses_the_manual_nocow_sequence(sandbox):
    sandbox.fs = "btrfs"
    sandbox.fail = lambda args: args[:3] == ("btrfs", "filesystem", "mkswapfile")
    memory.apply(sandbox.host, "swap-16")

    commands = [call[0] if call[0] != "btrfs" else " ".join(call[:3]) for call in sandbox.calls]
    assert "chattr" in commands
    chattr = next(call for call in sandbox.calls if call[0] == "chattr")
    assert chattr[1] == "+C"
    assert commands.index("chattr") < commands.index("mkswap")
    assert memory.SWAP in memory.swaps(sandbox.host)


def test_a_swapfile_must_leave_a_proportional_reserve_free(sandbox, monkeypatch):
    monkeypatch.setattr(
        memory.shutil, "disk_usage",
        lambda path: SimpleNamespace(free=20 * memory.GIB, total=400 * memory.GIB),
    )
    # 16 GiB plus 5 % of a 400 GiB disk (20 GiB) does not fit in 20 GiB free.
    with pytest.raises(SetupError, match="must still leave 20 GiB free"):
        memory.apply(sandbox.host, "swap-16")
    assert not sandbox.host.path(memory.SWAP).exists()


def test_status_reports_the_live_kernel_memory_state(sandbox):
    _zswap_knobs(sandbox, compressor="zstd")
    sandbox.put("/sys/block/zram0/mm_stat", "4096000 1024000 1200000 0 0 0 0 0 0\n")
    sandbox.put("/sys/block/zram0/comp_algorithm", "lzo lzo-rle lz4 [zstd]\n")
    live = memory.status(sandbox.host)["live"]

    assert live["zswap"]["compressor"] == "zstd"
    assert live["vm"]["swappiness"] == "60"
    assert live["zram_devices"] == [{
        "name": "zram0", "algorithm": "zstd",
        "original_bytes": 4096000, "compressed_bytes": 1024000,
    }]
    assert live["swap_devices"][0]["path"] == "/dev/user-swap"


def test_a_foreign_sysctl_dropin_is_never_overwritten(sandbox):
    _zswap_knobs(sandbox)
    sandbox.put(memory.SYSCTL, "vm.swappiness = 10\n")
    with pytest.raises(SetupError, match="Foreign file preserved"):
        memory.apply(sandbox.host, "zswap-16")
    assert sandbox.host.read(memory.SYSCTL) == "vm.swappiness = 10"


def test_package_removal_is_told_exactly_what_to_restore_and_how(sandbox):
    """A bare "restore it first" left users stuck at pacman -R (2026-09)."""
    import runpy

    helper = runpy.run_path(str(LIB / "bc250-system-setup-helper"))
    sandbox.grub()
    host = sandbox.host
    memory.apply(host, "swap-16", 8)
    # A limit an earlier release re-applied through the boot service.
    state = host.state("memory")
    state.update(ttm_pages=8 * memory.GIB // os.sysconf("SC_PAGE_SIZE"), ttm_original="12345")
    host.save("memory", state)

    blockers, steps, commands = helper["uninstall_blockers"](host, memory, STATE)
    text = helper["uninstall_guidance"](blockers, steps, commands)
    assert any("16 GiB swapfile" in item and "(in use)" in item for item in blockers)
    assert any("TTM) set to 8 GiB" in item for item in blockers)
    assert "Memory & Swap > Restore > Apply" in text
    assert "memory-apply --policy restore --ttm -1" in text
    assert "acpi-uninstall" not in text  # only what is actually in place

    memory.apply(host, "restore", -1)
    assert helper["uninstall_blockers"](host, memory, STATE) == ([], [], [])


# --------------------------------------------------- kernel boot options


def test_kernel_options_use_a_grub_dropin_and_leave_the_main_file_alone(sandbox):
    sandbox.grub()
    main = sandbox.host.read(kernel_args.GRUB_CONFIG)
    assert kernel_args.status(sandbox.host)["backend"] == "grub"

    applied = kernel_args.apply(sandbox.host, ["nosmt"])
    dropin = sandbox.host.read(kernel_args.GRUB_DROPIN)
    assert dropin.startswith(MARKER.strip())
    assert 'GRUB_CMDLINE_LINUX_DEFAULT="${GRUB_CMDLINE_LINUX_DEFAULT} nosmt"' in dropin
    assert ("update-grub",) in sandbox.calls
    assert sandbox.host.read(kernel_args.GRUB_CONFIG) == main
    assert applied["arguments"]["nosmt"] == {
        "active": False, "managed": True, "configured": True, "external": False,
    }
    assert applied["reboot_required"]

    # Both at once, then back to none: the drop-in goes away entirely.
    kernel_args.apply(sandbox.host, ["nosmt", "mitigations=off"])
    assert "mitigations=off nosmt" in sandbox.host.read(kernel_args.GRUB_DROPIN)
    kernel_args.apply(sandbox.host, [])
    assert not sandbox.host.path(kernel_args.GRUB_DROPIN).exists()
    assert sandbox.host.read(kernel_args.GRUB_CONFIG) == main


def test_hiding_the_boot_messages_is_one_more_reversible_option(sandbox):
    """The RDSEED warning is a level 0 kernel message: loglevel=0 is the only level that hides it."""
    sandbox.grub()
    main = sandbox.host.read(kernel_args.GRUB_CONFIG)

    applied = kernel_args.apply(sandbox.host, ["loglevel=0"])
    dropin = sandbox.host.read(kernel_args.GRUB_DROPIN)
    assert 'GRUB_CMDLINE_LINUX_DEFAULT="${GRUB_CMDLINE_LINUX_DEFAULT} loglevel=0"' in dropin
    assert applied["arguments"]["loglevel=0"]["managed"] and applied["arguments"]["loglevel=0"]["configured"]
    assert "loglevel=0" in kernel_args.status(sandbox.host)["allowed"]

    kernel_args.apply(sandbox.host, [])
    assert not sandbox.host.path(kernel_args.GRUB_DROPIN).exists()
    assert sandbox.host.read(kernel_args.GRUB_CONFIG) == main


def test_one_boot_parameter_change_preserves_desktop_switches_and_mastag_values(sandbox):
    sandbox.grub()
    sandbox.put("/etc/os-release", "ID=cachyos\n")
    parameter = kernel_args.PARAMETER_DIRECTORY + "bc250_hdr10plus_vsif"
    sandbox.put(parameter, "")
    payload = "8b8490" + "12" * 24
    kernel_args.apply(sandbox.host, ["loglevel=0"])
    kernel_args.set_value(sandbox.host, kernel_args.HDR10PLUS, payload)
    state = kernel_args.toggle(sandbox.host, "nosmt", True)
    assert state["distro"] == "cachyos"
    assert state["backend"] == "grub"
    assert state["arguments"]["nosmt"]["managed"]
    assert state["arguments"]["loglevel=0"]["managed"]
    assert state["values"][kernel_args.HDR10PLUS]["configured"] == payload
    sandbox.host.path(parameter).unlink()
    state = kernel_args.toggle(sandbox.host, "nosmt", False)
    assert state["arguments"]["loglevel=0"]["managed"]
    assert state["values"][kernel_args.HDR10PLUS]["managed"] == payload
    assert not state["values"][kernel_args.HDR10PLUS]["supported"]
    state = kernel_args.set_value(sandbox.host, kernel_args.HDR10PLUS, None)
    assert state["values"][kernel_args.HDR10PLUS]["configured"] is None


def test_a_loglevel_set_outside_control_center_is_left_as_it_is(sandbox):
    sandbox.grub()
    sandbox.put("/proc/cmdline", "BOOT_IMAGE=/boot/vmlinuz-linux root=UUID=aaa-bbb rw quiet loglevel=0")
    item = kernel_args.status(sandbox.host)["arguments"]["loglevel=0"]
    assert item["external"] and not item["managed"]
    with pytest.raises(SetupError, match="already set outside Control Center"):
        kernel_args.apply(sandbox.host, ["loglevel=0"])


def test_an_option_being_removed_is_not_called_somebody_elses(sandbox):
    sandbox.grub()
    kernel_args.apply(sandbox.host, ["nosmt"])
    sandbox.put("/proc/cmdline", "BOOT_IMAGE=/boot/vmlinuz-linux root=UUID=aaa-bbb rw nosmt")
    kernel_args.apply(sandbox.host, [])
    item = kernel_args.status(sandbox.host)["arguments"]["nosmt"]
    assert item == {"active": True, "managed": False, "configured": False, "external": False}
    # After the reboot a different boot id and no nosmt: nothing left.
    sandbox.put("/proc/sys/kernel/random/boot_id", "boot-two")
    sandbox.put("/proc/cmdline", "BOOT_IMAGE=/boot/vmlinuz-linux root=UUID=aaa-bbb rw")
    assert not kernel_args.status(sandbox.host)["reboot_required"]


def test_an_option_set_by_the_owner_is_reported_and_never_edited(sandbox):
    sandbox.grub()
    sandbox.put(
        kernel_args.GRUB_CONFIG,
        "GRUB_DEFAULT=0\n# GRUB_CMDLINE_LINUX_DEFAULT=\"nosmt\"\nGRUB_CMDLINE_LINUX_DEFAULT='quiet mitigations=off'\n",
    )
    state = kernel_args.status(sandbox.host)["arguments"]
    assert state["mitigations=off"]["external"] is True
    assert state["nosmt"]["external"] is False  # a comment is not a setting
    with pytest.raises(SetupError, match="outside Control Center"):
        kernel_args.apply(sandbox.host, ["mitigations=off"])
    assert not sandbox.host.path(kernel_args.GRUB_DROPIN).exists()


def test_kernel_options_on_limine_are_one_removable_block(sandbox):
    original = 'TIMEOUT=5\nKERNEL_CMDLINE[default]+="quiet splash"\n'
    sandbox.put(kernel_args.LIMINE_CONFIG, original)
    kernel_args.apply(sandbox.host, ["mitigations=off", "nosmt"])
    text = sandbox.host.path(kernel_args.LIMINE_CONFIG).read_text()
    assert text.startswith(original.rstrip("\n"))
    assert 'KERNEL_CMDLINE[default]+=" mitigations=off nosmt"' in text
    assert ("limine-mkinitcpio",) in sandbox.calls
    kernel_args.apply(sandbox.host, [])
    assert sandbox.host.path(kernel_args.LIMINE_CONFIG).read_text() == original


def test_intel_iommu_flag_is_managed_for_eac_cmdline_checks(sandbox):
    """Fortnite's EAC Linux v2 launcher checks literally for intel_iommu=on even on AMD hardware."""
    flag = kernel_args.INTEL_IOMMU_ON
    sandbox.put(kernel_args.LIMINE_CONFIG, 'KERNEL_CMDLINE[default]+="quiet"\n')
    state = kernel_args.status(sandbox.host)
    assert flag in state["allowed"] and flag in state["arguments"]
    kernel_args.toggle(sandbox.host, flag, True)
    text = sandbox.host.read(kernel_args.LIMINE_CONFIG)
    assert flag in text
    kernel_args.toggle(sandbox.host, flag, False)
    assert flag not in sandbox.host.read(kernel_args.LIMINE_CONFIG)


def test_native_dynamic_uma_detects_runtime_state_and_respects_external_limine_config(sandbox):
    option = kernel_args.DYNAMIC_UMA
    sandbox.put(kernel_args.LIMINE_CONFIG, 'KERNEL_CMDLINE[default]+="quiet"\n')
    with pytest.raises(SetupError, match="no amdgpu.bc250_dynamic_uma parameter"):
        kernel_args.apply(sandbox.host, [option])

    parameter = kernel_args.PARAMETER_DIRECTORY + "bc250_dynamic_uma"
    sandbox.put(parameter, "0")
    staged = kernel_args.apply(sandbox.host, [option])
    assert staged["arguments"][option] == {
        "managed": True, "configured": True, "active": False, "external": False,
    }
    assert staged["reboot_required"]
    sandbox.put(parameter, "1")
    assert kernel_args.status(sandbox.host)["arguments"][option]["active"]
    assert kernel_args.apply(sandbox.host, [])["reboot_required"]

    external = f'KERNEL_CMDLINE[default]+="quiet {option}"\n'
    sandbox.put(kernel_args.BOOT_ID, "boot-two")
    sandbox.put(kernel_args.LIMINE_CONFIG, external)
    assert kernel_args.status(sandbox.host)["arguments"][option]["external"]
    with pytest.raises(SetupError, match="outside Control Center"):
        kernel_args.apply(sandbox.host, [option])
    assert sandbox.host.read(kernel_args.LIMINE_CONFIG) == external.strip()


def test_a_failed_limine_regeneration_puts_the_file_back(sandbox):
    original = 'TIMEOUT=5\n'
    sandbox.put(kernel_args.LIMINE_CONFIG, original)
    sandbox.fail = lambda args: args[0] == "limine-mkinitcpio"
    with pytest.raises(SetupError):
        kernel_args.apply(sandbox.host, ["nosmt"])
    assert sandbox.host.path(kernel_args.LIMINE_CONFIG).read_text() == original
    assert not sandbox.host.state("kernel-options")


def test_mastag_value_options_keep_other_limine_settings(sandbox):
    original = 'KERNEL_CMDLINE[default]+="quiet"\n'
    sandbox.put(kernel_args.LIMINE_CONFIG, original)
    for name in (kernel_args.WGP_MASK, kernel_args.HDR10PLUS):
        sandbox.put(kernel_args.PARAMETER_DIRECTORY + name.split(".")[1], "")
    mask = "0x1d,0x1f,0x0f,0x1f"
    infoframe = "8b8490" + "00" * 24
    with pytest.raises(SetupError, match="Invalid value"):
        kernel_args.set_value(sandbox.host, kernel_args.WGP_MASK, "0x20,0x1f,0x1f,0x1f")
    with pytest.raises(SetupError, match="Invalid value"):
        kernel_args.set_value(sandbox.host, kernel_args.HDR10PLUS, "00" * 27)
    kernel_args.apply(sandbox.host, ["nosmt"])
    kernel_args.set_value(sandbox.host, kernel_args.WGP_MASK, mask)
    pending = kernel_args.set_value(sandbox.host, kernel_args.HDR10PLUS, infoframe)
    assert pending["values"][kernel_args.WGP_MASK]["configured"] == mask
    assert pending["values"][kernel_args.HDR10PLUS]["configured"] == infoframe
    assert pending["reboot_required"]
    restored = kernel_args.set_value(sandbox.host, kernel_args.WGP_MASK, None)
    assert restored["values"][kernel_args.WGP_MASK]["configured"] is None
    assert restored["values"][kernel_args.HDR10PLUS]["configured"] == infoframe
    assert restored["arguments"]["nosmt"]["managed"]
    kernel_args.set_value(sandbox.host, kernel_args.HDR10PLUS, None)
    kernel_args.apply(sandbox.host, [])
    assert sandbox.host.path(kernel_args.LIMINE_CONFIG).read_text() == original


def test_fedora_uses_grubby_with_only_the_arguments_it_added(sandbox):
    sandbox.put("/etc/os-release", "ID=fedora\n")
    assert kernel_args.status(sandbox.host)["backend"] == "grubby"
    kernel_args.apply(sandbox.host, ["nosmt"])
    kernel_args.apply(sandbox.host, ["nosmt", "mitigations=off"])
    kernel_args.apply(sandbox.host, [])
    grubby = [call for call in sandbox.calls if call[0] == "grubby" and call[1] != "--info=DEFAULT"]
    assert grubby == [
        ("grubby", "--update-kernel=ALL", "--args=nosmt"),
        ("grubby", "--update-kernel=ALL", "--args=mitigations=off"),
        ("grubby", "--update-kernel=ALL", "--remove-args=mitigations=off nosmt"),
    ]


def test_fedora_eac_preserves_gpu_blacklist(sandbox):
    sandbox.put("/etc/os-release", "ID=fedora\n")
    sandbox.put("/proc/cmdline", "quiet modprobe.blacklist=amdgpu")
    options = [kernel_args.KEXEC_LOAD_DISABLED, kernel_args.IOMMU_PASSTHROUGH_OFF,
               kernel_args.LOCKDOWN_INTEGRITY]
    kernel_args.apply(sandbox.host, options)
    kernel_args.apply(sandbox.host, [])
    writes = [call[2] for call in sandbox.calls if call[:2] == ("grubby", "--update-kernel=ALL")]
    assert len(writes) == 2
    assert writes[0].startswith("--args=") and writes[1].startswith("--remove-args=")
    assert all(set(write.split("=", 1)[1].split()) == set(options) for write in writes)


def test_bazzite_keeps_its_own_boot_handling(sandbox):
    sandbox.grub()
    sandbox.put("/etc/os-release", 'ID=bazzite\nVARIANT_ID=bazzite\n')
    assert kernel_args.status(sandbox.host)["available"] is False
    with pytest.raises(SetupError):
        kernel_args.apply(sandbox.host, ["nosmt"])


def test_smt_turned_off_while_running_is_somebody_elses_setting(sandbox):
    """bc250-steamos' cpu-smt writes sysfs, not the command line."""
    sandbox.grub()
    sandbox.put("/etc/os-release", "ID=steamos\nID_LIKE=arch\n")
    sandbox.put(kernel_args.STEAMOS_GRUB_OUTPUT, _steamos_menu())
    sandbox.put(kernel_args.SMT_CONTROL, "off\n")
    item = kernel_args.status(sandbox.host)["arguments"]["nosmt"]
    assert item["active"] and item["external"] and not item["managed"]
    with pytest.raises(SetupError, match="already set outside"):
        kernel_args.apply(sandbox.host, ["nosmt"])

    sandbox.put(kernel_args.SMT_CONTROL, "on\n")
    item = kernel_args.status(sandbox.host)["arguments"]["nosmt"]
    assert not item["active"] and not item["external"]


def test_steamos_takes_mitigations_and_smt_but_not_the_cu_unlock(sandbox):
    sandbox.grub()
    sandbox.put("/etc/os-release", "ID=steamos\nID_LIKE=arch\n")
    sandbox.put(kernel_args.STEAMOS_GRUB_OUTPUT, _steamos_menu())
    status = kernel_args.status(sandbox.host)
    assert status["allowed"] == list(kernel_args.STEAMOS_ARGUMENTS)
    with pytest.raises(SetupError, match="only mitigations=off, nosmt"):
        kernel_args.apply(sandbox.host, [kernel_args.CU_UNLOCK])


def test_only_the_reviewed_arguments_exist(sandbox):
    sandbox.grub()
    with pytest.raises(SetupError, match="Only mitigations=off, nosmt, loglevel=0, the BC-250 amdgpu switches and the GDDR6 memory driver"):
        kernel_args.apply(sandbox.host, ["init=/bin/sh"])
    with pytest.raises(SetupError, match="Only mitigations=off"):
        kernel_args.apply(sandbox.host, ["amdgpu.bc250_cc_write_mode=2"])


def test_the_memory_driver_is_offered_only_where_the_kernel_ships_it(sandbox):
    import os

    sandbox.grub()
    option = kernel_args.MEMORY_SENSOR
    assert option == "modules-load=bc250_memory"
    assert kernel_args.status(sandbox.host)["parameters"][option]["supported"] is False
    with pytest.raises(SetupError, match="no bc250_memory driver"):
        kernel_args.apply(sandbox.host, [option])
    release = os.uname().release
    sandbox.put(f"/usr/lib/modules/{release}/modules.dep", "kernel/drivers/hwmon/bc250_memory.ko.zst:\n")
    assert kernel_args.status(sandbox.host)["parameters"][option]["supported"] is True
    kernel_args.apply(sandbox.host, [option])
    assert kernel_args.status(sandbox.host)["arguments"][option]["managed"] is True


def test_steamos_gddr6_boot_options_require_driver_and_are_reversible(sandbox):
    _steamos_grub(sandbox)
    memory = kernel_args.MEMORY_SENSOR
    guard = kernel_args.MEMORY_SMU_GUARD
    with pytest.raises(SetupError, match="no bc250_memory driver"):
        kernel_args.apply(sandbox.host, [memory])
    sandbox.put(f"/usr/lib/modules/{os.uname().release}/modules.dep", "updates/dkms/bc250_memory.ko.zst:\n")
    for option in (memory, guard):
        state = kernel_args.apply(sandbox.host, [option])
        assert state["arguments"][option]["managed"]
        assert option in sandbox.host.read(kernel_args.STEAMOS_GRUB_OUTPUT)
        kernel_args.apply(sandbox.host, [])
        assert option not in sandbox.host.read(kernel_args.STEAMOS_GRUB_OUTPUT)


def test_cachyos_handheld_uses_the_same_kernel_boot_helper(sandbox):
    sandbox.grub()
    sandbox.put("/etc/os-release", "ID=cachyos\nID_LIKE=arch\nVARIANT_ID=handheld\n")
    state = kernel_args.status(sandbox.host)
    assert state["available"] and state["backend"] == "grub"
    assert "nosmt" in state["allowed"]
    changed = kernel_args.toggle(sandbox.host, "nosmt", True)
    assert changed["arguments"]["nosmt"]["managed"]


def test_alias_loaded_memory_has_same_state_and_controls_in_decky(sandbox):
    _steamos_grub(sandbox)
    module_dir = f"/usr/lib/modules/{os.uname().release}"
    sandbox.put(module_dir + "/modules.dep", "updates/dkms/bc250_memory.ko.zst:\n")
    sandbox.put(module_dir + "/modules.alias", "alias dmi:*BC-250* bc250_memory\n")
    option = kernel_args.MEMORY_SENSOR
    assert kernel_args.status(sandbox.host)["arguments"][option]["configured"]
    state = kernel_args.toggle(sandbox.host, option, False)
    assert not state["arguments"][option]["configured"]
    assert sandbox.host.owns(kernel_args.MEMORY_DENYLIST)
    assert ("modprobe", "-r", "bc250_memory") in sandbox.calls
    state = kernel_args.toggle(sandbox.host, option, True)
    assert state["arguments"][option]["configured"]
    assert not sandbox.host.path(kernel_args.MEMORY_DENYLIST).exists()


def test_alias_loaded_memory_preserves_foreign_denylist(sandbox):
    _steamos_grub(sandbox)
    module_dir = f"/usr/lib/modules/{os.uname().release}"
    sandbox.put(module_dir + "/modules.dep", "updates/dkms/bc250_memory.ko.zst:\n")
    sandbox.put(module_dir + "/modules.alias", "alias dmi:*BC-250* bc250_memory\n")
    foreign = sandbox.put("/etc/modprobe.d/foreign.conf", "blacklist bc250_memory\n")
    assert kernel_args.status(sandbox.host)["arguments"][kernel_args.MEMORY_SENSOR]["external"]
    with pytest.raises(SetupError, match="was preserved"):
        kernel_args.toggle(sandbox.host, kernel_args.MEMORY_SENSOR, True)
    assert foreign.read_text() == "blacklist bc250_memory\n"


def test_opt_in_memory_guard_preserves_boot_choices_and_is_reversible(sandbox):
    import os

    sandbox.grub()
    guard = kernel_args.MEMORY_SMU_GUARD
    memory = kernel_args.MEMORY_SENSOR
    with pytest.raises(SetupError, match="does not ship the bc250_memory module"):
        kernel_args.apply(sandbox.host, [guard])
    sandbox.put(f"/usr/lib/modules/{os.uname().release}/modules.dep", "kernel/drivers/hwmon/bc250_memory.ko.zst:\n")
    baseline = ["nosmt", memory]
    kernel_args.apply(sandbox.host, baseline)
    assert not kernel_args.status(sandbox.host)["arguments"][guard]["configured"]
    guarded = kernel_args.apply(sandbox.host, [*baseline, guard])["arguments"]
    assert guarded[guard]["managed"] and not guarded[guard]["active"]
    assert all(guarded[token]["managed"] for token in baseline)
    restored = kernel_args.apply(sandbox.host, baseline)["arguments"]
    assert not restored[guard]["configured"] and all(restored[token]["managed"] for token in baseline)


# ---------------------------------------------- the kernel's own CU unlock


def _bc250_kernel(sandbox, mode="0"):
    sandbox.put(kernel_args.CU_UNLOCK_PARAMETER, mode + "\n")


def test_a_kernel_without_the_parameter_is_never_offered_the_unlock(sandbox):
    sandbox.grub()
    status = kernel_args.status(sandbox.host)
    assert status["cu_unlock"] == {"supported": False, "mode": ""}
    with pytest.raises(SetupError, match="no amdgpu.bc250_cc_write_mode parameter"):
        kernel_args.apply(sandbox.host, [kernel_args.CU_UNLOCK])
    # Nothing was written: an argument the kernel ignores is not staged.
    assert not sandbox.host.path(kernel_args.GRUB_DROPIN).exists()
    assert not sandbox.host.state("kernel-options")


def test_the_bc250_kernel_is_offered_the_unlock_and_it_goes_in_the_boot_configuration(sandbox):
    sandbox.grub()
    _bc250_kernel(sandbox, "0")
    status = kernel_args.status(sandbox.host)
    assert status["cu_unlock"] == {"supported": True, "mode": "0"}
    assert status["arguments"][kernel_args.CU_UNLOCK]["external"] is False

    applied = kernel_args.apply(sandbox.host, [kernel_args.CU_UNLOCK])

    assert "amdgpu.bc250_cc_write_mode=3" in sandbox.host.read(kernel_args.GRUB_DROPIN)
    assert ("update-grub",) in sandbox.calls
    assert applied["arguments"][kernel_args.CU_UNLOCK]["managed"] is True
    assert applied["reboot_required"]
    # Restoring takes it out again and leaves the owner's file alone.
    kernel_args.apply(sandbox.host, [])
    assert not sandbox.host.path(kernel_args.GRUB_DROPIN).exists()


def test_the_unlock_goes_on_limine_as_part_of_the_one_removable_block(sandbox):
    original = 'TIMEOUT=5\nKERNEL_CMDLINE[default]+="quiet splash"\n'
    sandbox.put(kernel_args.LIMINE_CONFIG, original)
    _bc250_kernel(sandbox)
    kernel_args.apply(sandbox.host, ["nosmt", kernel_args.CU_UNLOCK])
    text = sandbox.host.path(kernel_args.LIMINE_CONFIG).read_text()
    assert 'KERNEL_CMDLINE[default]+=" nosmt amdgpu.bc250_cc_write_mode=3"' in text
    assert ("limine-mkinitcpio",) in sandbox.calls
    kernel_args.apply(sandbox.host, [])
    assert sandbox.host.path(kernel_args.LIMINE_CONFIG).read_text() == original


def test_the_unlock_on_fedora_uses_grubby_with_only_what_it_added(sandbox):
    sandbox.put("/etc/os-release", "ID=fedora\n")
    _bc250_kernel(sandbox)
    kernel_args.apply(sandbox.host, [kernel_args.CU_UNLOCK])
    kernel_args.apply(sandbox.host, [])
    grubby = [call for call in sandbox.calls if call[0] == "grubby" and call[1] != "--info=DEFAULT"]
    assert grubby == [
        ("grubby", "--update-kernel=ALL", "--args=amdgpu.bc250_cc_write_mode=3"),
        ("grubby", "--update-kernel=ALL", f"--remove-args={kernel_args.CU_UNLOCK}"),
    ]


def test_a_write_mode_the_owner_chose_is_never_overridden(sandbox):
    sandbox.grub()
    _bc250_kernel(sandbox)
    sandbox.put(
        kernel_args.GRUB_CONFIG,
        "GRUB_DEFAULT=0\nGRUB_CMDLINE_LINUX_DEFAULT='quiet amdgpu.bc250_cc_write_mode=1'\n",
    )
    state = kernel_args.status(sandbox.host)["arguments"]
    assert state[kernel_args.CU_UNLOCK]["external"] is True
    with pytest.raises(SetupError, match="outside Control Center"):
        kernel_args.apply(sandbox.host, [kernel_args.CU_UNLOCK])
    assert not sandbox.host.path(kernel_args.GRUB_DROPIN).exists()


def test_the_unlock_the_owner_already_set_is_reported_and_left_alone(sandbox):
    sandbox.grub()
    _bc250_kernel(sandbox, "3")
    sandbox.put(
        kernel_args.GRUB_CONFIG,
        "GRUB_DEFAULT=0\nGRUB_CMDLINE_LINUX_DEFAULT='quiet amdgpu.bc250_cc_write_mode=3'\n",
    )
    assert kernel_args.status(sandbox.host)["arguments"][kernel_args.CU_UNLOCK]["external"] is True
    with pytest.raises(SetupError, match="outside Control Center"):
        kernel_args.apply(sandbox.host, [kernel_args.CU_UNLOCK])


def test_taking_the_unlock_out_works_even_on_a_kernel_that_no_longer_has_the_parameter(sandbox):
    sandbox.grub()
    _bc250_kernel(sandbox)
    kernel_args.apply(sandbox.host, [kernel_args.CU_UNLOCK])
    sandbox.host.path(kernel_args.CU_UNLOCK_PARAMETER).unlink()  # booted an older kernel
    assert kernel_args.status(sandbox.host)["cu_unlock"]["supported"] is False
    kernel_args.apply(sandbox.host, [])  # removing is always allowed
    assert not sandbox.host.path(kernel_args.GRUB_DROPIN).exists()


# ------------------------------------ the BC-250 kernel's other amdgpu switches

GATED = (
    ("amdgpu.bc250_hdmi21=0", "bc250_hdmi21"),
    ("amdgpu.cs_relink_ms=0", "cs_relink_ms"),
)


def _put_parameter(sandbox, name, value="1"):
    sandbox.put(kernel_args.PARAMETER_DIRECTORY + name, value + "\n")


@pytest.mark.parametrize("argument,name", GATED)
def test_a_kernel_without_the_switch_is_never_offered_it(sandbox, argument, name):
    sandbox.grub()
    status = kernel_args.status(sandbox.host)
    assert status["parameters"][argument] == {"supported": False}
    with pytest.raises(SetupError, match=f"no amdgpu.{name} parameter"):
        kernel_args.apply(sandbox.host, [argument])
    assert not sandbox.host.path(kernel_args.GRUB_DROPIN).exists()


@pytest.mark.parametrize("argument,name", GATED)
def test_a_kernel_with_the_switch_takes_it_and_gives_it_back(sandbox, argument, name):
    sandbox.grub()
    _put_parameter(sandbox, name)
    assert kernel_args.status(sandbox.host)["parameters"][argument] == {"supported": True}
    applied = kernel_args.apply(sandbox.host, [argument])
    assert argument in sandbox.host.read(kernel_args.GRUB_DROPIN)
    assert applied["arguments"][argument]["managed"] is True
    kernel_args.apply(sandbox.host, [])
    assert not sandbox.host.path(kernel_args.GRUB_DROPIN).exists()


def test_the_scheduler_policy_needs_no_bc250_parameter(sandbox):
    sandbox.grub()
    applied = kernel_args.apply(sandbox.host, [kernel_args.SCHED_POLICY])
    assert "amdgpu.sched_policy=2" in sandbox.host.read(kernel_args.GRUB_DROPIN)
    assert applied["arguments"][kernel_args.SCHED_POLICY]["managed"] is True


def test_a_scheduler_policy_the_owner_chose_is_never_overridden(sandbox):
    sandbox.grub()
    sandbox.put(
        kernel_args.GRUB_CONFIG,
        "GRUB_DEFAULT=0\nGRUB_CMDLINE_LINUX_DEFAULT='quiet amdgpu.sched_policy=0'\n",
    )
    assert kernel_args.status(sandbox.host)["arguments"][kernel_args.SCHED_POLICY]["external"] is True
    with pytest.raises(SetupError, match="outside Control Center"):
        kernel_args.apply(sandbox.host, [kernel_args.SCHED_POLICY])


@pytest.mark.parametrize("argument", [kernel_args.SCHED_POLICY, *[a for a, _n in GATED]])
def test_steamos_is_not_offered_the_bc250_kernel_switches(argument):
    assert argument not in kernel_args.STEAMOS_ARGUMENTS
    assert argument in kernel_args.ARGUMENTS


def test_the_desktop_bridge_takes_the_new_switches_in_a_fixed_order():
    from bc250cc.infrastructure.ipc.system_setup import command

    text = command(
        "kernel-options-set",
        kernel_options=("amdgpu.cs_relink_ms=0", "amdgpu.sched_policy=2", "amdgpu.bc250_hdmi21=0", "nosmt"),
    )
    assert (
        "--kernel-options nosmt,amdgpu.sched_policy=2,amdgpu.bc250_hdmi21=0,amdgpu.cs_relink_ms=0" in text
    )
    with pytest.raises(ValueError):
        command("kernel-options-set", kernel_options=("amdgpu.sched_policy=0",))


@pytest.mark.parametrize(("release", "allowed"), [("26.04", True), ("26.10", False)])
def test_ubuntu_eac_lsm_is_only_offered_for_supported_versions(sandbox, release, allowed):
    sandbox.grub()
    sandbox.put("/etc/os-release", f"ID=ubuntu\nVERSION_ID={release}\n")
    assert (kernel_args.EAC_LSM in kernel_args.status(sandbox.host)["allowed"]) == allowed
    if not allowed:
        with pytest.raises(SetupError, match="Ubuntu"):
            kernel_args.apply(sandbox.host, [kernel_args.EAC_LSM])


def test_the_desktop_bridge_keeps_the_lsm_list_as_one_argument():
    import shlex

    from bc250cc.infrastructure.ipc.system_setup import command

    text = command("kernel-options-set", kernel_options=(kernel_args.EAC_LSM,))
    assert kernel_args.EAC_LSM + ";" in shlex.split(text)


def test_the_desktop_bridge_passes_only_the_reviewed_options():
    from bc250cc.infrastructure.ipc.system_setup import command

    text = command("kernel-options-set", kernel_options=("nosmt", "mitigations=off"))
    assert "kernel-options-set --kernel-options mitigations=off,nosmt" in text
    text = command("kernel-options-set", kernel_options=("amdgpu.bc250_cc_write_mode=3", "nosmt"))
    assert "kernel-options-set --kernel-options nosmt,amdgpu.bc250_cc_write_mode=3" in text
    with pytest.raises(ValueError):
        command("kernel-options-set", kernel_options=("amdgpu.bc250_cc_write_mode=2",))
    assert "kernel-options-set --kernel-options ''" in command("kernel-options-set")
    with pytest.raises(ValueError):
        command("kernel-options-set", kernel_options=("init=/bin/sh",))



# ------------------------------------------- GPU memory limit (TTM), shared
#
# amdgpu sizes GTT once, at driver init, from ttm_tt_pages_limit(): only a
# kernel boot argument reaches it. One implementation (system_setup_ttm.py)
# serves the desktop and the Decky panel, on every family it can.

import system_setup_ttm as ttm_setup  # noqa: E402

PAGES_8 = 8 * ttm_setup.GIB // os.sysconf("SC_PAGE_SIZE")
PAGES_10 = 10 * ttm_setup.GIB // os.sysconf("SC_PAGE_SIZE")


def _arch_grub_without_dropins(sandbox):
    """Upstream GRUB, as Arch ships it: grub-mkconfig reads /etc/default/grub only."""
    sandbox.grub()
    sandbox.put("/usr/bin/grub-mkconfig", '#!/bin/sh\n. "${sysconfdir}/default/grub"\n')


def test_the_limit_and_the_switches_share_one_limine_block_and_never_disturb_each_other(sandbox):
    original = 'TIMEOUT=5\nKERNEL_CMDLINE[default]+="quiet splash"\n'
    sandbox.put(kernel_args.LIMINE_CONFIG, original)
    kernel_args.apply(sandbox.host, ["nosmt"])
    ttm_setup.apply(sandbox.host, 8)
    text = sandbox.host.read(kernel_args.LIMINE_CONFIG)
    assert f'KERNEL_CMDLINE[default]+=" nosmt ttm.pages_limit={PAGES_8}"' in text
    # Changing the switches keeps the limit, and the other way round.
    kernel_args.apply(sandbox.host, ["nosmt", "mitigations=off"])
    assert f"mitigations=off nosmt ttm.pages_limit={PAGES_8}" in sandbox.host.read(kernel_args.LIMINE_CONFIG)
    ttm_setup.apply(sandbox.host, ttm_setup.DEFAULT)
    assert 'KERNEL_CMDLINE[default]+=" mitigations=off nosmt"' in sandbox.host.read(kernel_args.LIMINE_CONFIG)
    kernel_args.apply(sandbox.host, [])
    assert sandbox.host.path(kernel_args.LIMINE_CONFIG).read_text() == original


def test_restoring_the_default_when_nothing_was_set_changes_nothing_and_succeeds(sandbox):
    # Reported from Bazzite: "No GPU memory limit set by Control Center to
    # restore" was shown as a failed workflow for a request already satisfied.
    sandbox.put(kernel_args.LIMINE_CONFIG, "TIMEOUT=5\n")
    state = ttm_setup.apply(sandbox.host, ttm_setup.DEFAULT)
    assert not state["managed"] and state["configured_pages"] is None
    assert sandbox.host.read(kernel_args.LIMINE_CONFIG).strip() == "TIMEOUT=5"


def test_the_state_says_what_the_next_boot_uses_and_that_a_reboot_is_needed(sandbox):
    sandbox.put(kernel_args.LIMINE_CONFIG, "TIMEOUT=5\n")
    sandbox.put("/proc/cmdline", "BOOT_IMAGE=/vmlinuz-linux-cachyos root=UUID=aaa rw")
    state = ttm_setup.status(sandbox.host)
    assert state["supported"] and state["backend"] == "limine"
    assert state["configured_pages"] is None and not state["reboot_required"]
    assert state["presets_gib"] == [8, 10, 12, 14]  # 15.3 GiB visible
    state = ttm_setup.apply(sandbox.host, 10)
    assert state["managed"] and state["managed_pages"] == PAGES_10
    assert state["configured_pages"] == PAGES_10 and state["reboot_required"]
    # After the reboot the kernel booted with it.
    sandbox.put("/proc/sys/kernel/random/boot_id", "boot-two")
    sandbox.put("/proc/cmdline", f"BOOT_IMAGE=/vmlinuz-linux-cachyos root=UUID=aaa rw ttm.pages_limit={PAGES_10}")
    state = ttm_setup.status(sandbox.host)
    assert state["boot_pages"] == PAGES_10 and not state["reboot_required"] and not state["external"]


def test_changing_the_limit_within_a_boot_does_not_call_the_old_value_somebody_elses(sandbox):
    sandbox.put(kernel_args.LIMINE_CONFIG, "TIMEOUT=5\n")
    sandbox.put("/proc/cmdline", "root=UUID=aaa rw")
    ttm_setup.apply(sandbox.host, 8)
    # Rebooted with it.
    sandbox.put("/proc/sys/kernel/random/boot_id", "boot-two")
    sandbox.put("/proc/cmdline", f"root=UUID=aaa rw ttm.pages_limit={PAGES_8}")
    kernel_args.apply(sandbox.host, ["nosmt"])
    ttm_setup.apply(sandbox.host, 10)
    state = ttm_setup.status(sandbox.host)
    assert not state["external"] and state["configured_pages"] == PAGES_10
    # And a switch removed earlier in the same boot stays ours too.
    sandbox.put("/proc/cmdline", f"root=UUID=aaa rw nosmt ttm.pages_limit={PAGES_8}")
    kernel_args.apply(sandbox.host, [])
    ttm_setup.apply(sandbox.host, 8)
    assert kernel_args.status(sandbox.host)["arguments"]["nosmt"]["external"] is False


def test_an_external_ttm_limit_is_overridden_and_restored_without_editing_its_source(sandbox):
    sandbox.grub()
    original = 'GRUB_CMDLINE_LINUX_DEFAULT="quiet ttm.pages_limit=1310720"\n'
    sandbox.put(kernel_args.GRUB_CONFIG, original)
    sandbox.put('/proc/cmdline', 'root=UUID=aaa rw ttm.pages_limit=1310720')
    assert ttm_setup.status(sandbox.host)['external']
    applied = ttm_setup.apply(sandbox.host, 14)
    assert applied['managed'] and not applied['external']
    assert applied['configured_pages'] == 14 * memory.GIB // os.sysconf('SC_PAGE_SIZE')
    assert sandbox.host.path(kernel_args.GRUB_CONFIG).read_text() == original
    # Execute only the generated shell configuration in this temporary root.
    command = ('set -eu; . ' + str(sandbox.host.path(kernel_args.GRUB_CONFIG))
               + '; . ' + str(sandbox.host.path(kernel_args.GRUB_DROPIN))
               + '; printf "%s" "$GRUB_CMDLINE_LINUX_DEFAULT"')
    result = subprocess.run(['bash', '-c', command], capture_output=True, text=True, check=True)
    assert result.stdout.split() == ['quiet', f"ttm.pages_limit={14 * memory.GIB // os.sysconf('SC_PAGE_SIZE')}"]
    ttm_setup.apply(sandbox.host, ttm_setup.DEFAULT)
    assert sandbox.host.path(kernel_args.GRUB_CONFIG).read_text() == original
    assert not sandbox.host.path(kernel_args.GRUB_DROPIN).exists()
    assert ttm_setup.status(sandbox.host)['configured_pages'] == 1310720


def test_arch_grub_gets_a_block_in_its_main_file_because_it_never_reads_the_dropin(sandbox):
    _arch_grub_without_dropins(sandbox)
    main = sandbox.host.read(kernel_args.GRUB_CONFIG)
    # An earlier release wrote the drop-in, which this GRUB ignored.
    sandbox.put(kernel_args.GRUB_DROPIN, MARKER + 'GRUB_CMDLINE_LINUX_DEFAULT="${GRUB_CMDLINE_LINUX_DEFAULT} nosmt"\n')
    sandbox.host.save("kernel-options", {"backend": "grub", "arguments": ["nosmt"], "removed": [], "boot_id": "boot-one"})
    ttm_setup.apply(sandbox.host, 8)
    text = sandbox.host.path(kernel_args.GRUB_CONFIG).read_text()
    assert kernel_args.LIMINE_BEGIN in text
    assert f'GRUB_CMDLINE_LINUX_DEFAULT="${{GRUB_CMDLINE_LINUX_DEFAULT}} nosmt ttm.pages_limit={PAGES_8}"' in text
    assert not sandbox.host.path(kernel_args.GRUB_DROPIN).exists()
    assert ttm_setup.status(sandbox.host)["configured_pages"] == PAGES_8
    kernel_args.apply(sandbox.host, [])
    ttm_setup.apply(sandbox.host, ttm_setup.DEFAULT)
    assert sandbox.host.read(kernel_args.GRUB_CONFIG) == main


def test_debian_grub_keeps_using_its_dropin(sandbox):
    sandbox.grub()
    sandbox.put("/etc/os-release", "ID=ubuntu\nID_LIKE=debian\n")
    sandbox.put("/usr/sbin/grub-mkconfig", "for x in ${sysconfdir}/default/grub.d/*.cfg ; do . $x; done\n")
    main = sandbox.host.read(kernel_args.GRUB_CONFIG)
    ttm_setup.apply(sandbox.host, 12)
    assert f"ttm.pages_limit={12 * ttm_setup.GIB // os.sysconf('SC_PAGE_SIZE')}" in sandbox.host.read(kernel_args.GRUB_DROPIN)
    assert sandbox.host.read(kernel_args.GRUB_CONFIG) == main


def test_fedora_replaces_its_own_value_through_grubby(sandbox):
    sandbox.put("/etc/os-release", "ID=fedora\n")
    ttm_setup.apply(sandbox.host, 8)
    ttm_setup.apply(sandbox.host, 10)
    ttm_setup.apply(sandbox.host, ttm_setup.DEFAULT)
    grubby = [call for call in sandbox.calls if call[0] == "grubby" and call[1] != "--info=DEFAULT"]
    assert grubby == [
        ("grubby", "--update-kernel=ALL", f"--args=ttm.pages_limit={PAGES_8}"),
        # grubby matches an argument by name: the old value goes first.
        ("grubby", "--update-kernel=ALL", f"--remove-args=ttm.pages_limit={PAGES_8}"),
        ("grubby", "--update-kernel=ALL", f"--args=ttm.pages_limit={PAGES_10}"),
        ("grubby", "--update-kernel=ALL", f"--remove-args=ttm.pages_limit={PAGES_10}"),
    ]


def _bazzite(sandbox, kargs="rhgb quiet"):
    sandbox.put("/etc/os-release", "ID=bazzite\nVARIANT_ID=bazzite\n")
    sandbox.put("/run/ostree-booted", "")
    sandbox.kargs = kargs


def test_bazzite_uses_rpm_ostree_and_journals_what_it_found(sandbox):
    _bazzite(sandbox, "rhgb quiet ttm.pages_limit=1000")
    state = ttm_setup.apply(sandbox.host, 8)
    assert f"ttm.pages_limit={PAGES_8}" in sandbox.kargs.split()
    assert "ttm.pages_limit=1000" not in sandbox.kargs.split()
    saved = sandbox.host.path(ttm_setup.OSTREE_STATE)
    assert saved.read_text() == "# Managed by BC250 Control Center\nttm.pages_limit=1000\n"
    assert saved.stat().st_mode & 0o777 == 0o600
    assert state["managed"] and state["configured_pages"] == PAGES_8 and state["reboot_required"]
    # The desktop's unprivileged inventory sees the same thing without rpm-ostree.
    calls = len(sandbox.calls)
    quick = ttm_setup.status(sandbox.host, probe=False)
    assert quick["managed"] and quick["configured_pages"] == PAGES_8
    assert len(sandbox.calls) == calls
    ttm_setup.apply(sandbox.host, ttm_setup.DEFAULT)
    assert "ttm.pages_limit=1000" in sandbox.kargs.split()
    assert f"ttm.pages_limit={PAGES_8}" not in sandbox.kargs
    assert not saved.exists()


def test_a_limit_the_desktops_bazzite_workflow_set_is_restored_from_game_mode(sandbox):
    """Same journal file and format as bazzite_memory_tuning.py: either side restores."""
    _bazzite(sandbox, f"rhgb quiet ttm.pages_limit={PAGES_10}")
    sandbox.put(ttm_setup.OSTREE_STATE, "# Managed by BC250 Control Center\n").chmod(0o600)
    state = ttm_setup.status(sandbox.host)
    assert state["managed"] and state["managed_pages"] == PAGES_10 and not state["external"]
    ttm_setup.apply(sandbox.host, ttm_setup.DEFAULT)
    assert "ttm.pages_limit" not in sandbox.kargs


def test_steamos_is_told_why_and_nothing_runs(sandbox):
    """A SteamOS whose GRUB never reads the drop-in directory is not touched."""
    sandbox.grub()
    sandbox.put("/etc/os-release", "ID=steamos\nID_LIKE=arch\nVARIANT_ID=steamdeck\n")
    sandbox.put("/usr/bin/grub-mkconfig", '. "${sysconfdir}/default/grub"')
    state = ttm_setup.status(sandbox.host)
    assert not state["supported"] and "SteamOS" in state["reason"]
    with pytest.raises(SetupError, match="SteamOS"):
        ttm_setup.apply(sandbox.host, 8)
    assert sandbox.calls == []


def test_an_unmanaged_boot_loader_gets_the_exact_argument_to_add_by_hand(sandbox):
    sandbox.put("/etc/os-release", "ID=endeavouros\nID_LIKE=arch\n")  # systemd-boot, nothing we manage
    state = ttm_setup.status(sandbox.host)
    assert not state["supported"] and "systemd-boot" in state["reason"]
    assert state["manual_arguments"]["8"] == f"ttm.pages_limit={PAGES_8}"


def test_a_gttsize_override_is_reported_and_blocks_a_limit_that_would_do_nothing(sandbox):
    sandbox.put(kernel_args.LIMINE_CONFIG, "TIMEOUT=5\n")
    sandbox.put("/proc/cmdline", "root=UUID=aaa rw amdgpu.gttsize=4096")
    assert ttm_setup.status(sandbox.host)["gtt_override"] == 4096
    with pytest.raises(SetupError, match="amdgpu.gttsize=4096"):
        ttm_setup.apply(sandbox.host, 8)


def test_a_bigger_vram_size_waiting_in_cmos_hides_the_limits_the_next_boot_cannot_hold(sandbox):
    sandbox.put(kernel_args.LIMINE_CONFIG, "TIMEOUT=5\n")
    sandbox.put("/sys/class/drm/card1/device/vendor", "0x1002")
    sandbox.put("/sys/class/drm/card1/device/mem_info_vram_total", str(512 * 1024 * 1024))
    sandbox.put("/sys/class/drm/card1/device/mem_info_gtt_total", str(7 * ttm_setup.GIB))
    # 512 MiB booted, 8 GiB written to CMOS: about 8 GiB of RAM after the reboot.
    after = ttm_setup.next_boot_ram(sandbox.host, 8192)
    assert after is not None and after < 8.5 * ttm_setup.GIB
    state = ttm_setup.status(sandbox.host, next_boot_ram=after)
    assert state["presets_gib"] == [] and state["gtt_total_bytes"] == 7 * ttm_setup.GIB
    with pytest.raises(SetupError, match="smaller VRAM size"):
        ttm_setup.apply(sandbox.host, 8, next_boot_ram=after)
    # The same size as booted is not a new size.
    assert ttm_setup.next_boot_ram(sandbox.host, 512) is None


def test_applying_vram_records_same_boot_ceiling_for_unprivileged_ttm_status(sandbox):
    """Regression for R-da4ac901: after staging 6 GiB VRAM, unprivileged TTM status hides 10+ GiB."""
    import io

    sandbox.put(kernel_args.LIMINE_CONFIG, "TIMEOUT=5\n")
    sandbox.put("/sys/class/drm/card1/device/vendor", "0x1002")
    sandbox.put("/sys/class/drm/card1/device/mem_info_vram_total", str(512 * 1024 * 1024))
    sandbox.put("/sys/class/drm/card1/device/mem_info_gtt_total", str(7 * ttm_setup.GIB))
    sandbox.put(vram.DEVICE, "")

    cmos = bytearray(256)

    class FakePort(io.BytesIO):
        def __init__(self):
            super().__init__(cmos)
            self._idx = 0

        def write(self, b):
            pos = self.tell()
            if pos == vram.INDEX_PORT:
                self._idx = b[0]
            elif pos == vram.DATA_PORT:
                cmos[self._idx] = b[0]
            return len(b)

        def read(self, n=-1):
            if self.tell() == vram.DATA_PORT:
                return bytes((cmos[self._idx],))
            return b""

        def close(self):
            pass

    assert vram.recorded_uma_mb(sandbox.host) is None
    vram.apply(sandbox.host, 6144, port_open=FakePort)
    assert vram.recorded_uma_mb(sandbox.host) == 6144
    after = ttm_setup.next_boot_ram(sandbox.host, vram.recorded_uma_mb(sandbox.host))
    unprivileged = ttm_setup.status(sandbox.host, next_boot_ram=after, probe=False)
    assert unprivileged["presets_gib"] == [8]
    # Once the machine reboots into a new boot_id, the stale same-boot record is ignored.
    sandbox.put("/proc/sys/kernel/random/boot_id", "boot-two")
    assert vram.recorded_uma_mb(sandbox.host) is None


def test_a_limit_an_earlier_release_applied_at_boot_moves_to_the_boot_argument(sandbox):
    sandbox.grub()
    host = sandbox.host
    memory.install_service(host)
    host.save("memory", {"phase": "configured", "policy": "preserve", "ttm_pages": PAGES_8, "ttm_original": "12345"})
    state = ttm_setup.status(host)
    assert state["legacy_pages"] == PAGES_8
    assert memory.status(host)["ttm_restore_available"]
    ttm_setup.apply(host, 10)
    assert "ttm_pages" not in host.state("memory")
    assert not host.path(memory.SERVICE_PATH).exists()  # nothing left for it to do
    assert f"ttm.pages_limit={PAGES_10}" in host.read(kernel_args.GRUB_DROPIN)


def test_an_earlier_limit_can_be_dropped_even_where_no_boot_loader_is_managed(sandbox):
    host = sandbox.host
    host.save("memory", {"phase": "configured", "policy": "preserve", "ttm_pages": PAGES_8, "ttm_original": "12345"})
    ttm_setup.apply(host, ttm_setup.DEFAULT)
    assert "ttm_pages" not in host.state("memory")


def test_the_status_never_raises_on_a_damaged_state(sandbox):
    sandbox.put(kernel_args.LIMINE_CONFIG, "TIMEOUT=5\n")
    sandbox.put(f"{STATE}/kernel-options.json", "[not an object")
    state = ttm_setup.status(sandbox.host)
    assert state["supported"] is False and "Invalid" in state["reason"]


# --- review fixes -----------------------------------------------------------

UPSTREAM_MKCONFIG = ". /etc/default/grub\nfor x in /etc/grub.d/*; do :; done\n"


@pytest.mark.parametrize("original", [
    'GRUB_TIMEOUT=5\nGRUB_CMDLINE_LINUX_DEFAULT="quiet"\n',
    'GRUB_CMDLINE_LINUX_DEFAULT="quiet"\n\n',
    'GRUB_CMDLINE_LINUX_DEFAULT="quiet"\n\n\n',
])
def test_restoring_upstream_grub_returns_the_file_byte_for_byte(sandbox, original):
    sandbox.grub()
    sandbox.put("/usr/bin/grub-mkconfig", UPSTREAM_MKCONFIG)
    sandbox.put(kernel_args.GRUB_CONFIG, original)
    kernel_args.apply(sandbox.host, ["nosmt", "mitigations=off"])
    ttm_setup.apply(sandbox.host, 8)
    assert sandbox.host.path(kernel_args.GRUB_CONFIG).read_text() != original
    kernel_args.apply(sandbox.host, [])
    ttm_setup.apply(sandbox.host, ttm_setup.DEFAULT)
    assert sandbox.host.path(kernel_args.GRUB_CONFIG).read_text() == original


@pytest.mark.parametrize("original", [
    'KERNEL_CMDLINE[default]="quiet"\n',
    'KERNEL_CMDLINE[default]="quiet"\n\n',
])
def test_restoring_limine_returns_the_file_byte_for_byte(sandbox, original):
    sandbox.put(kernel_args.LIMINE_CONFIG, original)
    kernel_args.apply(sandbox.host, ["mitigations=off"])
    ttm_setup.apply(sandbox.host, 10)
    kernel_args.apply(sandbox.host, [])
    ttm_setup.apply(sandbox.host, ttm_setup.DEFAULT)
    assert sandbox.host.path(kernel_args.LIMINE_CONFIG).read_text() == original


def test_a_block_that_lost_its_blank_line_is_still_replaced_not_duplicated(sandbox):
    sandbox.put(kernel_args.LIMINE_CONFIG, 'KERNEL_CMDLINE[default]="quiet"\n')
    kernel_args.apply(sandbox.host, ["nosmt"])
    path = sandbox.host.path(kernel_args.LIMINE_CONFIG)
    path.write_text(path.read_text().replace("\n\n" + kernel_args.LIMINE_BEGIN, "\n" + kernel_args.LIMINE_BEGIN))
    kernel_args.apply(sandbox.host, ["nosmt", "mitigations=off"])
    assert path.read_text().count(kernel_args.LIMINE_BEGIN) == 1


def test_a_dropin_an_earlier_release_left_where_upstream_grub_never_reads_it_is_moved(sandbox):
    sandbox.grub()
    sandbox.put("/usr/bin/grub-mkconfig", UPSTREAM_MKCONFIG)
    main = sandbox.host.path(kernel_args.GRUB_CONFIG).read_text()
    sandbox.put(kernel_args.GRUB_DROPIN, "# Managed by BC250 Control Center\nGRUB_CMDLINE_LINUX_DEFAULT=\"${GRUB_CMDLINE_LINUX_DEFAULT} nosmt\"\n")
    sandbox.put(f"{STATE}/kernel-options.json", json.dumps(
        {"backend": "grub", "arguments": ["nosmt"], "removed": [], "boot_id": "older"}))
    state = kernel_args.status(sandbox.host)["arguments"]["nosmt"]
    assert state["managed"] and not state["configured"]  # not claimed as set
    kernel_args.apply(sandbox.host, ["nosmt"])  # the same choice, pressed again
    assert not sandbox.host.path(kernel_args.GRUB_DROPIN).exists()
    assert kernel_args.LIMINE_BEGIN in sandbox.host.path(kernel_args.GRUB_CONFIG).read_text()
    assert kernel_args.status(sandbox.host)["arguments"]["nosmt"]["configured"]
    kernel_args.apply(sandbox.host, [])
    assert sandbox.host.path(kernel_args.GRUB_CONFIG).read_text() == main


def test_a_refused_rpm_ostree_change_never_leaves_a_foreign_limit_looking_ours(sandbox):
    _bazzite(sandbox, kargs="rhgb quiet ttm.pages_limit=3000000")
    state_file = sandbox.host.path(ttm_setup.OSTREE_STATE)
    sandbox.fail = lambda args: args[:2] == ("rpm-ostree", "kargs") and len(args) > 2
    with pytest.raises(SetupError):
        ttm_setup.apply(sandbox.host, 8)
    assert not state_file.exists()
    state = ttm_setup.status(sandbox.host)
    assert state["managed"] is False and state["external_pages"] == 3000000


def test_the_setup_helper_blocks_removal_while_a_boot_argument_is_ours(sandbox):
    import importlib.machinery
    import importlib.util
    loader = importlib.machinery.SourceFileLoader(
        "setup_helper_under_test", str(Path(__file__).parents[3] / "platform/provisioners/system/bc250-system-setup-helper"))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    sandbox.put(kernel_args.LIMINE_CONFIG, 'KERNEL_CMDLINE[default]="quiet"\n')
    assert module.uninstall_blockers(sandbox.host, memory, STATE)[0] == []
    ttm_setup.apply(sandbox.host, 8)
    blockers, _steps, commands = module.uninstall_blockers(sandbox.host, memory, STATE)
    assert any("GPU memory limit" in item for item in blockers)
    assert any("ttm-apply --ttm -1" in item for item in commands)
    ttm_setup.apply(sandbox.host, ttm_setup.DEFAULT)
    assert module.uninstall_blockers(sandbox.host, memory, STATE)[0] == []


def test_an_injected_cmos_port_never_takes_the_system_wide_lock(sandbox, monkeypatch):
    monkeypatch.setattr(vram, "CMOS_LOCK", "/nonexistent/dir/cmos.lock")
    with vram.cmos_guard(lambda: None):
        pass


def test_two_processes_cannot_hold_the_cmos_index_pair_at_once(tmp_path, monkeypatch):
    import stat as stat_module
    lock = tmp_path / "cmos.lock"
    monkeypatch.setattr(vram, "CMOS_LOCK", str(lock))
    monkeypatch.setattr(vram, "CMOS_LOCK_TIMEOUT_SECONDS", 0.2)
    real_fstat = os.fstat
    # The lock must belong to root; in the test the file belongs to whoever runs it.
    monkeypatch.setattr(vram.os, "fstat", lambda fd: SimpleNamespace(
        st_mode=stat_module.S_IFREG | 0o600, st_uid=0, **{"st_size": real_fstat(fd).st_size}))
    with vram.cmos_guard():
        with pytest.raises(SetupError, match="still in progress"):
            with vram.cmos_guard():
                pass
    with vram.cmos_guard():  # released again
        pass


def test_btrfs_swap_subvolume_is_relabeled_for_selinux(sandbox):
    sandbox.fs = "btrfs"
    memory.apply(sandbox.host, "zswap-16")

    commands = [" ".join(call[:3]) if call[0] == "btrfs" else call[0] for call in sandbox.calls]
    assert ("restorecon", "-RF", memory.SWAP_DIR) in sandbox.calls
    # logind searches the directory and reads the swapfile; these types let it.
    assert ("chcon", "-t", "var_lib_t", memory.SWAP_DIR) in sandbox.calls
    assert ("chcon", "-t", "swapfile_t", memory.SWAP) in sandbox.calls
    assert (
        commands.index("btrfs subvolume create") < commands.index("restorecon")
        < commands.index("chcon") < commands.index("swapon")
    )


def test_a_swapfile_on_another_mount_gets_the_same_selinux_types(sandbox):
    """Under /home restorecon means user_home_dir_t, which logind may not search."""
    host = sandbox.host
    sandbox.extra_mounts = [{"target": "/mnt/games", "fstype": "ext4"}]
    memory.apply(host, "zswap-16", target_mount="/mnt/games")

    directory = "/mnt/games/bc250-control-center-swap"
    assert ("chcon", "-t", "var_lib_t", directory) in sandbox.calls
    assert ("chcon", "-t", "swapfile_t", directory + "/swapfile") in sandbox.calls


# ------------------------------------- SteamOS's real GRUB 2.13 output

#: Valve's grub-mkconfig and 10_linux run in a container with the kernel
#: options and ACPI drop-ins of this module (see the fixture's header).
VALVE_MENU = (Path(__file__).resolve().parents[2] / "fixtures/steamos/grub-2.13-generated.cfg").read_text(
    encoding="utf-8"
)


def test_valves_own_menu_is_read_the_way_grub_boots_it():
    entries = kernel_args._kernel_entries(VALVE_MENU)
    assert len(entries) == 3
    assert all(words[0] == "steamenv_boot" for words in entries)
    assert all({"mitigations=off", "nosmt", "ttm.pages_limit=3014656"} <= set(words) for words in entries)
    initrds = acpi._initrd_entries(VALVE_MENU)
    assert initrds[0] == ["/boot/amd-ucode.img", "/boot/bc250-acpi.cpio", "/boot/initramfs-linux-neptune-618.img"]
    assert acpi._steamos_menu_loads_tables(VALVE_MENU)
    stock = VALVE_MENU.replace(" /boot/bc250-acpi.cpio", "")
    assert not acpi._steamos_menu_loads_tables(stock)


def test_a_menu_that_would_load_a_missing_efi_uga_is_made_safe(sandbox):
    host = sandbox.host
    sandbox.put("/usr/lib/grub/x86_64-efi/efi_gop.mod", b"")
    safe = kernel_args.steamos_menu_without_missing_video(host, VALVE_MENU)
    assert "insmod efi_uga" not in safe
    assert "insmod efi_gop  # BC250 Control Center: no efi_uga.mod on this system" in safe
    # Nothing else changes, and nothing at all when the module is there.
    assert safe.replace("insmod efi_gop  # BC250 Control Center: no efi_uga.mod on this system", "insmod efi_uga") == VALVE_MENU
    sandbox.put("/usr/lib/grub/x86_64-efi/efi_uga.mod", b"")
    assert kernel_args.steamos_menu_without_missing_video(host, VALVE_MENU) == VALVE_MENU


def test_without_a_module_directory_the_menu_is_left_as_generated(sandbox):
    assert kernel_args.steamos_menu_without_missing_video(sandbox.host, VALVE_MENU) == VALVE_MENU


def test_steamos_regeneration_writes_the_safe_menu(sandbox):
    host = sandbox.host
    _steamos_grub(sandbox)
    sandbox.put("/usr/lib/grub/x86_64-efi/efi_gop.mod", b"")
    run = host.runner

    def runner(*args, check=True):
        result = run(*args, check=check)
        if args[0] == "grub-mkconfig":
            staged = host.path(args[-1])
            staged.write_text("insmod efi_uga\n" + staged.read_text(encoding="utf-8"), encoding="utf-8")
        return result

    host.runner = runner
    kernel_args.apply(host, ["mitigations=off"])
    menu = host.read(kernel_args.STEAMOS_GRUB_OUTPUT)
    assert "mitigations=off" in menu and "insmod efi_uga" not in menu


def test_smt_is_switched_while_the_system_runs_and_only_when_the_kernel_allows_it(sandbox):
    host = sandbox.host
    control = kernel_args.SMT_CONTROL
    sandbox.put(control, "on\n")
    assert kernel_args.smt_status(host) == {"control": "on", "supported": True}
    assert kernel_args.smt_live(host, "off")["smt"] == {"control": "off", "supported": True}
    assert host.read(control) == "off"
    assert kernel_args.smt_live(host, "on")["smt"]["control"] == "on"
    with pytest.raises(SetupError, match="on or off"):
        kernel_args.smt_live(host, "forceoff")
    # nosmt=force on the command line: the kernel cannot bring it back at run time.
    sandbox.put(control, "forceoff\n")
    assert kernel_args.smt_status(host)["supported"] is False
    with pytest.raises(SetupError, match="cannot be switched"):
        kernel_args.smt_live(host, "on")
    host.path(control).unlink()
    assert kernel_args.smt_status(host) == {"control": "", "supported": False}


def test_the_kernel_options_report_smt_for_the_panel(sandbox):
    sandbox.put(kernel_args.SMT_CONTROL, "on\n")
    assert kernel_args.status(sandbox.host)["smt"] == {"control": "on", "supported": True}


def test_a_steamos_without_its_boot_menu_is_not_offered_the_limit(sandbox):
    """The status used to offer a limit that the first apply refused."""
    sandbox.grub()
    sandbox.put("/etc/os-release", "ID=steamos\nID_LIKE=arch\n")
    assert kernel_args.backend(sandbox.host) == "unsupported"
    sandbox.put(kernel_args.STEAMOS_GRUB_OUTPUT, _steamos_menu())
    assert kernel_args.backend(sandbox.host) == "steamos-grub"


def test_steamos_full_memory_policies_keep_swap_under_home(sandbox):
    sandbox.put('/etc/os-release', STEAMOS_RELEASE)
    sandbox.put('/usr/lib/systemd/system-generators/zram-generator', '#!/bin/sh\n')
    result = memory.status(sandbox.host)
    assert {'swap-16', 'swap-32', 'zswap-16', 'zswap-32', 'zram'} <= set(result['policies'])
    assert result['default_swap_mount'] == '/home'
    assert 'zram-size = ram / 2' in memory.zram_config(sandbox.host)


def test_unprivileged_steamos_boot_detection_keeps_ttm_and_options_available(sandbox, monkeypatch):
    import system_setup_ttm as ttm
    _steamos_grub(sandbox)
    real_stat = Path.stat
    menu = sandbox.host.path(kernel_args.STEAMOS_GRUB_OUTPUT)

    def stat(path, *args, **kwargs):
        if path == menu:
            raise PermissionError(13, 'Permission denied', str(path))
        return real_stat(path, *args, **kwargs)

    monkeypatch.setattr(Path, 'stat', stat)
    options = kernel_args.status(sandbox.host)
    assert options['available']
    assert options['backend'] == 'steamos-grub'
    assert set(kernel_args.STEAMOS_ARGUMENTS) == set(options['allowed'])
    assert ttm.summary(sandbox.host)['supported']
    # Inventory remains read-only; the privileged apply revalidates the menu.
    assert not sandbox.host.path(kernel_args.GRUB_DROPIN).exists()


@pytest.mark.parametrize('distribution,loader', [
    ('arch','grub'), ('cachyos','limine'), ('manjaro','grub'), ('endeavouros','grub'),
    ('ubuntu','grub'), ('debian','grub'), ('fedora','grubby'), ('nobara','grubby'),
    ('bazzite','rpm-ostree'), ('steamos','steamos-grub'),
])
def test_14_gib_ttm_is_applied_and_restored_on_every_distribution_route(sandbox, distribution, loader):
    sandbox.put('/etc/os-release', f'ID={distribution}\n')
    if loader == 'grub':
        sandbox.grub()
    elif loader == 'limine':
        sandbox.put(kernel_args.LIMINE_CONFIG, 'TIMEOUT=5\n')
    elif loader == 'rpm-ostree':
        _bazzite(sandbox)
    elif loader == 'steamos-grub':
        _steamos_grub(sandbox)
    original = sandbox.host.read(memory.TTM)
    state = ttm_setup.apply(sandbox.host, 14)
    assert state['backend'] == loader
    assert state['configured_pages'] == 14 * 1024 ** 3 // os.sysconf('SC_PAGE_SIZE')
    assert state['reboot_required']
    assert sandbox.host.read(memory.TTM) == original
    restored = ttm_setup.apply(sandbox.host, ttm_setup.DEFAULT)
    assert not restored['managed']


def test_14_gib_is_refused_without_enough_visible_ram(sandbox):
    sandbox.grub()
    sandbox.put('/proc/meminfo', f'MemTotal: {13 * 1024 ** 2} kB\n')
    assert 14 not in ttm_setup.status(sandbox.host)['presets_gib']
    before = list(sandbox.calls)
    with pytest.raises(SetupError):
        ttm_setup.apply(sandbox.host, 14)
    assert sandbox.calls == before
    assert not sandbox.host.path(kernel_args.GRUB_DROPIN).exists()


@pytest.mark.parametrize('distro', ['fedora', 'nobara'])
def test_external_ttm_on_grubby_returns_to_its_original_value(sandbox, distro):
    sandbox.put('/etc/os-release', f'ID={distro}\n')
    sandbox.put('/proc/cmdline', 'root=UUID=aaa rw ttm.pages_limit=1310720')
    words = ['root=UUID=aaa', 'rw', 'ttm.pages_limit=1310720']
    original_runner = sandbox.host.runner

    def runner(*args, **kwargs):
        if args[:2] == ('grubby', '--info=DEFAULT'):
            return 'args="' + ' '.join(words) + '"'
        if args[0] == 'grubby':
            for arg in args:
                if arg.startswith('--remove-args='):
                    names = {v.split('=')[0] for v in arg.split('=', 1)[1].split()}
                    words[:] = [w for w in words if w.split('=')[0] not in names]
                elif arg.startswith('--args='):
                    for word in arg.split('=', 1)[1].split():
                        words[:] = [w for w in words if w.split('=')[0] != word.split('=')[0]]
                        words.append(word)
            return ''
        return original_runner(*args, **kwargs)

    sandbox.host.runner = runner
    ttm_setup.apply(sandbox.host, 14)
    assert words == ['root=UUID=aaa', 'rw', 'ttm.pages_limit=3670016']
    ttm_setup.apply(sandbox.host, ttm_setup.DEFAULT)
    assert words == ['root=UUID=aaa', 'rw', 'ttm.pages_limit=1310720']


def test_limine_ttm_override_does_not_edit_the_external_configuration(sandbox):
    original = 'KERNEL_CMDLINE[default]="quiet ttm.pages_limit=1310720"\n'
    sandbox.put(kernel_args.LIMINE_CONFIG, original)
    sandbox.put('/proc/cmdline', 'root=UUID=aaa rw ttm.pages_limit=1310720')
    ttm_setup.apply(sandbox.host, 14)
    config = sandbox.host.path(kernel_args.LIMINE_CONFIG)
    command = ('set -eu; declare -A KERNEL_CMDLINE; . ' + str(config)
               + '; printf "%s" "${KERNEL_CMDLINE[default]}"')
    result = subprocess.run(['bash', '-c', command], capture_output=True, text=True, check=True)
    assert result.stdout.split() == ['quiet', 'ttm.pages_limit=3670016']
    ttm_setup.apply(sandbox.host, ttm_setup.DEFAULT)
    assert config.read_text() == original
