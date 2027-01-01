"""Four reviewed kernel boot options: ``mitigations=off``, ``nosmt``,
``amdgpu.bc250_cc_write_mode=3`` and ``loglevel=0``.

Bazzite has its own reversible ``mitigations=off`` card through rpm-ostree;
this is the same choice for mutable distributions, plus ``nosmt``, which
BC-250 owners asked for. The third, ``amdgpu.bc250_cc_write_mode=3``, makes the
BC-250 amdgpu kernel driver unlock all 40 compute units itself, which replaces
umr and the live CU manager; only a kernel that has that module parameter
(linux-cachyos-bc250) is offered it. Only these arguments exist here: the
caller names the set it wants managed, and anything else is refused.

``loglevel=0`` hides the kernel's boot messages, among them the warning the
BC-250's unreliable RDRAND/RDSEED makes it print (``pr_emerg``, level 0: no
other level hides it). It fixes nothing; the messages stay in ``dmesg``.

Each boot loader is changed the way the eight-core telemetry repair already
does it:

* Limine (CachyOS): a marked block at the end of ``/etc/default/limine``,
  then ``limine-mkinitcpio``. Removing it leaves the file as it was.
* Limine without that tooling (plain Arch): the options are appended to every
  ``cmdline:`` line of ``limine.conf`` on the boot partition, and taken off
  again exactly; Limine reads that file at boot, so nothing is regenerated.
* GRUB (Arch family, Debian, Ubuntu): a managed drop-in in
  ``/etc/default/grub.d`` when this ``grub-mkconfig`` reads it, otherwise a
  marked block in ``/etc/default/grub`` (see below).
* grubby (Fedora, Nobara): ``grubby --update-kernel=ALL`` with only the
  arguments this module added, so arguments the owner set are left alone.

An argument already present that this module did not add is reported as
managed elsewhere and never touched. Everything applies at the next boot.

SteamOS (beta) takes the GPU memory limit, ``mitigations=off`` and ``nosmt``, the way
keyboardspecialist/bc250-steamos (public domain) sets the first: the same
drop-in in ``/etc/default/grub.d``, ``grub-mkconfig`` into a new file beside
``/efi/EFI/steamos/grub.cfg`` that replaces it only once every kernel entry
carries the argument, and the drop-in named in ``/etc/atomic-update.conf.d``
so an update keeps it. ``/etc/default/grub`` itself belongs to the image and is
never edited. The CU unlock stays off SteamOS.

Besides those fixed switches the same block carries one argument with a value,
``ttm.pages_limit=<pages>`` (the GPU memory limit, see system_setup_ttm.py).
It is set and removed on its own, never as part of the switches above, and a
value somebody else put on the command line is captured before an explicit TTM
change and restored when that change is undone.

Whether ``grub-mkconfig`` reads ``/etc/default/grub.d`` depends on the GRUB
build, not on the distribution: Debian and Ubuntu have always patched it in,
upstream GRUB gained it in its newest releases (Arch ships that today), and
older upstream builds (Manjaro or CachyOS on an older GRUB, for example) read
``/etc/default/grub`` only. The script itself is inspected; where it does not
read the directory, the options go in a marked block at the end of
``/etc/default/grub`` instead, taken out again byte for byte.
"""
from __future__ import annotations

import contextlib
import os
import re
import stat
import tempfile

from system_setup_common import STATE, Host, SetupError

CU_UNLOCK = "amdgpu.bc250_cc_write_mode=3"
#: The module parameter exists only on a kernel that carries the BC-250 patch;
#: on any other kernel the argument would be ignored and never take effect.
CU_UNLOCK_PARAMETER = "/sys/module/amdgpu/parameters/bc250_cc_write_mode"
CU_UNLOCK_PREFIX = "amdgpu.bc250_cc_write_mode="
#: Hides the kernel's boot messages, the RDSEED warning included.
HIDE_BOOT_MESSAGES = "loglevel=0"
#: MastaG's BC-250 kernel documents these amdgpu switches. The scheduler
#: policy is optional and workload dependent; the other two turn off features
#: its kernel has on by default (HDMI 2.1 / DSC negotiation, and the re-detect
#: that recovers the picture after a mode change).
SCHED_POLICY = "amdgpu.sched_policy=2"
HDMI21_OFF = "amdgpu.bc250_hdmi21=0"
RELINK_OFF = "amdgpu.cs_relink_ms=0"
#: Opt-in fixes the same kernel documents, each for one symptom: the CH7218
#: adapter that misreports itself (black 4K90/120), VRR with its 07.00.69
#: firmware, DSC forced on an adapter that reports none (VMM7100, 4:2:2 at
#: 4K120), and the picture re-detect also on the first screen of a boot.
CH7218_QUIRK = "amdgpu.bc250_ch7218_quirk=1"
CH7218_VRR = "amdgpu.bc250_ch7218_vrr=1"
PCON_FORCE_DSC = "amdgpu.bc250_pcon_force_dsc=1"
RELINK_AT_BOOT = "amdgpu.cs_relink_at_boot=1"
DYNAMIC_UMA = "amdgpu.bc250_dynamic_uma=1"
DYNAMIC_UMA_OPTOUT = "amdgpu.cyan_skillfish_dynamic_uma=0"
NVME_POLL_QUEUES = "nvme.poll_queues=1"
KEXEC_LOAD_DISABLED = "sysctl.kernel.kexec_load_disabled=1"
IOMMU_PASSTHROUGH_OFF = "iommu.passthrough=0"
_LEGACY_INTEL_IOMMU = "intel_iommu=on"
LOCKDOWN_INTEGRITY = "lockdown=integrity"
EAC_LSM = "lsm=landlock,lockdown,yama,integrity,apparmor,bpf"
PARAMETER_DIRECTORY = "/sys/module/amdgpu/parameters/"
#: Hexxeh's GDDR6 memory driver, shipped (unloaded) with MastaG's kernel.
#: systemd-modules-load reads ``modules-load=`` from the command line, so the
#: driver loads at boot without a file in /etc/modules-load.d. Loading it
#: patches the SMU firmware in memory and adds a user to the SMU mailbox: it is
#: offered off, and only where the running kernel ships the module.
MEMORY_SENSOR = "modules-load=bc250_memory"
MEMORY_MODULE = "bc250_memory"
MEMORY_DENYLIST = "/etc/modprobe.d/bc250-control-center-memory.conf"
_MEMORY_DENY_ENTRY = re.compile(r"^\s*(?:blacklist\s+bc250[_-]memory\s*|install\s+bc250[_-]memory\s+\S*/(?:true|false)\b.*)$", re.M)
_MEMORY_MODPROBE_DIRS = ("/etc/modprobe.d", "/run/modprobe.d", "/usr/local/lib/modprobe.d", "/usr/lib/modprobe.d")
MEMORY_SMU_GUARD = "modprobe.blacklist=bc250_memory"
#: The options whose parameter only the BC-250 kernel has: without it the
#: kernel ignores the argument, so it is neither offered nor written.
KERNEL_PARAMETERS = {
    CU_UNLOCK: "bc250_cc_write_mode",
    HDMI21_OFF: "bc250_hdmi21",
    RELINK_OFF: "cs_relink_ms",
    CH7218_QUIRK: "bc250_ch7218_quirk",
    CH7218_VRR: "bc250_ch7218_vrr",
    PCON_FORCE_DSC: "bc250_pcon_force_dsc",
    RELINK_AT_BOOT: "cs_relink_at_boot",
    DYNAMIC_UMA: "bc250_dynamic_uma",
    DYNAMIC_UMA_OPTOUT: "cyan_skillfish_dynamic_uma",
}
ARGUMENTS = (
    "mitigations=off", "nosmt", CU_UNLOCK, HIDE_BOOT_MESSAGES, SCHED_POLICY, NVME_POLL_QUEUES,
    KEXEC_LOAD_DISABLED, IOMMU_PASSTHROUGH_OFF, LOCKDOWN_INTEGRITY,
    EAC_LSM,
    HDMI21_OFF, RELINK_OFF,
    CH7218_QUIRK, CH7218_VRR, PCON_FORCE_DSC, RELINK_AT_BOOT, MEMORY_SENSOR, MEMORY_SMU_GUARD,
    DYNAMIC_UMA, DYNAMIC_UMA_OPTOUT,
)
#: What SteamOS's boot menu takes among the switches.
STEAMOS_ARGUMENTS = (
    "mitigations=off", "nosmt", HIDE_BOOT_MESSAGES, NVME_POLL_QUEUES,
    MEMORY_SENSOR, MEMORY_SMU_GUARD,
)
#: Arguments that carry a value, and the only values each may have.
WGP_MASK = "amdgpu.bc250_cc_wgp_mask"
HDR10PLUS = "amdgpu.bc250_hdr10plus_vsif"
MASTA_VALUE_ARGUMENTS = {
    WGP_MASK: re.compile(r"0x[01]?[0-9a-f](?:,0x[01]?[0-9a-f]){3}", re.I),
    HDR10PLUS: re.compile(r"8b8490[0-9a-f]{48}", re.I),
}
VALUE_ARGUMENTS = {"ttm.pages_limit": re.compile(r"[1-9][0-9]{0,9}"), **MASTA_VALUE_ARGUMENTS}
CMDLINE = "/proc/cmdline"
SMT_CONTROL = "/sys/devices/system/cpu/smt/control"
BOOT_ID = "/proc/sys/kernel/random/boot_id"
LIMINE_CONFIG = "/etc/default/limine"
REFIND_CONFIG = "/boot/refind_linux.conf"
#: Where Limine looks for its configuration on the boot partition, mounted at
#: /boot, /efi or /boot/efi (limine(8): the partition root, /limine, /boot,
#: /boot/limine and /EFI/BOOT).
LIMINE_CONF_CANDIDATES = tuple(
    f"{mount}{folder}/limine.conf"
    for mount in ("/boot", "/efi", "/boot/efi")
    for folder in ("", "/limine", "/boot", "/boot/limine", "/EFI/BOOT", "/EFI/limine")
)
#: A kernel line of limine.conf: ``cmdline:`` (``kernel_cmdline:`` is its alias).
_LIMINE_CMDLINE = re.compile(r"^(?P<lead>[ \t]*(?:kernel_)?cmdline:)(?P<value>[^\n]*)$", re.M | re.I)
GRUB_CONFIG = "/etc/default/grub"
GRUB_DROPIN = "/etc/default/grub.d/91-bc250-kernel-options.cfg"
GRUB_OUTPUTS = ("/boot/grub/grub.cfg", "/boot/grub2/grub.cfg")
GRUB_MKCONFIG = (
    "/usr/sbin/grub-mkconfig", "/usr/bin/grub-mkconfig", "/sbin/grub-mkconfig",
    "/usr/sbin/grub2-mkconfig", "/usr/bin/grub2-mkconfig", "/sbin/grub2-mkconfig",
)
LIMINE_BEGIN = "# BEGIN BC250 KERNEL OPTIONS"
LIMINE_END = "# END BC250 KERNEL OPTIONS"
#: The marked block, with the single line break that separates it from what
#: came before. Taking it out removes exactly what putting it in added, so a
#: file that ended in a newline (or in several) comes back byte for byte.
_LIMINE_BLOCK = re.compile(
    rf"(?:^|\n){re.escape(LIMINE_BEGIN)}\n[^\n]*\n{re.escape(LIMINE_END)}\n"
)
#: The same marked block, at the end of /etc/default/grub.
_GRUB_BLOCK = _LIMINE_BLOCK
_STATE_KEY = "kernel-options"
STEAMOS_GRUB_OUTPUT = "/efi/EFI/steamos/grub.cfg"
STEAMOS_GRUB_STAGED = "/efi/EFI/steamos/.bc250-grub.cfg.new"
STEAMOS_KEEP = "/etc/atomic-update.conf.d/bc250-control-center-boot.conf"
#: Where GRUB's modules are on SteamOS; one missing from every one of them
#: cannot be loaded at boot.
GRUB_MODULE_DIRS = ("/usr/lib/grub/x86_64-efi", "/boot/grub/x86_64-efi")


def _tokens(text: str) -> set[str]:
    """Words of the uncommented lines, with shell quotes treated as spaces."""
    lines = (line for line in str(text or "").splitlines() if not line.lstrip().startswith("#"))
    return set(" ".join(lines).replace('"', " ").replace("'", " ").split())


def _memory_alias_loads(host: Host) -> bool:
    aliases = host.read(f"/usr/lib/modules/{os.uname().release}/modules.alias")
    return any("BC-250" in line and line.split()[-1:] == [MEMORY_MODULE]
               for line in aliases.splitlines() if MEMORY_MODULE in line)


def _memory_denylist(host: Host) -> str:
    for directory in _MEMORY_MODPROBE_DIRS:
        for item in sorted(host.path(directory).glob("*.conf")):
            name = f"{directory}/{item.name}"
            if _MEMORY_DENY_ENTRY.search(host.read(name)):
                return name
    return ""


def _read_exact(host: Host, name: str) -> str:
    try:
        return host.path(name).read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        return ""


def _steamos_menu_present(host: Host) -> bool:
    """SteamOS's boot menu on the EFI partition.

    The unprivileged status cannot look inside /efi/EFI/steamos (root only):
    Path.is_file() raises there instead of answering, and that one error took
    the whole status down, so every memory, swap and TTM control was locked.
    A menu hidden from this user is taken as present; the privileged apply
    checks it again before writing anything.
    """
    try:
        # Python 3.14's is_file() suppresses PermissionError and returns False.
        # Use stat explicitly so an unreadable EFI partition does not hide
        # all boot controls from the unprivileged desktop inventory.
        return stat.S_ISREG(host.path(STEAMOS_GRUB_OUTPUT).stat().st_mode)
    except PermissionError:
        return True
    except OSError:
        return False


def _refind_direct(host: Host) -> bool:
    """EFI firmware selected rEFInd and Linux received EFI-stub initrd syntax.

    BOOT_IMAGE identifies the GRUB path even when rEFInd chainloads GRUB.
    Do not infer the active loader merely from installed configuration files.
    """
    cmdline = host.read(CMDLINE).split()
    if any(word.startswith("BOOT_IMAGE=") for word in cmdline):
        return False
    if not any(word.startswith("initrd=") and "\\" in word for word in cmdline):
        return False
    directory = host.path("/sys/firmware/efi/efivars")
    try:
        current = next(directory.glob("BootCurrent-*")).read_bytes()
        number = int.from_bytes(current[4:6], "little")
        entry = next(directory.glob(f"Boot{number:04X}-*")).read_bytes()
    except (OSError, StopIteration):
        return False
    return "refind" in entry[4:].decode("utf-16-le", errors="ignore").lower()


#: The Boot Loader Interface variable a loader fills in with its own name.
LOADER_INFO = "/sys/firmware/efi/efivars/LoaderInfo-4a67b082-0a4c-41cf-b6c7-440b29bb8c4f"


def _limine_entry_booted(host: Host) -> bool:
    """Limine booted this system (readable without root).

    Limine names itself in ``LoaderInfo`` ("Limine 12.9.6"), also when the
    firmware started it through the generic EFI/BOOT/BOOTX64.EFI path, whose
    boot entry is called "UEFI OS"; a boot entry named Limine is the fallback.
    """
    try:
        if "limine" in host.path(LOADER_INFO).read_bytes()[4:].decode("utf-16-le", errors="ignore").lower():
            return True
    except OSError:
        pass
    directory = host.path("/sys/firmware/efi/efivars")
    try:
        current = next(directory.glob("BootCurrent-*")).read_bytes()
        number = int.from_bytes(current[4:6], "little")
        entry = next(directory.glob(f"Boot{number:04X}-*")).read_bytes()
    except (OSError, StopIteration):
        return False
    return "limine" in entry[4:].decode("utf-16-le", errors="ignore").lower()


def limine_conf(host: Host) -> str | None:
    """The limine.conf this machine boots from, ``""`` when only root can tell.

    The boot partition is often root-only (mode 0700): the unprivileged status
    cannot look in it, so a firmware entry named Limine stands in for the file
    there, and the privileged apply finds the file itself before writing.
    """
    hidden = False
    for name in LIMINE_CONF_CANDIDATES:
        try:
            if stat.S_ISREG(host.path(name).stat().st_mode):
                return name
        except PermissionError:
            hidden = True
        except OSError:
            continue
    if hidden and _limine_entry_booted(host):
        return ""
    return None


def _backend(host: Host) -> str:
    if host.steamos():
        # Only a GRUB that reads the drop-in directory: SteamOS's own
        # /etc/default/grub belongs to the image and is never edited.
        # And its boot menu on the EFI partition, which every write regenerates:
        # without it the status offered a limit that the first apply refused.
        if (host.command("grub-mkconfig") and grub_reads_dropins(host)
                and _steamos_menu_present(host)):
            return "steamos-grub"
        return "unsupported"
    if host.immutable_image():
        # Bazzite keeps its own reviewed card.
        return "unsupported"
    if _refind_direct(host):
        return "refind"
    if host.path(LIMINE_CONFIG).is_file() and host.command("limine-mkinitcpio"):
        return "limine"
    # Plain Limine: GRUB would have named its image on the command line.
    if not any(word.startswith("BOOT_IMAGE=") for word in host.read(CMDLINE).split()) \
            and limine_conf(host) is not None:
        return "limine-conf"
    if host.distro_family() == "fedora" and host.command("grubby"):
        return "grubby"
    # The grub package can be installed on a machine another loader boots: then
    # there is no generated menu to rewrite and the options would do nothing.
    if host.path(GRUB_CONFIG).is_file() and (
        host.command("update-grub") or (
            (host.command("grub-mkconfig") or host.command("grub2-mkconfig"))
            and any(host.path(path).exists() for path in GRUB_OUTPUTS)
        )
    ):
        return "grub"
    return "unsupported"


#: Which boot loader this host's options would go through, for other modules.
backend = _backend


def grub_reads_dropins(host: Host) -> bool:
    """Whether this GRUB's ``grub-mkconfig`` sources ``/etc/default/grub.d``.

    Debian and Ubuntu patch it in; upstream GRUB, which Arch and its
    derivatives ship, reads ``/etc/default/grub`` only. When no script can be
    found the drop-in is assumed, which is what every earlier release did.
    """
    for name in GRUB_MKCONFIG:
        path = host.path(name)
        if path.is_file():
            return "default/grub.d" in _read_exact(host, name)
    return True


def _configured_tokens(host: Host, backend: str) -> set[str]:
    """Every word the boot configuration puts on the command line."""
    if backend == "refind":
        text = host.read(REFIND_CONFIG)
    elif backend == "limine":
        text = host.read(LIMINE_CONFIG)
    elif backend == "limine-conf":
        name = limine_conf(host)
        text = "\n".join(match["value"] for match in _LIMINE_CMDLINE.finditer(_read_exact(host, name))) if name else None
        if text is None:
            # Unreadable from here: what this boot started with stands in.
            text = host.read(CMDLINE)
    elif backend == "grub":
        text = host.read(GRUB_CONFIG)
        if grub_reads_dropins(host):
            text += "\n" + host.read(GRUB_DROPIN)
    elif backend == "steamos-grub":
        # What the next boot reads; the drop-in when the EFI partition is not
        # readable from here (the unprivileged inventory).
        text = host.read(STEAMOS_GRUB_OUTPUT) or (
            host.read(GRUB_CONFIG) + "\n" + host.read(GRUB_DROPIN)
        )
    elif backend == "grubby":
        text = host.run("grubby", "--info=DEFAULT", check=False)
    else:
        text = ""
    return _tokens(text)


def _owned_tokens(host: Host, backend: str) -> set[str]:
    """Words inside Control Center's own marked block or drop-in.

    The saved state can be lost (reinstall, cleared /var, another install of
    the app) while the block it wrote stays in the boot configuration. Those
    words are ours, not "set outside Control Center", and must stay switchable.
    """
    texts = []
    if backend in ("limine", "limine-conf"):
        name = LIMINE_CONFIG if backend == "limine" else limine_conf(host)
        texts.append(host.read(name) if name else "")
    elif backend in ("grub", "steamos-grub"):
        texts.append(host.read(GRUB_CONFIG))
    owned: set[str] = set()
    pattern = re.compile(
        rf"{re.escape(LIMINE_BEGIN)}\n(?P<line>[^\n]*)\n{re.escape(LIMINE_END)}"
    )
    for text in texts:
        for match in pattern.finditer(text or ""):
            owned |= _tokens(match["line"])
    if backend in ("grub", "steamos-grub"):
        owned |= _tokens(host.read(GRUB_DROPIN))
    return owned


def _other_cu_mode(tokens: set[str]) -> bool:
    """The write mode set to something other than 3, by somebody else."""
    return any(token.startswith(CU_UNLOCK_PREFIX) and token != CU_UNLOCK for token in tokens)


def _other_value(tokens, argument: str) -> bool:
    """The same amdgpu parameter given another value, by somebody else."""
    prefix = argument.split("=", 1)[0] + "="
    return any(token.startswith(prefix) and token != argument for token in tokens)


def _values(saved: dict) -> dict[str, str]:
    """The valued arguments this module manages, only in their allowed form."""
    values = saved.get("values") or {}
    if not isinstance(values, dict):
        return {}
    return {
        name: str(value) for name, value in values.items()
        if name in VALUE_ARGUMENTS and VALUE_ARGUMENTS[name].fullmatch(str(value))
    }


def _managed_tokens(arguments, values: dict[str, str]) -> list[str]:
    """What the managed block holds, in a stable order."""
    fixed = [argument for argument in ARGUMENTS if argument in set(arguments or ())]
    return fixed + [f"{name}={values[name]}" for name in VALUE_ARGUMENTS if name in values]


def _value_of(tokens, name: str) -> str | None:
    """The value the kernel would use: the last occurrence wins."""
    found = None
    for token in tokens:
        if token.startswith(name + "="):
            found = token.split("=", 1)[1]
    return found


def _stale(host: Host, backend: str, saved: dict, configured_tokens: set[str] | None = None) -> set[str]:
    """Managed tokens the boot configuration does not actually carry.

    Only for the file-based loaders, whose files can be read back: a drop-in
    that an earlier release put where this GRUB never reads it, or a block the
    owner deleted by hand, would otherwise count as set and never be redone.
    """
    if backend not in ("limine", "limine-conf", "grub", "steamos-grub", "refind"):
        return set()
    if backend == "limine-conf" and not limine_conf(host):
        # The file cannot be read from here; the saved state is what we know.
        return set()
    managed = set(_managed_tokens(saved.get("arguments"), _values(saved)))
    if not managed:
        return set()
    if configured_tokens is None:
        configured_tokens = _configured_tokens(host, backend)
    return managed - configured_tokens


def smt_status(host: Host) -> dict:
    """Whether SMT can be switched while the system runs, and what it is now.

    The kernel reports ``on``, ``off``, ``forceoff`` (``nosmt=force`` on the
    command line: it cannot be switched back without a reboot),
    ``notsupported`` or ``notimplemented``.
    """
    control = host.read(SMT_CONTROL).strip()
    return {"control": control, "supported": control in {"on", "off"} and host.writable_parameter(SMT_CONTROL)}


def smt_live(host: Host, mode: str) -> dict:
    """Switch SMT on or off now. It is not saved: the next boot starts as its boot options say."""
    if mode not in {"on", "off"}:
        raise SetupError("SMT can only be switched on or off")
    current = smt_status(host)
    if not current["supported"]:
        raise SetupError(
            f"SMT cannot be switched while the system runs here (the kernel reports "
            f"{current['control'] or 'no SMT control'})"
        )
    host.parameter(SMT_CONTROL, mode)
    return {"smt": smt_status(host)}


def status(host: Host) -> dict:
    backend = _backend(host)
    saved = host.state(_STATE_KEY)
    managed = set(saved.get("arguments") or ())
    values = _values(saved)
    # Removed by this module on this boot: still active until the reboot, but
    # not somebody else's setting.
    removing = set(saved.get("removed") or ()) if saved.get("boot_id") == host.read(BOOT_ID) else set()
    command_line = host.read(CMDLINE).split()
    active = set(command_line)
    # SMT switched off while the system runs (bc250-steamos' cpu-smt, or by
    # hand) is not on the command line, but it is just as active: it counts
    # as somebody else's setting, never as "Enabled".
    if host.read(SMT_CONTROL).strip() in {"off", "forceoff"}:
        active.add("nosmt")
    configured_tokens = _configured_tokens(host, backend)
    # Our own block survives a lost saved state: adopt it.
    managed |= {argument for argument in ARGUMENTS if argument in _owned_tokens(host, backend)}
    configured = {argument for argument in ARGUMENTS if argument in configured_tokens}
    stale = _stale(host, backend, saved, configured_tokens)
    # A different write mode, set by hand, would fight this one on the same
    # command line: it counts as somebody else's setting of the same option.
    foreign_cu_mode = _other_cu_mode(configured_tokens) or _other_cu_mode(active)
    arguments = {}
    for argument in ARGUMENTS:
        mine = argument in managed or argument in removing
        external = (argument in configured or argument in active) and not mine
        if argument == CU_UNLOCK and foreign_cu_mode and not mine:
            external = True
        elif argument in (SCHED_POLICY, HDMI21_OFF, RELINK_OFF, DYNAMIC_UMA, EAC_LSM,
                          LOCKDOWN_INTEGRITY, IOMMU_PASSTHROUGH_OFF, KEXEC_LOAD_DISABLED) and not mine and (
            _other_value(configured_tokens, argument) or _other_value(active, argument)
        ):
            external = True
        arguments[argument] = {
            "active": argument in active,
            "managed": argument in managed,
            "configured": (argument in managed and argument not in stale)
            or (argument in configured and not mine),
            "external": external,
        }
    dynamic_uma = host.read(PARAMETER_DIRECTORY + KERNEL_PARAMETERS[DYNAMIC_UMA]).strip().lower()
    if dynamic_uma in {"0", "1", "n", "y"}:
        arguments[DYNAMIC_UMA]["active"] = dynamic_uma in {"1", "y"}
    for tokens, field in ((active, "active"), (configured_tokens, "configured")):
        if any(
            token.startswith("modprobe.blacklist=")
            and MEMORY_MODULE in token.partition("=")[2].replace("-", "_").split(",")
            for token in tokens if token != MEMORY_SMU_GUARD
        ):
            arguments[MEMORY_SMU_GUARD][field] = True
            arguments[MEMORY_SMU_GUARD]["external"] = not arguments[MEMORY_SMU_GUARD]["managed"]
    if _memory_alias_loads(host):
        blocked = _memory_denylist(host)
        loads = not blocked
        arguments[MEMORY_SENSOR] = {
            **arguments[MEMORY_SENSOR], "configured": loads, "managed": loads,
            "active": host.path(f"/sys/module/{MEMORY_MODULE}").exists(),
            "external": bool(blocked and blocked != MEMORY_DENYLIST), "autoload_alias": True,
        }
    value_items = {}
    for name in VALUE_ARGUMENTS:
        mine_token = f"{name}={values[name]}" if name in values else ""
        ours = {mine_token, *removing} - {""}
        foreign_configured = [t for t in configured_tokens if t.startswith(name + "=") and t not in ours]
        foreign_active = [t for t in command_line if t.startswith(name + "=") and t not in ours]
        if name in values:
            replaced = _values({'values': saved.get('replaced_values')}).get(name)
            foreign_configured = [t for t in foreign_configured if t != f"{name}={replaced}"]
            foreign_active = [t for t in foreign_active if t != f"{name}={replaced}"]
        configured_value = values.get(name) or _value_of(foreign_configured, name)
        value_items[name] = {
            "managed": values.get(name),
            # What the next boot asks for, whoever set it.
            "configured": None if mine_token in stale else configured_value,
            # What this boot started with.
            "active": _value_of(command_line, name),
            "external": bool(foreign_configured or foreign_active),
            "external_value": _value_of(foreign_configured, name) or _value_of(foreign_active, name),
        }
        if name in MASTA_VALUE_ARGUMENTS:
            value_items[name]["supported"] = host.path(PARAMETER_DIRECTORY + name.split(".", 1)[1]).exists()
    mode = host.read(CU_UNLOCK_PARAMETER).strip()
    release = host.os_release()
    allowed = list(STEAMOS_ARGUMENTS if backend == "steamos-grub" else ARGUMENTS)
    version = re.fullmatch(r"(\d+)\.(\d+)", release.get("VERSION_ID", ""))
    if EAC_LSM in allowed and EAC_LSM not in managed and (
        release.get("ID") != "ubuntu" or not version or tuple(map(int, version.groups())) > (26, 4)
    ):
        allowed.remove(EAC_LSM)
    return {
        "smt": smt_status(host),
        "backend": backend,
        "distro": release.get("ID", ""),
        "available": backend != "unsupported" and host.bc250(),
        # The switches this host's boot loader takes; SteamOS not the CU unlock.
        "allowed": allowed,
        "arguments": arguments,
        "values": value_items,
        # Whether this kernel has the parameter at all, and what it is set to now.
        "cu_unlock": {
            "supported": host.path(CU_UNLOCK_PARAMETER).exists(),
            "mode": mode,
        },
        # Which of the BC-250 kernel's switches this kernel has at all.
        "parameters": {
            **{
                argument: {"supported": host.path(PARAMETER_DIRECTORY + name).exists()}
                for argument, name in KERNEL_PARAMETERS.items()
            },
            MEMORY_SENSOR: {
                "supported": memory_module_present(host),
                "loaded": host.path(f"/sys/module/{MEMORY_MODULE}").exists(),
            },
            MEMORY_SMU_GUARD: {"supported": memory_module_can_be_blocked(host)},
        },
        "reboot_required": any(
            item["configured"] != item["active"] for item in arguments.values()
        ) or any(
            item["configured"] != item["active"] for item in value_items.values()
        ),
    }


def memory_module_present(host: Host) -> bool:
    """Whether the running kernel ships the bc250_memory module (or has it loaded)."""
    if host.path(f"/sys/module/{MEMORY_MODULE}").exists():
        return True
    release = os.uname().release
    for root in ("/usr/lib/modules", "/lib/modules"):
        dependencies = host.read(f"{root}/{release}/modules.dep")
        if f"/{MEMORY_MODULE}.ko" in dependencies:
            return True
    return False


def memory_module_can_be_blocked(host: Host) -> bool:
    release = os.uname().release
    if any(
        line.endswith(f"/{MEMORY_MODULE}.ko")
        for root in ("/usr/lib/modules", "/lib/modules")
        for line in host.read(f"{root}/{release}/modules.builtin").splitlines()
    ):
        return False
    return memory_module_present(host)


def _regenerate_grub(host: Host) -> None:
    if host.command("update-grub"):
        host.run("update-grub")
        return
    output = next((path for path in GRUB_OUTPUTS if host.path(path).exists()), "")
    if not output:
        raise SetupError("The active GRUB output file could not be identified")
    command = "grub2-mkconfig" if host.command("grub2-mkconfig") else "grub-mkconfig"
    host.run(command, "-o", output)


def _block(tokens: list[str], line: str) -> str:
    return f"\n{LIMINE_BEGIN}\n{line}\n{LIMINE_END}\n" if tokens else ""


def _with_block(text: str, pattern, tokens: list[str], line: str) -> str:
    """``text`` without any managed block, plus a fresh one when ``tokens`` is set.

    A file that does not end in a newline gets one first (a block cannot start
    mid-line); nothing else about the file is touched.
    """
    base = pattern.sub("", text)
    if not tokens:
        return base
    if base and not base.endswith("\n"):
        base += "\n"
    return base + _block(tokens, line)


def _ttm_filter(variable: str, tokens: list[str]) -> str:
    """Override only TTM in the generated command line, leaving its source intact.

    Removing the managed block restores the original value automatically.
    The variable names here are fixed by the supported bootloader backends.
    """
    if not any(token.startswith('ttm.pages_limit=') for token in tokens):
        return ''
    return (
        f'{variable}="$(set -f; bc250_cmdline=""; '
        f'for bc250_word in ${{{variable}-}}; do '
        "case \"$bc250_word\" in ttm.pages_limit'='*) ;; "
        '*) bc250_cmdline="$bc250_cmdline $bc250_word" ;; esac; '
        "done; printf '%s' \"${bc250_cmdline# }\")\"; "
    )


def _write(host: Host, backend: str, tokens: list[str], previous: list[str]) -> None:
    """Put exactly ``tokens`` in the managed place, or put everything back."""
    if backend == "refind":
        # Own only the file we create. Existing user menus need explicit review.
        existing = host.read(REFIND_CONFIG)
        if existing and not existing.startswith("# Managed by BC250 Control Center"):
            raise SetupError("Existing /boot/refind_linux.conf belongs to another tool; review it before changing boot options")
        if not tokens:
            host.remove_managed(REFIND_CONFIG)
            return
        if existing:
            match = re.search(r'^"Boot with BC250 options" "([^"\n]*)"$', existing, re.M)
            if not match:
                raise SetupError("Invalid managed rEFInd configuration")
            base = match[1].split()
        else:
            base = host.read(CMDLINE).split()
            # rEFInd discovers the initrd matching the selected kernel version.
            base = [word for word in base if not word.startswith("initrd=")]
        base = [word for word in base if word not in previous]
        if any(word.startswith('ttm.pages_limit=') for word in tokens):
            base = [word for word in base if not word.startswith('ttm.pages_limit=')]
        if not any(word.startswith("root=") for word in base) or any('"' in word for word in base):
            raise SetupError("Cannot safely derive rEFInd root options from this boot")
        options = " ".join(base + tokens)
        host.managed(REFIND_CONFIG, f'"Boot with BC250 options" "{options}"\n')
    elif backend == "limine":
        original = _read_exact(host, LIMINE_CONFIG)
        updated = _with_block(
            original, _LIMINE_BLOCK, tokens,
            _ttm_filter('KERNEL_CMDLINE[default]', tokens) + f'KERNEL_CMDLINE[default]+=" {" ".join(tokens)}"'
        )
        try:
            if updated != original:
                host.write(LIMINE_CONFIG, updated)
            host.run("limine-mkinitcpio")
        except Exception:
            host.write(LIMINE_CONFIG, original)
            raise
    elif backend == "limine-conf":
        _write_limine_conf(host, tokens, previous)
    elif backend == "grub":
        line = (_ttm_filter('GRUB_CMDLINE_LINUX', tokens)
                + _ttm_filter('GRUB_CMDLINE_LINUX_DEFAULT', tokens)
                + f'GRUB_CMDLINE_LINUX_DEFAULT="${{GRUB_CMDLINE_LINUX_DEFAULT}} {" ".join(tokens)}"')
        dropin_before = _read_exact(host, GRUB_DROPIN) if host.path(GRUB_DROPIN).exists() else None
        main_before = _read_exact(host, GRUB_CONFIG)
        # Whichever place this GRUB does not read is emptied, so a block left
        # by an earlier release in the other place cannot linger.
        use_dropin = grub_reads_dropins(host)
        main_after = _with_block(
            main_before, _GRUB_BLOCK, [] if use_dropin else tokens, line
        )
        try:
            if tokens and use_dropin:
                host.managed(GRUB_DROPIN, line + "\n")
            else:
                host.remove_managed(GRUB_DROPIN)
            if main_after != main_before:
                host.write(GRUB_CONFIG, main_after)
            _regenerate_grub(host)
        except Exception:
            if dropin_before is not None:
                host.write(GRUB_DROPIN, dropin_before)
            elif host.path(GRUB_DROPIN).exists():
                host.path(GRUB_DROPIN).unlink()
            if _read_exact(host, GRUB_CONFIG) != main_before:
                host.write(GRUB_CONFIG, main_before)
            raise
    elif backend == "steamos-grub":
        _write_steamos_grub(host, tokens, previous)
    else:
        added = [token for token in tokens if token not in previous]
        removed = [token for token in previous if token not in tokens]
        # Remove first: grubby matches an argument by name, so adding the new
        # value of ttm.pages_limit and then removing the old one could take the
        # new one out again.
        if removed:
            host.run("grubby", "--update-kernel=ALL", f"--remove-args={' '.join(removed)}")
        if added:
            host.run("grubby", "--update-kernel=ALL", f"--args={' '.join(added)}")


def limine_conf_with(text: str, tokens: list[str], previous: list[str]) -> str:
    """Every ``cmdline:`` line without ``previous`` and ending in ``tokens``.

    What this module appended is taken off the end of the line first, byte for
    byte; a managed word found elsewhere on the line (moved by hand) is taken
    out on its own. Nothing else on the line, or in the file, changes.
    """
    def line(match) -> str:
        value = match["value"]
        suffix = " " + " ".join(previous) if previous else ""
        if suffix and value.endswith(suffix):
            value = value[: -len(suffix)]
        elif previous:
            words = value.split(" ")
            value = " ".join(word for word in words if word not in set(previous))
        if any(word.startswith('ttm.pages_limit=') for word in tokens):
            value = " ".join(word for word in value.split(" ") if not word.startswith('ttm.pages_limit='))
        if tokens:
            value = value.rstrip() + " " + " ".join(tokens)
        return match["lead"] + value

    return _LIMINE_CMDLINE.sub(line, text)


def _write_limine_conf(host: Host, tokens: list[str], previous: list[str]) -> None:
    """Change limine.conf in place, checking every kernel line before keeping it."""
    name = limine_conf(host)
    if not name:
        raise SetupError("Limine's limine.conf was not found on the boot partition")
    path = host.safe(name)
    original = _read_exact(host, name)
    if not original:
        raise SetupError(f"{name} could not be read")
    if not _LIMINE_CMDLINE.search(original):
        raise SetupError(f"{name} has no cmdline: line to carry kernel options")
    updated = limine_conf_with(original, tokens, previous)
    gone = [token for token in previous if token not in tokens]
    for match in _LIMINE_CMDLINE.finditer(updated):
        words = match["value"].split()
        repeated = any(sum(word.startswith(n + "=") for word in words) > 1 for n in VALUE_ARGUMENTS)
        if repeated or any(t not in words for t in tokens) or any(t in words for t in gone):
            raise SetupError(f"{name} could not be changed safely; it was left as it was")
    if updated == original:
        return
    # A copy beside the state, from before the first change, for recovery by hand.
    backup = f"{STATE}/limine.conf.before-bc250"
    if not host.path(backup).exists():
        host.write(backup, original, mode=0o600)
    # The boot partition is usually FAT: no chmod (it would fail there), and
    # the temporary file goes beside the original so the rename stays on it.
    fd, temp = tempfile.mkstemp(prefix=".bc250-", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            stream.write(updated)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp, path)
    except Exception:
        with contextlib.suppress(OSError):
            os.unlink(temp)
        raise


def _kernel_entries(menu: str) -> list[list[str]]:
    """The words of every kernel line of a generated GRUB menu.

    SteamOS does not write ``linux /vmlinuz...`` itself: its entries call a
    helper, ``steamenv_boot linux /vmlinuz... <arguments>`` (the same lines
    keyboardspecialist/bc250-steamos validates).
    """
    entries = []
    for line in menu.splitlines():
        words = line.split()
        if words and (words[0].startswith("linux")
                      or (words[0] == "steamenv_boot" and len(words) > 1 and words[1].startswith("linux"))):
            entries.append(words)
    return entries


def steamos_menu_without_missing_video(host: Host, menu: str) -> str:
    """``insmod efi_uga`` commented out when GRUB ships no efi_uga.mod.

    Valve's GRUB 2.13 (holo) has no efi_uga.mod. Its 00_header only loads it
    when all_video is missing, but upstream's later "disable loading
    all_video for EFI" loads it on every EFI boot, and a failed insmod stops
    the boot at "Press any key to continue" on a console without a keyboard
    (rpf16rj/bc250-steamos-real-toolkit). The BC-250's firmware draws through
    GOP, never UGA, so leaving the line out changes nothing that boots.
    """
    dirs = [host.path(name) for name in GRUB_MODULE_DIRS if host.path(name).is_dir()]
    if not dirs or any((directory / "efi_uga.mod").is_file() for directory in dirs):
        return menu
    # A statement, not just a comment: the line may be alone in an if block,
    # and GRUB's script parser refuses an empty one. efi_gop is loaded anyway.
    if any((directory / "efi_gop.mod").is_file() for directory in dirs):
        replacement = r"\1insmod efi_gop  # BC250 Control Center: no efi_uga.mod on this system"
    else:
        replacement = r"\1# \2"
    return re.sub(r"^([ \t]*)(insmod[ \t]+efi_uga)\b", replacement, menu, flags=re.M)


def _write_steamos_grub(host: Host, tokens: list[str], previous: list[str]) -> None:
    """The drop-in, then a regenerated menu that replaces SteamOS's only when right."""
    output = host.path(STEAMOS_GRUB_OUTPUT)
    staged = host.path(STEAMOS_GRUB_STAGED)
    if output.is_symlink() or not output.is_file():
        raise SetupError(f"SteamOS's boot menu ({STEAMOS_GRUB_OUTPUT}) was not found")
    if staged.is_symlink():
        raise SetupError(f"Refusing symbolic link: {STEAMOS_GRUB_STAGED}")
    line = (_ttm_filter('GRUB_CMDLINE_LINUX', tokens)
            + _ttm_filter('GRUB_CMDLINE_LINUX_DEFAULT', tokens)
            + f'GRUB_CMDLINE_LINUX_DEFAULT="${{GRUB_CMDLINE_LINUX_DEFAULT}} {" ".join(tokens)}"')
    dropin_before = _read_exact(host, GRUB_DROPIN) if host.path(GRUB_DROPIN).exists() else None
    keep_before = _read_exact(host, STEAMOS_KEEP) if host.path(STEAMOS_KEEP).exists() else None
    gone = [token for token in previous if token not in tokens]
    try:
        if tokens:
            host.managed(GRUB_DROPIN, line + "\n")
            host.managed(STEAMOS_KEEP, GRUB_DROPIN + "\n")
        else:
            host.remove_managed(GRUB_DROPIN)
        staged.unlink(missing_ok=True)
        host.run("grub-mkconfig", "-o", STEAMOS_GRUB_STAGED)
        try:
            generated = staged.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as error:
            raise SetupError("grub-mkconfig wrote no readable boot menu") from error
        safe = steamos_menu_without_missing_video(host, generated)
        if safe != generated:
            staged.write_text(safe, encoding="utf-8")
            generated = safe
        entries = _kernel_entries(generated)
        if not entries:
            raise SetupError("grub-mkconfig produced no kernel entries; the boot menu was left as it was")
        for words in entries:
            # A valued argument at most once: with two, the kernel would take
            # whichever comes last.
            repeated = any(sum(word.startswith(name + "=") for word in words) > 1
                           for name in VALUE_ARGUMENTS)
            if (repeated or any(token not in words for token in tokens)
                    or any(token in words for token in gone)):
                raise SetupError(
                    "SteamOS's grub-mkconfig did not carry the change into every kernel entry; "
                    "the boot menu was left as it was"
                )
        os.replace(staged, output)
        if not tokens:
            host.remove_managed(STEAMOS_KEEP)
    except Exception:
        staged.unlink(missing_ok=True)
        if dropin_before is not None:
            host.write(GRUB_DROPIN, dropin_before)
        elif host.path(GRUB_DROPIN).exists():
            host.path(GRUB_DROPIN).unlink()
        if keep_before is not None:
            host.write(STEAMOS_KEEP, keep_before)
        elif host.path(STEAMOS_KEEP).exists():
            host.path(STEAMOS_KEEP).unlink()
        raise


def _prepare(host: Host) -> tuple[dict, str, dict]:
    if not host.bc250():
        raise SetupError("AMD BC-250 PCI device 1002:13fe was not found")
    current = status(host)
    backend = current["backend"]
    if backend == "unsupported":
        raise SetupError("No supported Limine, GRUB or grubby boot configuration was detected")
    saved = host.state(_STATE_KEY)
    originals = saved.get('replaced_values') or {}
    if originals != _values({'values': originals}):
        raise SetupError('Invalid saved kernel argument value')
    if (saved.get("arguments") or _values(saved)) and saved.get("backend") != backend and not (
            saved.get("backend") == "grub" and backend == "refind"):
        raise SetupError("The boot loader changed since these options were set; restore them first")
    return current, backend, saved


def _commit(host: Host, backend: str, saved: dict, arguments: list[str], values: dict[str, str]) -> dict:
    previous = _managed_tokens(saved.get("arguments"), _values(saved))
    tokens = _managed_tokens(arguments, values)
    if tokens == previous and not _stale(host, backend, saved):
        return status(host)
    originals = dict(saved.get('replaced_values') or {})
    restored = [f'{name}={original}' for name, original in originals.items() if name not in values]
    # These backends edit concrete entries rather than evaluating a managed
    # shell block. Put the captured value back when their override is removed.
    write_tokens = tokens + (restored if backend in {'grubby', 'limine-conf', 'refind'} else [])
    # Older releases wrote this flag in the same block as the visible options.
    # Carry it forward only when it is actually there, even after a reinstall.
    if _LEGACY_INTEL_IOMMU in _owned_tokens(host, backend):
        write_tokens.append(_LEGACY_INTEL_IOMMU)
    _write(host, backend, write_tokens, previous)
    boot_id = host.read(BOOT_ID)
    # Removals add up within one boot: taking a second option off must not
    # make the first one, still on this boot's command line, look foreign.
    removed = set(previous) - set(tokens)
    if saved.get("boot_id") == boot_id:
        removed |= set(saved.get("removed") or ())
    removed -= set(tokens)
    host.save(_STATE_KEY, {
        "backend": backend,
        "arguments": [argument for argument in ARGUMENTS if argument in set(arguments)],
        "values": {name: values[name] for name in VALUE_ARGUMENTS if name in values},
        "removed": sorted(removed),
        "boot_id": boot_id,
        "replaced_values": {name: original for name, original in originals.items() if name in values},
    })
    return status(host)


def apply(host: Host, wanted: list[str] | tuple[str, ...]) -> dict:
    """Make exactly ``wanted`` the set of switches this module manages."""
    wanted_set = set(wanted)
    if wanted_set - set(ARGUMENTS):
        raise SetupError("Only mitigations=off, nosmt, loglevel=0, the BC-250 amdgpu switches and the GDDR6 memory driver can be managed here")
    current, backend, saved = _prepare(host)
    if EAC_LSM in wanted_set and EAC_LSM not in current["allowed"]:
        raise SetupError("The EAC LSM option is only supported on Ubuntu 26.04 or older.")
    if backend == "steamos-grub" and wanted_set - set(STEAMOS_ARGUMENTS):
        if wanted_set & {KEXEC_LOAD_DISABLED, IOMMU_PASSTHROUGH_OFF, LOCKDOWN_INTEGRITY, EAC_LSM}:
            raise SetupError("SteamOS has no verified EAC Linux v2 boot setup on the BC-250")
        raise SetupError("On SteamOS only mitigations=off, nosmt, loglevel=0, GDDR6 module options and the GPU memory limit are set here")
    for argument in wanted_set:
        if current["arguments"][argument]["external"]:
            raise SetupError(f"{argument} is already set outside Control Center and is left as it is")
    if CU_UNLOCK in wanted_set and not current["arguments"][CU_UNLOCK]["managed"] and (
        current["values"][WGP_MASK]["configured"] or current["values"][WGP_MASK]["active"]
    ):
        raise SetupError("Restore the selective WGP mask and reboot before enabling the 40 CU mode")
    for argument, name in KERNEL_PARAMETERS.items():
        if (
            argument in wanted_set
            and argument not in set(saved.get("arguments") or ())
            and not current["parameters"][argument]["supported"]
        ):
            # Without the parameter the kernel ignores the argument: it would be
            # written, a reboot asked for, and nothing would change.
            raise SetupError(
                f"This kernel has no amdgpu.{name} parameter, so the argument would do nothing. "
                "It comes with the BC-250 kernel (linux-cachyos-bc250)."
            )
    if (
        MEMORY_SENSOR in wanted_set
        and MEMORY_SENSOR not in set(saved.get("arguments") or ())
        and not current["parameters"][MEMORY_SENSOR]["supported"]
    ):
        raise SetupError(
            "This kernel has no bc250_memory driver, so loading it at boot would do nothing. "
            "It comes with the BC-250 kernel (linux-cachyos-bc250)."
        )
    if (
        MEMORY_SMU_GUARD in wanted_set
        and not current["arguments"][MEMORY_SMU_GUARD]["managed"]
        and not current["parameters"][MEMORY_SMU_GUARD]["supported"]
    ):
        raise SetupError("This kernel does not ship the bc250_memory module.")
    wanted_list = [argument for argument in ARGUMENTS if argument in wanted_set]
    return _commit(host, backend, saved, wanted_list, _values(saved))


def toggle(host: Host, argument: str, enabled: bool) -> dict:
    """Update one switch under the system setup lock, preserving other changes."""
    if argument not in ARGUMENTS:
        raise SetupError("This kernel argument is not supported")
    if argument == MEMORY_SENSOR and _memory_alias_loads(host):
        current, _backend_name, _saved = _prepare(host)
        if argument not in current["allowed"] or not current["parameters"][argument]["supported"]:
            raise SetupError("The GDDR6 module is not available on this system")
        blocked = _memory_denylist(host)
        if enabled:
            if current["arguments"][MEMORY_SMU_GUARD]["configured"]:
                raise SetupError("Disable the SMU protection first; the GDDR6 driver remains blocked")
            if blocked and blocked != MEMORY_DENYLIST:
                raise SetupError(f"The GDDR6 module is blocked by {blocked}, which was preserved")
            if blocked:
                host.remove_managed(MEMORY_DENYLIST)
        elif not blocked:
            host.managed(MEMORY_DENYLIST, f"blacklist {MEMORY_MODULE}\n")
            host.run("modprobe", "-r", MEMORY_MODULE, check=False)
        return status(host)
    wanted = set(host.state(_STATE_KEY).get("arguments") or ()) & set(ARGUMENTS)
    wanted |= {a for a in ARGUMENTS if a in _owned_tokens(host, _backend(host))}
    if enabled:
        wanted.add(argument)
    else:
        wanted.discard(argument)
    return apply(host, sorted(wanted))


def set_value(host: Host, name: str, value: str | None) -> dict:
    """Manage ``name=value`` in the same block, or take it out with ``None``.

    The switches above are left exactly as they are.
    """
    if name not in VALUE_ARGUMENTS:
        raise SetupError("This kernel argument is not supported")
    if value is not None and not VALUE_ARGUMENTS[name].fullmatch(str(value)):
        raise SetupError(f"Invalid value for {name}")
    current, backend, saved = _prepare(host)
    if name in MASTA_VALUE_ARGUMENTS and value is not None:
        if backend == "steamos-grub" or not current["values"][name]["supported"]:
            raise SetupError(f"The running kernel or boot loader does not support {name}")
        if current["values"][name]["external"]:
            raise SetupError(f"{name} is already set outside Control Center")
        if name == WGP_MASK:
            if not any(int(mask, 16) for mask in value.split(",")):
                raise SetupError("At least one WGP must be enabled")
            cu = current["arguments"][CU_UNLOCK]
            if cu["configured"] or cu["active"] or cu["external"]:
                raise SetupError("Restore the 40 CU boot option and reboot before setting the selective WGP mask")
            live_service = "bc250-cu-live-manager.service"
            if host.run("systemctl", "is-enabled", live_service, check=False).strip() in {"enabled", "enabled-runtime"} or (
                host.run("systemctl", "is-active", live_service, check=False).strip() in {"active", "activating", "reloading"}
            ):
                raise SetupError("Stop and disable the CU Live Manager service before setting the selective WGP mask")
    if value is not None and current["values"][name]["external"]:
        original = current['values'][name]['external_value']
        configured = {t for t in _configured_tokens(host, backend) if t.startswith(name + '=')}
        if not original or not VALUE_ARGUMENTS[name].fullmatch(original) or len(configured) > 1:
            raise SetupError(f"Invalid value for {name}")
        saved = dict(saved)
        originals = dict(saved.get('replaced_values') or {})
        originals.setdefault(name, original)
        saved['replaced_values'] = originals
    values = _values(saved)
    if value is None:
        values.pop(name, None)
    else:
        values[name] = str(value)
    return _commit(host, backend, saved, list(saved.get("arguments") or ()), values)
