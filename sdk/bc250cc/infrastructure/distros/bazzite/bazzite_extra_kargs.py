"""The remaining BC-250 kernel options, for Bazzite, through ``rpm-ostree kargs``.

The other distributions manage these in the protected helper's boot block;
Bazzite keeps its arguments in the image deployment, so each one is the same
reversible transaction as ``nosmt`` (see ``bazzite_kargs``). Options that only
the BC-250 kernel understands are offered when the running amdgpu reports the
parameter (or when one is already staged, to take it back), so a stock Bazzite
kernel is never told to set an argument that does nothing.
"""

from __future__ import annotations

import os
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from bc250cc.infrastructure.distros.bazzite.bazzite_kargs import (
    KargSpec,
    build_karg_command,
    probe_karg,
)

PARAMETER_DIRECTORY = Path("/sys/module/amdgpu/parameters")
STATE_DIRECTORY = Path("/etc/bc250-control-center")
MEMORY_MODULE = "bc250_memory"
MEMORY_DENYLIST = "/etc/modprobe.d/bc250-control-center-memory.conf"
_MEMORY_DENY_ENTRY = re.compile(
    r"^\s*(?:blacklist\s+bc250[_-]memory\s*|install\s+bc250[_-]memory\s+\S*/(?:true|false)\b.*)$",
    re.M,
)
_MEMORY_MODPROBE_DIRS = (
    "/etc/modprobe.d",
    "/run/modprobe.d",
    "/usr/local/lib/modprobe.d",
    "/usr/lib/modprobe.d",
)


@dataclass(frozen=True)
class ExtraKarg:
    key: str
    spec: KargSpec
    title: str
    detail: str
    enable_label: str
    restore_label: str
    #: amdgpu parameter that must exist for the option to be offered; empty = always.
    parameter: str = ""
    danger: bool = False
    #: Kernel module name that must be shipped (or built under /var/lib/bc250-control-center)
    #: for the option to be offered.
    module: str = ""
    #: Optional exact regex override when sharing a generic key like modules-load= or modprobe.blacklist=.
    exact_pattern: str = ""


def _spec(key: str, argument: str, title: str, noun: str, exact_pattern: str = "") -> KargSpec:
    name = argument.split("=", 1)[0]
    pattern = exact_pattern or ("^" + name.replace(".", r"\.") + "=[A-Za-z0-9_,x]+$")
    return KargSpec(
        argument=argument,
        family=pattern,
        valid=pattern,
        state_file=STATE_DIRECTORY / f"{key}-kargs.original",
        title=f"BC250 Bazzite {title}",
        noun=noun,
        previous=f"previous {noun} setting",
        enable_action="enable",
        enabled_label="enabled",
        disabled_label="disabled",
        done_message=f"{argument} will be active after reboot.",
        restored_message=f"the previous {noun} setting will return after reboot.",
    )


def _extra(
    key, argument, title, detail, enable, restore,
    parameter="", danger=False, module="", exact_pattern="",
) -> ExtraKarg:
    return ExtraKarg(
        key, _spec(key, argument, title, key.replace("_", " "), exact_pattern),
        title, detail, enable, restore, parameter, danger, module, exact_pattern,
    )


EXTRAS: tuple[ExtraKarg, ...] = (
    _extra("sched_policy", "amdgpu.sched_policy=2", "GPU scheduler policy (non-HWS)",
           "Switches amdgpu to the software (non-HWS) GPU scheduler. Required for ROCm/KFD and smoother in "
           "certain games; applies on next boot.", "Use non-HWS scheduling", "Restore default scheduling"),
    _extra("nvme_poll_queues", "nvme.poll_queues=1", "NVMe polling queues (S3 sleep stability)",
           "Adds one dedicated NVMe polling queue to stabilize NVMe SSD resume from ACPI S3 sleep on the BC-250. "
           "Applies on next boot.", "Enable NVMe poll queues", "Restore default NVMe queues"),
    _extra("kexec_load_disabled", "sysctl.kernel.kexec_load_disabled=1", "Disable kexec at boot (Anti-cheat / EAC)",
           "Sets sysctl.kernel.kexec_load_disabled=1 at boot, required by Easy Anti-Cheat (such as Fortnite) "
           "alongside TPM 2.0, Secure Boot and IOMMU. Applies on next boot.", "Disable kexec", "Allow kexec"),
    _extra("iommu_passthrough_off", "iommu.passthrough=0", "Strict IOMMU mode (Anti-cheat / EAC)",
           "Sets iommu.passthrough=0 at boot, required by Easy Anti-Cheat (such as Fortnite). Keep Ciphay's "
           "IOMMU GPU fix installed so the BC-250 GPU stays in identity mode; applies on next boot.",
           "Enable strict IOMMU", "Restore IOMMU mode"),
    _extra("intel_iommu_on", "intel_iommu=on", "Intel IOMMU flag (Anti-cheat / EAC)",
           "Sets intel_iommu=on at boot. Ignored by AMD hardware, but Easy Anti-Cheat (such as Fortnite) checks "
           "for this flag on the kernel command line. Applies on next boot.",
           "Enable intel_iommu=on", "Remove intel_iommu=on"),
    _extra("lockdown_integrity", "lockdown=integrity", "Kernel lockdown · integrity (Anti-cheat / EAC)",
           "Sets lockdown=integrity at boot to restrict unsigned kernel modifications, often required by Easy "
           "Anti-Cheat (such as Fortnite) alongside Secure Boot. Applies on next boot.",
           "Enable lockdown", "Disable lockdown"),
    _extra("cu_unlock", "amdgpu.bc250_cc_write_mode=3", "Compute Units unlock (kernel)",
           "Unlocks all 40 GPU compute units through the BC-250 kernel at boot without umr. Turn off the live CU "
           "service first; applies on next boot.", "Unlock all 40 CUs", "Restore CU lock",
           "bc250_cc_write_mode"),
    _extra("hdmi21_off", "amdgpu.bc250_hdmi21=0", "HDMI 2.1 and DSC negotiation",
           "Disables HDMI 2.1 and DSC negotiation over DisplayPort adapters. Use only if 4K120 causes black "
           "screens or flicker; applies on next boot.", "Turn HDMI 2.1 off", "Turn HDMI 2.1 on", "bc250_hdmi21"),
    _extra("relink_off", "amdgpu.cs_relink_ms=0", "Picture recovery after a mode change",
           "Stops the kernel from re-detecting the display when video drops after a mode change. Applies on "
           "next boot.", "Turn recovery off", "Turn recovery on", "cs_relink_ms"),
    _extra("ch7218_quirk", "amdgpu.bc250_ch7218_quirk=1", "4K120 black screen fix (UGREEN / CH7218 adapter)",
           "Fixes black screens at 4K90 or 4K120 on DisplayPort to HDMI 2.1 adapters with a Chrontel CH7218 "
           "chip. Applies on next boot.", "Turn the CH7218 fix on", "Turn the CH7218 fix off",
           "bc250_ch7218_quirk"),
    _extra("ch7218_vrr", "amdgpu.bc250_ch7218_vrr=1", "VRR on CH7218 firmware 07.00.69",
           "Forces VRR support on CH7218 adapters running firmware 07.00.69 when the TV supports VRR. Applies "
           "on next boot.", "Force VRR on the adapter", "Stop forcing VRR", "bc250_ch7218_vrr"),
    _extra("pcon_force_dsc", "amdgpu.bc250_pcon_force_dsc=1", "Force DSC on a VMM7100 adapter (experimental)",
           "Experimental: forces Display Stream Compression on VMM7100 adapters to get full RGB at 4K120. "
           "Applies on next boot.", "Force DSC", "Stop forcing DSC", "bc250_pcon_force_dsc"),
    _extra("relink_at_boot", "amdgpu.cs_relink_at_boot=1", "Picture recovery at boot (experimental)",
           "Experimental: re-detects the display once on the first screen of startup for adapters already "
           "stuck before boot. Applies on next boot.", "Recover at boot", "Stop recovering at boot",
           "cs_relink_at_boot"),
    _extra("memory_sensor", "modules-load=bc250_memory",
           "GDDR6 temperature from the kernel (bc250_memory)",
           "Loads the bc250_memory driver at startup to read GDDR6 temperatures continuously. "
           "Shares the SMU mailbox with Cyan; applies on next boot.",
           "Load at boot", "Stop loading at boot",
           module="bc250_memory", exact_pattern=r"^modules-load=bc250_memory$"),
    _extra("memory_smu_guard", "modprobe.blacklist=bc250_memory",
           "SMU protection for GDDR6",
           "Prevents bc250_memory from starting automatically. Use Monitor live with Cyan out of SMU mode. "
           "Applies at next boot.",
           "Enable SMU protection", "Disable SMU protection",
           module="bc250_memory", exact_pattern=r"^modprobe\.blacklist=bc250_memory$"),
    _extra("dynamic_uma", "amdgpu.bc250_dynamic_uma=1", "Dynamic UMA (MastaG kernel)",
           "Enables the kernel scanout fix on boards configured with up to 1 GiB of reserved UMA VRAM. "
           "Applies on next boot.", "Enable Dynamic UMA", "Disable Dynamic UMA", "bc250_dynamic_uma"),
    _extra("dynamic_uma_optout", "amdgpu.cyan_skillfish_dynamic_uma=0", "Dynamic UMA 512 MiB patch opt-out",
           "Temporarily bypasses the 512 MiB Dynamic UMA scanout patch without uninstalling the patched amdgpu "
           "module. Applies on next boot.", "Disable 512 MiB UMA patch", "Re-enable 512 MiB UMA patch",
           "cyan_skillfish_dynamic_uma"),
)
BY_KEY = {item.key: item for item in EXTRAS}


def _memory_alias_loads() -> bool:
    try:
        kernel = os.uname().release
        aliases = Path(f"/usr/lib/modules/{kernel}/modules.alias").read_text(encoding="utf-8", errors="replace")
    except OSError:
        return False
    return any(
        "BC-250" in line and line.split()[-1:] == [MEMORY_MODULE]
        for line in aliases.splitlines() if MEMORY_MODULE in line
    )


def _memory_denylist() -> str:
    for directory in _MEMORY_MODPROBE_DIRS:
        base = Path(directory)
        if not base.is_dir():
            continue
        for item in sorted(base.glob("*.conf")):
            try:
                text = item.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            if _MEMORY_DENY_ENTRY.search(text):
                return f"{directory}/{item.name}"
    return ""


def _memory_sensor_command(action: str) -> str:
    """Match CachyOS/Fedora semantics for ``bc250_memory`` on Bazzite.

    When the module is autoloaded by DMI alias or already loaded from our
    per-kernel build under ``/var/lib/bc250-control-center``, toggling it off
    blacklists/unloads it instead of pretending ``modules-load=`` was set in
    ``rpm-ostree kargs``.
    """
    action = str(action or "").strip().lower()
    if action not in {"enable", "restore", "status"}:
        raise ValueError("Unsupported Bazzite kernel option action.")
    karg_script = build_karg_command(BY_KEY["memory_sensor"].spec, action)
    if action == "status":
        return karg_script
    if action == "restore":
        return "\n".join((
            "set -Eeuo pipefail",
            "export LANG=C LC_ALL=C",
            "echo '== BC250 Bazzite GDDR6 temperature (bc250_memory) =='",
            "sudo -v",
            f"if sudo test -f {STATE_DIRECTORY / 'memory_sensor-kargs.original'}; then",
            karg_script,
            "  exit 0",
            "fi",
            f"bc250_alias=0; grep -qs 'BC-250.*{MEMORY_MODULE}' \"/usr/lib/modules/$(uname -r)/modules.alias\" && bc250_alias=1 || true",
            'if [ "$bc250_alias" = 1 ]; then',
            f"  printf 'blacklist {MEMORY_MODULE}\\n' | sudo tee {MEMORY_DENYLIST} >/dev/null",
            f"  sudo chmod 0644 {MEMORY_DENYLIST}",
            'fi',
            f"if [ -d /sys/module/{MEMORY_MODULE} ]; then",
            f"  sudo modprobe -r {MEMORY_MODULE} 2>/dev/null || sudo rmmod {MEMORY_MODULE} 2>/dev/null || "
            f"{{ echo 'ERROR: {MEMORY_MODULE} is in use and could not be unloaded.'; exit 69; }}",
            'fi',
            f"echo 'OK: {MEMORY_MODULE} stopped.'",
        ))
    # enable
    return "\n".join((
        "set -Eeuo pipefail",
        "export LANG=C LC_ALL=C",
        "echo '== BC250 Bazzite GDDR6 temperature (bc250_memory) =='",
        "sudo -v",
        f"if sudo test -f {MEMORY_DENYLIST}; then sudo rm -f {MEMORY_DENYLIST}; fi",
        f"bc250_ko=\"/var/lib/bc250-control-center/kernel-modules/$(uname -r)/{MEMORY_MODULE}.ko\"",
        f"if [ ! -d /sys/module/{MEMORY_MODULE} ] && [ -f \"$bc250_ko\" ]; then",
        '  sudo insmod "$bc250_ko"',
        f"  echo 'OK: {MEMORY_MODULE} loaded from the per-kernel Bazzite build.'",
        "  exit 0",
        "fi",
        f"if [ -d /sys/module/{MEMORY_MODULE} ]; then",
        f"  echo 'OK: {MEMORY_MODULE} is already loaded.'",
        "  exit 0",
        "fi",
        karg_script,
    ))


def build_extra_command(key: str, action: str) -> str:
    if key not in BY_KEY:
        raise ValueError("Unsupported Bazzite kernel option.")
    if key == "memory_sensor":
        return _memory_sensor_command(action)
    return build_karg_command(BY_KEY[key].spec, action)


def _module_available(module: str, runner: Callable[..., subprocess.CompletedProcess[str]]) -> bool:
    if not module:
        return True
    try:
        kernel = os.uname().release
    except OSError:
        kernel = ""
    if kernel and Path(f"/var/lib/bc250-control-center/kernel-modules/{kernel}/{module}.ko").is_file():
        return True
    try:
        res = runner(("modinfo", "-F", "filename", module), check=False, capture_output=True, text=True, timeout=3,
                     env={**os.environ, "LANG": "C", "LC_ALL": "C"})
        return res.returncode == 0 and bool(res.stdout.strip())
    except (OSError, subprocess.SubprocessError):
        return False


def probe_bazzite_extra(
    *,
    proc_cmdline: Path = Path("/proc/cmdline"),
    parameter_directory: Path = PARAMETER_DIRECTORY,
    runner: Callable[..., subprocess.CompletedProcess[str]] = subprocess.run,
) -> dict[str, dict[str, object]]:
    """State of every extra option; ``rpm-ostree kargs`` is asked only once."""
    try:
        result = runner(("rpm-ostree", "kargs"), check=False, capture_output=True, text=True, timeout=20,
                        env={**os.environ, "LANG": "C", "LC_ALL": "C"})
        staged = result.stdout.split() if result.returncode == 0 else None
    except (OSError, subprocess.SubprocessError):
        staged = None
    module_cache: dict[str, bool] = {}
    out: dict[str, dict[str, object]] = {}
    for item in EXTRAS:
        # Reuse the single-argument probe for the root-owned state check, with
        # the kargs answer already in hand.
        def cached(*_args, _staged=staged, **_kwargs):
            return subprocess.CompletedProcess(
                ("rpm-ostree", "kargs"), 0 if _staged is not None else 1,
                " ".join(_staged or ()), "")

        state = probe_karg(item.spec, proc_cmdline=proc_cmdline, runner=cached)
        if item.module:
            if item.module not in module_cache:
                module_cache[item.module] = _module_available(item.module, runner)
            supported = module_cache[item.module]
        else:
            supported = (not item.parameter) or (parameter_directory / item.parameter).exists()
        state["supported"] = bool(supported or state["managed"] or state["configured"])
        if item.key == "memory_sensor":
            loaded = Path(f"/sys/module/{MEMORY_MODULE}").exists()
            if _memory_alias_loads():
                blocked = _memory_denylist()
                loads = not blocked
                state.update({
                    "configured": loads,
                    "managed": loads,
                    "active": loaded,
                    "external": bool(blocked and blocked != MEMORY_DENYLIST),
                    "reboot_required": False,
                    "autoload_alias": True,
                })
            elif loaded and not state["configured"]:
                state.update({
                    "configured": True,
                    "managed": True,
                    "active": True,
                    "external": False,
                    "reboot_required": False,
                })
        out[item.key] = state
    return out
