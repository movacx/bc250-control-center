#!/usr/bin/env bash
# ==============================================================================
# BC-250 (Cyan Skillfish) — 512MB Dynamic VRAM amdgpu.ko Builder & RPM Packager
#
# Builds ONLY the patched amdgpu.ko out-of-tree against the running kernel
# headers (/lib/modules/$(uname -r)/build) and optionally packages a clean,
# rollbackable RPM for Bazzite / Fedora Atomic (rpm-ostree).
#
# This script NEVER modifies the running OS, NEVER installs packages, and
# NEVER reboots automatically.
# ==============================================================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PATCH_FILE="${SCRIPT_DIR}/0001-drm-amdgpu-cyan-skillfish-fix-512mb-dynamic-uma-scanout.patch"
KVER="${KVER:-$(uname -r)}"
KBUILD_DIR="/lib/modules/${KVER}/build"
WORK_DIR="${WORK_DIR:-${SCRIPT_DIR}/build-${KVER}}"
OUT_DIR="${OUT_DIR:-${SCRIPT_DIR}/out}"

REPO_URL=""
GIT_TAG=""
ACTION="build-only"

usage() {
  cat <<EOF
Usage: $0 [OPTIONS]

Actions (pick one):
  --build-only       Fetch matching amdgpu sources, apply patch, compile amdgpu.ko (default)
  --package-rpm      Build amdgpu.ko (if needed) and create a kmod-amdgpu-bc250-512mb RPM
  --check            Run a 100% passive health check (loaded module, param, VRAM/GTT, logs)
  --upgrade-help     Show safe Bazzite / rpm-ostree kernel upgrade procedure
  --rollback-help    Show safe install, opt-out parameter, and rollback commands
  --clean            Remove temporary build directory (${WORK_DIR})

Options:
  --kver <version>   Target kernel version (default: \$(uname -r) = ${KVER})
  --repo <url>       Override kernel git repository URL
  --tag <ref>        Override git tag/branch to fetch
  -h, --help         Show this help message
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --build-only)    ACTION="build-only"; shift ;;
    --package-rpm)   ACTION="package-rpm"; shift ;;
    --check)         ACTION="check"; shift ;;
    --upgrade-help)  ACTION="upgrade-help"; shift ;;
    --clean)         ACTION="clean"; shift ;;
    --rollback-help) ACTION="rollback-help"; shift ;;
    --kver)          KVER="$2"; KBUILD_DIR="/lib/modules/${KVER}/build"; WORK_DIR="${SCRIPT_DIR}/build-${KVER}"; shift 2 ;;
    --repo)          REPO_URL="$2"; shift 2 ;;
    --tag)           GIT_TAG="$2"; shift 2 ;;
    -h|--help)       usage; exit 0 ;;
    *)               echo "Unknown option: $1" >&2; usage; exit 1 ;;
  esac
done

show_rollback_help() {
  cat <<EOF
=== Safe Installation on Bazzite / Fedora Atomic (rpm-ostree) ===

1. Layer the built RPM in a NEW ostree deployment (keeps current OS as GRUB entry #2):
     sudo rpm-ostree install ${OUT_DIR}/kmod-amdgpu-bc250-512mb-*.rpm
     sudo rpm-ostree initramfs --enable

2. (Optional) Switch BC-250 to 512 MB dynamic UMA:
     sudo bc250memcfg UMA_SIZE 512   # or set UMA Frame Buffer Size = 512M in BIOS
     # Verify ttm.pages_limit allows ~12 GiB GTT (e.g. ttm.pages_limit=3145728)

3. Reboot and verify the patched module is loaded:
     modinfo -n amdgpu
     # Expected: /lib/modules/${KVER}/updates/amdgpu.ko

4. Monitor VRAM headroom while gaming in Gamescope:
     sudo cat /sys/kernel/debug/dri/1/amdgpu_vram_mm | tail -n 10
     journalctl -b -k | grep -iE "pin framebuffer|ENOMEM|amdgpu"

=== Emergency Opt-Out (no rebuild needed) ===

- Append to kernel cmdline in GRUB (press 'e' on boot entry):
     amdgpu.cyan_skillfish_dynamic_uma=0

=== Instant Rollback (10 seconds) ===

- At boot: pick entry #2 in GRUB (your untouched stock Bazzite deployment).
- Or from terminal:
     sudo rpm-ostree uninstall kmod-amdgpu-bc250-512mb
     sudo rpm-ostree initramfs --disable
     sudo systemctl reboot
EOF
}

show_upgrade_help() {
  cat <<EOF
=== Safe Kernel Upgrade Workflow on Bazzite / Fedora Atomic (rpm-ostree) ===

Because kmod-amdgpu-bc250-512mb requires the exact kernel version it was built
against (Requires: kernel-core = ${KVER%.x86_64}), rpm-ostree will safely prevent
upgrading to a newer kernel while the old kmod is still layered.

When Bazzite releases a new kernel:
  1. Temporarily remove the old kmod (safe; your UMA_SIZE=512 still boots Desktop/CLI):
       sudo rpm-ostree uninstall kmod-amdgpu-bc250-512mb
       sudo rpm-ostree initramfs --disable
  2. Upgrade Bazzite normally and reboot into the new kernel:
       ujust update   # or: sudo rpm-ostree upgrade
       sudo systemctl reboot
  3. Rebuild & reinstall the kmod for the new running kernel (~3 min):
       ./build-and-test-bc250.sh --package-rpm
       sudo rpm-ostree install ./out/kmod-amdgpu-bc250-512mb-*.rpm
       sudo rpm-ostree initramfs --enable
       sudo systemctl reboot

(On Arch / CachyOS / Fedora Workstation / Ubuntu, use ./dkms/install-dkms.sh
instead so DKMS rebuilds the module automatically on every kernel update!)
EOF
}

run_passive_check() {
  echo "=== BC-250 512MB Dynamic UMA — Passive Health Check ==="
  echo "Kernel        : $(uname -r)"
  echo "amdgpu module : $(modinfo -n amdgpu 2>/dev/null || echo 'unknown')"
  if [[ -r /sys/module/amdgpu/parameters/cyan_skillfish_dynamic_uma ]]; then
    echo "Patch param   : amdgpu.cyan_skillfish_dynamic_uma=$(cat /sys/module/amdgpu/parameters/cyan_skillfish_dynamic_uma)"
  else
    echo "Patch param   : not exposed (v1 patch or unpatched stock amdgpu)"
  fi

  local card_dev=""
  for d in /sys/class/drm/card*/device; do
    if [[ -r "${d}/mem_info_vram_total" ]]; then
      card_dev="${d}"
      break
    fi
  done

  if [[ -n "${card_dev}" ]]; then
    local vram_used vram_tot gtt_used gtt_tot
    vram_used=$(( $(cat "${card_dev}/mem_info_vram_used") / 1048576 ))
    vram_tot=$(( $(cat "${card_dev}/mem_info_vram_total") / 1048576 ))
    gtt_used=$(( $(cat "${card_dev}/mem_info_gtt_used") / 1048576 ))
    gtt_tot=$(( $(cat "${card_dev}/mem_info_gtt_total") / 1048576 ))
    echo "Static VRAM   : ${vram_used} / ${vram_tot} MiB"
    echo "Dynamic GTT   : ${gtt_used} / ${gtt_tot} MiB"
  fi

  echo ""
  echo "=== Memory (free -h) ==="
  free -h
  echo ""
  echo "=== Kernel -ENOMEM / framebuffer pin errors (current boot) ==="
  if journalctl -b -k 2>/dev/null | grep -iE "pin framebuffer|ENOMEM"; then
    echo "(Errors found above)"
  else
    echo "None (clean!)"
  fi
}

if [[ "$ACTION" == "rollback-help" ]]; then
  show_rollback_help
  exit 0
fi

if [[ "$ACTION" == "upgrade-help" ]]; then
  show_upgrade_help
  exit 0
fi

if [[ "$ACTION" == "check" ]]; then
  run_passive_check
  exit 0
fi

if [[ "$ACTION" == "clean" ]]; then
  echo "Removing ${WORK_DIR}..."
  rm -rf "${WORK_DIR}"
  exit 0
fi

# Auto-detect kernel source repository and tag
detect_source() {
  local base_ver
  base_ver="$(echo "${KVER}" | sed -E 's/^([0-9]+\.[0-9]+\.[0-9]+).*/\1/')"

  if [[ -z "${REPO_URL}" ]]; then
    if [[ "${KVER}" == *"-ogc"* ]]; then
      REPO_URL="https://github.com/OpenGamingCollective/linux.git"
    else
      REPO_URL="https://git.kernel.org/pub/scm/linux/kernel/git/stable/linux.git"
    fi
  fi

  if [[ -z "${GIT_TAG}" ]]; then
    if [[ "${KVER}" =~ -ogc([0-9]+) ]]; then
      GIT_TAG="v${base_ver}-ogc${BASH_REMATCH[1]}"
    else
      # Mainline stable releases use vX.Y, not vX.Y.0.
      if [[ "${REPO_URL}" == "https://git.kernel.org/pub/scm/linux/kernel/git/stable/linux.git" && "${base_ver}" == *.0 ]]; then
        base_ver="${base_ver%.0}"
      fi
      GIT_TAG="v${base_ver}"
    fi
  fi
}

check_prereqs() {
  [[ -f "${PATCH_FILE}" ]] || { echo "ERROR: Patch file not found: ${PATCH_FILE}" >&2; exit 1; }
  [[ -d "${KBUILD_DIR}" ]] || {
    echo "ERROR: Kernel build headers not found at ${KBUILD_DIR}." >&2
    echo "Install kernel-devel matching ${KVER} first." >&2
    exit 1
  }
  for cmd in git make modinfo; do
    command -v "${cmd}" >/dev/null 2>&1 || { echo "ERROR: Missing required tool: ${cmd}" >&2; exit 1; }
  done
  command -v gcc >/dev/null 2>&1 || command -v clang >/dev/null 2>&1 || {
    echo "ERROR: Missing required compiler: gcc or clang" >&2
    exit 1
  }
}

build_module() {
  source_override="$REPO_URL$GIT_TAG"
  detect_source
  check_prereqs

  local src_dir="${WORK_DIR}/linux"
  mkdir -p "${WORK_DIR}" "${OUT_DIR}"

  echo "==> Target kernel : ${KVER}"
  echo "==> Work dir      : ${WORK_DIR}"

  ubuntu_make_args=()
  source "${SCRIPT_DIR}/dkms/ubuntu-source.sh"
  if [[ -z "$source_override" ]] && use_ubuntu_source; then
    src_dir+=".ubuntu"
    ubuntu_uma_source "$src_dir" "$PATCH_FILE"
    echo "==> Applied UMA to Ubuntu sources."
  else
    echo "==> Source repo   : ${REPO_URL}"
    echo "==> Source tag    : ${GIT_TAG}"
    if [[ ! -d "${src_dir}/.git" ]]; then
      echo "==> Fetching drivers/gpu/drm/amd (sparse shallow clone)..."
      git clone --depth 1 --filter=blob:none --sparse --branch "${GIT_TAG}" "${REPO_URL}" "${src_dir}"
      git -C "${src_dir}" sparse-checkout set drivers/gpu/drm/amd
    else
      echo "==> Reusing existing source tree in ${src_dir} (resetting cleanly)..."
      git -C "${src_dir}" reset --hard -q
      git -C "${src_dir}" clean -fdx -q
    fi

    echo "==> Applying BC-250 512MB dynamic UMA patch (zero fuzz via git apply)..."
    local patch_to_apply="${PATCH_FILE}"
    if ! git -C "${src_dir}" apply --check "${patch_to_apply}" 2>/dev/null; then
      sed 's/Failed to pin framebuffer: %pe\\n", ERR_PTR(r)/Failed to pin framebuffer with error %d\\n", r/' "${PATCH_FILE}" > "${WORK_DIR}/uma-compat.patch"
      if git -C "${src_dir}" apply --check "${WORK_DIR}/uma-compat.patch" 2>/dev/null; then
        patch_to_apply="${WORK_DIR}/uma-compat.patch"
      fi
    fi
    if ! git -C "${src_dir}" apply --check "${patch_to_apply}"; then
      echo "ERROR: The dynamic UMA patch is incompatible with ${GIT_TAG}. No module was built; matching distribution kernel sources and a compatible patch are required." >&2
      exit 1
    fi
    git -C "${src_dir}" apply "${patch_to_apply}"
  fi

  # Ensure out-of-tree Kbuild finds amdgpu_trace.h via -I$(FULL_AMD_PATH)/amdgpu
  # (in-tree uses ../../drivers/gpu/drm/amd/amdgpu relative to include/trace/)
  local amdgpu_dir="${src_dir}/drivers/gpu/drm/amd/amdgpu"
  sed -i 's|^#define TRACE_INCLUDE_PATH ../../drivers/gpu/drm/amd/amdgpu$|#define TRACE_INCLUDE_PATH .|' \
    "${amdgpu_dir}/amdgpu_trace.h"

  local llvm_args=()
  if grep -qs '^CONFIG_CC_IS_CLANG=y' "${KBUILD_DIR}/.config" 2>/dev/null; then
    llvm_args=(LLVM=1)
  fi

  echo "==> Compiling amdgpu.ko with $(nproc) threads..."
  make -C "${KBUILD_DIR}" \
    M="${amdgpu_dir}" \
    CONFIG_DRM_AMDGPU=m "${llvm_args[@]}" "${ubuntu_make_args[@]}" \
    -j"$(nproc)" \
    modules

  local built_ko="${amdgpu_dir}/amdgpu.ko"
  [[ -f "${built_ko}" ]] || { echo "ERROR: amdgpu.ko was not produced!" >&2; exit 1; }

  local built_vermagic
  built_vermagic="$(modinfo -F vermagic "${built_ko}")"
  echo "==> Built module  : ${built_ko} ($(du -h "${built_ko}" | cut -f1) unstripped)"
  echo "==> vermagic      : ${built_vermagic}"

  if [[ "${built_vermagic}" != "${KVER} "* ]]; then
    echo "ERROR: vermagic mismatch! Expected prefix '${KVER} ', got '${built_vermagic}'." >&2
    exit 1
  fi

  cp -f "${built_ko}" "${OUT_DIR}/amdgpu-${KVER}.ko"
  if command -v strip >/dev/null 2>&1; then
    strip --strip-debug "${OUT_DIR}/amdgpu-${KVER}.ko"
    echo "==> Stripped size : $(du -h "${OUT_DIR}/amdgpu-${KVER}.ko" | cut -f1) (initramfs-safe)"
  fi
  echo "==> Saved verified module to: ${OUT_DIR}/amdgpu-${KVER}.ko"
}

package_rpm() {
  local built_ko="${OUT_DIR}/amdgpu-${KVER}.ko"
  # Rebuild when the patch changed since the saved module was compiled
  if [[ ! -f "${built_ko}" || "${PATCH_FILE}" -nt "${built_ko}" ]]; then
    build_module
  fi

  local rpm_ver
  rpm_ver="$(echo "${KVER}" | tr '-' '_')"
  local rpm_work="${WORK_DIR}/rpmbuild"
  mkdir -p "${rpm_work}"/{BUILD,RPMS,SOURCES,SPECS,SRPMS}
  rm -f "${rpm_work}"/RPMS/x86_64/kmod-amdgpu-bc250-512mb-*.rpm

  cp -f "${built_ko}" "${rpm_work}/SOURCES/amdgpu.ko"
  cat > "${rpm_work}/SOURCES/bc250-amdgpu.conf" <<'EOF'
override amdgpu * updates
EOF

  cat > "${rpm_work}/SPECS/kmod-amdgpu-bc250-512mb.spec" <<EOF
%global debug_package %{nil}
%global __brp_strip %{nil}
%global __brp_strip_comment_note %{nil}
%global __brp_strip_static_archive %{nil}
%global __brp_check_rpaths %{nil}

Name:           kmod-amdgpu-bc250-512mb
Version:        ${rpm_ver}
Release:        4.bc250
Summary:        Patched amdgpu kernel module for AMD BC-250 512MB dynamic UMA scanout
License:        MIT AND GPL-2.0-only
ExclusiveArch:  x86_64
Source0:        amdgpu.ko
Source1:        bc250-amdgpu.conf
Requires:       kernel-core = ${KVER%.x86_64}

%description
Out-of-tree patched amdgpu.ko for AMD Cyan Skillfish (BC-250)
fixing Gamescope -ENOMEM framebuffer pinning failures in 512MB dynamic
UMA mode while preserving 128 MiB static VRAM scanout headroom.

%install
mkdir -p %{buildroot}/usr/lib/modules/${KVER}/updates
mkdir -p %{buildroot}/etc/depmod.d
install -m 0644 %{SOURCE0} %{buildroot}/usr/lib/modules/${KVER}/updates/amdgpu.ko
install -m 0644 %{SOURCE1} %{buildroot}/etc/depmod.d/bc250-amdgpu.conf

%post
/usr/sbin/depmod -a ${KVER} >/dev/null 2>&1 || true

%postun
/usr/sbin/depmod -a ${KVER} >/dev/null 2>&1 || true

%files
/usr/lib/modules/${KVER}/updates/amdgpu.ko
/etc/depmod.d/bc250-amdgpu.conf
EOF

  if command -v rpmbuild >/dev/null 2>&1; then
    echo "==> Building RPM locally with rpmbuild..."
    rpmbuild --define "_topdir ${rpm_work}" -bb "${rpm_work}/SPECS/kmod-amdgpu-bc250-512mb.spec"
  elif command -v podman >/dev/null 2>&1; then
    echo "==> rpmbuild not installed on host; packaging RPM inside temporary Fedora container via podman..."
    podman run --rm \
      -v "${rpm_work}:/rpmbuild:Z" \
      registry.fedoraproject.org/fedora:latest \
      bash -c 'dnf -y install rpm-build >/dev/null && rpmbuild --define "_topdir /rpmbuild" -bb /rpmbuild/SPECS/kmod-amdgpu-bc250-512mb.spec'
  else
    echo "ERROR: Neither rpmbuild nor podman is available to package the RPM." >&2
    exit 1
  fi

  local rpm_file
  rpm_file="$(find "${rpm_work}/RPMS" -name 'kmod-amdgpu-bc250-512mb-*.rpm' | head -n 1)"
  [[ -n "${rpm_file}" ]] || { echo "ERROR: RPM build produced no output file!" >&2; exit 1; }
  cp -f "${rpm_file}" "${OUT_DIR}/"
  echo "==> Built RPM: ${OUT_DIR}/$(basename "${rpm_file}")"
  echo ""
  show_rollback_help
}

case "${ACTION}" in
  build-only)  build_module ;;
  package-rpm) package_rpm ;;
esac
