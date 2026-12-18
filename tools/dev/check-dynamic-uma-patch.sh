#!/usr/bin/env bash
set -euo pipefail

if [[ $# != 1 ]]; then
  echo "Usage: bash tools/dev/check-dynamic-uma-patch.sh KERNEL_CHECKOUT" >&2
  exit 64
fi

root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd -P)"
patch="$root/platform/kernel-patches/dynamic-uma/0001-drm-amdgpu-cyan-skillfish-fix-512mb-dynamic-uma-scanout.patch"
kernel="$(git -C "$1" rev-parse --show-toplevel)"
revision="$(git -C "$kernel" rev-parse HEAD)"
case "$revision" in
  619793996114551ae4aff891c3a6ac5dc806aa66) baseline="OpenGamingCollective v7.3.6-ogc4" ;;
  1a0388846138eda9f6eb4258ff227a223afc2f52) baseline="Linux stable v7.3.6" ;;
  *)
    echo "ERROR: $revision is not a checked baseline for the dynamic UMA patch." >&2
    exit 65
    ;;
esac

printf '%s  %s\n' ca51f46a6876ed642fdf6f7d327356e83fa607eacf5628aa550de625b02289f8 "$patch" |
  sha256sum --check --status || { echo "ERROR: the upstream patch does not match the recorded SHA-256." >&2; exit 66; }

git -C "$kernel" diff --quiet HEAD -- drivers/gpu/drm/amd || {
  echo "ERROR: the AMD DRM source differs from the checked commit." >&2
  exit 67
}
git -C "$kernel" apply --check --index "$patch"
printf '%s\n' "OK: the patch applies to $baseline ($revision)."
