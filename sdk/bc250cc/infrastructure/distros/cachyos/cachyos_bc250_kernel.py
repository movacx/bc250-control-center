"""Closed, reviewable Arch/CachyOS BC-250 stack installation workflow.

The packages are intentionally supplied by MastaG's external repository. This
module never accepts a repository URL, package name, or shell fragment from the
UI: the high-impact operation has one reviewed target and is exposed only on
plain Arch Linux or CachyOS, the two layouts documented by upstream.
"""

from __future__ import annotations

import os
import platform
import re
import subprocess
import time
from pathlib import Path

from .cachyos_pahole import build_pahole_prepare_command, pahole_dependency_state

CACHYOS_BC250_REPOSITORY = "https://github.com/MastaG/linux-cachyos-bc250"
CACHYOS_BC250_PACMAN_REPOSITORY = "bc250-cachyos"
CACHYOS_BC250_INCLUDE = "/etc/pacman.d/bc250-control-center-bc250-cachyos.conf"
CACHYOS_BC250_PACKAGES = (
    "linux-cachyos-bc250",
    "linux-cachyos-bc250-headers",
)
#: Every kernel the repository builds, keyed by the suffix ``uname -r`` ends
#: with (``7.2.9-2-cachyos-bc250``, ``7.3.0-rc6-2-cachyos-rc-bc250``). The
#: app installs the stable one; RC and BORE are put in by hand beside it and
#: count as the BC-250 kernel just the same.
CACHYOS_BC250_KERNEL_VARIANTS = {
    "stable": "linux-cachyos-bc250",
    "rc": "linux-cachyos-rc-bc250",
    "bore": "linux-cachyos-bore-bc250",
}
CACHYOS_BC250_MESA_PACKAGES = ("mesa", "vulkan-radeon")
MESA_ONLY_ACTIONS = {"mesa", "mesa-git"}
# Pacman's package dependency names do not distinguish the libdisplay-info ABI.
_RADV_ABI_CHECK = r'''bc250_check_radv_abi() (
  local driver="$1" provider="$2" libdir="$3" work driver_url provider_url dynamic needed
  for tool in curl bsdtar readelf; do
    command -v "$tool" >/dev/null || { echo "ERROR: $tool is required to validate the RADV packages."; return 69; }
  done
  work="$(mktemp -d)" || return 1
  trap 'rm -rf -- "$work"' EXIT
  driver_url="$(pacman -Sddp --cachedir "$work" --print-format '%l' "$driver")" &&
  provider_url="$(pacman -Sddp --cachedir "$work" --print-format '%l' "$provider")" &&
  curl -fsSL --retry 2 --output "$work/driver.pkg" -- "$driver_url" &&
  curl -fsSL --retry 2 --output "$work/provider.pkg" -- "$provider_url" &&
  bsdtar -xOf "$work/driver.pkg" "$libdir/libvulkan_radeon.so" >"$work/radv.so" &&
  dynamic="$(readelf -d "$work/radv.so")" &&
  bsdtar -tf "$work/provider.pkg" >"$work/provider-files" || {
    echo "ERROR: Could not inspect the RADV and $provider packages from the current repositories."
    return 74
  }
  needed="$(sed -nE 's/.*\(NEEDED\).*\[(libdisplay-info\.so\.[0-9]+)\].*/\1/p' <<<"$dynamic")"
  if [ -n "$needed" ] && ! grep -Fxq -e "$libdir/$needed" -e "./$libdir/$needed" "$work/provider-files"; then
    echo "ERROR: $driver requires $needed, but the current $provider package does not provide it."
    echo "ERROR: No graphics packages were changed. Retry when the BC-250 and distribution repositories offer matching packages."
    return 74
  fi
)'''
#: Proton builds the same repository ships for the BC-250 (patched for its
#: GPU). Fixed names: nothing from the UI ever reaches the pacman command.
CACHYOS_BC250_PROTON_PACKAGES = {
    "native": "proton-cachyos-native-bc250",
    "ge": "protonge-latest-bc250",
    "slr": "proton-cachyos-slr-bc250",
}
#: Small optional packages of the same repository: corrections for other
#: packages, and a pacman cache cleanup after every update. Fixed names, too.
CACHYOS_BC250_EXTRA_PACKAGES = {
    "fixes": "bc250-fixes",
    "q36": "q36-git",
    "pytorch": "bc250-pytorch",
    "paccache": "bc250-paccache-cleanup",
    # Only the updater and its firmware images: flashing the UGREEN adapter
    # stays a manual command, as upstream documents it.
    "ch7218": "bc250-ch7218-fw",
    # A permanent Dolby Digital 5.1 output beside native HDMI (WirePlumber
    # policy). The same job as Control Center's own 5.1 output: never both.
    "dual-audio": "bc250-dual-audio",
}
#: Upstream's recommended set in one package: stable kernel and headers, dual
#: audio, bc250-cec, bc250-fixes and all three Proton builds (about 4.5 GB).
CACHYOS_BC250_META_PACKAGE = "linux-cachyos-bc250-meta"
#: The RC and BORE kernels, installed beside the stable one (each with headers).
CACHYOS_BC250_VARIANT_ACTIONS = {"kernel-rc": "rc", "kernel-bore": "bore"}
CACHYOS_BC250_KERNEL_ACTIONS = {"kernel", "full", "meta", *MESA_ONLY_ACTIONS, *CACHYOS_BC250_VARIANT_ACTIONS}
CACHYOS_BC250_ACTIONS = (
    CACHYOS_BC250_KERNEL_ACTIONS
    | {"pahole"}
    | {f"proton-{key}" for key in CACHYOS_BC250_PROTON_PACKAGES}
    | {f"remove-proton-{key}" for key in CACHYOS_BC250_PROTON_PACKAGES}
    | {f"extra-{key}" for key in CACHYOS_BC250_EXTRA_PACKAGES}
    | {f"remove-extra-{key}" for key in CACHYOS_BC250_EXTRA_PACKAGES}
)
MASTA_BC250_SUPPORTED_IDS = frozenset({"arch", "cachyos", "cachy"})


def _resolved_repository_valid(anchor: str) -> bool:
    """Accept an existing upstream entry only when pacman resolves it exactly."""
    try:
        def query(*arguments: str) -> subprocess.CompletedProcess[str]:
            return subprocess.run(
                ("pacman-conf", *arguments),
                check=False,
                capture_output=True,
                text=True,
                timeout=2,
                env={**os.environ, "LANG": "C", "LC_ALL": "C"},
            )

        repositories = query("--repo-list")
        names = repositories.stdout.splitlines()
        if repositories.returncode != 0:
            return False
        if names.count(CACHYOS_BC250_PACMAN_REPOSITORY) != 1:
            return False
        if anchor != "core":
            anchor = next(name for name in names if _CACHYOS_ANCHOR_RE.fullmatch(f"[{name}]"))
        repository_index = names.index(CACHYOS_BC250_PACMAN_REPOSITORY)
        anchor_index = names.index(anchor)
        server = query("-r", CACHYOS_BC250_PACMAN_REPOSITORY, "Server")
        signature = query("-r", CACHYOS_BC250_PACMAN_REPOSITORY, "SigLevel")
    except (OSError, subprocess.SubprocessError, ValueError, StopIteration):
        return False
    expected_signature = {
        "PackageOptional", "PackageTrustAll", "DatabaseOptional", "DatabaseTrustAll",
    }
    return bool(
        repository_index < anchor_index
        and server.returncode == 0
        and server.stdout.strip()
        == "https://github.com/MastaG/linux-cachyos-bc250/releases/download/repo"
        and signature.returncode == 0
        and expected_signature.issubset(signature.stdout.splitlines())
    )


def masta_bc250_stack_supported(*, distro_id: str, family: str) -> bool:
    """Return whether upstream documents this exact pacman layout.

    Arch derivatives intentionally share the generic dependency backend, but
    they do not necessarily share Arch/CachyOS repository priority, package
    versions, signatures, or kernel ABI.  Keep this high-impact workflow
    narrower than the general package-family classifier.
    """

    normalized_id = str(distro_id or "").strip().lower()
    normalized_family = str(family or "").strip().lower()
    return (
        normalized_id in MASTA_BC250_SUPPORTED_IDS
        and normalized_family in {"arch", "cachyos"}
    )


#: The dashboard asks for this state twice per refresh (the inventory and the
#: GFX1013 row). Kept this long, the second ask is free.
_STACK_STATE_SECONDS = 3.0
_stack_state_cache: dict[tuple[str, str], tuple[float, dict]] = {}


def _installed_packages(packages: tuple[str, ...]) -> frozenset[str]:
    """Which of these packages pacman has installed, in one query.

    One ``pacman -Qq`` per package was 28 processes and about a second of the
    dashboard's first load. Asked together, pacman lists the installed ones and
    names the others on stderr.
    """
    try:
        result = subprocess.run(
            ("pacman", "-Qq", *packages),
            check=False,
            capture_output=True,
            text=True,
            timeout=4,
            env={**os.environ, "LANG": "C", "LC_ALL": "C"},
        )
    except (OSError, subprocess.SubprocessError):
        return frozenset()
    wanted = set(packages)
    return frozenset(line.strip() for line in result.stdout.splitlines() if line.strip() in wanted)


def masta_bc250_stack_state(*, distro_id: str, family: str) -> dict:
    """Return a read-only installation snapshot for the compatibility UI."""
    key = (str(distro_id), str(family))
    cached = _stack_state_cache.get(key)
    if cached is not None and time.monotonic() - cached[0] < _STACK_STATE_SECONDS:
        return dict(cached[1])
    state = _masta_bc250_stack_state(distro_id=distro_id, family=family)
    _stack_state_cache[key] = (time.monotonic(), state)
    return dict(state)


_CACHYOS_ANCHOR_RE = re.compile(
    r"^\s*\[(cachyos(?:-((?:extra|core)-)?(?:v[34]|znver[1-5])|-(?:extra|core))?|core)\]\s*$"
)


def _detect_cachyos_anchor(pacman_conf: Path = Path("/etc/pacman.conf")) -> str:
    try:
        for raw_line in pacman_conf.read_text(encoding="utf-8", errors="replace").splitlines():
            match = _CACHYOS_ANCHOR_RE.match(raw_line)
            if match:
                return match.group(1)
    except OSError:
        pass
    return "cachyos-v3"


def _masta_bc250_stack_state(*, distro_id: str, family: str) -> dict:

    supported = masta_bc250_stack_supported(
        distro_id=distro_id,
        family=family,
    )
    anchor = "core" if str(distro_id).strip().lower() == "arch" else _detect_cachyos_anchor()
    repository_configured = supported and _resolved_repository_valid(anchor)

    present = _installed_packages((
        *CACHYOS_BC250_KERNEL_VARIANTS.values(), "mesa", "vulkan-radeon", "mesa-git",
        *CACHYOS_BC250_PROTON_PACKAGES.values(), *CACHYOS_BC250_EXTRA_PACKAGES.values(),
        CACHYOS_BC250_META_PACKAGE, "bc250-cec",
    ))

    def installed(package: str) -> bool:
        return package in present

    installed_variants = [
        variant
        for variant, package in CACHYOS_BC250_KERNEL_VARIANTS.items()
        if installed(package)
    ]
    running_variant = running_bc250_kernel_variant(platform.release())
    mesa_packages = ("mesa", "vulkan-radeon")
    installed_mesa = all(installed(package) for package in mesa_packages)
    mesa_from_bc250_repository = False
    mesa_git = installed("mesa-git")
    if repository_configured and (installed_mesa or mesa_git):
        try:
            result = subprocess.run(
                ("pacman", "-Sl", CACHYOS_BC250_PACMAN_REPOSITORY),
                check=False,
                capture_output=True,
                text=True,
                timeout=2,
                env={**os.environ, "LANG": "C", "LC_ALL": "C"},
            )
            installed_rows = {
                fields[1]
                for line in result.stdout.splitlines()
                if len(fields := line.split()) >= 4
                and fields[0] == CACHYOS_BC250_PACMAN_REPOSITORY
                and fields[-1] == "[installed]"
            }
            mesa_from_bc250_repository = all(
                package in installed_rows for package in mesa_packages
            ) or (mesa_git and "mesa-git" in installed_rows)
        except (OSError, subprocess.SubprocessError):
            pass
    release = platform.release()
    boot_fallbacks = _fallback_kernels(release)
    return {
        "supported": supported,
        "repository_configured": repository_configured,
        "kernel_release": release,
        "kernel_is_bc250": bool(running_variant),
        "kernel_fallbacks": boot_fallbacks,
        "proton_installed": {
            key: installed(package)
            for key, package in CACHYOS_BC250_PROTON_PACKAGES.items()
        },
        "extras_installed": {
            key: installed(package)
            for key, package in CACHYOS_BC250_EXTRA_PACKAGES.items()
        },
        "variants_installed": {
            variant: variant in installed_variants for variant in CACHYOS_BC250_KERNEL_VARIANTS
        },
        "meta_installed": installed(CACHYOS_BC250_META_PACKAGE),
        # MastaG's own CEC daemon, which the bundle pulls in.
        "cec_package_installed": installed("bc250-cec"),
        "kernel_installed": bool(installed_variants),
        "kernel_active": running_variant in installed_variants,
        "kernel_variant": running_variant if running_variant in installed_variants
        else (installed_variants[0] if installed_variants else ""),
        "mesa_installed": mesa_from_bc250_repository,
        "mesa_git": mesa_git,
        "pahole_dependency": pahole_dependency_state() if supported else {},
    }


def _fallback_kernels(running_release: str) -> list[str]:
    """Other kernels still installed in /usr/lib/modules: the boot fallbacks."""
    try:
        names = sorted(
            entry.name
            for entry in Path("/usr/lib/modules").iterdir()
            if entry.is_dir() and entry.name != running_release
            and (entry / "vmlinuz").exists()
        )
    except OSError:
        return []
    return names


def running_bc250_kernel_variant(release: str) -> str:
    """``stable``, ``rc`` or ``bore`` for a MastaG kernel's ``uname -r``, else ``""``."""
    release = str(release or "").strip().lower()
    for variant, package in sorted(
        CACHYOS_BC250_KERNEL_VARIANTS.items(), key=lambda item: -len(item[1])
    ):
        if release.endswith("-" + package.removeprefix("linux-")):
            return variant
    return ""


def build_cachyos_bc250_kernel_command(action: str = "kernel") -> str:
    """Return one fixed Arch/CachyOS BC-250 kernel/Mesa workflow.

    ``kernel`` keeps the current kernel as a boot fallback, ``mesa``
    updates only the stable patched Mesa packages, and ``full`` performs both.
    The repository is external and unsigned by design, so its source and
    ``Optional TrustAll`` policy are repeated before any package transaction.
    """

    action = str(action or "kernel").strip().lower()
    if action not in CACHYOS_BC250_ACTIONS:
        raise ValueError("Unsupported CachyOS BC-250 action.")
    if action == "pahole":
        return build_pahole_prepare_command()
    if action.startswith("remove-proton-"):
        return _build_proton_removal_command(action.removeprefix("remove-proton-"))
    if action.startswith("remove-extra-"):
        return _build_proton_removal_command(
            action.removeprefix("remove-extra-"), CACHYOS_BC250_EXTRA_PACKAGES,
            "Remove BC-250 extra", "The package is removed; what it changed in other packages stays as it is.",
        )
    proton_package = CACHYOS_BC250_PROTON_PACKAGES.get(action.removeprefix("proton-")) if action.startswith("proton-") else None
    extra_package = CACHYOS_BC250_EXTRA_PACKAGES.get(action.removeprefix("extra-")) if action.startswith("extra-") else None
    single_package = proton_package or extra_package
    include = CACHYOS_BC250_INCLUDE
    repository = CACHYOS_BC250_PACMAN_REPOSITORY
    selected = []
    if single_package:
        selected.append(single_package)
    variant = CACHYOS_BC250_VARIANT_ACTIONS.get(action, "stable")
    kernel_package = CACHYOS_BC250_KERNEL_VARIANTS[variant]
    kernel_packages = (kernel_package, f"{kernel_package}-headers")
    installs_kernel = action in {"kernel", "full", "meta", *CACHYOS_BC250_VARIANT_ACTIONS}
    if action == "meta":
        selected.append(CACHYOS_BC250_META_PACKAGE)
    if installs_kernel:
        selected.extend(kernel_packages)
    if action in {"mesa", "full"}:
        selected.extend(CACHYOS_BC250_MESA_PACKAGES)
    if action == "mesa-git":
        selected.append("mesa-git")  # The upstream split packages provide RADV too.
    targets = " ".join(f"{repository}/{name}" for name in selected)
    if single_package:
        # Only the chosen package: neither the BC-250 kernel nor the patched
        # Mesa of this repository is touched as a side effect.
        scope_guard = (
            "bc250_scope_guard=(--ignore 'linux-cachyos-bc250*,linux-cachyos-rc-bc250*,"
            "linux-cachyos-bore-bc250*,mesa*,lib32-mesa*,vulkan-*,lib32-vulkan-*,"
            "opencl-mesa,lib32-opencl-mesa')"
        )
    elif action in {"kernel", "meta", *CACHYOS_BC250_VARIANT_ACTIONS}:
        # This repository also has higher-priority Mesa split packages.  Keep
        # the explicit kernel-only action honest while still performing the
        # full Arch system upgrade required by pacman.
        scope_guard = "bc250_scope_guard=(--ignore 'mesa*,lib32-mesa*,vulkan-*,lib32-vulkan-*,opencl-mesa,lib32-opencl-mesa')"
    elif action in MESA_ONLY_ACTIONS:
        # An already installed BC-250 kernel must not be upgraded as a side
        # effect of the Mesa-only transaction.
        scope_guard = "bc250_scope_guard=(--ignore 'linux-cachyos-bc250*,linux-cachyos-rc-bc250*,linux-cachyos-bore-bc250*')"
        # During a flavor switch, do not queue the outgoing packages for an
        # update in the same transaction that replaces them.
        outgoing = (
            "mesa,lib32-mesa,vulkan-radeon,lib32-vulkan-radeon,vulkan-intel,lib32-vulkan-intel,"
            "vulkan-nouveau,lib32-vulkan-nouveau,mesa-vulkan-layers,lib32-mesa-vulkan-layers,"
            "vulkan-mesa-layers,lib32-vulkan-mesa-layers,opencl-mesa,lib32-opencl-mesa,"
            "libva-mesa-driver,lib32-libva-mesa-driver,vulkan-swrast,lib32-vulkan-swrast"
            if action == "mesa-git" else "mesa-git,lib32-mesa-git"
        )
        scope_guard += f"\nbc250_scope_guard+=(--ignore '{outgoing}')"
    else:
        scope_guard = "bc250_scope_guard=()"
    # Explicit repository targets (without --needed) also repair a same-version
    # stock installation. Mesa's Vulkan driver is a separate split package.
    mesa_git_target = action == "mesa-git"
    radv_target = "mesa-git" if mesa_git_target else "vulkan-radeon"
    multilib_targets = "lib32-mesa-git" if mesa_git_target else "lib32-mesa lib32-vulkan-radeon"
    multilib_sources = " ".join(f"{repository}/{name}" for name in multilib_targets.split())
    mesa_flavor = "experimental Mesa Git" if mesa_git_target else "stable BC-250 patched Mesa and RADV"
    mesa_selection = (
        f'''echo "== Installing {mesa_flavor} =="
bc250_packages+=(libdisplay-info)
bc250_multilib=0
if pacman-conf --repo-list | grep -Fxq multilib || pacman -Qq lib32-glibc >/dev/null 2>&1; then
  bc250_packages+=({multilib_sources} lib32-libdisplay-info)
  bc250_multilib=1
else
  echo "[INFO] multilib is unavailable; only the 64-bit Mesa/RADV pair will be installed."
fi'''
        if action in MESA_ONLY_ACTIONS | {"full"} else ""
    )
    mesa_abi_check = (
        f'''echo "== Checking RADV and libdisplay-info compatibility =="
bc250_check_radv_abi {repository}/{radv_target} libdisplay-info usr/lib
if [ "$bc250_multilib" -eq 1 ]; then
  bc250_check_radv_abi {repository}/lib32-{radv_target} lib32-libdisplay-info usr/lib32
fi'''
        if action in MESA_ONLY_ACTIONS | {"full"} else ""
    )
    kernel_step = (
        f'''pacman -Q {" ".join(kernel_packages)}
printf '%s\\n' nct6687 | sudo tee /etc/modules-load.d/nct6687.conf >/dev/null
echo "BC250_REBOOT_REQUIRED=1"'''
        if installs_kernel
        else ""
    )
    if action == "meta":
        kernel_step += (
            "\necho \"[INFO] The bundle also installed dual audio, bc250-cec, bc250-fixes and the three "
            "BC-250 Proton builds. Restart Steam to see the Proton builds.\""
        )
    proton_step = (
        f'''pacman -Q {proton_package}
echo "[INFO] Restart Steam; pick this Proton in a game's Compatibility settings."'''
        if proton_package
        else f'''pacman -Q {extra_package}
systemctl --user restart pipewire pipewire-pulse wireplumber || echo "[WARN] Restart the session so the audio change applies."
echo "[INFO] Pick Dolby Digital 5.1 (AC3 Encoder) as the output; check it with /usr/share/bc250-dual-audio/check.sh"'''
        if extra_package == "bc250-dual-audio"
        else f'''pacman -Q {extra_package}
echo "[INFO] {extra_package} is installed; nothing else was changed."'''
        if extra_package
        else ""
    )
    mesa_step = (
        f'''pacman -Q {"mesa-git" if mesa_git_target else "mesa vulkan-radeon"}
echo "[INFO] Log out/restart games after Mesa changes; reboot is recommended when combined with the kernel."'''
        if action in MESA_ONLY_ACTIONS | {"full"}
        else ""
    )
    kernel_suffix = kernel_package.removeprefix("linux-")
    kernel_notice = (
        f'''echo "[INFO] Booted kernel now: $(uname -r)"
echo "[INFO] CachyOS Kernel Manager only lists kernels from CachyOS's own repositories, so the BC-250 kernel (from MastaG's repository) does not appear there."
echo "[INFO] After rebooting, verify with: uname -r  (it must end in -{kernel_suffix}). Your previous kernel stays as a boot fallback."'''
        if installs_kernel
        else ""
    )
    return f'''set -euo pipefail
export LANG=C LC_ALL=C
echo
echo "=========================================================================="
echo "  BC-250 kernel, Mesa and Proton - Arch/CachyOS"
echo "  {action} workflow - external upstream repository"
echo "=========================================================================="
echo 
test -r /etc/os-release || {{ echo "ERROR: /etc/os-release is unavailable."; exit 64; }}
. /etc/os-release
case "${{ID:-}}" in
  arch) bc250_anchor='core' ;;
  cachyos|cachy) bc250_anchor='cachyos-v3' ;;
  *) echo "ERROR: This optional workflow is supported only on plain Arch Linux or CachyOS."; exit 64 ;;
esac
command -v pacman >/dev/null 2>&1 || {{ echo "ERROR: pacman is required on Arch/CachyOS."; exit 69; }}
command -v pacman-conf >/dev/null 2>&1 || {{ echo "ERROR: pacman-conf is required to validate repositories."; exit 69; }}
command -v getent >/dev/null 2>&1 || {{ echo "ERROR: getent is required to validate DNS before changing pacman configuration."; exit 69; }}
getent ahosts github.com >/dev/null 2>&1 || {{ echo "ERROR: DNS cannot resolve github.com. Check the network and DNS configuration, then try again. No pacman configuration was changed."; exit 68; }}
echo "[WARN] External source: {CACHYOS_BC250_REPOSITORY}"
echo "[WARN] Its pacman repository uses Optional TrustAll (unsigned packages)."
echo "[INFO] The current kernel is not removed; keep its boot entry as a recovery fallback."
echo "[INFO] Credit: MastaG (linux-cachyos-bc250) builds and hosts these packages; this app only runs pacman."
echo "[WARN] Pacman performs a full system upgrade. Other installed packages, including Mesa, may update from this repository."
bc250_packages=({targets})
{scope_guard}
{mesa_selection}
bc250_stage="$(mktemp -d)"
bc250_repo_file="$bc250_stage/repository.conf"
bc250_pacman_conf=''
bc250_plan=''
trap 'rm -rf -- "$bc250_stage"; rm -f -- "$bc250_plan"' EXIT
bc250_pacman_conf="$bc250_stage/pacman.conf"
bc250_original_hash="$(sha256sum /etc/pacman.conf)"
# Remove only our own Include directives, including whitespace and comments.
awk -v managed='{include}' '
  {{ line=$0; sub(/#.*/, "", line); gsub(/[[:space:]]/, "", line) }}
  line != "Include=" managed {{ print }}
' /etc/pacman.conf > "$bc250_pacman_conf"
bc250_repo_order="$(pacman-conf --config "$bc250_pacman_conf" --repo-list)" || {{
  echo "ERROR: Could not resolve pacman repositories. Check pacman.conf and its Include files."; exit 65
}}
if [ "$bc250_anchor" = cachyos-v3 ]; then
  bc250_anchor="$(printf '%s\\n' "$bc250_repo_order" | awk '
    /^(cachyos(-((extra|core)-)?(v[34]|znver[1-5])|-(extra|core))?|core)$/ {{ print; exit }}
  ')"
fi
if [ -z "$bc250_anchor" ] || ! grep -Fxq "$bc250_anchor" <<< "$bc250_repo_order"; then
  echo "ERROR: No supported CachyOS or core repository was found. Check pacman.conf and its Include files."; exit 65
fi
bc250_manage_repo=1
bc250_count="$(grep -Fxc '{repository}' <<< "$bc250_repo_order" || true)"
if [ "$bc250_count" -gt 1 ]; then
  echo "ERROR: Multiple unmanaged [{repository}] entries. Review pacman.conf and its Include files before retrying."; exit 65
fi
if [ "$bc250_count" = 1 ]; then
  bc250_expected_server='https://github.com/MastaG/linux-cachyos-bc250/releases/download/repo'
  bc250_server="$(pacman-conf --config "$bc250_pacman_conf" -r '{repository}' Server)"
  bc250_siglevel="$(pacman-conf --config "$bc250_pacman_conf" -r '{repository}' SigLevel)"

  bc250_priority_ok="$(printf '%s\\n' "$bc250_repo_order" | awk -v repo='{repository}' -v anchor="$bc250_anchor" '
    $0 == repo && !repo_position {{ repo_position=NR }}
    $0 == anchor && !anchor_position {{ anchor_position=NR }}
    END {{ print(repo_position && anchor_position && repo_position < anchor_position ? 1 : 0) }}
  ')"
  if [ "$bc250_server" = "$bc250_expected_server" ] \
    && printf '%s\\n' "$bc250_siglevel" | grep -Fxq PackageOptional \
    && printf '%s\\n' "$bc250_siglevel" | grep -Fxq PackageTrustAll \
    && printf '%s\\n' "$bc250_siglevel" | grep -Fxq DatabaseOptional \
    && printf '%s\\n' "$bc250_siglevel" | grep -Fxq DatabaseTrustAll \
    && [ "$bc250_priority_ok" = 1 ]; then
    bc250_manage_repo=0
    if ! cmp -s /etc/pacman.conf "$bc250_pacman_conf"; then
      bc250_manage_repo=2
    fi
    echo "[INFO] Reusing the existing verified MastaG BC-250 repository configuration."
  else
    echo "ERROR: The existing BC-250 repository has an unexpected server, signature policy, or priority. Review pacman.conf before continuing."; exit 65
  fi
fi
if [ "$bc250_manage_repo" = 1 ]; then
# For an anchor in an Include file, place our entry before the first
# Include and verify the resulting order before installing it.
bc250_indirect=0
if ! grep -Eq "^[[:space:]]*\\[$bc250_anchor\\][[:space:]]*(#.*)?$" "$bc250_pacman_conf"; then
  bc250_indirect=1
fi
if ! awk -v indirect="$bc250_indirect" -v anchor="$bc250_anchor" -v include_line='Include = {include}' '
  {{
    normalized=$0
    sub(/^[[:space:]]*/, "", normalized)
    sub(/#.*/, "", normalized)
    sub(/[[:space:]]*$/, "", normalized)
    if (!inserted && (normalized == "[" anchor "]" ||
        (indirect && normalized ~ /^Include[[:space:]]*=/))) {{ print include_line; inserted=1 }}
    print
  }}
  END {{ if (!inserted) exit 42 }}
' "$bc250_pacman_conf" > "$bc250_repo_file.inserted"; then
  echo "ERROR: Could not place the BC-250 repository before [$bc250_anchor]."; exit 65
fi
mv "$bc250_repo_file.inserted" "$bc250_pacman_conf"
# Resolve the candidate against a temporary copy of the managed repository.
printf '%s\\n' '[{repository}]' 'SigLevel = Optional TrustAll' 'Server = https://github.com/MastaG/linux-cachyos-bc250/releases/download/repo' > "$bc250_repo_file"
awk -v path="$bc250_repo_file" '$0 == "Include = {include}" {{ print "Include = " path; next }} {{ print }}' "$bc250_pacman_conf" > "$bc250_repo_file.check"
bc250_candidate="$(pacman-conf --config "$bc250_repo_file.check" --repo-list)"
if ! printf '%s\\n' "$bc250_candidate" | awk -v anchor="$bc250_anchor" '
  $0 == "{repository}" {{ count++ }}
  $0 == anchor && !seen {{ seen=1; ordered=(count==1) }}
  END {{ exit !(ordered && count==1) }}
'; then
  echo "ERROR: Could not verify the BC-250 repository order. No changes made."; exit 65
fi
fi
if [ "$bc250_manage_repo" != 0 ]; then
sudo install -d -m 0755 /var/backups
bc250_backup="$(sudo mktemp -d /var/backups/bc250-pacman.XXXXXX)"
sudo cp -a /etc/pacman.conf "$bc250_backup/pacman.conf"
if sudo test -e '{include}'; then sudo cp -a '{include}' "$bc250_backup/bc250-repository.conf"; fi
echo "[INFO] Original pacman configuration preserved in $bc250_backup"
if [ "$bc250_manage_repo" = 1 ]; then
sudo install -D -m 0644 "$bc250_repo_file" "{include}"
fi
[ "$(sha256sum /etc/pacman.conf)" = "$bc250_original_hash" ] || {{ echo "ERROR: pacman.conf changed during setup."; exit 65; }}
sudo install -m 0644 "$bc250_pacman_conf" /etc/pacman.conf
fi
echo "== Installing selected BC-250 packages in one system-upgrade transaction =="
bc250_plan="$(mktemp)"
if sudo pacman -Syu --print --noconfirm --print-format '%n' "${{bc250_scope_guard[@]}}" "${{bc250_packages[@]}}" 2>&1 | tee "$bc250_plan"; then
  for bc250_target in "${{bc250_packages[@]}}"; do
    grep -Fxq "${{bc250_target#*/}}" "$bc250_plan" || {{ echo "ERROR: A requested package was omitted from the installation plan. Resolve its dependencies before retrying."; exit 74; }}
  done
else
  bc250_status=$?
  case "$bc250_status" in 130|143) exit "$bc250_status" ;; esac
  echo "[INFO] No packages from this transaction were installed."
  bc250_dependency="$(grep -m 1 -E '^:: ((installing|removing) .* breaks dependency |unable to satisfy dependency )|^warning: cannot resolve .*a dependency of ' "$bc250_plan" || true)"
  if [ -n "$bc250_dependency" ]; then
    bc250_dependency="${{bc250_dependency#:: }}"
    printf 'ERROR: %s\\n' "${{bc250_dependency#warning: }}"
    if printf '%s\\n' "$bc250_dependency" | grep -Eq "(dependency |cannot resolve )['\\\"]pahole([<>=]|['\\\"])"; then
      echo "ERROR: Use Prepare dependencies in the BC-250 graphics stack row, then retry."
    else
      echo "ERROR: Check your distribution's repositories for compatible versions of the packages named above, then retry the BC-250 workflow."
    fi
  fi
  exit "$bc250_status"
fi
{_RADV_ABI_CHECK if mesa_abi_check else ""}
{mesa_abi_check}
# R-f193b192: a downloaded package failed its checksum, pacman asked whether to
# delete it, the answer was no, and every retry reused the same damaged copy.
# The damaged copies are deleted here, the package lists refreshed, and the
# transaction tried once more, without asking anything.
bc250_cache_dirs="$(pacman-conf CacheDir 2>/dev/null || echo /var/cache/pacman/pkg/)"
bc250_attempt=1
echo "[INFO] Review the package list and answer pacman's installation question in this terminal."
while :; do
  bc250_out="$(mktemp)"
  set +e
  if command -v script >/dev/null 2>&1 && tty -s; then
    bc250_pacman_cmd="$(printf '%q ' sudo pacman -Su "${{bc250_scope_guard[@]}}" "${{bc250_packages[@]}}")"
    script -qefc "$bc250_pacman_cmd" "$bc250_out"
    bc250_status=$?
    tr -d '\r' < "$bc250_out" > "$bc250_out.clean" && mv "$bc250_out.clean" "$bc250_out"
  else
    sudo pacman -Su "${{bc250_scope_guard[@]}}" "${{bc250_packages[@]}}" 2>&1 | tee "$bc250_out"
    bc250_status=${{PIPESTATUS[0]}}
  fi
  set -e
  if [ "$bc250_status" -eq 0 ]; then rm -f -- "$bc250_out"; break; fi
  case "$bc250_status" in 130|143) rm -f -- "$bc250_out"; exit "$bc250_status" ;; esac
  if ! grep -q 'corrupted package (checksum)' "$bc250_out"; then
    if [ "$bc250_status" -eq 1 ] && grep -q '^Total Installed Size:' "$bc250_out" &&
       ! grep -qiE '(^error:|^fatal:|Proceed with installation|Operation aborted)' "$bc250_out"; then
      echo "ERROR: pacman stopped after listing the packages without confirming the transaction."
      echo "ERROR: Retry in an interactive terminal and wait for pacman's confirmation question. Keep the terminal open until pacman finishes."
    fi
    rm -f -- "$bc250_out"
    exit "$bc250_status"
  fi
  if [ "$bc250_attempt" -ge 2 ]; then
    rm -f -- "$bc250_out"
    echo "ERROR: The BC-250 repository is serving a damaged package right now: it failed its checksum again after a fresh download. Nothing was installed and the previous kernel still boots. Try again later."
    exit 75
  fi
  echo "[INFO] A downloaded package was damaged (its checksum did not match). Deleting the damaged copies and downloading them again..."
  grep -o '/[^ ]*\\.pkg\\.tar\\.zst' "$bc250_out" | sort -u | while read -r bc250_file; do
    sudo rm -f -- "$bc250_file" "$bc250_file.sig"
  done
  # The other BC-250 package of the same download may be damaged too.
  for bc250_target in "${{bc250_packages[@]}}"; do
    for bc250_dir in $bc250_cache_dirs; do
      sudo find "$bc250_dir" -maxdepth 1 -name "${{bc250_target#*/}}-[0-9]*.pkg.tar.zst*" -delete 2>/dev/null || true
    done
  done
  rm -f -- "$bc250_out"
  sudo pacman -Syy
{mesa_abi_check}
  bc250_attempt=2
done
for bc250_target in "${{bc250_packages[@]}}"; do
  bc250_name="${{bc250_target#*/}}"
  [[ "$bc250_target" == "{repository}/"* ]] || continue
  pacman -Sl '{repository}' | awk -v package="$bc250_name" '
    $1 == "{repository}" && $2 == package && $NF == "[installed]" {{ found=1 }}
    END {{ exit(found ? 0 : 1) }}
  ' || {{ echo "ERROR: $bc250_name was not verified as the installed {repository} build."
  # R-b47961ba: pacman offered to skip it over an unresolved dependency and
  # the answer was yes. Say so, and what to do; the previous kernel still boots.
  echo "ERROR: pacman may have skipped it because one of its dependencies could not be resolved. Answer N (the default) to a skip question, update the system, then run this again. The previous kernel still boots."
  exit 74; }}
done
{kernel_step}
{mesa_step}
{proton_step}
{kernel_notice}
echo "OK: Arch/CachyOS BC-250 {action} workflow completed. Review package output before rebooting."'''


def _build_proton_removal_command(
    key: str,
    packages: dict[str, str] | None = None,
    title: str = "Remove BC-250 Proton",
    done: str = "Restart Steam; games that used it will ask for another Proton.",
) -> str:
    """Remove one BC-250 package; the repository stays configured."""
    package = (CACHYOS_BC250_PROTON_PACKAGES if packages is None else packages).get(key)
    if package is None:
        raise ValueError("Unsupported CachyOS BC-250 action.")
    return f'''set -euo pipefail
export LANG=C LC_ALL=C
echo
echo "=========================================================================="
echo "  {title} - Arch/CachyOS"
echo "=========================================================================="
test -r /etc/os-release || {{ echo "ERROR: /etc/os-release is unavailable."; exit 64; }}
. /etc/os-release
case "${{ID:-}}" in
  arch|cachyos|cachy) ;;
  *) echo "ERROR: This optional workflow is supported only on plain Arch Linux or CachyOS."; exit 64 ;;
esac
command -v pacman >/dev/null 2>&1 || {{ echo "ERROR: pacman is required on Arch/CachyOS."; exit 69; }}
if ! pacman -Qq {package} >/dev/null 2>&1; then
  echo "[INFO] {package} is not installed; nothing to remove."
  exit 0
fi
sudo pacman -Rns {package}
! pacman -Qq {package} >/dev/null 2>&1 || {{ echo "ERROR: {package} is still installed."; exit 74; }}
echo "OK: {package} removed. {done}"'''
