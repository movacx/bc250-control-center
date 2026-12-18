#!/usr/bin/env bash
# ==============================================================================
# Installer / Uninstaller for amdgpu-bc250-512mb via DKMS
# For mutable Linux distributions: Arch, CachyOS, Fedora Workstation,
# Nobara, Debian, Ubuntu, SteamOS (mutable), etc.
#
# For Bazzite / Fedora Atomic (rpm-ostree), use ../build-and-test-bc250.sh instead.
# ==============================================================================
set -euo pipefail

PKG_NAME="amdgpu-bc250-512mb"
PKG_VER="1.0.0"
DST_DIR="/usr/src/${PKG_NAME}-${PKG_VER}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PATCH_SRC="${HERE}/../0001-drm-amdgpu-cyan-skillfish-fix-512mb-dynamic-uma-scanout.patch"

if [[ "${EUID}" -ne 0 ]]; then
  echo "Please run as root (sudo $0 $*)" >&2
  exit 1
fi

command -v dkms >/dev/null 2>&1 || { echo "ERROR: dkms is not installed." >&2; exit 1; }

if [[ "${1:-}" == "--uninstall" ]]; then
  echo "==> Removing ${PKG_NAME}/${PKG_VER} from DKMS..."
  dkms remove "${PKG_NAME}/${PKG_VER}" --all || true
  rm -rf "${DST_DIR}" /etc/depmod.d/bc250-amdgpu.conf
  depmod -a
  echo "==> Uninstalled. Regenerate your initramfs (mkinitcpio -P / dracut --regenerate-all / update-initramfs -u) and reboot."
  exit 0
fi

[[ -f "${PATCH_SRC}" ]] || { echo "ERROR: Patch file not found: ${PATCH_SRC}" >&2; exit 1; }

echo "==> Staging DKMS source tree in ${DST_DIR}..."
rm -rf "${DST_DIR}"
mkdir -p "${DST_DIR}"
cp -f "${HERE}/dkms.conf" "${DST_DIR}/dkms.conf"
cp -f "${HERE}/dkms-build.sh" "${DST_DIR}/dkms-build.sh"
cp -f "${PATCH_SRC}" "${DST_DIR}/0001-drm-amdgpu-cyan-skillfish-fix-512mb-dynamic-uma-scanout.patch"
chmod +x "${DST_DIR}/dkms-build.sh"

cat > /etc/depmod.d/bc250-amdgpu.conf <<'EOF'
override amdgpu * updates/dkms
override amdgpu * updates
EOF

echo "==> Registering, building, and installing ${PKG_NAME}/${PKG_VER} via DKMS..."
dkms remove "${PKG_NAME}/${PKG_VER}" --all >/dev/null 2>&1 || true
dkms add -m "${PKG_NAME}" -v "${PKG_VER}"
dkms build -m "${PKG_NAME}" -v "${PKG_VER}"
dkms install -m "${PKG_NAME}" -v "${PKG_VER}"

echo ""
echo "==> Done! Remember to regenerate your initramfs so the patched amdgpu.ko loads at early boot:"
echo "    Arch / CachyOS : sudo mkinitcpio -P"
echo "    Fedora / Nobara: sudo dracut --force"
echo "    Debian / Ubuntu: sudo update-initramfs -u"
echo ""
echo "Emergency kernel opt-out parameter (add to GRUB if ever needed):"
echo "    amdgpu.cyan_skillfish_dynamic_uma=0"
