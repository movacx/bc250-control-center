#!/usr/bin/env bash
# ==============================================================================
# DKMS build hook for amdgpu-bc250-512mb
# Invoked automatically by DKMS on every kernel install/upgrade.
# Fetches matching upstream drivers/gpu/drm/amd sources, applies the
# Cyan Skillfish 512MB dynamic UMA patch, compiles amdgpu.ko, and strips debug
# symbols so initramfs stays compact.
# ==============================================================================
set -euo pipefail

KVER="${1:-$(uname -r)}"
KBUILD_DIR="/lib/modules/${KVER}/build"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PATCH_FILE="${HERE}/0001-drm-amdgpu-cyan-skillfish-fix-512mb-dynamic-uma-scanout.patch"
BUILD_DIR="${HERE}/build/${KVER}"
OUT_DIR="${HERE}/out"

[[ -f "${PATCH_FILE}" ]] || { echo "ERROR: Patch missing: ${PATCH_FILE}" >&2; exit 1; }
[[ -d "${KBUILD_DIR}" ]] || { echo "ERROR: Kernel headers missing: ${KBUILD_DIR}" >&2; exit 1; }

BASE_VER="$(echo "${KVER}" | sed -E 's/^([0-9]+\.[0-9]+\.[0-9]+).*/\1/')"
REPO_URL="${BC250_KERNEL_REPO:-}"
GIT_TAG="${BC250_KERNEL_TAG:-}"

if [[ -z "${REPO_URL}" ]]; then
  if [[ "${KVER}" == *"-ogc"* ]]; then
    REPO_URL="https://github.com/OpenGamingCollective/linux.git"
  else
    REPO_URL="https://git.kernel.org/pub/scm/linux/kernel/git/stable/linux.git"
  fi
fi

if [[ -z "${GIT_TAG}" ]]; then
  if [[ "${KVER}" =~ -ogc([0-9]+) ]]; then
    GIT_TAG="v${BASE_VER}-ogc${BASH_REMATCH[1]}"
  else
    if [[ "${REPO_URL}" == "https://git.kernel.org/pub/scm/linux/kernel/git/stable/linux.git" && "${BASE_VER}" == *.0 ]]; then
      GIT_TAG="v${BASE_VER%.0}"
    else
      GIT_TAG="v${BASE_VER}"
    fi
  fi
fi

mkdir -p "${BUILD_DIR}" "${OUT_DIR}"

# Reuse a verified module already compiled in Step 1 (Build UMA module) for this exact kernel.
if [[ -n "${BC250_PREBUILT_AMDGPU_KO:-}" && -f "${BC250_PREBUILT_AMDGPU_KO}" ]] && command -v modinfo >/dev/null 2>&1; then
  PREBUILT_VERMAGIC="$(modinfo -F vermagic "${BC250_PREBUILT_AMDGPU_KO}" 2>/dev/null || true)"
  if [[ "${PREBUILT_VERMAGIC}" == "${KVER} "* ]] && modinfo -p "${BC250_PREBUILT_AMDGPU_KO}" 2>/dev/null | grep -q '^cyan_skillfish_dynamic_uma:'; then
    echo "==> Using pre-built verified UMA module for ${KVER}: ${BC250_PREBUILT_AMDGPU_KO}"
    cp -f "${BC250_PREBUILT_AMDGPU_KO}" "${OUT_DIR}/amdgpu.ko"
    exit 0
  fi
fi

SRC_DIR="${BUILD_DIR}/linux"
ubuntu_make_args=()
if [[ -f "${HERE}/ubuntu-source.sh" ]]; then
  # shellcheck disable=SC1091
  source "${HERE}/ubuntu-source.sh"
fi

if [[ -z "${BC250_KERNEL_REPO:-}${BC250_KERNEL_TAG:-}" ]] && declare -F use_ubuntu_source >/dev/null && use_ubuntu_source; then
  SRC_DIR+=".ubuntu"
  ubuntu_uma_source "${SRC_DIR}" "${PATCH_FILE}"
else
  if [[ ! -d "${SRC_DIR}/.git" ]]; then
    git clone --depth 1 --filter=blob:none --sparse --branch "${GIT_TAG}" "${REPO_URL}" "${SRC_DIR}"
    git -C "${SRC_DIR}" sparse-checkout set drivers/gpu/drm/amd
  else
    git -C "${SRC_DIR}" reset --hard -q
    git -C "${SRC_DIR}" clean -fdx -q
  fi

  PATCH_TO_APPLY="${PATCH_FILE}"
  if ! git -C "${SRC_DIR}" apply --check "${PATCH_TO_APPLY}" 2>/dev/null; then
    sed 's/Failed to pin framebuffer: %pe\\n", ERR_PTR(r)/Failed to pin framebuffer with error %d\\n", r/' "${PATCH_FILE}" > "${BUILD_DIR}/uma-compat.patch"
    if git -C "${SRC_DIR}" apply --check "${BUILD_DIR}/uma-compat.patch" 2>/dev/null; then
      PATCH_TO_APPLY="${BUILD_DIR}/uma-compat.patch"
    fi
  fi
  git -C "${SRC_DIR}" apply --check "${PATCH_TO_APPLY}"
  git -C "${SRC_DIR}" apply "${PATCH_TO_APPLY}"
fi

AMDGPU_DIR="${SRC_DIR}/drivers/gpu/drm/amd/amdgpu"
sed -i 's|^#define TRACE_INCLUDE_PATH ../../drivers/gpu/drm/amd/amdgpu$|#define TRACE_INCLUDE_PATH .|' \
  "${AMDGPU_DIR}/amdgpu_trace.h"

llvm_args=()
if grep -qs '^CONFIG_CC_IS_CLANG=y' "${KBUILD_DIR}/.config" 2>/dev/null; then
  llvm_args=(LLVM=1)
fi

make -C "${KBUILD_DIR}" \
  M="${AMDGPU_DIR}" \
  CONFIG_DRM_AMDGPU=m "${llvm_args[@]}" "${ubuntu_make_args[@]}" \
  -j"$(nproc)" \
  modules

BUILT_KO="${AMDGPU_DIR}/amdgpu.ko"
[[ -f "${BUILT_KO}" ]] || { echo "ERROR: amdgpu.ko build failed" >&2; exit 1; }

cp -f "${BUILT_KO}" "${OUT_DIR}/amdgpu.ko"
if command -v strip >/dev/null 2>&1; then
  strip --strip-debug "${OUT_DIR}/amdgpu.ko"
fi
