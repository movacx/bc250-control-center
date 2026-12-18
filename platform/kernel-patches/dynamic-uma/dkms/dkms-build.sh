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
    GIT_TAG="v${BASE_VER}"
  fi
fi

mkdir -p "${BUILD_DIR}" "${OUT_DIR}"
SRC_DIR="${BUILD_DIR}/linux"

if [[ ! -d "${SRC_DIR}/.git" ]]; then
  git clone --depth 1 --filter=blob:none --sparse --branch "${GIT_TAG}" "${REPO_URL}" "${SRC_DIR}"
  git -C "${SRC_DIR}" sparse-checkout set drivers/gpu/drm/amd
else
  git -C "${SRC_DIR}" reset --hard -q
  git -C "${SRC_DIR}" clean -fdx -q
fi

git -C "${SRC_DIR}" apply --check "${PATCH_FILE}"
git -C "${SRC_DIR}" apply "${PATCH_FILE}"

AMDGPU_DIR="${SRC_DIR}/drivers/gpu/drm/amd/amdgpu"
sed -i 's|^#define TRACE_INCLUDE_PATH ../../drivers/gpu/drm/amd/amdgpu$|#define TRACE_INCLUDE_PATH .|' \
  "${AMDGPU_DIR}/amdgpu_trace.h"

make -C "${KBUILD_DIR}" \
  M="${AMDGPU_DIR}" \
  CONFIG_DRM_AMDGPU=m \
  -j"$(nproc)" \
  modules

BUILT_KO="${AMDGPU_DIR}/amdgpu.ko"
[[ -f "${BUILT_KO}" ]] || { echo "ERROR: amdgpu.ko build failed" >&2; exit 1; }

cp -f "${BUILT_KO}" "${OUT_DIR}/amdgpu.ko"
if command -v strip >/dev/null 2>&1; then
  strip --strip-debug "${OUT_DIR}/amdgpu.ko"
fi
