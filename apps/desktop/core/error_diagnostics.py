"""Turn low-level failures into useful, stable support diagnostics."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Callable

from bc250cc.shared import error_catalog

Translator = Callable[[object], str]


@dataclass(frozen=True)
class ErrorDiagnosis:
    code: str
    summary: str
    cause: str
    action: str


@dataclass(frozen=True)
class _Rule:
    code: str
    patterns: tuple[str, ...]
    summary: str
    cause: str
    action: str

    def matches(self, value: str) -> bool:
        return any(re.search(pattern, value, re.IGNORECASE) for pattern in self.patterns)


#: BC250-GPU-003. amdgpu.cs_legacy_8core_metrics=1, the advice this used to
#: give, was removed from linux-cachyos-bc250 on 2026-09-17. Verified on a
#: board with MeiMeiDXE v3: with that kernel, eight cores read correctly only
#: with the BIOS's "SMU Reporting Patch" on; with it off every GPU reading was
#: garbage (44587 mV, 0 °C, 4764 MHz).
GPU_TELEMETRY_LAYOUT_CAUSE = (
    "With all eight CPU cores on, the SMU writes its metrics table in one of two layouts and "
    "the kernel has to read the same one. The SMU firmware patch widens the table for eight "
    "cores: on RescueMei's MeiMeiDXE v3 BIOS it is \"SMU Reporting Patch\" (Advanced › Patch "
    "Options), off by default. Unlocking the cores from Control Center never applies it."
)
GPU_TELEMETRY_LAYOUT_ACTION = (
    "With linux-cachyos-bc250, which reads the eight-core layout, turn SMU Reporting Patch on "
    "and keep Core Unlock on All Cores (or flash the UEFI v2.2 firmware, which already carries "
    "the patch). With a kernel that reads only the stock layout, turn it off, or use "
    "linux-cachyos-bc250. Hardware control keeps working meanwhile."
)

#: The dashboard's guide for the same fault, in plain steps. The recommended
#: route is MeiMeiDXE v3 with its SMU patch on: the settings below are the ones
#: verified on a real board. Bazzite's kernel (7.2.4-ogc3.1) has no cs_*
#: parameters and reads only the stock table, so there the patch must be off.
#: A support code, the same in every language.
TELEMETRY_GUIDE_CODE = "BC250-GPU-003"
TELEMETRY_GUIDE_TITLE = "GPU readings are wrong with 8 cores"
TELEMETRY_GUIDE_BODY = (
    "Your board is fine: only the numbers are wrong. With 8 cores on, the SMU has to be "
    "patched for them, or the GPU temperature, voltage and clock read as nonsense. Control "
    "Center's core unlock cannot patch it; the BIOS can."
)
TELEMETRY_GUIDE_PATCH_ON = (
    "Recommended: unlock the cores from the BIOS with MeiMeiDXE v3 and turn its SMU patch on.\n\n"
    "1. Flash MeiMeiDXE v3 from the {page} page, if the board does not have it yet.\n"
    "2. Restart and enter the BIOS: Advanced › MeiMeiDXEv3 Menu.\n"
    "3. Set Core Unlock to All Cores, SMU Unlock to Enabled and SMU Reporting Patch to Enabled.\n"
    "4. Press F10 to save and restart."
)
TELEMETRY_GUIDE_PATCH_OFF = (
    "This system's kernel (Bazzite's, for example) cannot read the patched table yet, so here "
    "it is the other way round:\n\n"
    "1. Restart and enter the BIOS: Advanced › MeiMeiDXEv3 Menu.\n"
    "2. Keep Core Unlock on All Cores and set SMU Reporting Patch to Disabled.\n"
    "3. Press F10 to save and restart."
)
TELEMETRY_GUIDE_BAZZITE_NOTE = (
    "On Bazzite, set SMU Reporting Patch to Disabled instead: its kernel cannot read the "
    "patched table yet."
)
TELEMETRY_GUIDE_SOURCES = (
    TELEMETRY_GUIDE_TITLE, TELEMETRY_GUIDE_BODY, TELEMETRY_GUIDE_PATCH_ON,
    TELEMETRY_GUIDE_PATCH_OFF, TELEMETRY_GUIDE_BAZZITE_NOTE,
)

#: BC250-UMR-001. UMR links against LLVM. After a system update it can stay
#: installed and stop starting ("libLLVM.so.22.1: cannot open shared object
#: file"); the CU manager then only says it could not read the WGP register.
#: Seen on CachyOS with 1.20.4: reinstalling UMR was the whole fix. The steps
#: name the command for this system; commands are never translated.
UMR_REPAIR_CODE = "BC250-UMR-001"
UMR_REPAIR_COMMANDS = {
    "arch": "sudo pacman -Rdd --noconfirm $(pacman -Qq umr umr-git 2>/dev/null); paru -S umr-git",
    # A umr built from source by Prepare dependencies is not in apt: it
    # cannot be reinstalled, so it is removed and step 4 builds it again.
    "debian": "sudo apt update; sudo apt install --reinstall -y umr || sudo apt remove -y umr",
    "fedora": "sudo dnf upgrade --refresh -y && sudo dnf reinstall -y umr",
    "bazzite": "sudo rpm-ostree upgrade",
}
#: UMR is not installed at all (removed, or never prepared): install it. The
#: window offers the command for this system; SteamOS has no command, its
#: steps use Prepare selected.
UMR_INSTALL_COMMANDS = {
    "arch": "sudo pacman -S --needed umr || paru -S --needed umr",
    "debian": "sudo apt update && sudo apt install -y umr",
    "fedora": "sudo dnf install -y umr",
    "bazzite": "rpm-ostree install -y umr",
}
UMR_MISSING_SUMMARY = "UMR is not installed."
UMR_MISSING_CAUSE = (
    "UMR is the program Control Center uses to read and change the Compute Units, and this computer "
    "does not have it. It was removed, or it was never installed."
)
UMR_MISSING_ACTION = "Install UMR by following these steps:"
_UMR_MISSING_PATTERN = re.compile(r"cannot find the umr executable|umr was not found", re.IGNORECASE)


def umr_is_missing(message: object) -> bool:
    """Whether the failure says UMR is not installed (as opposed to broken)."""
    return bool(_UMR_MISSING_PATTERN.search(str(message or "")))


_UMR_COMMAND_FAMILY = {
    "arch": "arch", "cachyos": "arch", "manjaro": "arch",
    "debian": "debian", "ubuntu": "debian",
    "fedora": "fedora", "bazzite": "bazzite",
}
UMR_STEPS_COPY = (
    "1. Press {button} in the box below.\n"
    "2. Open a terminal (Konsole), paste the command with Ctrl+Shift+V and press Enter."
)
UMR_STEPS_WAIT_AUR = (
    "3. Type your password if it asks for it and press Enter on every question. Building UMR "
    "takes a few minutes. If it says paru was not found, change paru to yay and run it again."
)
UMR_STEPS_WAIT = "3. Type your password if it asks for it and wait until it finishes."
UMR_STEPS_RETRY = "4. Close Control Center, open it again and repeat what you were doing."
UMR_STEPS_PREPARE = (
    "4. Open Control Center, go to {page}, open {section} at the bottom, tick UMR and press "
    "{button}. Then repeat what you were doing."
)
UMR_STEPS_REBOOT = "4. Restart the computer and repeat what you were doing."
UMR_STEPS_STEAMOS = (
    "On SteamOS you do not need a terminal:\n"
    "1. Go to {page}, open {section} at the bottom, tick UMR and press {button}.\n"
    "2. Wait until it finishes and repeat what you were doing."
)
UMR_STEPS_OTHER = (
    "Reinstall the umr package with your system's package manager. Then go to {page}, open "
    "{section} at the bottom, tick UMR and press {button}."
)
_UMR_STEPS_FINISH = {
    "arch": UMR_STEPS_RETRY, "debian": UMR_STEPS_PREPARE,
    "fedora": UMR_STEPS_RETRY, "bazzite": UMR_STEPS_REBOOT,
}
UMR_REPAIR_SOURCES = (
    UMR_STEPS_COPY, UMR_STEPS_WAIT_AUR, UMR_STEPS_WAIT, UMR_STEPS_RETRY,
    UMR_STEPS_PREPARE, UMR_STEPS_REBOOT, UMR_STEPS_STEAMOS, UMR_STEPS_OTHER,
    "Copy command",
)

# Same wording as the terminal diagnosis, so both surfaces say one thing.
_GFX_RELEASE_INSTALLED = error_catalog.BY_CODE["BC250-GFX-001"]
_PKG_DAMAGED = error_catalog.BY_CODE["BC250-PKG-006"]
_PKG_DUPLICATE_REPO = error_catalog.BY_CODE["BC250-PKG-007"]
_BUILD_FAILURE = error_catalog.BY_CODE["BC250-BUILD-003"]

_RULES = (
    # SteamOS 7.3.1's matching headers compile far enough to prove they were
    # installed, then reject the AIC8800 source's older cfg80211 API.  Put this
    # before package and header preflight patterns: those lines can be present
    # in the same long workflow log but are not what stopped the action.
    _Rule(
        "BC250-BUILD-003",
        (r"cfg80211_probe_status[^\n]*expected 8[^\n]*have 7",
         r"struct cfg80211_ops[^\n]*no member named[^\n]*probe_client",
         r"failed to build aic8800 modules"),
        _BUILD_FAILURE.summary,
        _BUILD_FAILURE.cause,
        _BUILD_FAILURE.action,
    ),
    # First on purpose. Cyan's fix-metrics / fix-freq replace two GPU sensor
    # files with patched copies through a bind mount. When one is left behind
    # the daemon cannot start, and the log carries so many generic words
    # ("failed", "no such file", "D-Bus name is unavailable") that without a
    # rule of its own it lands on whichever broad pattern happens to be first.
    _Rule(
        "BC250-GPU-005",
        (r"patched_(?:gpu|freq)_metrics", r"move_mount\(\) failed",
         r"mount --bind.*failed", r"mount.*failed: exit status: 32",
         r"failed to place its patched", r"left-?over mount", r"stale mount"),
        "The governor could not put its patched sensor files in place.",
        "Cyan replaces two GPU sensor files with patched copies while it runs. One replacement from an earlier run is still in place, so the new one cannot be made and the service stops.",
        "Stop the governor, undo the leftover replacement on the path named in the technical detail, then start it again. If it keeps happening, turn off Fix metrics and Fix frequencies.",
    ),
    _Rule(
        "BC250-GPU-006",
        (r"does not expose the gpu_metrics file", r"cannot provide cyan gpu_metrics",
         r"fix-metrics was requested", r"not to support cyan's gpu_metrics"),
        "This kernel cannot do the Cyan metrics fix.",
        "Fix metrics makes Cyan publish its own gpu_metrics file. The running kernel does not expose the file it needs to replace, so the governor refuses to start while that option is on. Nothing on the hardware was changed.",
        "Turn off Fix metrics in Cyan kernel compatibility and apply again. Leave Fix frequencies off too if the start still fails. A BC-250 patched kernel is the other way out.",
    ),
    # The voltage curve is written through the running Cyan; with Cyan
    # stopped the edit is refused before anything changes (R-cbc5ba02).
    _Rule(
        "BC250-GPU-008",
        (r"must be active before changing its voltage curve", r"cyan is not running[^\n]*voltage"),
        "Cyan is not running, so the voltage curve was not changed.",
        "The voltage curve is applied through the running governor: Cyan has to be active so the new values can be written, read back and verified.",
        "Press Start governor on the governor card, wait a few seconds until it shows Connected, then apply the voltage curve again.",
    ),
    # Before the broad Compute Units and missing-command rules: their patterns
    # ("umr", "no such file or directory") also match this text, and their
    # advice does not bring a broken UMR back.
    _Rule(
        UMR_REPAIR_CODE,
        (r"failed to (?:read|write) [^\n]{0,160}? with umr", r"cannot find the umr executable",
         r"\bumr: error while loading shared libraries",
         r"\bumr\b[^\n]{0,40}does not start"),
        "UMR is not working.",
        "UMR is the program Control Center uses to read and change the Compute Units. It does not start or cannot read the GPU, usually because a system update replaced a library it needs.",
        "Reinstall UMR by following these steps:",
    ),
    # The dynamic loader's own words for a binary built on a newer system
    # (Oberon built in fedora:latest for an older Bazzite, the SteamOS audio
    # tools). Early on purpose: the same text also says "not found".
    _Rule(
        "BC250-RUNTIME-001",
        (r"version `?glib(?:c|cxx)_[\d.]+'? not found", r"\bcxxabi_[\d.]+'? not found",
         r"glibcxx_[\d.]+'? not found", r"glibc_2\.\d+'? not found"),
        "A program needs a newer system library than this system has.",
        "The program, or a build tool downloaded for it, was built against a newer glibc or libstdc++ than the one installed here, so Linux refuses to start it.",
        "Update the system and retry, or use a build made for this release. Never replace the system's glibc or libstdc++ by hand; if the program came from a BC250 workflow, report it with this code.",
    ),
    # Adding the OptiScaler launch option edits Steam's own settings file,
    # one game or the whole library at a time.
    _Rule(
        "BC250-STEAM-001",
        (r"close steam completely", r"no installed steam game", r"no steam profile was found",
         r"steam profile has no apps section", r"change could not be read back"),
        "Steam's settings could not be changed.",
        "Control Center adds the launch option by editing Steam's own settings file. Steam has to be closed while that happens, and the Steam profile needs at least one game started from it.",
        "Close Steam completely (Steam > Exit, not just its window), start the game once from Steam if it never ran, then try again. The previous settings file is kept beside it as a backup.",
    ),
    # HelixSR's bridge refuses a game with an anti-cheat unless told
    # --anticheat-ok, which Control Center never passes (R-c6ab33f2). Before
    # the GPU context fallback that used to claim it.
    _Rule(
        "BC250-UPSCALE-002",
        (r"has anti-?cheat", r"anticheat-ok"),
        "HelixSR refused this game because of its anti-cheat.",
        "HelixSR's bridge reports that the game uses an anti-cheat such as EasyAntiCheat. Replacing its upscaler files can get the account banned in online play, so HelixSR's bridge declined to install it.",
        "Use HelixSR with games that have no anti-cheat. Control Center never overrides this check on its own.",
    ),
    # Per-game upscalers (HelixSR, and OptiScaler for FSR4) refuse a game
    # they cannot change safely. Before the missing-command rule: "not
    # installed" here is about a game or a tool, never a system command.
    _Rule(
        "BC250-UPSCALE-001",
        (r"helixsr (?:is|was) (?:already|not)", r"\binstall helixsr\b", r"remove helixsr from",
         r"helixsr's setup runs", r"fsr 3\.1 dll", r"original fsr file",
         r"\.original\.dll backup", r"not installed in steam", r"invalid steam app id",
         r"optiscaler client list", r"optiscaler is not installed in this game",
         r"optiscaler's settings file", r"helixsr folder that", r"close this game before",
         r"steam's non-steam games", r"helixsr release is not on offer",
         # Undoing OptiScaler Client's install (opticlient_undo): every
         # refusal leaves the game and the client's record as they were.
         r"nothing was touched", r"everything was put back",
         r"optiscaler client (?:has (?:no|a) record|was interrupted|operation is still)",
         r"close optiscaler client first", r"unknown backup", r"that backup is no longer",
         r"this backup (?:is incomplete|holds only)", r"could not create a backup folder",
         r"the game's folder is gone", r"unsafe path in the installation record",
         # Only with "game file/folder" in front: the same words close fan,
         # Cyan and firmware messages that have nothing to do with a game.
         r"game (?:file|folder)\b.*(?:it was not (?:moved|touched|replaced|used)|did not verify)",
         r"still in the game folder"),
        "The game's upscaler files were not changed.",
        "The per-game upscaler found the game in a state it does not change safely: the tool is not installed or prepared yet, the game is not where Steam says, or its files were already changed by hand. Nothing in the game folder was changed.",
        "Read the technical detail below: it names the step that is missing. Usually that is installing or preparing the tool first, closing the game, or using Steam > Verify integrity of game files to put the game's own files back.",
    ),
    _Rule(
        "BC250-AUTH-001",
        (r"no authentication agent", r"active authentication agent",
         r"textual authentication agent", r"/dev/tty.*no such device", r"controlling terminal",
         r"a terminal is required", r"no tty present", r"must be run from a terminal",
         r"pkexec:.*terminal"),
        "The authorization window could not be opened.",
        "The application was started from a session that Polkit cannot attach its password prompt to.",
        "Start the installed Polkit authentication agent in your graphical session, then retry. If it exits, inspect its startup error.",
    ),
    _Rule(
        "BC250-AUTH-002",
        (r"not authorized", r"authentication.*(?:cancel|fail|dismiss)", r"authorization.*(?:cancel|fail|dismiss)",
         r"sudo: .*(?:timed out reading password|a password is required|incorrect password)"),
        "Administrator authorization was not completed.",
        "The password dialog was cancelled, closed, timed out, or rejected the supplied password.",
        "Run the action again and finish the administrator password dialog.",
    ),
    _Rule(
        "BC250-AUTH-003",
        (r"pkexec.*not found", r"polkit.*not found", r"polkit/pkexec",
         # pkexec is there but the polkit daemon is not answering.
         r"error getting authority", r"error initializing authority"),
        "The system authorization service is missing.",
        "BC250 Control Center needs Polkit for protected changes, but pkexec is not installed or cannot be found.",
        "Install the Polkit package for this distribution, sign out and back in, then retry the action.",
    ),
    # Rootless Podman without subordinate IDs (R-32e499fb): its lchown error
    # reads like a permission problem. Before PERM-001.
    _Rule(
        "BC250-CONTAINER-001",
        (r"insufficient uids or gids available in user namespace",
         r"has no subordinate user and group ids"),
        "Rootless Podman has no subordinate user IDs for this user.",
        "Podman builds this component in a container as your user, which needs a range of subordinate user and group IDs in /etc/subuid and /etc/subgid. Your user has none, or Podman has not picked up a range that was added, so the container image could not be unpacked.",
        "Run the commands printed just above the error: they add the range for your user and let Podman pick it up. Then run this action again.",
    ),
    # SteamOS said the root was writable, yet pacman could not write its
    # database (R-fc1cfbe2). Before PERM-001, whose words it shares.
    _Rule(
        "BC250-IMMUTABLE-002",
        (r"could not create directory[^\n]*read-only file system", r"pacman database is still read-only"),
        "The SteamOS root was still read-only when packages were written.",
        "SteamOS reported a writable root, but the pacman database under /usr/lib/holo/pacmandb was still read-only when pacman wrote to it, so the transaction was aborted and no package was changed.",
        "Restart SteamOS and run the action again. If it repeats, report it with this code and the findmnt and steamos-readonly lines printed above; do not change the read-only state by hand.",
    ),
    _Rule(
        "BC250-PERM-001",
        (r"permission denied", r"operation not permitted", r"access denied", r"read-only file system"),
        "Linux refused access to a required file or device.",
        "A helper, device node, configuration file, or immutable system path has ownership or permission settings that do not allow this operation.",
        "Reinstall this version so its helpers are in place. On Bazzite or SteamOS, finish any pending deployment and restart before retrying.",
    ),
    _Rule(
        "BC250-HELPER-001",
        (r"helper.*(?:missing|not found|unavailable)", r"protected helper", r"system setup helper must be root-owned", r"to install the protected system setup helper", r"protected backend guard", r"unsafe ownership", r"unsafe.*permissions", r"traceback \(most recent call last\)", r"helper is not installed"),
        "A protected BC250 helper is missing or failed its safety check.",
        "The application and its root-owned helper are from different installs, or another toolkit changed the helper's owner, mode, or path.",
        "Reinstall BC250 Control Center. Do not copy a helper manually into /usr/libexec.",
    ),
    _Rule(
        "BC250-PROTOCOL-001",
        (r"protocol.*incompat", r"version mismatch", r"expected protocol", r"stale.*helper",
         r"helper is older than this application", r"unsupported system setup protocol"),
        "The interface and protected helper are different versions.",
        "An older Desktop or Decky component is still running after an update, or only part of the application was replaced.",
        "Reinstall the current build and restart the application. Restart Decky Loader too when the Quick Access panel is affected.",
    ),
    _Rule(
        "BC250-BUSY-001",
        (r"\A(?!.*(?:pacman|apt(?:-get)?|dnf|zypper|rpmdb|rpm-ostree|apk|emerge|xbps)).*\balready (?:running|applying|in progress)", r"operation.*still.*(?:running|progress)", r"resource busy", r"device or resource busy",
         r"smu returned status 0x(?:00|fc)\b", r"smu timed out after",
         r"another bc250 system setup change is running"),
        "Another operation is still using this component.",
        "A previous BC250 action, package manager, service restart, or external toolkit still holds the required lock.",
        "Wait for the current terminal or progress indicator to finish, refresh the page, and retry once. Close other BC250 toolkits if the lock remains.",
    ),
    # Before the generic "is not installed" / "no such file": a missing
    # governor is a step to take, not a broken program.
    _Rule(
        "BC250-GPU-007",
        (r"cyan is not installed", r"cyan-skillfish-governor-smu/config\.toml.*no such file",
         r"no such file.*cyan-skillfish-governor-smu/config\.toml", r"governor configuration is unavailable.*no such file",
         r"\[errno 2\].*cyan-skillfish-governor-smu/config\.toml"),
        "Cyan is not installed or its configuration is missing.",
        "The Cyan governor or its configuration file is not on this system: dependencies were not prepared, or Cyan was removed.",
        "Press Prepare dependencies on the Dashboard, then start Cyan from the governor card.",
    ),
    _Rule(
        "BC250-DBUS-001",
        (r"d-bus.*(?:not ready|unavailable|failed)", r"dbus.*(?:not ready|unavailable|failed)", r"failed to connect to bus", r"busctl.*failed", r"org\.freedesktop\.dbus\.error", r"serviceunknown", r"com\.cyanskillfish", r"no such interface", r"range objects did not become ready", r"could not be restored safely", r"could not be read through d-bus"),
        "The GPU governor did not expose its D-Bus controls.",
        "Cyan is stopped, still starting, using an incompatible configuration, or another governor owns the GPU control path.",
        "Check the governor service status, resolve any Cyan/Oberon conflict, start the selected service, and wait a few seconds before refreshing.",
    ),
    _Rule(
        "BC250-SERVICE-001",
        (r"unit .*masked", r"service.*masked", r"is masked"),
        "The required service is masked.",
        "Linux is explicitly blocking the service from starting. This can remain after a manual rollback or another toolkit installation.",
        "Open the service status, remove the mask only for the named BC250 service, then reinstall its boot persistence from the application.",
    ),
    _Rule(
        "BC250-SERVICE-002",
        (r"unit .*not found", r"service.*not[- ]found", r"service.*does not exist", r"no such.*service", r"unit not found"),
        "The required service definition was not found.",
        "The tool may be present without its systemd or OpenRC service, or a rollback left a service pointing to a removed file.",
        "Prepare that module again from the Dashboard, then install its service.",
    ),
    _Rule(
        "BC250-SERVICE-003",
        (r"systemctl.*(?:failed|exited)", r"rc-service.*(?:failed|exited)", r"service.*failed", r"failed to start", r"job for .*(?:failed|exited)", r"control process exited", r"invalid openrc .*action", r"requires an active systemd", r"boot persistence is not supported", r"no service action was run", r"invalid .*service action", r"journalctl.*(?:failed|error|cannot)", r"failed.*(?:unit|job)",
         r"cyan rejected the requested compatibility settings and the automatic rollback also failed"),
        "The service manager could not complete the requested change.",
        "The service configuration is invalid, its executable is missing, or the selected init system does not match the installed service files.",
        "Open the service status and read the first reported error. Repair the module from the Dashboard before enabling it again.",
    ),
    _Rule(
        "BC250-PKG-001",
        (r"unable to lock", r"failed to lock", r"database is locked", r"could not get lock", r"another app is currently holding", r"transaction.*lock", r"lock-?frontend", r"could not lock database", r"dpkg.*lock", r"pacman.*(?:lock|busy)", r"zypper.*(?:lock|locked)", r"rpmdb.*(?:locked|busy)", r"apk.*database.*locked", r"emerge.*(?:lock|another emerge)", r"xbps.*(?:lock|locked)"),
        "The package manager is busy.",
        "A system update, software center, or another terminal is already changing packages.",
        "Let that update finish, close the other package tool, and retry. Do not delete package-manager lock files by hand.",
    ),
    # A repository defined twice is fixed in pacman.conf, not by waiting or
    # updating keys (R-d0e4fa7c).
    _Rule(
        _PKG_DUPLICATE_REPO.code,
        (r"database already registered",),
        _PKG_DUPLICATE_REPO.summary,
        _PKG_DUPLICATE_REPO.cause,
        _PKG_DUPLICATE_REPO.action,
    ),
    # Before the signature rule: "invalid or corrupted package" is in both, and
    # a damaged download is not fixed by updating the keyring (R-f193b192).
    _Rule(
        _PKG_DAMAGED.code,
        (r"corrupted package \(checksum\)", r"repository is serving a damaged package"),
        _PKG_DAMAGED.summary,
        _PKG_DAMAGED.cause,
        _PKG_DAMAGED.action,
    ),
    _Rule(
        "BC250-PKG-002",
        (r"invalid or corrupted package", r"signature.*(?:invalid|unknown|trust)", r"keyring", r"gpg.*(?:error|failed)", r"public key.*unknown", r"gpg check failed", r"signatures:\s+not ok", r"digests signature:\s*bad", r"firma:\s*incorrecto", r"cannot be verified and repo.*GPG enabled", r"unknown trust", r"integrity validation", r"could not fingerprint", r"origin, revision"),
        "The package signature or repository key could not be verified.",
        "The keyring may be outdated, the download may be incomplete, or an external repository has a trust configuration that differs from the selected workflow.",
        "Update the distribution keyring and retry. If this is an external repository, review its configured signature policy before changing pacman, DNF, or APT settings.",
    ),
    _Rule(
        "BC250-PKG-003",
        (r"already configured outside control center", r"repository.*already.*configured", r"duplicate database entry", r"conflicting values set for option", r"repository .* is already configured"),
        "An external repository is already configured differently.",
        "A previous manual installation or another toolkit owns the same repository entry, so the application cannot safely rewrite it.",
        "Review the named repository in the package-manager configuration, remove or reconcile the old entry, then run the BC250 workflow again.",
    ),
    _Rule(
        "BC250-RESOURCE-001",
        (r"fork: (?:retry: )?resource temporarily unavailable", r"cannot allocate memory"),
        "The system could not start another process.",
        "The system reached its limit of running processes, or it is out of memory, so a step of the workflow could not start.",
        "Close programs you do not need, or restart the computer, then run the action again.",
    ),
    _Rule(
        "BC250-PKG-004",
        (r"nothing provides", r"unmet dependencies", r"unable to satisfy dependenc", r"could not satisfy dependencies",
         r"error: target not found", r"packages not found:"),
        "A required package is not available from the enabled repositories.",
        "The package, or one of its dependencies, is not published for this distribution or release, or the repository that provides it is not enabled.",
        "Read the package named in the output. Enable the repository that provides it, or report the workflow with this code so the package list can be fixed.",
    ),
    _Rule(
        "BC250-PKG-005",
        (r"returned error: 404[\s\S]*failed to commit transaction \(failed to retrieve some files\)",),
        "This system's package list is out of date.",
        "The list of packages on this computer names versions that the mirrors no longer carry. This happens when the system has not been updated for a while.",
        "Update the system with sudo pacman -Syu, then run this action again.",
    ),
    _Rule(
        "BC250-WINE-001",
        (r"could not load kernel32\.dll",),
        "Wine could not start.",
        "Wine could not load its own Windows files, so the Proton build it uses or its Wine prefix is incomplete.",
        "In Steam, verify the files of the Proton version in use, then run this action again.",
    ),
    # bash's words for a wine that passes test -x but cannot be loaded here
    # (a Toolbx, an incomplete Proton; R-a45942d4).
    _Rule(
        "BC250-WINE-002",
        (r"wine[^\n]*cannot execute: required file not found", r"wine[^\n]*cannot be executed here"),
        "Wine or Proton cannot run in this environment.",
        "The Wine program that HelixSR uses to compile its shaders exists, but Linux cannot execute it here: a loader or library it depends on is missing, which happens inside a Toolbx or Distrobox container or with an incomplete Proton.",
        "In Steam, verify the files of the Proton version in use, or install Wine for this system. Inside a container, install the libraries Wine needs there, then run this action again.",
    ),
    _Rule(
        "BC250-UPSTREAM-404",
        (r"github\.com[^\n]*(?:returned error: 404|http 404|\b404\b)", r"\b404\b[^\n]*github\.com",
         r"github\.com[^\n]*\.db\b", r"github\.com[\s\S]{0,400}failed to synchronize all databases"),
        "The external package repository is temporarily unavailable at its address.",
        "The upstream project republishes this pacman repository as a GitHub release, and its assets are unavailable while that release is being rebuilt. The address is still the documented one, and nothing is wrong with this system or its network.",
        "Wait for the upstream rebuild to finish and run the workflow again later; the currently installed kernel keeps working meanwhile. Only report the diagnostic code if it still fails after a day.",
    ),
    _Rule(
        "BC250-REPORT-001",
        (r"report service (?:could not be reached|is busy|did not confirm|gave an unreadable|refused)",
         r"a required answer is empty", r"a report was sent a moment ago"),
        "The report was not sent.",
        "The report service could not be reached, was busy, or did not confirm the report.",
        "Check the internet connection and press Send again. A copy of the report was kept on this computer.",
    ),
    # A compiler, linker or make stopped (R-bb33f44b). Before NET-001 and CMD-001:
    # a download error that was recovered from must not outrank the build that
    # failed after it, and make's line is not a missing program.
    _Rule(
        "BC250-BUILD-003",
        (r"fatal error: [^\n]*: no such file or directory", r"compilation terminated", r"collect2: error",
         r"ninja: build stopped", r"ld returned 1 exit status", r"undefined reference to",
         r"make(?:\[\d+\])?: \*\*\* \[[^\n]*\] error \d+"),
        "A build step failed.",
        "The compiler, linker or make stopped on an error before the program or module was produced. A missing header file means a development package (kernel headers or linux-api-headers) is not installed; another error names the file and line involved.",
        "Read the first compiler error in the log above. If it names a missing header, prepare dependencies from the Dashboard and retry; otherwise report the workflow with this code and the log.",
    ),
    _Rule(
        "BC250-NET-001",
        (r"github's (?:release information could not be read|answer was larger than a release)", r"could not resolve", r"temporary failure in name resolution", r"network is unreachable", r"connection.*(?:timed out|refused|reset)", r"ssl|certificate verify|tls", r"curl: \(\d+\)", r"git.*(?:could not resolve host|unable to access|failed to connect|connection timed out)", r"failed to fetch.*(?:mirror|repository)", r"mirror.*(?:unavailable|not found|failed)", r"could not resolve host",
         r"could not connect to server", r"problems accessing github api",
         r"requested url returned error: \d{3}", r"frame_size_error"),
        "A required download could not be reached or verified.",
        "The network, DNS, proxy, system clock, certificate store, or upstream server interrupted the download.",
        "Confirm internet access and the system date, then retry. If a proxy or filtered network is in use, test the repository URL in a browser.",
    ),
    _Rule(
        "BC250-STORAGE-001",
        (r"no space left", r"disk quota exceeded", r"not enough free space"),
        "There is not enough writable storage.",
        "The target filesystem, temporary directory, boot partition, or user quota is full.",
        "Free space on the filesystem named in the technical detail, then retry. Kernel installs also require free space in /boot.",
    ),
    _Rule(
        "BC250-IMMUTABLE-001",
        (r"rpm-ostree[^\n]*(?:pending|staged|failed|error|refused|busy)", r"ostree[^\n]*(?:pending|staged|failed|error)",
         r"deployment.*pending", r"pending deployment", r"transaction in progress"),
        "The immutable system deployment is not ready for this change.",
        "Bazzite or SteamOS may have a pending update, rollback, rebase, or restart, or the selected workflow is intended for a mutable distribution.",
        "Finish the pending deployment and restart. Then use the Bazzite or SteamOS workflow shown by the compatibility filter.",
    ),
    _Rule(
        "BC250-CMD-001",
        (r"web server dependencies are unavailable", r"no installer is known for this system", r"no configuration program for",
         r"command not found", r"no such file or directory", r"executable.*not found", r"returned an empty command", r": command not found", r"needs one boolean", r"does not accept additional arguments", r"not prepared", r"is not installed", r"was not found", r"does not exist at", r"is missing from", r"unavailable in this build", r"terminal integration is required", r"qualification", r"bundle error", r"refusing .*without --", r"evidence error", r"expects a .*path", r"command is required", r"no custom values", r"integration script", r"requires --", r"runner is unavailable", r"executor is invalid", r"path is invalid", r"cargo.*(?:command not found|failed)", r"rustc.*(?:not found|error)", r"cmake.*(?:error|failed)", r"fatal error: .*\.(?:h|hpp):", r"(?:gcc|g\+\+|cc): command not found"),
        "A required program or generated command is missing.",
        "Dependencies were not prepared, a toolkit was removed, or the active distribution provides the program under a different package or path.",
        "Return to the Dashboard and prepare the affected module.",
    ),
    _Rule(
        "BC250-GFX-001",
        (r"a release is already installed",),
        _GFX_RELEASE_INSTALLED.summary,
        _GFX_RELEASE_INSTALLED.cause,
        _GFX_RELEASE_INSTALLED.action,
    ),
    _Rule(
        "BC250-KERNEL-001",
        (r"kernel headers", r"module.*(?:not found|invalid format|unknown symbol)", r"modprobe.*(?:failed|fatal)", r"dkms.*(?:failed|error)", r"vermagic", r"version magic", r"headers .*(?:not found|were not found)", r"invalid module format", r"-ogc\d", r"boot the patched entry"),
        "The running kernel and its driver or headers do not match.",
        "The machine may still be running the old kernel, headers may be missing, Secure Boot may reject the module, or a partial update mixed versions.",
        "Restart into the intended BC250 kernel, verify its matching headers, then repair the affected driver. Review Secure Boot only if the module log names it.",
    ),
    _Rule(
        "BC250-HW-001",
        (r"1002:13fe.*not", r"bc-?250.*not detected", r"unsupported.*hardware", r"amdgpu.*not.*(?:found|detected)", r"1002:13fe", r"\b13fe\b", r"no device with pci", r"pci id .*not", r"only run this on bc-?250"),
        "Compatible BC-250 hardware was not detected.",
        "The AMDGPU device is unavailable, the application is running in a container or remote session, or the active kernel did not bind the BC-250 GPU.",
        "Verify that lspci shows 1002:13fe and that AMDGPU is loaded. Restart into the BC250 kernel if the device is present without a driver.",
    ),
    # A repeated or conflicting TOML key is a configuration fault, not a
    # telemetry one (R-2942b02f, R-c38d23ef). Before GPU-001 on purpose.
    _Rule(
        "BC250-CONFIG-001",
        (r"duplicate (?:gpu-usage|gpu|frequency-range|dbus)\.[\w-]+ key", r"cannot overwrite a value", r"conflicting \["),
        "A configuration file is invalid or incomplete.",
        "A manual edit, older toolkit, interrupted write, or unsupported option left syntax or values the current component cannot read.",
        "Open the named file from the application, correct the first reported line or restore the module defaults, then apply the settings again.",
    ),
    _Rule(
        "BC250-GPU-001",
        (r"gpu_busy_percent", r"gpu busy", r"busy-flag", r"frequency.*(?:unavailable|not detected)", r"sensor unavailable"),
        "The selected GPU telemetry source is unavailable.",
        "The active kernel or BIOS does not expose that sensor, or Cyan is using a telemetry method that this kernel does not support.",
        "For an unpatched kernel, select busy-flag or process. Use kernel only when gpu_busy_percent is readable, then apply Fix metrics or Fix frequencies only when needed.",
    ),
    _Rule(
        "BC250-GPU-002",
        (r"cyan.*oberon", r"governor.*conflict", r"incompatible gpu governor", r"multiple.*governor"),
        "More than one GPU governor is installed or active.",
        "Cyan, Oberon, or a community toolkit is trying to manage the same GPU controls.",
        "Keep only the governor selected in Control Center active. Disable the other service, refresh, and verify the active governor before applying clocks.",
    ),
    # Before BC250-CONFIG-001 on purpose: its "invalid ... value" pattern
    # matches argparse's "invalid int_freq value" and used to report a broken
    # configuration file for a value the interface itself had offered.
    _Rule(
        "BC250-CPUTOOL-001",
        (
            r"cannot overclock below stock frequency",
            r"target frequency is too high",
            r"invalid int_(?:freq|vid|temp) value",
            r"it is not allowed to go (?:below|above) \d+ ?mv vid",
            r"temperature limit cannot be above",
            r"specify positive integers for temperature limit",
        ),
        'The audited CPU payload refused the requested value.',
        'The R64 detector shipped inside this build enforces its own limits, and they are narrower than what this screen offers: it accepts the stock CPU frequency and above, never below it, and it caps VID and temperature on its own terms.',
        'Ask for a value the payload accepts, or install a build whose audited payload carries the wider range. Nothing is missing and nothing needs reinstalling.',
    ),
    _Rule(
        "BC250-CONFIG-001",
        (r"toml.*(?:invalid|parse|validation|error)", r"governor toml", r"\[gpu\]", r"\[frequency-range\]", r"\[[a-z-]+\] section", r"duplicate \[", r"safe-?point.*not present", r"missing mhz", r"voltage decreases", r"conflicting voltage", r"section is invalid", r"exactly one \[", r"changed during", r"yaml.*(?:invalid|parse|validation|error)", r"json.*(?:invalid|parse|decode)", r"configuration.*(?:invalid|malformed)", r"invalid .*(?:toml|action|value|entry|table|key)", r"must be boolean", r"must be smu or kernel", r"must use frequency=", r"needs set-method", r"compatibility values are invalid", r"must be unchanged, default, or one of",
         # An imported fan profile file that is not one, or not whole.
         r"fan profile export", r"fan profile file", r"holds no fan profiles", r"fan profile in the file",
         r"names a fan profile", r"fan curve in the file", r"fan profile (?:names|speeds) must"),
        "A configuration file is invalid or incomplete.",
        "A manual edit, older toolkit, interrupted write, or unsupported option left syntax or values the current component cannot read.",
        "Open the named file from the application, correct the first reported line or restore the module defaults, then apply the settings again.",
    ),
    _Rule(
        "BC250-RANGE-001",
        (r"out of range", r"unsupported.*(?:profile|safe-point|mode|voltage level)", r"cannot exceed maximum", r"cannot be negative", r"requires positive", r"outside cyan's active", r"minimum cannot exceed", r"invalid lab level", r"must be (?:between|an? )", r"exceeds.*(?:limit|ceiling|ram)", r"invalid.*(?:frequency|voltage|target|mask)", r"the ui limits", r"outside the safe editor range", r"limits .* to \d", r"must not exceed", r"outside the supported", r"outside the reviewed",
         r"decky (?:gpu|fan|cpu) profile (?:names|speeds|range|values|bounds)", r"needs a unique known key",
         r"needs exactly one profile list",
         # The SteamOS toolkit module's 2230 MHz GPU clock limit.
         r"reports the gpu clock only up to", r"mhz or lower"),
        "The requested value is outside the supported range.",
        "The value does not match the active hardware table, available RAM, safe points, or the limits enforced by the selected backend.",
        "Choose a value currently offered by the application. Refresh first if another toolkit or a restart may have changed the live limits.",
    ),
    _Rule(
        "BC250-CU-001",
        (r"\bumr\b", r"wgp", r"compute unit", r"cu_(?:table|backend|verify|service|mode)", r"0x77", r"(?<!status )0xff\b", r"shader_array_config", r"wgp mask", r"topolog", r"core presence mask", r"bc250_cc_write_mode", r"disable_cu"),
        "The Compute Units operation could not be verified.",
        "UMR, the GPU database, the live manager, the saved WGP map, or the AMDGPU topology may not match the running kernel and Mesa stack.",
        "Run Unlock/Sync again, check the displayed live map, prepare UMR if missing, and apply only after the requested and driver maps agree.",
    ),
    _Rule(
        "BC250-COLLISION-001",
        (r"\blimine\b", r"already owns", r"owned by another", r"another toolkit",
         r"bc250-toolkit", r"nct668[36]\b", r"ssdt-cst", r"duplicate.*(?:table|ssdt)",
         r"conflicting.*(?:driver|table|bootloader|ownership)"),
        "Another BC-250 toolkit already owns this setting.",
        "A different tool installed its own driver, boot entry, or system table for the same job. Two owners for one setting is what breaks it.",
        "Remove or disable the other tool's copy of this piece, then run this step again.",
    ),
    _Rule(
        "BC250-FAN-001",
        (r"\bpwm\b", r"nct668", r"hwmon.*(?:fan|pwm)", r"(?:fan|pwm).*hwmon", r"fan.*(?:failed|unavailable|not found)", r"fan channel", r"fan request", r"\bfan (?:curves?|policy|presets?|mix|modes?|setting)\b", r"no nct", r"hwmon sensor", r"acpi.*resource conflict", r"acpi support missing from driver", r"ec base i/o port", r"failed to insert module 'nct", r"nct668\d", r"acpi_enforce_resources", r"\bpwm\d?_enable\b"),
        "The fan control path is unavailable or rejected the write.",
        "The NCT driver may be read-only, the hwmon number may have changed, the selected PWM channel may not exist, or another fan service is controlling it.",
        "Refresh fan detection, confirm the physical channel, prepare NCT6687 PWM support, and stop other fan-control tools before retrying.",
    ),
    _Rule(
        "BC250-CPU-001",
        (r"bc250-detect", r"stress(?:-ng)?", r"cpu.*(?:scale|vid|frequency|profile|tuning)", r"smu.*(?:failed|error|unavailable)", r"\bvid\b", r"core unlock", r"smu[_-]oc", r"1\.325", r"mprime", r"per-core telemetry"),
        "The CPU tuning result could not be applied or verified.",
        "The stress dependency, SMU helper, same-boot detector evidence, temperature limit, or selected frequency and VID do not satisfy the validated workflow.",
        "Run automatic detection for this exact frequency first. Keep the terminal open, monitor temperature, and save the service only after the live result is verified.",
    ),
    _Rule(
        "BC250-GPU-004",
        (r"did not publish", r"accepted set(?:range|fixedfrequency)",
         r"did not expose the requested", r"allowed \(\d+, \d+\)",
         r"backend active .*allows", r"od_range"),
        "The governor took the request, but the hardware did not apply it.",
        "The driver publishes its own allowed range and refuses anything outside it. With the governor method set to Kernel that ceiling is usually 2000 MHz on a stock BC-250 driver.",
        "Switch the governor method to SMU under Cyan kernel compatibility, or use a patched kernel. The TOML was saved; only the live range was refused.",
    ),
    _Rule(
        "BC250-GPU-003",
        (r"cs_legacy_8core_metrics", r"per-core telemetry", r"8[- ]core.*(?:telemetry|metrics)",
         r"telemetry.*(?:scrambled|nonsense)", r"freq1_input", r"pp_dpm_sclk"),
        "The GPU readings cannot be trusted right now.",
        GPU_TELEMETRY_LAYOUT_CAUSE,
        GPU_TELEMETRY_LAYOUT_ACTION,
    ),
    _Rule(
        "BC250-PLATFORM-001",
        (r"only on steamos", r"only available on", r"available only on", r"does not meet the .*requirement", r"by upstream policy", r"no reviewed distribution", r"must be selected", r"only on plain arch", r"not supported on", r"is unavailable on",
         r"requires a headless host", r"unsupported .*(?:bazzite|steamos|cachyos|fedora|distribution|platform)",
         r"(?:bazzite|steamos|cachyos) .*(?:requires|refus|not)"),
        "This step is not available on this system.",
        "The workflow is written for a different distribution, system image, or init system than the one now running.",
        "Use the option the Dashboard offers for this system. The compatibility filter shows which workflow applies here.",
    ),
    _Rule(
        "BC250-RECOVERY-001",
        (r"snapshot", r"\brecovery\b.*(?:requires|invalid|does not exist|failed)",
         r"rollback.*(?:failed|unavailable)"),
        "The saved snapshot could not be used.",
        "The snapshot is missing, was named incorrectly, or belongs to a different installation of the application.",
        "Open the recovery list, choose a snapshot that appears there, and run the action again.",
    ),
    _Rule(
        "BC250-TIMEOUT-001",
        (r"timed out", r"timeout", r"exit (?:code|status) 124"),
        "The operation did not finish within its safety limit.",
        "A service, hardware read-back, package download, or external toolkit stopped responding or needed longer than expected.",
        "Check whether the terminal or service is still active, then review its log. Retry only after the previous process has ended.",
    ),
    _Rule(
        "BC250-TERMINAL-001",
        (r"no supported graphical terminal", r"terminal.*could not.*open", r"exit (?:code|status) 126", r"exit (?:code|status) 127"),
        "The required terminal workflow could not be started.",
        "No supported graphical terminal was found, its launcher rejected the command, or a required executable is absent.",
        "Install a supported terminal or run the private script path shown in the technical detail from your existing terminal.",
    ),
    _Rule(
        "BC250-DATA-001",
        (r"exit (?:code|status) 65", r"exited with code 65", r"already exists", r"will not be overwritten", r"duplicates will fail to load"),
        "The workflow rejected an existing or inconsistent configuration.",
        "A repository, toolkit file, package source, or saved value already exists in a form the workflow will not overwrite automatically.",
        "Read the ERROR line immediately above the exit code, correct the named configuration, and run the workflow again.",
    ),
    _Rule(
        "BC250-INTERNAL-001",
        (r"invalid privileged command", r"unsupported focus direction", r"unknown process task",
         r"result must contain exactly one of value or error",
         r"cannot be empty", r"must be (?:integers|strings|numbers|a mapping|a sequence)",
         r"non-finite", r"unsupported .*action\b", r"unknown .*(?:integration|action|backend)\b",
         r"invalid .*identifier", r"requires platformcapabilities", r"unexpectedly large",
         r"must be a valid", r"contains an invalid", r"invalid .*count", r"unsupported .*component", r"must not end with", r"unknown .*component",
         r"must be an immutable tuple", r"not registered with an immutable reviewed revision", r"immutable archive fallback"),
        "A check inside the application failed.",
        "One part of BC250 Control Center passed a value that another part refuses. This is a defect in the application, not a problem with this machine or its hardware.",
        "Nothing on the hardware was changed. Copy this complete diagnostic and report it so the check can be fixed.",
    ),
    # Firmware (BIOS) USB kits. Last on purpose: a full stick, a refused
    # password or a lost connection keep the more precise rules above.
    _Rule(
        "BC250-FIRMWARE-001",
        (r"does not match the reviewed file", r"larger than the reviewed file",
         r"is missing from .*\.(?:zip|7z)", r"has an unexpected size", r"needs 7-zip",
         r"could not unpack"),
        "A firmware file could not be verified.",
        "A file downloaded or unpacked for the USB is not byte for byte the one the catalog pins, or the tool that unpacks it is missing. Nothing was written to the USB.",
        "Check the internet connection and prepare the USB again: the file is downloaded afresh. If the message asks for 7-Zip or bsdtar, install one of them first.",
    ),
    _Rule(
        "BC250-FIRMWARE-002",
        (r"custom boot logo", r"a logo can be added to", r"liblzma", r"\blogo\b", r"\bdxe\b",
         r"compressed data", r"firmware format", r"flash region", r"picture this system can read",
         r"picture file could not", r"jpeg the firmware reads", r"too much fine detail"),
        "The boot logo could not be added.",
        "The picture or the firmware did not pass the checks that make sure only the logo changes, so the USB was not touched.",
        "Prepare the USB again, choose another picture, or remove the custom logo to prepare it with the firmware as published. The technical detail below says which check stopped it.",
    ),
    _Rule(
        "BC250-USB-001",
        (r"usb drive is no longer connected", r"different drive is now connected",
         r"reports this drive as part of the system", r"not a kernel block device name",
         r"unsafe kit path", r"uefi shell syntax character", r"unsafe file name for a uefi script",
         r"preparation stamp"),
        "The USB drive was not touched.",
        "Right before erasing it, the drive no longer matched the one chosen, or it looked like part of the running system. Nothing on it was changed.",
        "Plug the USB drive back in, choose it again on the Firmware (BIOS) page and prepare it again.",
    ),
    _Rule(
        "BC250-USB-002",
        (r"udisks2", r"formatted .*, not fat32", r"new fat32 partition did not appear",
         r"could not write to the usb", r"could not read back", r"does not match what was written"),
        "The USB drive could not be prepared.",
        "Erasing, formatting or writing the USB drive stopped partway, so it is not a working update kit.",
        "Close any window that shows the USB drive, unplug it, plug it back in and prepare it again. If it fails the same way, use another USB drive.",
    ),
)


# Raise messages that used to fall to BC250-GENERAL-001, each sorted to the rule
# whose explanation stays true for it. Kept apart from the rules above so the
# reason every pattern is here stays visible: the corpus test in
# tests/desktop/test_error_diagnostics_coverage.py reads these messages.
_MORE_PATTERNS: dict[str, tuple[str, ...]] = {
    "BC250-INTERNAL-001": (
        r"(?:passive|daemon governor).*probe requires a valid argv",
        r"command is not approved for (?:passive|daemon governor) telemetry",
        r"(?:passive|daemon governor).*probe.*(?:budget|outside a refresh)",
        r"passive telemetry subprocess.*(?:budget|outside a refresh)",
        r"requires (?:an? )?(?:settings|activity) service",
        r"source repository must use a canonical https url",
        r"source destination cannot contain parent traversal", r"source branch contains unsupported characters",
        r"real toolkit .*contract changed", r"adapted real toolkit entrypoint failed bash syntax validation",
    ),
    "BC250-PROTOCOL-001": (r"helper_version_mismatch",),
    "BC250-AUTH-001": (r"real toolkit launcher requires sudo", r"launch real toolkit from the desktop user through sudo"),
    "BC250-BUSY-001": (
        r"another web runtime preparation is still in progress",
        r"state source.*is still loading",
        r"oberon profile changes require an idle gpu",
    ),

    # Wording our own scripts print, found by the error-code audit: without
    # these the desktop fell back to GENERAL/PLATFORM/FAN for each of them.
    "BC250-KERNEL-001": (
        r"headers for another kernel", r"exact neptune headers", r"nct6687 build failed",
        r"nct6687\.ko was not produced", r"nct6687 is not available for",
        r"was not installed for the active kernel", r"dkms installation did not produce a module",
        r"kernel-devel mismatch", r"matching kernel-devel is unavailable", r"rebuilt nct6687 has vermagic",
        r"kernel lockdown is active", r"dkms tree already contains",
    ),
    "BC250-STORAGE-001": (
        'real toolkit source preparation needs at least .*free',r"mb free and this needs", r"steamos keeps /var small", r"not enough free space on", r"insufficient disk space", r"no space left on device"),
    "BC250-IMMUTABLE-001": (
        r"steamos reports a writable root", r"steamos read-only state",
        r"failed to restore steamos read-only protection", r"systemd-sysext or another immutable layer",
    ),
    "BC250-NET-001": (
        r"unable to download", r"reviewed source commit is unavailable after fetch",
        r"reviewed source revision could not be checked out",
    ),
    "BC250-FAN-001": (
        r"fan/pwm hwmon", r"usable nct6687 module", r"nct6687 could not be loaded",
        r"persisted nct6687 source is missing", r"\bfan\b.*does not exist",
        r"\btachometer\b", r"reserved profile name", r"overheating: temperature at or above",
    ),
    "BC250-HELPER-001": (
        'real toolkit (?:storage|workspace|guard runtime).*(?:absolute|symlink|protected|root-owned)', 'installed toolkit guard runtime is not protected', 'web server runtime path is a symbolic link',
        r"protected bc250 openrc service helper is missing",
        r"needs the installed, root-owned bc250 fan helper", r"protected gddr6 patch helper is not installed",
        r"reviewed root-owned steamos graphics backend is unavailable or changed",
        r"installation permission repair is unavailable",
        r"install the local name repair helper",
        r"install the lan firewall helper",
    ),
    "BC250-PLATFORM-001": (
        r"gddr6_firmware_unsupported", r"unsupported accessory", r"openlinkhub.*x86_64", r"trcc.*(?:no package|not installed)",
        r"debian release.*backports kernel", r"kernel boot options.*managed differently",
        r"only mitigations=off", r"optiscaler client.*x86_64",
        r"directmesh's installer does not support", r"offered on arch, cachyos",
        r"fedora release of this bazzite", r"directmesh is unsupported",
        r"frame generation is not available for this release",
    ),
    "BC250-COLLISION-001": (r"openlinkhub.*already installed another way",),
    "BC250-UPSCALE-001": (
        r"(?:optiscaler client|that build).*not on offer", r"install optiscaler client first",
        r"choose the game's folder", r"that folder does not exist", r"choose the game's own folder",
        r"this folder is not on the list", r"no optiscaler\.ini was found", r"more than one optiscaler\.ini",
        r"helixsr's own folder", r"game already has optiscaler", r"build helixsr's frame generation first",
        r"no earlier helixsr version kept", r"helixsr scaler is not recorded",
        r"install directmesh first", r"its current helixsr was kept", r"directmesh release (?:is not on offer|cannot be verified)",
        r"(?:invalid|unsupported) helixsr (?:bridge |)action", r"invalid helixsr bridge way or release",
        r"invalid network build option", r"build options require helixsr",
        r"adding vulkan to a built network requires rebuild", r"selected helixsr way is not ready",
        r"remove the existing optiscaler integration first", r"restore or inspect the existing helixsr files",
        r"original backup was kept; inspect it", r"bridge installed helixsr.*record could not be saved",
        r"helixsr bridge install is not recorded", r"bridge reports the network is not ready",
    ),
    "BC250-CONFIG-001": (
        'invalid fan (?:profiles|labels)', 'gpu profile limits are invalid', 'active cyan service is using a different toml', 'cyan.s configuration does not turn on its d-bus controls', 'governor configuration could not be opened', 'profile backup directory cannot be a symbolic link',
        r"cyan configuration is not usable", r"invalid web network option", r"invalid browser session registry",
        r"choose a session duration between one minute and one year",
        # Both governors' own files, read, checked and rewritten by the helper.
        r"oberon yaml", r"(?:governor|oberon) configuration (?:is unavailable|could not be (?:read|updated)|changed to a symlink)",
        r"oberon minimum (?:frequency|voltage) cannot exceed",
        r"frequency floor cannot exceed", r"high-frequency safe-point", r"safe startup range.*preserved",
        r"persisted range.*safe-point", r"active safe-point is not a toml table", r"every active safe-point",
        r"duplicate active safe-point frequency", r"invalid helixsr settings", r"metrics format must be jsonl or csv",
        r"bundle contains", r"profile bundle", r"evidence manifest", r"artifact (?:path|sha256|hash)",
        r"keys mismatch", r"unknown requirement", r"duplicate requirement", r"invalid check status",
        r"passed requirement", r"invalid dll name", r"nested too deep", r"truncated value",
    ),
    "BC250-RANGE-001": (
        'active voltage points', 'oberon.*(?:frequency|voltage) must be',
        r"no custom voltage values", r"duplicate voltage frequency", r"voltage outside (?:the )?editor range",
    ),
    "BC250-CMD-001": (r"(?:preview-voltage-level|apply-voltage-level|status) expects one",),
    "BC250-SERVICE-003": (
        'cyan is not running', 'openrc capability check is unavailable', 'cyan on openrc requires a ready privileged service environment',r"starting with the session needs systemd", r"the web server (?:did not start|could not restart)", r"systemctl is not available", r"service management is not supported", r"openrc is not the active", r"rc-service is not available"),
    "BC250-GPU-001": (
        r"no recorded metrics", r"current metrics sample could not be recorded", r"temp-read",
        r"gpu load or live clock telemetry is unavailable",
    ),
    "BC250-AUTH-003": (r"pkexec is not available",),
    "BC250-TERMINAL-001": (r"requested terminal workflow is empty",),
}
_RULES = tuple(
    _Rule(rule.code, rule.patterns + _MORE_PATTERNS.get(rule.code, ()), rule.summary, rule.cause, rule.action)
    for rule in _RULES
)
# Two faults no rule above describes; first, as their patterns name nothing else.
_RULES = (
    _Rule(
        "BC250-FIRMWARE-003",
        (r"incomplete bios read", r"backup verification failed", r"(?:verified|original) backup has changed",
         r"invalid original backup", r"chip model does not match the backup",
         r"selected backup does not match the interrupted installation",
         r"compatible bios and a verified backup are required", r"invalid bios check result"),
        "The BIOS backup could not be verified.",
        "The chip reading or backup did not pass a required identity or integrity check.",
        "Do not write to the chip. Preserve the original backup and read the technical detail; if an installation was interrupted, keep the board powered on and follow the recovery guide.",
    ),
    _Rule(
        "BC250-FIRMWARE-004",
        (r"resolve the pending bios recovery first", r"keep the board powered on\. open firmware to resume recovery",
         r"board does not match the pending recovery", r"recovery information does not match this boot or firmware revision",
         r"invalid recovery information"),
        "The BIOS recovery needs attention.",
        "A previous BIOS operation requires recovery, or its recovery information could not be verified.",
        "Keep the board powered on, preserve the original backup and follow the recovery guide. Do not write an unverified backup.",
    ),
    _Rule(
        "BC250-FIRMWARE-005",
        (r"checking requires an amd bc-250 with p3\.00", r"check the board, tools and boot status again",
         r"this action requires a regular user session on an amd bc-250 with p3\.00",
         r"invalid firmware confirmation", r"verify the iommu fix first"),
        "The BIOS operation cannot start yet.",
        "A required board, boot, tool, confirmation or IOMMU check has not passed.",
        "Review the detailed message and the firmware guide, then check the requirements again before proceeding.",
    ),
    _Rule(
        "BC250-RECOVERY-002",
        (r"recovery (?:file|entry|backup|manifest|files)", r"source changed and is no longer a regular file",
         r"non-captured recovery entry"),
        "The recovery snapshot could not be verified.",
        "A snapshot file changed, has unsafe metadata, is outside the approved paths, or does not match the recovery manifest.",
        "Discard that snapshot and create a new one. Do not restore a file that could not be verified.",
    ),
    # Before PERM-001, which read the English words only and blamed permissions;
    # the number is the same in every language (R-fd89122f, R-71dbcb21).
    _Rule(
        "BC250-DISK-001",
        (r"\[errno 30\]",),
        "The disk is read-only.",
        "Linux mounted the folder Control Center writes to as read-only. It does that when the file system has errors, after a power cut for example.",
        "Save your work and restart. If it repeats, check the file system with your distribution's repair tool before anything else.",
    ),
    _Rule(
        "BC250-UPDATE-001",
        (r"github (?:returned|answered|could not be reached|release information)", r"release has no version tag",
         r"only https addresses.*updates", r"published checksum", r"package (?:is larger|name is not)",
         r"download (?:failed|answered|ended|is larger)", r"downloaded package does not match",
         r"update package is not in the application updates folder"),
        "The Control Center update could not be downloaded or verified.",
        "GitHub returned incomplete release data, or the downloaded file did not match its published size or checksum.",
        "Check the network and the system date, then try the update again. If it keeps failing, install the package from the release page.",
    ),
) + _RULES

# Classify remaining preset and governor messages after more specific rules.
_RULES += (
    _Rule(
        "BC250-PRESET-001",
        (r"^(?:invalid|unsupported) (?:community|mastag|proton|steam|game preset|preset)",
         r"^the preset catalog is too large", r"^no (?:community|mastag|preset backup) .*preset",
         r"^freefg requires optiscaler", r"^install a mastag proton build"),
        "The selected game preset could not be applied.",
        "The preset, its catalog, or a required compatibility tool is unavailable or invalid.",
        "Read the detailed message, check the selected game and compatibility tool, then retry.",
    ),
    _Rule(
        "BC250-PRESET-002",
        (r"^(?:restore|recover|edit) (?:the existing|the previous|this game's|the existing optiscaler)",
         r"^(?:steam settings|settings|the pending steam transaction|preset recovery|another preset).*(?:changed|edited|identified|recover|different)",
         r"^an earlier steam update must be recovered",
         r"^the (?:existing|managed) .*\.drirc",
         r"^the game preset backup is invalid",
         r"^no preset backup was found",
         r"^could not identify one steam account",
         r"^steam (?:settings file is missing|did not accept)"),
        "The game preset could not be changed safely.",
        "Steam settings, a previous preset, or its recovery data needs attention before this operation can continue.",
        "Read the detailed message and resolve the named Steam setting or preset before retrying.",
    ),
    _Rule(
        "BC250-GPU-010",
        (r"^(?:the |every active |this )?(?:cyan|oberon|active cyan|governor|amd gpu sysfs|gpu frequency floor)",
         r"^(?:startup range persistence|mhz is (?:below|above|not loaded))",
         r"^apply a range at or below 2000 mhz"),
        "The GPU governor could not apply the requested settings.",
        "The governor, requested range, or its configuration did not meet the requirements shown in the detailed message.",
        "Refresh the governor status and follow the detailed message before retrying.",
    ),
)

# The desktop's copies of catalog codes whose markers already identify them.
_RULES = (
    *(
        _Rule(code, patterns, error_catalog.BY_CODE[code].summary, error_catalog.BY_CODE[code].cause,
              error_catalog.BY_CODE[code].action)
        for code, patterns in (
            ("BC250-KERNEL-003", (r"\bbc250_sensor_lockdown_integrity\b",)),
            ("BC250-KERNEL-002", (r"does not apply to linux-.*this kernel is not supported yet",)),
            ("BC250-TOOLKIT-001", (r"^the combined fix's downloaded python needs glibc 2\.44",)),
            ("BC250-FAN-003", (r"chip id 0xffff is outside the nuvoton",)),
            ("BC250-GPU-009", (r"cyan skillfish gpu not found at expected pci bus",)),
        )
    ),
    *_RULES,
    *(
        _Rule(code, patterns, error_catalog.BY_CODE[code].summary, error_catalog.BY_CODE[code].cause,
              error_catalog.BY_CODE[code].action)
        for code, patterns in (
            ("BC250-UPSCALE-003", (r"helixsr-setup\] error:", r"the network was not built\. helixsr is installed")),
            ("BC250-PKG-009", (r"failed to commit transaction \(transaction aborted",)),
            ("BC250-PKG-008", (r"some index files failed to download",)),
        )
    ),
)


_CONTEXT_FALLBACKS = (
    ("BC250-GPU-900", ("gpu", "governor", "cyan", "oberon"), "The GPU operation could not be completed.", "The active governor, its service, configuration, or live hardware state did not accept the request.", "Refresh GPU status, verify the selected governor, and retry with a profile offered by the current page."),
    ("BC250-CPU-900", ("cpu", "smu"), "The CPU operation could not be completed.", "The CPU helper, detector, stress test, or live profile did not return a verified result.", "Refresh CPU status and repeat the guided detect, test, and save sequence."),
    ("BC250-CU-900", ("compute", "40cu", "wgp", "cu "), "The Compute Units operation could not be completed.", "The live topology, UMR backend, or persistence service did not return a verified result.", "Refresh the live CU map and repeat the guided sync, apply, test, and save sequence."),
    ("BC250-FAN-900", ("fan", "pwm"), "The fan operation could not be completed.", "The detected sensor, PWM channel, driver mode, or read-back did not accept the request.", "Refresh sensor detection and return the channel to Automatic before trying another manual value."),
    ("BC250-USB-900", ("firmware usb",), "The USB drive could not be prepared.", "The download, the drive check or the writing did not finish.", "Plug the USB drive back in and prepare it again. The technical detail below says where it stopped."),
    ("BC250-DECKY-900", ("decky", "quick access"), "The Quick Access operation could not be completed.", "The Decky plugin, protected helper, or live Desktop configuration did not return a verified result.", "Open BC250 Control Center in Desktop Mode, repair Quick Access, then restart Decky Loader."),
)

# Wording generated into the terminal script. It is produced in ``src`` but
# translated here, so it has to be part of the locale inventory too.
TERMINAL_SOURCES = (
    "The workflow did not finish successfully.",
    "Reported error",
    "Last lines from the workflow output:",
    "Full log saved to",
    "You can share that .log file if something failed.",
    "Enter to close...",
)

DIAGNOSTIC_SOURCES = tuple(dict.fromkeys((
    "What happened",
    "Likely cause",
    "How to fix it",
    "Technical detail",
    "Diagnostic code",
    "No additional technical detail was returned.",
    *error_catalog.translatable_strings(),
    error_catalog.COPR_UNREACHABLE,
    *TERMINAL_SOURCES,
    *(value for rule in _RULES for value in (rule.summary, rule.cause, rule.action)),
    *TELEMETRY_GUIDE_SOURCES,
    *UMR_REPAIR_SOURCES,
    *(value for _code, _markers, summary, cause, action in _CONTEXT_FALLBACKS for value in (summary, cause, action)),
    "The operation could not be completed.",
    "The component returned a failure that does not yet match a more specific diagnostic rule.",
    "Read the technical detail below, refresh the affected page, and retry once. If it repeats, copy this complete diagnostic for support.",
)))


_SECTION_CODE = re.compile(r"BC250-([A-Z0-9]+)-000")


def explain_code(code: str) -> ErrorDiagnosis | None:
    """The explanation behind a code already printed somewhere, or None."""
    section = _SECTION_CODE.fullmatch(str(code or ""))
    if section is not None:
        from bc250cc.shared.error_origins import SECTION_NAMES

        name = SECTION_NAMES.get(section.group(1))
        if name:
            return with_section(ErrorDiagnosis("BC250-GENERAL-001", "", "", ""), (section.group(1), name))
    for rule in _RULES:
        if rule.code == code:
            return ErrorDiagnosis(rule.code, rule.summary, rule.cause, rule.action)
    for fallback, _markers, summary, cause, action in _CONTEXT_FALLBACKS:
        if fallback == code:
            return ErrorDiagnosis(fallback, summary, cause, action)
    for entry in error_catalog.all_codes():
        if entry.code == code:
            return ErrorDiagnosis(entry.code, entry.summary, entry.cause, entry.action)
    return None


def _clean_detail(value: object) -> str:
    detail = re.sub(r"\x1b\[[0-?]*[ -/]*[@-~]", "", str(value or "")).strip()
    detail = re.sub(r"^ERR\s+", "", detail, flags=re.IGNORECASE)
    detail = re.sub(r"\n{3,}", "\n\n", detail)
    if len(detail) > 1800:
        detail = detail[:1797].rstrip() + "..."
    return detail or "No additional technical detail was returned."


#: The helper prefixes themselves (``QUICK_ACCESS_GPU_ALLOWED:``), not the
#: catalog's plain-language markers, which the desktop rules already cover.
_PREFIX_MARKER = re.compile(
    "|".join(
        re.escape(marker)
        for entry in error_catalog.all_codes()
        for marker in entry.markers
        if re.fullmatch(r"[A-Z][A-Z0-9_]{2,}[A-Z0-9]", marker)
    )
)


def diagnose_error(message: object, *, context: object = "") -> ErrorDiagnosis:
    """Classify a failure, letting the message outrank where it came from.

    The context is the operation the user was running. It used to be appended
    to the message and matched as one string, which meant a rule whose pattern
    only appeared in the *context* could beat every rule that actually read the
    *message*: a GPU governor that failed to start was once reported as a
    Compute Units problem because the surrounding workflow said "compute
    units". So the message is matched on its own first, and the context is only
    consulted when the message alone says nothing.
    """
    # Real Toolkit's AIC8800 log is long: its preflight warning about headers
    # is near the start, while the cfg80211 API compiler error is near the end.
    # Check that exact, upstream-driver signature before bounding the detail
    # for display or for the general classifier.
    raw_message = str(message or "")
    if re.search(
        r"cfg80211_probe_status[^\n]*expected 8[^\n]*have 7|"
        r"struct cfg80211_ops[^\n]*no member named[^\n]*probe_client|"
        r"failed to build aic8800 modules",
        raw_message,
        re.IGNORECASE,
    ):
        return ErrorDiagnosis(
            _BUILD_FAILURE.code,
            _BUILD_FAILURE.summary,
            _BUILD_FAILURE.cause,
            _BUILD_FAILURE.action,
        )
    if re.search(r"/boot/bc250-s3\.cpio[^\n]*read-only file system", raw_message, re.IGNORECASE):
        entry = error_catalog.BY_CODE["BC250-SLEEP-001"]
        return ErrorDiagnosis(entry.code, entry.summary, entry.cause, entry.action)
    detail = _clean_detail(message)
    message_only = detail.casefold()
    operation = f"{context} {detail}".casefold()
    if ("real toolkit" in operation and "combined-install" in operation
            and re.search(r"glibc_2\.44['’] not found \(required by .*deps/usr/lib/python3\.14/", message_only)):
        entry = error_catalog.BY_CODE["BC250-TOOLKIT-001"]
        return ErrorDiagnosis(entry.code, entry.summary, entry.cause, entry.action)
    # SteamOS report R-325b072e: pacman could not create its database lock
    # because the root was still read-only, before any module was compiled.
    if ("steamos" in operation and re.search(
        r"could not lock database[^\n]*read-only file system", message_only
    )):
        rule = next(rule for rule in _RULES if rule.code == "BC250-IMMUTABLE-002")
        return ErrorDiagnosis(rule.code, rule.summary, rule.cause, rule.action)
    # A helper's own ``PREFIX:`` (QUICK_ACCESS_VRAM, SMU_IN_USE, ...) names the
    # fault exactly; the shared catalog maps it the same way the terminal does,
    # so a broad desktop word ("gpu", "range") cannot outrank it.
    marked = error_catalog.for_marker(detail)
    if marked is not None and (
        _PREFIX_MARKER.search(detail) or "BC250_TOOL_FAILURE:" in detail
        or marked.code in {"BC250-PERM-001", "BC250-PERM-002"}
    ):
        return ErrorDiagnosis(marked.code, marked.summary, marked.cause, marked.action)
    # Pacman routinely prints keyring/signature setup before downloading. A
    # mirror HTTP failure must not be diagnosed as a broken signing key just
    # because that harmless earlier text includes "keyring" (R-8870245a).
    if re.search(r"failed retrieving file[^\n]*(?:connection timed out|could not resolve|connection refused)", message_only):
        rule = next(rule for rule in _RULES if rule.code == "BC250-NET-001")
        return ErrorDiagnosis(rule.code, rule.summary, rule.cause, rule.action)
    if re.search(r"failed retrieving file[^\n]*returned error: 404", message_only):
        # Existing 404 diagnoses distinguish a stale package index from a
        # missing upstream GitHub database; preserve that distinction even if
        # the preceding package-manager output mentions its keyring.
        for code in ("BC250-PKG-005", "BC250-UPSTREAM-404"):
            rule = next(rule for rule in _RULES if rule.code == code)
            if rule.matches(message_only):
                return ErrorDiagnosis(rule.code, rule.summary, rule.cause, rule.action)
    for rule in _RULES:
        if rule.matches(message_only):
            if rule.code == "BC250-NET-001" and "failed to connect to copr.fedorainfracloud.org " in message_only:
                return ErrorDiagnosis(rule.code, error_catalog.COPR_UNREACHABLE, rule.cause, rule.action)
            return ErrorDiagnosis(rule.code, rule.summary, rule.cause, rule.action)

    combined = f"{detail}\n{context}".casefold()
    for rule in _RULES:
        if rule.matches(combined):
            return ErrorDiagnosis(rule.code, rule.summary, rule.cause, rule.action)
    # With no rule for the message, the operation names the area: a refused CPU
    # unlock that says "the GPU governors are back" is not a GPU fault (R-ef9d2a5c).
    for text in (str(context).casefold(), combined):
        for code, markers, summary, cause, action in _CONTEXT_FALLBACKS:
            if any(marker in text for marker in markers):
                return ErrorDiagnosis(code, summary, cause, action)
    return ErrorDiagnosis(
        "BC250-GENERAL-001",
        "The operation could not be completed.",
        "The component returned a failure that does not yet match a more specific diagnostic rule.",
        "Read the technical detail below, refresh the affected page, and retry once. If it repeats, copy this complete diagnostic for support.",
    )


def _os_family() -> str:
    try:
        from bc250cc.platform.packages.strategies.detector import detect_os_info

        return detect_os_info().family
    except Exception:  # A diagnosis must never fail because os-release did not.
        return "unsupported"


def umr_repair_command(message: object, *, context: object = "", os_family: str | None = None) -> str:
    """The one command that reinstalls UMR here, or "" when this is not that fault."""
    if diagnose_error(message, context=context).code != UMR_REPAIR_CODE:
        return ""
    family = _UMR_COMMAND_FAMILY.get(os_family or _os_family(), "")
    commands = UMR_INSTALL_COMMANDS if umr_is_missing(message) else UMR_REPAIR_COMMANDS
    return commands.get(family, "")


def _umr_repair_steps(os_family: str, translate: Translator) -> str:
    places = {
        "page": translate("Dashboard"),
        "section": translate("Prepare BC250 system"),
        "button": translate("Prepare selected"),
    }
    if os_family == "steamos":
        return translate(UMR_STEPS_STEAMOS).format(**places)
    family = _UMR_COMMAND_FAMILY.get(os_family, "")
    if not family:
        return translate(UMR_STEPS_OTHER).format(**places)
    wait = UMR_STEPS_WAIT_AUR if family == "arch" else UMR_STEPS_WAIT
    return "\n".join((
        translate(UMR_STEPS_COPY).format(button=translate("Copy command")),
        translate(wait),
        translate(_UMR_STEPS_FINISH[family]).format(**places),
    ))


def format_error_for_user(
    message: object,
    *,
    context: object = "",
    translate: Translator = str,
    os_family: str | None = None,
    section: tuple[str, str] | None = None,
    classify: object = "",
) -> str:
    """Return a human explanation while preserving bounded technical evidence."""
    explained = error_sections(
        message, context=context, translate=translate, os_family=os_family, section=section, classify=classify,
    )
    if explained is None:
        return _clean_detail(message)
    sections, code = explained
    rendered = "\n\n".join(f"{heading}\n{body}" for heading, body in sections)
    return f"{rendered}\n\n{translate('Diagnostic code')}: {code}"


#: When no rule knows a failure, the part of the app it came from still does:
#: ``BC250-<SECTION>-000`` (``BC250-UPS-000``) instead of one code for everything.
SECTION_SUMMARY = "{area}: the operation could not be completed."
SECTION_CAUSE = "This failure has no specific explanation yet. The origin code and the raw error say exactly where it came from."
SECTION_ACTION = "Read the raw error below. If it does not make the cause clear, press Report this problem: the code, the origin and the raw error go with it."


def section_code(section: str) -> str:
    return f"BC250-{section}-000"


def with_section(
    diagnosis: ErrorDiagnosis, section: tuple[str, str] | None, translate: Translator = str,
) -> ErrorDiagnosis:
    """A generic diagnosis given the section's own code and words.

    ``section`` is ``(code, name)`` from ``error_origins``. A specific rule's
    diagnosis is returned as it is.
    """
    if section is None or diagnosis.code not in GENERIC_CODES:
        return diagnosis
    code, name = section
    return ErrorDiagnosis(
        section_code(code),
        translate(SECTION_SUMMARY).replace("{area}", translate(name)),
        translate(SECTION_CAUSE),
        translate(SECTION_ACTION),
    )


GENERIC_CODES = frozenset({"BC250-GENERAL-001"})
#: One or two sentences on one line, not a path, a command or a dump.
_PLAIN_SENTENCE = re.compile(r"[A-Z0-9][^\n]{15,300}[.!?]")


def error_sections(
    message: object,
    *,
    context: object = "",
    translate: Translator = str,
    os_family: str | None = None,
    section: tuple[str, str] | None = None,
    classify: object = "",
) -> tuple[tuple[tuple[str, str], ...], str] | None:
    """The explanation as (heading, text) pairs and its code, for a dialog to lay out.

    None for a message that already carries its own explanation. ``classify``
    is the same failure in English, when the message is already translated:
    the rules are English, so a Polish message fell to the generic code.
    """
    detail = _clean_detail(message)
    if "Diagnostic code:" in detail or "Código de diagnóstico:" in detail:
        return None
    diagnosis = diagnose_error(_clean_detail(classify) if str(classify or "").strip() else detail, context=context)
    if section is not None and diagnosis.code in GENERIC_CODES:
        # Already translated by with_section; the rest of the path translates.
        diagnosis = with_section(diagnosis, section, translate)
        translate_text = str
    else:
        translate_text = translate
    action = translate_text(diagnosis.action)
    summary_text, cause_text = diagnosis.summary, diagnosis.cause
    if diagnosis.code == UMR_REPAIR_CODE:
        if umr_is_missing(detail):
            summary_text, cause_text = UMR_MISSING_SUMMARY, UMR_MISSING_CAUSE
            action = translate_text(UMR_MISSING_ACTION)
        action = f"{action}\n{_umr_repair_steps(os_family or _os_family(), translate)}"
    if diagnosis.code.endswith("-900") and _PLAIN_SENTENCE.fullmatch(detail) and "Traceback" not in detail:
        # No rule, but the failure said it itself: its sentence is what happened,
        # not the area's general one (six of six GPU-900 reports carried it).
        summary_text = detail
    sections = (
        (translate("What happened"), translate_text(summary_text)),
        (translate("Likely cause"), translate_text(cause_text)),
        (translate("How to fix it"), action),
        (translate("Technical detail"), translate(detail)),
    )
    return sections, diagnosis.code



def diagnosis_for(code: str) -> ErrorDiagnosis:
    """One rule's explanation by code, for a screen that already knows the fault."""
    rule = next(rule for rule in _RULES if rule.code == code)
    return ErrorDiagnosis(rule.code, rule.summary, rule.cause, rule.action)
