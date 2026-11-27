"""Executable integration manifest for reviewed third-party BC250 tools.

The manifest describes trust and lifecycle boundaries.  It never downloads,
executes or updates a tool; adapters provide read-only checkout evidence only.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import asdict, dataclass
from enum import StrEnum
from pathlib import Path
from urllib.parse import urlparse

_PAYLOAD_DISTRIBUTION_MODES = frozenset({
    "bundled-reviewed-snapshot",
    "runtime-fetch-reviewed-revision",
    "runtime-fetch-upstream-main",
    "reference-only",
})


@dataclass(frozen=True)
class ExternalToolSpec:
    key: str
    upstream: str
    license: str
    reviewed_revision: str
    privilege_class: str
    hardware_writes: bool
    automated: bool
    rollback: str
    validation_level: str
    update_strategy: str = "reviewed-revision"
    payload_distribution: str = "runtime-fetch-reviewed-revision"

    def validation_issues(self) -> tuple[str, ...]:
        issues: list[str] = []
        parsed = urlparse(self.upstream)
        if parsed.scheme != "https" or not parsed.netloc:
            issues.append("canonical HTTPS upstream is required")
        tracks_upstream = self.payload_distribution == "runtime-fetch-upstream-main"
        if self.automated and self.privilege_class != "userspace" and not tracks_upstream:
            revision = self.reviewed_revision.lower()
            if len(revision) != 40 or any(char not in "0123456789abcdef" for char in revision):
                issues.append("automated privileged integration requires an immutable 40-character revision")
        if tracks_upstream and self.update_strategy != "upstream-branch":
            issues.append("moving upstream payload requires the upstream-branch update strategy")
        if self.automated and self.privilege_class != "userspace":
            if not self.rollback.strip():
                issues.append("automated privileged integration requires rollback documentation")
        if not self.license.strip():
            issues.append("license review is missing")
        if self.payload_distribution not in _PAYLOAD_DISTRIBUTION_MODES:
            issues.append("payload distribution mode is invalid")
        if self.bundled_payload and not self.redistribution_ready:
            issues.append("bundled payload requires a declared upstream license")
        return tuple(issues)

    @property
    def adoption_ready(self) -> bool:
        return not self.validation_issues()

    @property
    def redistribution_ready(self) -> bool:
        normalized = self.license.strip().lower()
        return normalized not in {
            "", "unknown", "not-declared", "not-declared-upstream"
        }

    @property
    def release_gates(self) -> tuple[str, ...]:
        if self.redistribution_ready:
            return ()
        return (
            "upstream license is not declared; keep the integration runtime-fetch-only and do not bundle its payload",
        )

    @property
    def bundled_payload(self) -> bool:
        return self.payload_distribution.startswith("bundled-")

    def to_dict(self) -> dict[str, object]:
        result = asdict(self)
        result["adoption_ready"] = self.adoption_ready
        result["redistribution_ready"] = self.redistribution_ready
        result["release_gates"] = list(self.release_gates)
        result["validation_issues"] = list(self.validation_issues())
        return result


class LifecycleAction(StrEnum):
    CHECK = "check"
    INSTALL = "install"
    APPLY = "apply"
    ROLLBACK = "rollback"
    UNINSTALL = "uninstall"


@dataclass(frozen=True)
class ExternalToolLifecycle:
    """Uniform lifecycle metadata without hiding tool-specific hardware logic."""

    install_contract: str
    health_contract: str
    uninstall_contract: str
    known_conflicts: tuple[str, ...]
    maintainer_note: str
    user_vocabulary: str
    deprecation_owner: str
    actions: frozenset[LifecycleAction]

    def validation_issues(self) -> tuple[str, ...]:
        fields = {
            "install contract": self.install_contract,
            "health contract": self.health_contract,
            "uninstall contract": self.uninstall_contract,
            "maintainer note": self.maintainer_note,
            "user vocabulary": self.user_vocabulary,
            "deprecation owner": self.deprecation_owner,
        }
        issues = [f"{name} is missing" for name, value in fields.items() if not value.strip()]
        if LifecycleAction.CHECK not in self.actions:
            issues.append("read-only check action is required")
        if LifecycleAction.ROLLBACK in self.actions and not self.uninstall_contract.strip():
            issues.append("rollback requires an uninstall/recovery contract")
        return tuple(issues)

    def to_dict(self) -> dict[str, object]:
        result = asdict(self)
        result["actions"] = sorted(action.value for action in self.actions)
        return result


EXTERNAL_TOOLS: dict[str, ExternalToolSpec] = {
    "cachyos_pahole": ExternalToolSpec(
        key="cachyos_pahole",
        upstream="https://github.com/CachyOS/CachyOS-PKGBUILDS",
        license="GPL-2.0-only",
        reviewed_revision="4235eec8e257993ea4d5d0016d2f0845014d2ee8",
        privilege_class="package-manager",
        hardware_writes=False,
        automated=True,
        rollback="Reinstall the distribution's pahole package with pacman.",
        validation_level="code-reviewed",
    ),
    "cyan_smu": ExternalToolSpec(
        key="cyan_smu",
        upstream="https://github.com/filippor/cyan-skillfish-governor",
        license="MIT",
        # v0.4.15, installed as upstream publishes it: the official release
        # binary, or this commit built unmodified where its glibc is too old.
        reviewed_revision="34cea69cdf617d1ad05edc71c4c61df501a13c8e",
        privilege_class="service-config",
        hardware_writes=True,
        automated=True,
        rollback="Disable/remove the managed service overlay and restore the previous TOML/range.",
        validation_level="code-reviewed-and-mocked",
    ),
    "cpu_smu_oc": ExternalToolSpec(
        key="cpu_smu_oc",
        upstream="https://github.com/bc250-collective/bc250_smu_oc",
        license="MIT",
        reviewed_revision="17294cb495cf80bbd27254c711af4742c979d951",
        privilege_class="live-hardware",
        hardware_writes=True,
        automated=True,
        rollback="Temporary settings end on reboot; persistent state has an explicit disable/restore action.",
        validation_level="code-reviewed-mocked-hardware-gate-pending",
        payload_distribution="bundled-reviewed-snapshot",
    ),
    "core_unlock": ExternalToolSpec(
        key="core_unlock",
        upstream="https://github.com/rw-r-r-0644/bc250-core-unlock",
        license="MIT",
        reviewed_revision="569785a36bd19008f8d83eb91c0b3ee80596c430",
        privilege_class="live-hardware-reboot",
        hardware_writes=True,
        automated=True,
        rollback="Full power removal restores the factory core mask; physical recovery gate remains mandatory.",
        validation_level="code-reviewed-mocked-hardware-gate-pending",
    ),
    # The boot service that re-applies the same unlock on every cold boot.
    # Maintained alongside Control Center; still pinned like any other tool,
    # because it installs a unit that runs as root before sysinit.target.
    "core_unlock_persistent": ExternalToolSpec(
        key="core_unlock_persistent",
        upstream="https://github.com/movacx/core_unlock_bc250_boot_service",
        license="MIT",
        reviewed_revision="07e0c4a6a234445ec5b42e53c85de5fc28e9be87",
        privilege_class="boot-service-hardware-reboot",
        hardware_writes=True,
        automated=True,
        rollback=(
            "Uninstall removes the boot service; the next full power-off restores the "
            "factory core mask. bc250.core_unlock=0 on the kernel command line skips it."
        ),
        validation_level="hardware-validated-warm-reboot-cold-boot-pending",
    ),
    "cu_manager_standard": ExternalToolSpec(
        key="cu_manager_standard",
        upstream="https://github.com/WinnieLV/bc250-cu-live-manager",
        license="not-declared-upstream",
        reviewed_revision="a929085d791f126ce76a60eb609610820fb08066",
        privilege_class="live-hardware-service-reboot",
        hardware_writes=True,
        automated=True,
        rollback=(
            "Restore factory 24-CU routing and uninstall the persistence service; "
            "a cold power cycle restores the optional volatile CPU-core mask."
        ),
        validation_level="code-reviewed-mocked-hardware-gate-pending",
    ),
    "cu_manager_steamos": ExternalToolSpec(
        key="cu_manager_steamos",
        upstream="https://github.com/F5GO/bc250-cu-live-manager-SteamOS",
        license="not-declared-upstream",
        reviewed_revision="c4e91184e4cd194b9c7be0862b34e317faca6393",
        privilege_class="live-hardware-service",
        hardware_writes=True,
        automated=True,
        rollback="Restore the factory 24-CU route and uninstall the persistent service.",
        validation_level="code-reviewed-mocked-hardware-gate-pending",
    ),
    "steamos_real_toolkit": ExternalToolSpec(
        key="steamos_real_toolkit",
        upstream="https://github.com/rpf16rj/bc250-steamos-real-toolkit",
        license="not-declared-upstream",
        # Last revision a person reviewed. The runtime follows the newest commit.
        reviewed_revision="88abd200170c8855f45cc6883e72d243151ceb7a",
        privilege_class="live-hardware-service-boot-kernel-initramfs",
        hardware_writes=True,
        automated=True,
        rollback="Use the selected component's upstream revert/recovery path; preserve native Control Center services and other providers' installations.",
        validation_level="code-reviewed-mocked-hardware-gate-pending",
    ),
    "steamos_amdgpu": ExternalToolSpec(
        key="steamos_amdgpu",
        upstream="https://github.com/keyboardspecialist/bc250-steamos",
        license="mixed-per-subproject",
        # v0.40.1 (master, 2026-11-19), used unmodified. Its kernel module is
        # the one v0.30.0 built (same patches, GFX1013 d3e6dc06 and the
        # smu-8core-metrics-r1 markers); v0.38 builds it with dependencies
        # from the installed SteamOS channel (fetch-build-deps.sh), so the
        # GLIBC_2.44 adapter of Control Center is retired. Its RADV is Mesa
        # 26.3.0 with DirectMesh 1.4 and FSR4 (profile
        # directmesh-1.4-mesa-26.3-fsr4-v7), which needs
        # bc250-mesa-patches/libdrm-2.4.134-wrap.patch in the protected copy.
        reviewed_revision="0d567d3264faae02006b7324caf4b76fbc2b15c6",
        privilege_class="boot-kernel-initramfs",
        hardware_writes=False,
        automated=True,
        rollback="Upstream AMDGPU and RADV transactions provide independent uninstall/rollback paths; physical boot recovery is still required.",
        validation_level="code-reviewed-hardware-gate-pending",
    ),
    "steamos_proton": ExternalToolSpec(
        key="steamos_proton",
        upstream="https://github.com/keyboardspecialist/bc250-steamos",
        license="mixed-per-subproject",
        # Last revision a person reviewed (v0.40.1; bc250-proton.sh is
        # unchanged since 5fe7ae9). The checkout follows master.
        reviewed_revision="0d567d3264faae02006b7324caf4b76fbc2b15c6",
        privilege_class="userspace",
        hardware_writes=False,
        automated=True,
        rollback="Upstream bc250-proton.sh uninstall removes its managed user-local tool and preserves Steam prefixes and saves.",
        validation_level="code-reviewed-hardware-gate-pending",
        update_strategy="upstream-branch",
        payload_distribution="runtime-fetch-upstream-main",
    ),
    # Per-user FSR4 runtime. Registered here so the shared manifest validator
    # and checkout inventory can see it; it was previously pinned only inside
    # bc250_fsr4.py and was therefore invisible to both.
    "fsr4_runtime": ExternalToolSpec(
        key="fsr4_runtime",
        upstream="https://github.com/dmorazasanchez/bc250-fsr4",
        # Upstream publishes no LICENSE file, so redistribution stays gated and
        # the integration remains runtime-fetch only.
        license="not-declared-upstream",
        reviewed_revision="fd4e9dc760241f61e5fe5c77b1cd5ef862b82134",
        privilege_class="userspace",
        hardware_writes=False,
        automated=True,
        rollback="Remove the per-user prefix under ~/.local/share/bc250-fsr4 and drop the Steam launch option.",
        validation_level="code-reviewed-field-tested-single-host",
    ),
    # FSR4 INT8 through the BC250 build of OptiScaler Client. The pinned
    # release archive is checked against its published SHA-256 and its own
    # SHA256SUMS; the reviewed revision is the commit the release was cut from.
    "fsr4_opticlient": ExternalToolSpec(
        key="fsr4_opticlient",
        upstream="https://github.com/daniel-h-0/bc250-fsr4-fork",
        license="GPL-3.0-or-later (OptiScaler Client) · MIT (BC250 additions)",
        reviewed_revision="528f13b17e48bfba5b153f17ec4ebdfb3afa5bcb",
        privilege_class="userspace",
        hardware_writes=False,
        automated=True,
        rollback="Restore / recover selected in the client puts each game back; removing the client keeps ~/.config/OptiscalerClient-BC250.",
        validation_level="code-reviewed-field-tested-single-host",
    ),
    # HelixSR: DLSS Model E behind an FSR 3.1 DLL. The DLL is freeware that
    # may only be passed on unmodified from the official release, so the
    # picked archive is fetched on the user's PC and checked by SHA-256 (the
    # reviewed one, or the one GitHub publishes for a newer release); the
    # NVIDIA-derived network is built there and never leaves it.
    "helixsr": ExternalToolSpec(
        key="helixsr",
        upstream="https://github.com/lonewolf0622/HelixSR",
        license="HelixSR Freeware License (DLL) · Apache-2.0 (setup scripts)",
        reviewed_revision="cf44676aefa87e696240744528a877fc95a8b548",
        privilege_class="userspace",
        hardware_writes=False,
        automated=True,
        rollback="Remove HelixSR from each game, which renames its *.original.dll back; then remove the release and ~/.local/share/HelixSR.",
        validation_level="code-reviewed-upstream-tested-bc250",
    ),
    # simpmix's VA-API driver for the BC-250's missing video block. GPL-3.0:
    # built on the user's PC from the pinned source archive, in a container,
    # and switched on only after libva starts it with H.264 and HEVC.
    "vaapi_video": ExternalToolSpec(
        key="vaapi_video",
        upstream="https://github.com/simpmix/bc250-encoding-decoding-fix",
        license="GPL-3.0-only",
        reviewed_revision="b8de980fa58806ba34f3cdc91192584fe9e433d5",
        privilege_class="userspace",
        hardware_writes=False,
        automated=True,
        rollback="Remove deletes /var/lib/bc250-control-center/vaapi and the environment.d, profile.d and SteamOS keep-list files that switch it on; programs use software video from the next login.",
        validation_level="code-reviewed-field-tested-single-host",
    ),
    "nct6687": ExternalToolSpec(
        key="nct6687",
        upstream="https://github.com/Fred78290/nct6687d",
        license="GPL-2.0",
        reviewed_revision="163ffdcc3928a2bb04acdf9607e45f98eeb46b8a",
        privilege_class="kernel-module-live-hardware",
        hardware_writes=True,
        automated=True,
        rollback="Unload nct6687, remove its persistence unit/module and restore the prior module preference.",
        validation_level="code-reviewed-field-tested-single-host",
    ),
    "oberon_governor": ExternalToolSpec(
        key="oberon_governor",
        upstream="https://gitlab.com/mothenjoyer69/oberon-governor",
        license="MIT",
        reviewed_revision="7e13da6c2cb9f1e0519242b1cb084ef767631a5c",
        privilege_class="service-config-live-hardware",
        hardware_writes=True,
        automated=True,
        rollback="Disable/remove the managed service and binary; preserve the existing YAML unless explicitly removed.",
        validation_level="code-reviewed-and-mocked",
    ),
    "gfx1013_direct": ExternalToolSpec(
        key="gfx1013_direct",
        upstream="https://github.com/DryhoppedIPA/bc250-gfx1013-fix",
        license="GPL/MIT components",
        reviewed_revision="5bb0dac39d094fe9cbd10d2b34868837125d9c39",
        privilege_class="boot-kernel-mesa",
        hardware_writes=False,
        automated=True,
        rollback="Use the official upstream uninstall action; the stock Fedora boot entry remains the recovery path.",
        validation_level="reviewed-upstream-commit-with-local-host-and-hardware-gates",
        update_strategy="reviewed-commit",
        payload_distribution="runtime-fetch-reviewed-revision",
    ),
    "gddr6_memory_temp": ExternalToolSpec(
        key="gddr6_memory_temp",
        upstream="https://github.com/pan-Rijovich/bc250-memory-temperature",
        license="MIT",
        # 4a2221d (Oct 14, 2026): the payload gives up on a chip that does not
        # answer instead of waiting forever, rejects a chip index above 7, and
        # reads four chips per message; patch_smu.py checks the SMU firmware
        # version and verifies the handlers it writes.
        reviewed_revision="4a2221d1da387fa2e738bb9368b39594e242ba4b",
        privilege_class="live-hardware-firmware",
        hardware_writes=True,
        automated=True,
        rollback=(
            "The SMU patch lives in volatile SMU RAM only; a full power cycle "
            "restores the factory Queue 3 handlers. No persistent "
            "or flash state is written."
        ),
        validation_level="reverse-engineered-community-reported-hardware-gate-pending",
    ),
    "apu_telemetry": ExternalToolSpec(
        key="apu_telemetry",
        upstream="https://github.com/onlinermm/BC250-Telemetry",
        license="MIT",
        reviewed_revision="36580709e4102c775e985d0b01e57b8efc1b40ed",  # v0.4.4-beta
        privilege_class="root-service",
        # The daemon writes one register: the standard PMBus PAGE selector that
        # picks the CPU or GPU rail before each read. It changes no regulator
        # setting; everything else it does on the bus is a read.
        hardware_writes=True,
        automated=True,
        rollback="Disable and remove the managed service and binary; no board state is kept.",
        validation_level="code-reviewed-hardware-gate-pending",
    ),
    # Listed so the community's work on kernel-side sensors is on record. Control
    # Center neither installs nor runs these: a person who wants them follows the
    # upstream README. The revision is the upstream main at the time of listing,
    # NOT a code review, which is what validation_level says.
    "bc250_vrm_dkms": ExternalToolSpec(
        key="bc250_vrm_dkms",
        upstream="https://github.com/Hexxeh/bc250-vrm-dkms",
        license="GPL-2.0",
        reviewed_revision="67aea0d9416eec93ec058af3ff519e81af283950",
        privilege_class="kernel-module-reference",
        hardware_writes=False,
        automated=False,
        rollback="Nothing is installed by Control Center; remove the DKMS module following upstream.",
        validation_level="reference-only-listed-not-code-reviewed",
        payload_distribution="reference-only",
    ),
    "bc250_memory_dkms": ExternalToolSpec(
        key="bc250_memory_dkms",
        upstream="https://github.com/Hexxeh/bc250-memory-dkms",
        license="GPL-2.0",
        reviewed_revision="de4740c9b60b93c36f3ff6c85789e4aea3cefe31",
        privilege_class="kernel-module-reference",
        hardware_writes=False,
        automated=False,
        rollback="Nothing is installed by Control Center; remove the DKMS module following upstream.",
        validation_level="reference-only-listed-not-code-reviewed",
        payload_distribution="reference-only",
    ),
}


def _lifecycle(
    install: str,
    health: str,
    uninstall: str,
    *,
    conflicts: tuple[str, ...] = (),
    vocabulary: str,
    actions: tuple[LifecycleAction, ...],
    maintainer: str = "BC250 Control Center maintainers review pinned upstream changes.",
) -> ExternalToolLifecycle:
    return ExternalToolLifecycle(
        install_contract=install,
        health_contract=health,
        uninstall_contract=uninstall,
        known_conflicts=conflicts,
        maintainer_note=maintainer,
        user_vocabulary=vocabulary,
        deprecation_owner="BC250 Control Center maintainers",
        actions=frozenset(actions),
    )


EXTERNAL_TOOL_LIFECYCLES: dict[str, ExternalToolLifecycle] = {
    "cachyos_pahole": _lifecycle(
        "Verify the pinned CachyOS recipe and patches, build as the user and install pahole through pacman.",
        "Check the installed package against the pahole dependency in the BC-250 headers database.",
        "Reinstall the distribution's pahole package through pacman.",
        vocabulary="BC-250 kernel build dependency",
        actions=(LifecycleAction.CHECK, LifecycleAction.INSTALL, LifecycleAction.ROLLBACK),
    ),
    "cyan_smu": _lifecycle(
        "Install the reviewed upstream release, unmodified, and the managed service/config overlay.",
        "Verify the binary's release, service state, D-Bus range and telemetry overlay.",
        "Disable the service, remove managed overlay and restore prior configuration.",
        conflicts=("oberon-governor.service",),
        vocabulary="GPU governor and frequency range",
        actions=(LifecycleAction.CHECK, LifecycleAction.INSTALL, LifecycleAction.APPLY, LifecycleAction.ROLLBACK, LifecycleAction.UNINSTALL),
    ),
    "cpu_smu_oc": _lifecycle(
        "Prepare the pinned userspace detector; privileged execution stays in the packaged helper.",
        "Verify exact source revision, detector binding and boot/session identity.",
        "Disable persistent CPU tuning and remove only Control Center-owned state.",
        vocabulary="CPU frequency, scale and temperature limit",
        actions=(LifecycleAction.CHECK, LifecycleAction.INSTALL, LifecycleAction.APPLY, LifecycleAction.ROLLBACK, LifecycleAction.UNINSTALL),
    ),
    "fsr4_runtime": _lifecycle(
        "Build or stage the pinned per-user FSR4 RADV runtime under the user prefix.",
        "Verify the checked-out revision and that the ICD manifest matches the reviewed build.",
        "Remove the per-user prefix and stop offering the Steam launch option.",
        vocabulary="per-game FSR4 RADV runtime",
        actions=(LifecycleAction.CHECK, LifecycleAction.INSTALL, LifecycleAction.UNINSTALL),
    ),
    "fsr4_opticlient": _lifecycle(
        "Download the pinned OptiScaler Client release, verify both checksums and install it in the user's data folder.",
        "Verify the archive marker, the launcher and the binary of the installed copy.",
        "Remove the client program and its desktop entry; the client's own game backups are kept.",
        vocabulary="FSR4 INT8 per game (OptiScaler Client)",
        actions=(LifecycleAction.CHECK, LifecycleAction.INSTALL, LifecycleAction.UNINSTALL),
    ),
    "helixsr": _lifecycle(
        "Download the picked HelixSR release (the reviewed v1.8.1 by default), verify its SHA-256 and DLL digest, and build the network with upstream's setup.",
        "Verify the archive marker, the DLL digest and the network files; per game, check the recorded DLL is still HelixSR.",
        "Restore each game's original FSR DLL, then remove the release and upstream's setup cache.",
        vocabulary="HelixSR per game (FSR 3.1 games)",
        actions=(LifecycleAction.CHECK, LifecycleAction.INSTALL, LifecycleAction.ROLLBACK, LifecycleAction.UNINSTALL),
    ),
    "vaapi_video": _lifecycle(
        "Download the pinned source archive, verify its SHA-256, build it in a Fedora container and install it only after libva starts it with H.264 and HEVC.",
        "Start the installed driver through libva and list its codecs; encode and decode a 1080p60 sample with ffmpeg when it is installed.",
        "Remove the driver folder and the files that switch it on; nothing else on the system was changed.",
        conflicts=("bc250-encoding-decoding-fix's own installers", "keyboardspecialist/bc250-steamos video-codec"),
        vocabulary="Hardware video (VA-API)",
        actions=(LifecycleAction.CHECK, LifecycleAction.INSTALL, LifecycleAction.UNINSTALL),
    ),
    "core_unlock": _lifecycle(
        "Prepare the exact reviewed revision and SHA-256 payload for descriptor-bound execution.",
        "Verify origin, pinned revision, payload digest, helper ownership and CPU topology.",
        "Power removal restores factory cores; remove the prepared checkout only when idle.",
        conflicts=("cyan-skillfish-governor-smu.service", "oberon-governor.service"),
        vocabulary="Temporary CPU core unlock",
        actions=(LifecycleAction.CHECK, LifecycleAction.INSTALL, LifecycleAction.APPLY, LifecycleAction.ROLLBACK, LifecycleAction.UNINSTALL),
    ),
    "core_unlock_persistent": _lifecycle(
        "Prepare the exact reviewed revision beside the temporary unlock; the helper installs its boot service from a root-only staged copy.",
        "Verify origin, pinned revision and payload digest; report the boot service's enabled state and its last recorded result.",
        "Remove the boot service (no clone needed); the next full power-off restores the factory cores.",
        conflicts=("Hexxeh/bc250-efi-core-unlock", "BIOS DXE core-unlock mods"),
        vocabulary="Persistent CPU core unlock (boot service)",
        actions=(LifecycleAction.CHECK, LifecycleAction.INSTALL, LifecycleAction.UNINSTALL),
    ),
    "cu_manager_standard": _lifecycle(
        "Stage the exact reviewed userspace manager; privileged actions remain locked in Control Center.",
        "Verify exact source revision; live status remains unavailable until a root-owned backend exists.",
        "Restore factory routing before removing boot persistence; cold power restores its optional CPU-core mask.",
        conflicts=("unreviewed CU persistence services", "independent CPU core-unlock workflows"),
        vocabulary="GPU compute units; upstream also contains an independent volatile CPU core unlock",
        actions=(LifecycleAction.CHECK, LifecycleAction.INSTALL, LifecycleAction.ROLLBACK, LifecycleAction.UNINSTALL),
    ),
    "cu_manager_steamos": _lifecycle(
        "Prepare the pinned SteamOS CU backend and reconciled UMR database.",
        "Verify UMR selector, live CU routing, saved target and service synchronization.",
        "Restore factory 24-CU routing before removing the persistence service.",
        vocabulary="GPU compute units and factory restore",
        actions=(LifecycleAction.CHECK, LifecycleAction.INSTALL, LifecycleAction.APPLY, LifecycleAction.ROLLBACK, LifecycleAction.UNINSTALL),
    ),
    "steamos_real_toolkit": _lifecycle(
        "Download the newest upstream commit by hash, check the entrypoint's structure and adapt only its explicit action dispatch; retain upstream prompts. A failed action clears the cache.",
        "Inspect provider metadata and actual component artifacts separately from native Control Center and the optional keyboardspecialist backend.",
        "Use component-specific revert/recovery, checking shared files and service ownership before changes.",
        conflicts=("Control Center CPU/GPU/CU persistence", "other providers' kernel/Mesa installations", "shared fan and Decky services"),
        vocabulary="SteamOS Real Toolkit components, performance, graphics, devices and recovery",
        actions=(LifecycleAction.CHECK, LifecycleAction.INSTALL, LifecycleAction.ROLLBACK, LifecycleAction.UNINSTALL),
    ),
    "steamos_amdgpu": _lifecycle(
        "Build the pinned kernel-matched override first, then the matched Mesa/RADV runtime in an explicit second stage.",
        "Verify AMDGPU capabilities, scheduler policy, RADV ownership and optional per-game FSR4 independently.",
        "Use the pinned AMDGPU rollback and RADV/FSR4 uninstall paths after recovery-path validation.",
        conflicts=("unreviewed amdgpu overrides",),
        vocabulary="SteamOS AMDGPU, telemetry, async-compute RADV and optional FSR4 compatibility",
        actions=(LifecycleAction.CHECK, LifecycleAction.INSTALL, LifecycleAction.ROLLBACK, LifecycleAction.UNINSTALL),
    ),
    "steamos_proton": _lifecycle(
        "Run keyboardspecialist's unmodified bc250-proton.sh from upstream master as the desktop user; it verifies and installs the GE-Proton package in Steam's user folder.",
        "Run upstream status, preserving its absent/incomplete states as inspection results.",
        "Run upstream uninstall, preserving Steam prefixes, saved games and unrelated compatibility tools.",
        vocabulary="SteamOS BC-250 GE-Proton",
        actions=(LifecycleAction.CHECK, LifecycleAction.INSTALL, LifecycleAction.UNINSTALL),
        maintainer="keyboardspecialist maintains the Proton installer and its tests; the app maintains only this SteamOS adapter.",
    ),
    "nct6687": _lifecycle(
        "Build and install the reviewed driver for the exact running kernel.",
        "Verify module vermagic, loaded driver, NCT hwmon and writable PWM capability.",
        "Restore module preference, unload/remove the module and disable its loader service.",
        conflicts=("nct6683",),
        vocabulary="Fan sensor and PWM driver",
        actions=(LifecycleAction.CHECK, LifecycleAction.INSTALL, LifecycleAction.APPLY, LifecycleAction.ROLLBACK, LifecycleAction.UNINSTALL),
    ),
    "oberon_governor": _lifecycle(
        "Build the exact reviewed source and exact yaml-cpp dependency, then install the managed service.",
        "Verify binary, YAML endpoints, service ownership/state and conflicts.",
        "Disable/remove the service and managed binary while preserving user YAML by default.",
        conflicts=("cyan-skillfish-governor-smu.service",),
        vocabulary="Alternative GPU governor and two operating points",
        actions=(LifecycleAction.CHECK, LifecycleAction.INSTALL, LifecycleAction.APPLY, LifecycleAction.ROLLBACK, LifecycleAction.UNINSTALL),
    ),
    "gfx1013_direct": _lifecycle(
        "Update the official main branch and run its combined kernel + Mesa/RADV installer after explicit confirmation.",
        "Report kernel and Mesa/RADV halves independently; reject Atomic/Bazzite and defer Fedora/kernel compatibility checks to upstream.",
        "Run the official upstream uninstall action and retain the stock Fedora boot entry as the recovery default.",
        conflicts=("legacy mesh/task RADV patch",),
        vocabulary="GFX1013 async-compute compatibility",
        actions=(LifecycleAction.CHECK, LifecycleAction.INSTALL, LifecycleAction.ROLLBACK, LifecycleAction.UNINSTALL),
        maintainer="DryhoppedIPA maintains the installer and patch series; Control Center only maintains safety gates and invocation.",
    ),
    "gddr6_memory_temp": _lifecycle(
        "Prepare the pinned upstream checkout (SMU payload + read/patch scripts); privileged execution stays in the packaged helper.",
        "Verify exact source revision and read the last per-chip average/hotspot sample, best-effort and read-only.",
        "Power-cycle the board to discard the runtime SMU patch; Control Center holds no persistent state for this integration.",
        vocabulary="GDDR6 per-chip memory temperature (average and hotspot)",
        actions=(LifecycleAction.CHECK, LifecycleAction.INSTALL, LifecycleAction.APPLY, LifecycleAction.UNINSTALL),
        maintainer=(
            "pan-Rijovich (bc250-collective) maintains the SMU/UMC reverse "
            "engineering; Control Center only maintains safety gates and "
            "invocation. Author's own note: the implementation is reverse-"
            "engineered and not fully verified — incorrect SMU/UMC state, DQ "
            "mapping, timing or firmware addresses could interfere with "
            "normal GDDR6 traffic and cause memory corruption, instability or "
            "crashes. Use at your own risk."
        ),
    ),
    "apu_telemetry": _lifecycle(
        "Build the pinned daemon on this machine and install only apu-telemetry.service; the web server, fan module and memory collector are not installed.",
        "Verify the managed unit and binary, then that /run/apu_telemetry.json is being published.",
        "Disable and remove the managed unit and binary; a service installed by upstream's own installer is never touched.",
        conflicts=("apu-telemetry.service installed by upstream's install.sh",),
        vocabulary="Power delivery readings (CPU and GPU rail voltage, current and temperature)",
        actions=(LifecycleAction.CHECK, LifecycleAction.INSTALL, LifecycleAction.UNINSTALL),
        maintainer=(
            "onlinermm maintains the daemon; Control Center only builds the "
            "pinned revision and installs its service. Readings need the "
            "physical I2C modification described in the project's hardware.md."
        ),
    ),
    "bc250_vrm_dkms": _lifecycle(
        "Not installed by Control Center. Reference only: follow the upstream README to build the DKMS module.",
        "No health check: Control Center does not run this project.",
        "Nothing to remove; Control Center keeps no state for it.",
        vocabulary="VRM temperature kernel module (reference)",
        actions=(LifecycleAction.CHECK,),
    ),
    "bc250_memory_dkms": _lifecycle(
        "Not installed by Control Center. Reference only: follow the upstream README to build the DKMS module.",
        "No health check: Control Center does not run this project.",
        "Nothing to remove; Control Center keeps no state for it.",
        vocabulary="GDDR6 memory temperature kernel module (reference)",
        actions=(LifecycleAction.CHECK,),
    ),
}


@dataclass(frozen=True)
class CheckoutEvidence:
    tool: str
    path: str
    present: bool
    git_checkout: bool
    origin_matches: bool
    revision_matches: bool
    dirty: bool | None

    @property
    def verified(self) -> bool:
        return all((self.present, self.git_checkout, self.origin_matches, self.revision_matches)) and self.dirty is False


@dataclass(frozen=True)
class LifecycleReport:
    tool: str
    checkout: CheckoutEvidence
    health: Mapping[str, object]
    health_error: str = ""

    @property
    def healthy(self) -> bool:
        return self.checkout.verified and not self.health_error and bool(self.health.get("healthy"))


@dataclass(frozen=True)
class LifecyclePlan:
    tool: str
    action: LifecycleAction
    available: bool
    reasons: tuple[str, ...]
    privilege_class: str
    hardware_writes: bool
    requires_confirmation: bool


ReadOnlyProbe = Callable[[], Mapping[str, object]]


class GitCheckoutReader:
    """Small fail-closed adapter around a repository subprocess runner."""

    def __init__(self, runner):
        self.runner = runner
        self._cache: dict[tuple[str, tuple[str, ...]], tuple[int, str]] = {}

    def _run(self, path: Path, *arguments: str) -> tuple[int, str]:
        cache_key = (str(path), tuple(arguments))
        if cache_key in self._cache:
            return self._cache[cache_key]
        try:
            result = self.runner(
                ["git", "-C", str(path), *arguments], timeout=2
            )
            code, output = int(result[0]), str(result[1] or "")
            result = (code, output.strip())
        except (OSError, RuntimeError, TypeError, ValueError, IndexError):
            result = (1, "")
        self._cache[cache_key] = result
        return result

    def origin(self, path: Path) -> str:
        code, output = self._run(path, "remote", "get-url", "origin")
        return output if code == 0 else ""

    def revision(self, path: Path) -> str:
        code, output = self._run(path, "rev-parse", "--verify", "HEAD")
        return output.splitlines()[0] if code == 0 and output else ""

    def dirty(self, path: Path) -> bool | None:
        code, output = self._run(
            path, "status", "--porcelain", "--untracked-files=all"
        )
        return bool(output) if code == 0 else None

    def status_details(self, path: Path) -> dict[str, object]:
        code, output = self._run(
            path, "status", "--porcelain", "--untracked-files=all"
        )
        if code != 0:
            return {
                "available": False,
                "tracked_dirty": None,
                "untracked_count": None,
            }
        lines = [line for line in output.splitlines() if line]
        untracked = sum(line.startswith("??") for line in lines)
        return {
            "available": True,
            "tracked_dirty": any(not line.startswith("??") for line in lines),
            "untracked_count": untracked,
        }


EXTERNAL_TOOL_DIRECTORIES = {
    # Archive workspace, not a git checkout. Component evidence is reported by
    # probe_real_toolkit; a folder alone must never count as verified code.
    "steamos_real_toolkit": "/home/.bc250-control-center/real-toolkit/workspace",
    "cachyos_pahole": "cachyos-pahole",
    "cyan_smu": "cyan-skillfish-governor-smu",
    "cpu_smu_oc": "bc250_smu_oc",
    "core_unlock": "bc250-core-unlock",
    "core_unlock_persistent": "core_unlock_bc250",
    "cu_manager_standard": "bc250-cu-live-manager",
    "cu_manager_steamos": "bc250-cu-live-manager-steamos",
    "steamos_amdgpu": "bc250-steamos",
    "steamos_proton": "bc250-steamos-proton",
    "nct6687": "nct6687d",
    "fsr4_runtime": "bc250-fsr4",
    # Not a git checkout: a verified release archive installed per user.
    "fsr4_opticlient": "bc250-opticlient",
    # Not a git checkout either: the verified release, per user.
    "helixsr": "helixsr",
    # Not a git checkout: a source archive built in a container, then removed.
    "vaapi_video": "bc250-vaapi",
    "oberon_governor": "oberon-governor",
    "gfx1013_direct": "bc250-gfx1013-fix",
    "gddr6_memory_temp": "bc250-memory-temperature",
    "apu_telemetry": "bc250-telemetry",
    # Reference only: never checked out by Control Center, listed for the record.
    "bc250_vrm_dkms": "bc250-vrm-dkms",
    "bc250_memory_dkms": "bc250-memory-dkms",
}


class ExternalToolAdapter:
    """Read-only lifecycle adapter; mutation remains in typed tool-specific helpers."""

    def __init__(
        self,
        spec: ExternalToolSpec,
        destination: str | Path,
        git_reader,
        *,
        lifecycle: ExternalToolLifecycle | None = None,
        read_only_probe: ReadOnlyProbe | None = None,
    ):
        self.spec = spec
        self.destination = Path(destination)
        self.git_reader = git_reader
        self.lifecycle = lifecycle or EXTERNAL_TOOL_LIFECYCLES[spec.key]
        self.read_only_probe = read_only_probe

    def inspect(self) -> CheckoutEvidence:
        present = self.destination.is_dir()
        git_checkout = (self.destination / ".git").is_dir() if present else False
        origin = self.git_reader.origin(self.destination) if git_checkout else ""
        revision = self.git_reader.revision(self.destination) if git_checkout else ""
        dirty = self.git_reader.dirty(self.destination) if git_checkout else None
        revision_matches = (
            len(revision) == 40
            and all(char in "0123456789abcdef" for char in revision.lower())
            if self.spec.payload_distribution == "runtime-fetch-upstream-main"
            else revision == self.spec.reviewed_revision
        )
        return CheckoutEvidence(
            tool=self.spec.key,
            path=str(self.destination),
            present=present,
            git_checkout=git_checkout,
            origin_matches=origin.rstrip("/") == self.spec.upstream.rstrip("/"),
            revision_matches=revision_matches,
            dirty=dirty,
        )

    def report(self) -> LifecycleReport:
        evidence = self.inspect()
        if self.read_only_probe is None:
            return LifecycleReport(self.spec.key, evidence, {})
        try:
            health = dict(self.read_only_probe() or {})
        except (OSError, RuntimeError, TypeError, ValueError) as error:
            return LifecycleReport(
                self.spec.key,
                evidence,
                {},
                str(error) or error.__class__.__name__,
            )
        return LifecycleReport(self.spec.key, evidence, health)

    def plan(self, action: LifecycleAction | str) -> LifecyclePlan:
        requested = LifecycleAction(action)
        reasons: list[str] = []
        if requested not in self.lifecycle.actions:
            reasons.append(f"{requested.value} is not exposed by this integration")
        reasons.extend(self.spec.validation_issues())
        if requested is LifecycleAction.APPLY and not self.inspect().verified:
            reasons.append("an exact clean reviewed checkout is required before apply")
        high_risk = self.spec.privilege_class != "userspace" or self.spec.hardware_writes
        return LifecyclePlan(
            tool=self.spec.key,
            action=requested,
            available=not reasons,
            reasons=tuple(reasons),
            privilege_class=self.spec.privilege_class,
            hardware_writes=self.spec.hardware_writes,
            requires_confirmation=high_risk and requested is not LifecycleAction.CHECK,
        )


def build_external_checkout_inventory(
    tool_dir: str | Path,
    git_reader: GitCheckoutReader,
) -> dict[str, dict[str, object]]:
    """Build read-only checkout/lifecycle evidence shared by GUI and CLI."""
    base = Path(tool_dir)
    inventory: dict[str, dict[str, object]] = {}
    for key, spec in EXTERNAL_TOOLS.items():
        destination = base / EXTERNAL_TOOL_DIRECTORIES[key]
        evidence = ExternalToolAdapter(
            spec,
            destination,
            git_reader,
            lifecycle=EXTERNAL_TOOL_LIFECYCLES[key],
        ).inspect()
        status = (
            git_reader.status_details(destination)
            if evidence.git_checkout
            else {
                "available": False,
                "tracked_dirty": None,
                "untracked_count": None,
            }
        )
        source_verified = bool(
            evidence.present
            and evidence.git_checkout
            and evidence.origin_matches
            and evidence.revision_matches
            and status["tracked_dirty"] is False
        )
        inventory[key] = {
            "path": evidence.path,
            "present": evidence.present,
            "git_checkout": evidence.git_checkout,
            "origin_matches": evidence.origin_matches,
            "revision_matches": evidence.revision_matches,
            "dirty": evidence.dirty,
            "verified": evidence.verified,
            # This diagnostic ignores untracked build/runtime artifacts. Never
            # use it instead of exact-clean ``verified`` for authorization.
            "source_verified": source_verified,
            "tracked_dirty": status["tracked_dirty"],
            "untracked_count": status["untracked_count"],
            "validation_level": spec.validation_level,
            "redistribution_ready": spec.redistribution_ready,
            "release_gates": list(spec.release_gates),
            "actions": sorted(
                action.value for action in EXTERNAL_TOOL_LIFECYCLES[key].actions
            ),
        }
    return inventory


def validate_external_tool_manifest() -> dict[str, tuple[str, ...]]:
    results: dict[str, tuple[str, ...]] = {}
    for key, spec in EXTERNAL_TOOLS.items():
        issues = list(spec.validation_issues())
        lifecycle = EXTERNAL_TOOL_LIFECYCLES.get(key)
        if lifecycle is None:
            issues.append("lifecycle contract is missing")
        else:
            issues.extend(lifecycle.validation_issues())
        if issues:
            results[key] = tuple(issues)
    for key in EXTERNAL_TOOL_LIFECYCLES.keys() - EXTERNAL_TOOLS.keys():
        results[key] = ("lifecycle has no matching tool specification",)
    return results
