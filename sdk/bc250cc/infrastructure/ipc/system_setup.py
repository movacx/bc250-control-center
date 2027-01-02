"""Desktop bridge to the root-owned optional setup helper."""
from __future__ import annotations

import json
import re
import shlex
import subprocess
from pathlib import Path

from bc250cc.infrastructure.memory import memory_autoload

HELPER = Path("/usr/libexec/bc250-control-center/bc250-system-setup-helper")
POLICIES = {"preserve", "restore", "swap-16", "swap-32", "zram", "zswap-16", "zswap-32"}
#: The BC-250 kernel unlocks all 40 compute units itself when amdgpu is given
#: this write mode; it replaces umr and the live CU manager.
CU_UNLOCK_OPTION = "amdgpu.bc250_cc_write_mode=3"
#: What the extra compute units cost. From the linux-cachyos-bc250 notes: about
#: +30 W at a held 1500 MHz, and a board at the governor's 2 GHz default drew
#: around 181 W and reached 96 °C, which is not a sustainable operating point.
CU_UNLOCK_THERMAL_NOTE = (
    "The extra CUs raise power draw by about 30 W, and at a 2 GHz GPU clock a board reached "
    "96 °C in upstream tests: cap the GPU clock to about 1500 MHz with the governor."
)
#: Hides the kernel's boot messages, among them the RDSEED warning of the BC-250's CPU.
HIDE_BOOT_MESSAGES_OPTION = "loglevel=0"
#: MastaG's BC-250 kernel switches: the scheduler policy (optional, depends on
#: the workload), and the two features its kernel has on by default.
SCHED_POLICY_OPTION = "amdgpu.sched_policy=2"
HDMI21_OFF_OPTION = "amdgpu.bc250_hdmi21=0"
RELINK_OFF_OPTION = "amdgpu.cs_relink_ms=0"
#: Opt-in fixes of the same kernel, each for one display symptom.
CH7218_QUIRK_OPTION = "amdgpu.bc250_ch7218_quirk=1"
CH7218_VRR_OPTION = "amdgpu.bc250_ch7218_vrr=1"
PCON_FORCE_DSC_OPTION = "amdgpu.bc250_pcon_force_dsc=1"
RELINK_AT_BOOT_OPTION = "amdgpu.cs_relink_at_boot=1"
DYNAMIC_UMA_OPTION = "amdgpu.bc250_dynamic_uma=1"
DYNAMIC_UMA_OPTOUT_OPTION = "amdgpu.cyan_skillfish_dynamic_uma=0"
NVME_POLL_QUEUES_OPTION = "nvme.poll_queues=1"
KEXEC_LOAD_DISABLED_OPTION = "sysctl.kernel.kexec_load_disabled=1"
IOMMU_PASSTHROUGH_OFF_OPTION = "iommu.passthrough=0"
INTEL_IOMMU_ON_OPTION = "intel_iommu=on"
LOCKDOWN_INTEGRITY_OPTION = "lockdown=integrity"
EAC_LSM_OPTION = "lsm=landlock,lockdown,yama,integrity,apparmor,bpf"
MASTAG_VALUE_OPTIONS = {
    "wgp-mask": "amdgpu.bc250_cc_wgp_mask",
    "hdr10plus": "amdgpu.bc250_hdr10plus_vsif",
}
#: Loads Hexxeh's bc250_memory driver (shipped unloaded with that kernel) at
#: boot, so the GDDR6 temperature is published all the time.
MEMORY_SENSOR_OPTION = "modules-load=bc250_memory"
MEMORY_SMU_GUARD_OPTION = "modprobe.blacklist=bc250_memory"
#: The only kernel boot options the helper manages.
KERNEL_OPTIONS = (
    "mitigations=off", "nosmt", CU_UNLOCK_OPTION, HIDE_BOOT_MESSAGES_OPTION,
    SCHED_POLICY_OPTION, NVME_POLL_QUEUES_OPTION, KEXEC_LOAD_DISABLED_OPTION,
    IOMMU_PASSTHROUGH_OFF_OPTION, INTEL_IOMMU_ON_OPTION, LOCKDOWN_INTEGRITY_OPTION,
    EAC_LSM_OPTION,
    HDMI21_OFF_OPTION, RELINK_OFF_OPTION,
    CH7218_QUIRK_OPTION, CH7218_VRR_OPTION, PCON_FORCE_DSC_OPTION, RELINK_AT_BOOT_OPTION,
    MEMORY_SENSOR_OPTION, MEMORY_SMU_GUARD_OPTION, DYNAMIC_UMA_OPTION, DYNAMIC_UMA_OPTOUT_OPTION,
)


def inventory() -> dict:
    if not HELPER.is_file():
        return {"helper_available": False, "memory": {}, "acpi": {}, "telemetry": {}, "kernel_options": {}, "vram": {},
                "reason": "Install or update Control Center's system setup helper first"}
    try:
        info = HELPER.stat()
        if info.st_uid != 0 or info.st_mode & 0o022 or HELPER.is_symlink():
            raise ValueError("System setup helper must be root-owned")
        result = subprocess.run(["/usr/bin/python3", "-I", str(HELPER), "status"],
                                capture_output=True, text=True, timeout=20, check=True)
        data = json.loads(result.stdout)
        if data.get("protocol") != 2:
            raise ValueError("Unsupported system setup protocol")
        options = data.get("kernel_options")
        if isinstance(options, dict):
            data["kernel_options"] = memory_autoload.corrected(options, MEMORY_SENSOR_OPTION)
        return {**data, "helper_available": True}
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        return {"helper_available": False, "memory": {}, "acpi": {}, "telemetry": {}, "kernel_options": {}, "vram": {}, "reason": str(exc)}


def command(action: str, policy: str = "preserve", ttm_gib: int = 0, uma_size_mb: int = 0,
            takeover_zram: bool = False, target_mount: str = "",
            kernel_options: tuple[str, ...] = (), smt: str = "",
            mastag_option: str = "", mastag_value: str = "",
            parameter: str = "", value: str = "") -> str:
    if action not in {
        "memory-apply", "memory-tune", "acpi-install", "acpi-update", "acpi-uninstall", "acpi-check",
        "telemetry-fix", "telemetry-restore", "vram-read", "vram-apply",
        "kernel-options-set", "kernel-mastag-value", "ttm-apply", "smt-live", "quick-auth-enable", "quick-auth-disable",
    }:
        raise ValueError("Unsupported system setup action")
    kernel_options = tuple(kernel_options or ())
    if any(option not in KERNEL_OPTIONS for option in kernel_options):
        raise ValueError("Invalid kernel option request")
    if policy not in POLICIES or type(ttm_gib) is not int or ttm_gib not in {-1, 0, 8, 10, 12, 14}:
        raise ValueError("Invalid memory setup request")
    if action == "vram-apply" and (
        type(uma_size_mb) is not int or not (256 <= uma_size_mb <= 12288) or uma_size_mb & ~15 == 2048
    ):
        # 2048 MB: the BC-250 documentation warns that Linux does not boot with it.
        raise ValueError("Invalid VRAM setup request")
    if action == "smt-live" and smt not in {"on", "off"}:
        raise ValueError("Unsupported SMT action.")
    target_mount = str(target_mount or "")
    if target_mount and not re.fullmatch(r"/[A-Za-z0-9_./-]*", target_mount):
        raise ValueError("Invalid swap target mount")
    if action == "memory-tune":
        from bc250cc.application.preparation.memory_parameters import validate_parameter

        validate_parameter(parameter, value)
        args = f" --parameter {shlex.quote(parameter)}"
        if value:
            args += f" --value {shlex.quote(value)}"
    elif action == "memory-apply":
        args = f" --policy {policy} --ttm {ttm_gib}"
        if takeover_zram:
            args += " --takeover-zram"
        if target_mount:
            args += f" --target-mount {shlex.quote(target_mount)}"
    elif action == "ttm-apply":
        if ttm_gib == 0:
            raise ValueError("Choose a GPU memory limit or the kernel default")
        args = f" --ttm {ttm_gib}"
    elif action == "vram-apply":
        args = f" --uma-size {uma_size_mb}"
    elif action == "smt-live":
        args = f" --smt {smt}"
    elif action == "kernel-mastag-value":
        if mastag_option not in MASTAG_VALUE_OPTIONS or not re.fullmatch(r"[0-9a-fA-FxX,]{0,54}", mastag_value):
            raise ValueError("Invalid MastaG kernel value")
        args = f" --mastag-option {MASTAG_VALUE_OPTIONS[mastag_option]} --mastag-value {shlex.quote(mastag_value)}"
    elif action == "kernel-options-set":
        chosen = [option for option in KERNEL_OPTIONS if option in kernel_options]
        sep = ";" if len(chosen) > 1 and any("," in option for option in chosen) else ","
        wanted = sep.join(chosen)
        if len(chosen) == 1 and "," in wanted:
            wanted += ";"
        args = f" --kernel-options {shlex.quote(wanted)}"
    else:
        args = ""
    return ("set -euo pipefail\n"
            "echo '== BC250 optional system setup (testing) =='\n"
            # "ERROR:" so the terminal reads this line as the explanation
            # (HELPER-001) instead of guessing from the status (R-2c5122d2).
            f"test -x {HELPER} || {{ echo 'ERROR: Update/reinstall Control Center to install the protected system setup helper.' >&2; exit 69; }}\n"
            f"sudo {HELPER} {action}{args}\n")
