"""The kernel boot options' names, buttons and questions, for every frontend."""

from __future__ import annotations

import re

from bc250cc.infrastructure.ipc.system_setup import (
    CH7218_QUIRK_OPTION,
    CH7218_VRR_OPTION,
    CU_UNLOCK_OPTION,
    DYNAMIC_UMA_OPTION,
    DYNAMIC_UMA_OPTOUT_OPTION,
    EAC_LSM_OPTION,
    HDMI21_OFF_OPTION,
    HIDE_BOOT_MESSAGES_OPTION,
    INTEL_IOMMU_ON_OPTION,
    IOMMU_PASSTHROUGH_OFF_OPTION,
    KEXEC_LOAD_DISABLED_OPTION,
    LOCKDOWN_INTEGRITY_OPTION,
    MEMORY_SENSOR_OPTION,
    MEMORY_SMU_GUARD_OPTION,
    NVME_POLL_QUEUES_OPTION,
    PCON_FORCE_DSC_OPTION,
    RELINK_AT_BOOT_OPTION,
    RELINK_OFF_OPTION,
    SCHED_POLICY_OPTION,
)

MASTAG_VALUES = (
    ("wgp-mask", "amdgpu.bc250_cc_wgp_mask", "Selective CU mask", "Four 5-bit hex values: SE0.SH0,SE0.SH1,SE1.SH0,SE1.SH1 (0x00 to 0x1f each)", "0x1f,0x1f,0x1f,0x1f"),
    ("hdr10plus", "amdgpu.bc250_hdr10plus_vsif", "HDR10+ fixed payload (experimental)", "54 hexadecimal digits starting with 8b8490", "8b8490" + "0" * 48),
)


def valid_mastag_value(key: str, value: object) -> bool:
    if not isinstance(value, str):
        return False
    if key == "wgp-mask":
        return bool(re.fullmatch(r"0x[01]?[0-9a-f](?:,0x[01]?[0-9a-f]){3}", value, re.I)) and any(int(part, 16) for part in value.split(","))
    return key == "hdr10plus" and bool(re.fullmatch(r"8b8490[0-9a-f]{48}", value, re.I))

#: The two boot options, in the order the panel shows them.
ROWS = (
    ("mitigations=off", "CPU security mitigations", "Disable mitigations", "Restore mitigations"),
    ("nosmt", "Simultaneous multithreading (SMT)", "Disable SMT", "Restore SMT"),
    (CU_UNLOCK_OPTION, "Compute Units unlock (kernel)", "Unlock all 40 CUs", "Restore CU lock"),
    (HIDE_BOOT_MESSAGES_OPTION, "Boot messages (hides the RDSEED warning)", "Hide boot messages", "Show boot messages"),
    (SCHED_POLICY_OPTION, "GPU scheduler policy (non-HWS)", "Use non-HWS scheduling", "Restore default scheduling"),
    (NVME_POLL_QUEUES_OPTION, "NVMe polling queues (S3 sleep stability)", "Enable NVMe poll queues", "Restore default NVMe queues"),
    (KEXEC_LOAD_DISABLED_OPTION, "Disable kexec at boot (Anti-cheat / EAC)", "Disable kexec", "Allow kexec"),
    (IOMMU_PASSTHROUGH_OFF_OPTION, "Strict IOMMU mode (Anti-cheat / EAC)", "Enable strict IOMMU", "Restore IOMMU mode"),
    (INTEL_IOMMU_ON_OPTION, "Intel IOMMU flag (Anti-cheat / EAC)", "Enable intel_iommu=on", "Remove intel_iommu=on"),
    (LOCKDOWN_INTEGRITY_OPTION, "Kernel lockdown · integrity (Anti-cheat / EAC)", "Enable lockdown", "Disable lockdown"),
    (EAC_LSM_OPTION, "BPF LSM stack (Ubuntu 26.04 or older · EAC)", "Enable BPF LSM", "Restore LSM"),
    (HDMI21_OFF_OPTION, "HDMI 2.1 and DSC negotiation", "Turn HDMI 2.1 off", "Turn HDMI 2.1 on"),
    (RELINK_OFF_OPTION, "Picture recovery after a mode change", "Turn recovery off", "Turn recovery on"),
    # Opt-in fixes of MastaG's kernel, each for one symptom; off by default there.
    (CH7218_QUIRK_OPTION, "4K120 black screen fix (UGREEN / CH7218 adapter)", "Turn the CH7218 fix on", "Turn the CH7218 fix off"),
    (CH7218_VRR_OPTION, "VRR on CH7218 firmware 07.00.69", "Force VRR on the adapter", "Stop forcing VRR"),
    (PCON_FORCE_DSC_OPTION, "Force DSC on a VMM7100 adapter (experimental)", "Force DSC", "Stop forcing DSC"),
    (RELINK_AT_BOOT_OPTION, "Picture recovery at boot (experimental)", "Recover at boot", "Stop recovering at boot"),
    # Off on purpose: the driver patches the SMU firmware and shares its mailbox.
    (MEMORY_SENSOR_OPTION, "GDDR6 temperature from the kernel (bc250_memory)", "Load at boot", "Stop loading at boot"),
    (MEMORY_SMU_GUARD_OPTION, "SMU protection for GDDR6", "Enable SMU protection", "Disable SMU protection"),
    (DYNAMIC_UMA_OPTION, "Dynamic UMA (MastaG kernel)", "Enable Dynamic UMA", "Disable Dynamic UMA"),
    (DYNAMIC_UMA_OPTOUT_OPTION, "Dynamic UMA 512 MiB patch opt-out", "Disable 512 MiB UMA patch", "Re-enable 512 MiB UMA patch"),
)
#: Options only the BC-250 kernel has a parameter for: offered where the
#: kernel reports it (or where one is already staged, to take it back).
PARAMETER_OPTIONS = frozenset({
    HDMI21_OFF_OPTION, RELINK_OFF_OPTION,
    CH7218_QUIRK_OPTION, CH7218_VRR_OPTION, PCON_FORCE_DSC_OPTION, RELINK_AT_BOOT_OPTION,
    MEMORY_SENSOR_OPTION,
    MEMORY_SMU_GUARD_OPTION,
    DYNAMIC_UMA_OPTION,
    DYNAMIC_UMA_OPTOUT_OPTION,
})
#: Options that give something up, and so are drawn as a warning. Unlocking
#: compute units gives nothing up: it is the BC-250 kernel's own method.
#: Hiding boot messages risks nothing for the board; it is explained in its
#: confirmation, not painted red.
NEUTRAL = frozenset({
    CU_UNLOCK_OPTION, HIDE_BOOT_MESSAGES_OPTION, SCHED_POLICY_OPTION, NVME_POLL_QUEUES_OPTION,
    KEXEC_LOAD_DISABLED_OPTION, IOMMU_PASSTHROUGH_OFF_OPTION, INTEL_IOMMU_ON_OPTION, LOCKDOWN_INTEGRITY_OPTION,
    EAC_LSM_OPTION,
    HDMI21_OFF_OPTION, RELINK_OFF_OPTION,
    CH7218_QUIRK_OPTION, CH7218_VRR_OPTION, PCON_FORCE_DSC_OPTION, RELINK_AT_BOOT_OPTION,
    DYNAMIC_UMA_OPTOUT_OPTION,
})

#: Concise hover tooltips shown on each boot parameter's action button.
TOOLTIPS = {
    "mitigations=off": (
        "Turns off kernel CPU vulnerability protections to reduce overhead in some workloads. "
        "Exposes the CPU to security flaws; applies on next boot."
    ),
    "nosmt": (
        "Runs one thread per physical CPU core instead of two. "
        "Helps frame pacing in some games and hurts others; applies on next boot."
    ),
    CU_UNLOCK_OPTION: (
        "Unlocks all 40 GPU compute units through the BC-250 kernel at boot without umr. "
        "Turn off the live CU service first; applies on next boot."
    ),
    HIDE_BOOT_MESSAGES_OPTION: (
        "Silences on-screen kernel messages during startup, including the BC-250 RDSEED warning. "
        "Logs remain available in dmesg; applies on next boot."
    ),
    SCHED_POLICY_OPTION: (
        "Switches amdgpu to the software (non-HWS) GPU scheduler. "
        "Required for ROCm/KFD and smoother in certain games; applies on next boot."
    ),
    NVME_POLL_QUEUES_OPTION: (
        "Adds one dedicated NVMe polling queue to stabilize NVMe SSD resume from ACPI S3 sleep "
        "on the BC-250. Applies on next boot."
    ),
    KEXEC_LOAD_DISABLED_OPTION: (
        "Sets sysctl.kernel.kexec_load_disabled=1 at boot, required by Easy Anti-Cheat "
        "(such as Fortnite) alongside TPM 2.0, Secure Boot and IOMMU. Applies on next boot."
    ),
    IOMMU_PASSTHROUGH_OFF_OPTION: (
        "Sets iommu.passthrough=0 at boot, required by Easy Anti-Cheat (such as Fortnite). "
        "Keep Ciphay's IOMMU GPU fix installed so the BC-250 GPU stays in identity mode; applies on next boot."
    ),
    INTEL_IOMMU_ON_OPTION: (
        "Sets intel_iommu=on at boot. Ignored by AMD hardware, but Easy Anti-Cheat (such as Fortnite) "
        "checks for this flag on the kernel command line. Applies on next boot."
    ),
    LOCKDOWN_INTEGRITY_OPTION: (
        "Sets lockdown=integrity at boot to restrict unsigned kernel modifications, often required by "
        "Easy Anti-Cheat (such as Fortnite) alongside Secure Boot. Applies on next boot."
    ),
    EAC_LSM_OPTION: (
        "Sets lsm=landlock,lockdown,yama,integrity,apparmor,bpf at boot. Required by Easy Anti-Cheat "
        "Linux v2 on Ubuntu 26.04 or older (not needed on Debian, Fedora, CachyOS or Ubuntu 26.10+). Applies on next boot."
    ),
    HDMI21_OFF_OPTION: (
        "Disables HDMI 2.1 and DSC negotiation over DisplayPort adapters. "
        "Use only if 4K120 causes black screens or flicker; applies on next boot."
    ),
    RELINK_OFF_OPTION: (
        "Stops the kernel from re-detecting the display when video drops after a mode change. "
        "Applies on next boot."
    ),
    CH7218_QUIRK_OPTION: (
        "Fixes black screens at 4K90 or 4K120 on DisplayPort to HDMI 2.1 adapters "
        "with a Chrontel CH7218 chip (such as UGREEN). Applies on next boot."
    ),
    CH7218_VRR_OPTION: (
        "Forces VRR support on CH7218 adapters running firmware 07.00.69 "
        "when the TV supports VRR. Applies on next boot."
    ),
    PCON_FORCE_DSC_OPTION: (
        "Experimental: forces Display Stream Compression on VMM7100 adapters "
        "to get full RGB at 4K120 instead of 4:2:2. Applies on next boot."
    ),
    RELINK_AT_BOOT_OPTION: (
        "Experimental: re-detects the display once on the first screen of startup "
        "for adapters already stuck before boot. Applies on next boot."
    ),
    MEMORY_SENSOR_OPTION: (
        "Loads the bc250_memory driver at startup to read GDDR6 temperatures continuously. "
        "Shares the SMU mailbox with Cyan; applies on next boot."
    ),
    MEMORY_SMU_GUARD_OPTION: (
        "Prevents bc250_memory from starting automatically. Use Monitor live with Cyan out of SMU mode. Applies at next boot."
    ),
    DYNAMIC_UMA_OPTION: (
        "Enables MastaG's kernel scanout fix on boards configured with up to 1 GiB "
        "of reserved UMA VRAM. Applies on next boot."
    ),
    DYNAMIC_UMA_OPTOUT_OPTION: (
        "Temporarily bypasses the 512 MiB Dynamic UMA scanout patch without uninstalling "
        "the patched amdgpu module. Applies on next boot."
    ),
}

#: What is asked before one is added: (title, text, button, tone). Restoring needs no question.
CONFIRMATIONS = {
    MEMORY_SMU_GUARD_OPTION: (
        "Enable SMU protection",
        "This keeps bc250_memory from loading automatically from the next boot, including through its hardware alias. "
        "Monitor live stays available when Cyan is stopped or uses the kernel backend with the SMU frequency fix off. "
        "Turn the protection off here to restore the previous boot behavior.",
        "Enable SMU protection",
        "orange",
    ),
    DYNAMIC_UMA_OPTION: (
        "Enable Dynamic UMA",
        "Uses MastaG's built-in scanout fix on boards with up to 1 GiB of reserved VRAM. The change applies after reboot.",
        "Enable Dynamic UMA",
        "orange",
    ),
    DYNAMIC_UMA_OPTOUT_OPTION: (
        "Disable 512 MiB Dynamic UMA patch",
        "Bypasses the patched amdgpu 512 MiB Dynamic UMA scanout behavior from the next boot without removing the module.",
        "Disable 512 MiB UMA patch",
        "orange",
    ),
    NVME_POLL_QUEUES_OPTION: (
        "Enable NVMe polling queues",
        "Sets nvme.poll_queues=1 on the kernel command line, which avoids NVMe controller timeouts when waking from ACPI S3 sleep on the BC-250. The change applies after reboot and can be restored from Control Center.",
        "Enable NVMe poll queues",
        "orange",
    ),
    KEXEC_LOAD_DISABLED_OPTION: (
        "Disable kexec at boot (Anti-cheat / EAC)",
        "Sets sysctl.kernel.kexec_load_disabled=1 on the kernel command line so the running kernel cannot be replaced via kexec. Required by Easy Anti-Cheat (such as Fortnite) on Linux. The change applies after reboot and can be restored from Control Center.",
        "Disable kexec",
        "orange",
    ),
    IOMMU_PASSTHROUGH_OFF_OPTION: (
        "Strict IOMMU mode (Anti-cheat / EAC)",
        "Sets iommu.passthrough=0 on the kernel command line, required by Easy Anti-Cheat (such as Fortnite) on Linux. Make sure Ciphay's IOMMU GPU fix is installed so the BC-250 GPU stays in identity mode. The change applies after reboot and can be restored from Control Center.",
        "Enable strict IOMMU",
        "orange",
    ),
    INTEL_IOMMU_ON_OPTION: (
        "Intel IOMMU flag (Anti-cheat / EAC)",
        "Sets intel_iommu=on on the kernel command line. AMD hardware ignores this flag, but Easy Anti-Cheat (such as Fortnite) requires it to be present at boot. The change applies after reboot and can be restored from Control Center.",
        "Enable intel_iommu=on",
        "orange",
    ),
    LOCKDOWN_INTEGRITY_OPTION: (
        "Kernel lockdown · integrity (Anti-cheat / EAC)",
        "Sets lockdown=integrity on the kernel command line to block unsigned kernel modifications, required by Easy Anti-Cheat (such as Fortnite) on Linux. Note: while active, direct flashrom writes are blocked until you disable it. The change applies after reboot and can be restored from Control Center.",
        "Enable lockdown",
        "orange",
    ),
    EAC_LSM_OPTION: (
        "BPF LSM stack (Ubuntu 26.04 or older · EAC)",
        "Sets lsm=landlock,lockdown,yama,integrity,apparmor,bpf on the kernel command line. Easy Anti-Cheat Linux v2 requires this on Ubuntu 26.04 or older alongside lockdown=integrity, iommu.passthrough=0, intel_iommu=on and sysctl.kernel.kexec_load_disabled=1. The change applies after reboot and can be restored from Control Center.",
        "Enable BPF LSM",
        "orange",
    ),
    CU_UNLOCK_OPTION: ("Unlock all 40 compute units with the kernel", (
        "The BC-250 kernel unlocks the compute units by itself when amdgpu starts, so umr "
        "and the CU live manager are not needed. Turn off the live manager's boot service "
        "so only one of them sets the CUs. A board with a damaged CU pair cannot run all "
        "40. The change applies after reboot and can be restored from Control Center."
    ), "Unlock 40 CUs", "orange"),
    "mitigations=off": ("Disable CPU security mitigations", (
        "This disables optional kernel protections against multiple CPU vulnerabilities. "
        "It may improve performance in some workloads. The change applies after reboot "
        "and can be restored from Control Center."
    ), "Disable mitigations", "red"),
    HIDE_BOOT_MESSAGES_OPTION: ("Hide the kernel's boot messages", (
        "The BC-250's CPU makes the kernel print a warning about its random-number "
        "instructions (RDSEED) at every boot. This hides it by silencing all kernel messages "
        "on screen while the system starts, errors included, so a boot problem will show "
        "nothing there. It fixes nothing: the messages stay in dmesg and the system log. "
        "The change applies after reboot and can be restored from Control Center."
    ), "Hide boot messages", "orange"),
    SCHED_POLICY_OPTION: ("Use the non-HWS GPU scheduler", (
        "Some systems and games run smoother with the software GPU scheduler "
        "(amdgpu.sched_policy=2), others slower, so measure yours. ROCm and KFD work needs it. "
        "The change applies after reboot and can be restored from Control Center."
    ), "Use non-HWS scheduling", "orange"),
    HDMI21_OFF_OPTION: ("Turn HDMI 2.1 negotiation off", (
        "This removes 4K120 at 4:4:4 through a DisplayPort to HDMI 2.1 adapter. Only do it if "
        "that negotiation gives you a black screen or flicker. The change applies after "
        "reboot and can be restored from Control Center."
    ), "Turn HDMI 2.1 off", "orange"),
    RELINK_OFF_OPTION: ("Turn picture recovery off", (
        "The kernel re-detects the display when the picture stays off after a mode change. "
        "Turning this off leaves a lost picture as it is. The change applies after reboot "
        "and can be restored from Control Center."
    ), "Turn recovery off", "orange"),
    CH7218_QUIRK_OPTION: ("Turn the CH7218 adapter fix on", (
        "Only for a DisplayPort to HDMI 2.1 adapter with a Chrontel CH7218 chip (UGREEN and "
        "others) where 4K60 works but 4K90 or 4K120 gives a black screen. It makes the driver "
        "treat the adapter as the HDMI 2.1 converter it is. Many CH7218 adapters work without "
        "it and nothing tells them apart, so leave it off unless you have that symptom. It "
        "needs HDMI 2.1 negotiation on. The change applies after reboot and can be restored "
        "from Control Center."
    ), "Turn the CH7218 fix on", "orange"),
    CH7218_VRR_OPTION: ("Force VRR on the CH7218 adapter", (
        "UGREEN's 07.00.69 firmware for the CH7218 adapter no longer tells the driver that it "
        "supports VRR, so none is offered although the TV has it. This makes the driver assume "
        "it does. It was tested on one setup: if the picture misbehaves with VRR on, turn it "
        "off again. It needs HDMI 2.1 negotiation on. The change applies after reboot and can "
        "be restored from Control Center."
    ), "Force VRR on the adapter", "orange"),
    PCON_FORCE_DSC_OPTION: ("Force DSC on the adapter", (
        "Experimental. For a DisplayPort to HDMI 2.1 adapter that reports no DSC decoder, such "
        "as the Cable Matters 102101 (VMM7100), and so gives 4K120 in 4:2:2 instead of RGB. "
        "The driver then drives it as if it had DSC. Either 4K120 comes out in full colour, or "
        "the screen stays black at 4K120 and you turn it off again. The change applies after "
        "reboot and can be restored from Control Center."
    ), "Force DSC", "orange"),
    RELINK_AT_BOOT_OPTION: ("Recover the picture at boot", (
        "Experimental. Re-detects the display once on the first screen of each boot, for an "
        "adapter that was already stuck before the machine started. Each re-detect costs a real "
        "mode change, so leave it off unless you have that symptom. The change applies after "
        "reboot and can be restored from Control Center."
    ), "Recover at boot", "orange"),
    MEMORY_SENSOR_OPTION: ("Load the GDDR6 memory driver at boot", (
        "The kernel's bc250_memory driver then publishes the temperature of the eight GDDR6 "
        "chips all the time, without pressing Monitor live. To read it, the driver patches the "
        "SMU firmware in memory, and it asks the SMU for readings through the same single "
        "mailbox that Cyan and CPU overclocking use. It does not make the board more stable: "
        "it adds one more user to that mailbox, and if two of them collide the board can "
        "freeze until it is switched off at the plug. Leave it off unless you need the "
        "temperature all the time. The change applies after reboot; to undo the patch, "
        "switch the board off completely."
    ), "Load at boot", "orange"),
    "nosmt": ("Disable simultaneous multithreading", (
        "The CPU runs one thread per core: 6 or 8 threads instead of 12 or 16. Some games "
        "run smoother, others slower; measure yours. The change applies after reboot and "
        "can be restored from Control Center."
    ), "Disable SMT", "orange"),
}


def bazzite_toggle_work(service, option: str, on: bool):
    from bc250cc.infrastructure.distros.bazzite.bazzite_extra_kargs import EXTRAS

    if option == "mitigations=off":
        return lambda: service.gestionar_mitigaciones_bazzite("restore" if on else "disable")
    if option == "nosmt":
        return lambda: service.gestionar_smt_bazzite("restore" if on else "disable")
    if option == "loglevel=0":
        return lambda: service.gestionar_mensajes_arranque_bazzite("restore" if on else "hide")
    by_arg = {spec.spec.argument: spec.key for spec in EXTRAS}
    key = by_arg.get(option)
    if key:
        return lambda k=key, a=("restore" if on else "enable"): service.gestionar_karg_bazzite(k, a)
    return None
