"""Which compatibility rows each distribution gets. Shared by the desktop and the terminal interface."""

from __future__ import annotations

from collections.abc import Mapping

CACHYOS_EAC_SETUP = (
    "Runs CachyOS's official eac-setup tool to enroll the CachyOS EAC CA certificate, "
    "install linux-cachyos-eac and systemd-boot-cachyos-signed, and create a separate "
    "UEFI entry (CachyOS EAC). Your normal Limine boot entry stays untouched."
)
CACHYOS_EAC_BOOT = (
    "Sets UEFI BootNext to CachyOS EAC and restarts the board once into the signed "
    "Easy Anti-Cheat kernel. Do not pick linux-cachyos-eac from Limine; use this "
    "one-time boot instead. The next normal reboot returns to your default kernel."
)
BAZZITE_EAC_ENABLE = (
    "Runs Bazzite's official ujust check-anticheat --set-kargs command to apply the "
    "Easy Anti-Cheat Linux v2 boot arguments. Reboot to apply."
)
BAZZITE_EAC_REVERT = (
    "Runs Bazzite's official ujust check-anticheat --unset-kargs command to remove the "
    "Easy Anti-Cheat Linux v2 boot arguments. Reboot to apply."
)

#: Where the SteamOS toolkit's own row replaces ours. Ours stays visible for
#: anyone who already has it installed, so it can still be updated or removed.
SUPERSEDED_WHEN = frozenset({"", "not-installed", "unsupported", "managed-elsewhere", "hardware-vcn", "unknown"})

STEAMOS_UMA_DETAIL = (
    "The bundled UMA patch is not verified for the SteamOS kernel. Check its status and upstream project; "
    "installation is unavailable until the exact kernel source is supported."
)

#: ACPI states that mean this application put something there.
NATIVE_ACPI_PRESENT = frozenset({"active", "pending-reboot", "not-active", "incomplete",
                                 "outdated", "needs-repair", "needs-check"})


def distribution_group(family: str) -> str:
    family = str(family or "").strip().lower()
    if family in {"arch", "cachyos", "manjaro"}:
        return "arch"
    if family in {"ubuntu", "debian"}:
        return "debian"
    if family in {"steamos", "bazzite", "fedora"}:
        return family
    return "other"


def acpi_offered(group: str, status: str) -> bool:
    """SteamOS uses the toolkit's ACPI row; ours stays there only while one of ours is in place."""
    return status in NATIVE_ACPI_PRESENT if group == "steamos" else group in {"arch", "bazzite"}


def native_row_offered(group: str, state: str) -> bool:
    """A row of ours that the SteamOS toolkit also has (VA-API, AC-3, HDMI-CEC)."""
    return group != "steamos" or state not in SUPERSEDED_WHEN


def dynamic_uma_route(tools: Mapping, family: str) -> str:
    """Select the same UMA route on each frontend from the detected system."""
    from bc250cc.infrastructure.ipc.system_setup import DYNAMIC_UMA_OPTION

    kernel = (tools.get("system_setup") or {}).get("kernel_options") or {}
    parameter = (kernel.get("parameters") or {}).get(DYNAMIC_UMA_OPTION) or {}
    argument = (kernel.get("arguments") or {}).get(DYNAMIC_UMA_OPTION) or {}
    if parameter.get("supported") or argument.get("managed"):
        return "native"
    if tools.get("os_rpm_ostree"):
        return "rpm-ostree"
    if tools.get("os_immutable") or (tools.get("os_family") or family) in {"steamos", "bazzite"}:
        return "status"
    return "dkms"


def directmesh_offered(group: str, state: dict) -> bool:
    if group == "steamos":
        return bool(state.get("installed"))
    return group in {"arch", "bazzite", "fedora", "debian"} or bool(
        state.get("supported") or state.get("installed")
    )
