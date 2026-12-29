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

printf '%s  %s\n' cc0b7704217552949d4fdb01059ab2fc58c8f7393504a3e77c5853d81fe275a3 "$patch" |
  sha256sum --check --status || { echo "ERROR: the upstream patch does not match the recorded SHA-256." >&2; exit 66; }

git -C "$kernel" diff --quiet HEAD -- drivers/gpu/drm/amd || {
  echo "ERROR: the AMD DRM source differs from the checked commit." >&2
  exit 67
}
git -C "$kernel" apply --check --index "$patch"
printf '%s\n' "OK: the patch applies to $baseline ($revision)."
