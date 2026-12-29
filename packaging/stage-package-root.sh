#!/usr/bin/env bash
set -euo pipefail
umask 022

if [[ $# -ne 1 ]]; then
  echo "Usage: $0 DESTDIR" >&2
  exit 64
fi

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
ROOT_DIR="$(cd -- "$SCRIPT_DIR/.." && pwd -P)"
DESTDIR="$(realpath -m -- "$1")"

if [[ "$DESTDIR" == / || -z "$DESTDIR" ]]; then
  echo "Refusing unsafe package staging root: $DESTDIR" >&2
  exit 64
fi

bash "$ROOT_DIR/tools/qa/validate-install-source.sh" "$ROOT_DIR"
python3 "$ROOT_DIR/tools/lib/fetch_web.py"
install -d -m755 "$DESTDIR"
install -d -m755 \
  "$DESTDIR/usr/share/bc250-control-center" \
  "$DESTDIR/usr/share/bc250-control-center/tools" \
  "$DESTDIR/usr/share/bc250-control-center/packaging" \
  "$DESTDIR/usr/share/doc/bc250-control-center" \
  "$DESTDIR/usr/bin" \
  "$DESTDIR/usr/lib/systemd/user" \
  "$DESTDIR/usr/libexec/bc250-control-center" \
  "$DESTDIR/usr/libexec/bc250-control-center/lib" \
  "$DESTDIR/usr/share/applications" \
  "$DESTDIR/usr/share/metainfo" \
  "$DESTDIR/usr/share/polkit-1/actions"

cp -a -- "$ROOT_DIR/sdk" "$DESTDIR/usr/share/bc250-control-center/sdk"
install -d "$DESTDIR/usr/share/bc250-control-center/apps"
tar -C "$ROOT_DIR/apps" --exclude='./decky/node_modules' --exclude='./web/app' \
  --exclude='__pycache__' --exclude='*.pyc' --exclude='*.pyo' -cf - . \
  | tar -C "$DESTDIR/usr/share/bc250-control-center/apps" -xf -
cp -a -- "$ROOT_DIR/platform" "$DESTDIR/usr/share/bc250-control-center/platform"
cp -a -- "$ROOT_DIR/assets" "$DESTDIR/usr/share/bc250-control-center/assets"
cp -a -- "$ROOT_DIR/tools/system" "$DESTDIR/usr/share/bc250-control-center/tools/system"
install -m644 "$ROOT_DIR/packaging/bc250-package-maintenance" \
  "$DESTDIR/usr/share/bc250-control-center/packaging/bc250-package-maintenance"
# The source tree may contain private working-copy permissions (for example
# 0600 locale JSON files).  Everything under /usr/share is runtime data read
# by the desktop user, so normalize the staged copy to public read/traverse
# access while preserving executability of scripts that were already marked
# executable.
chmod -R a+rX "$DESTDIR/usr/share/bc250-control-center"
find "$DESTDIR/usr/share/bc250-control-center" -type d -exec chmod 0755 {} +
find "$DESTDIR/usr/share/bc250-control-center" -type f -exec chmod go-w {} +
rm -rf -- "$DESTDIR/usr/share/bc250-control-center/apps/web/app"
rm -rf -- "$DESTDIR/usr/share/bc250-control-center/apps/decky/node_modules"
find "$DESTDIR/usr/share/bc250-control-center/apps/decky" \
  -type d -name __pycache__ -prune -exec rm -rf -- {} +
find "$DESTDIR/usr/share/bc250-control-center/apps/decky" \
  -type f \( -name '*.pyc' -o -name '*.pyo' \) -delete
find "$DESTDIR/usr/share/bc250-control-center/sdk" "$DESTDIR/usr/share/bc250-control-center/apps" \
  "$DESTDIR/usr/share/bc250-control-center/platform" \
  "$DESTDIR/usr/share/bc250-control-center/tools/system" \
  -type d -name __pycache__ -prune -exec rm -rf -- {} +
find "$DESTDIR/usr/share/bc250-control-center/sdk" "$DESTDIR/usr/share/bc250-control-center/apps" \
  "$DESTDIR/usr/share/bc250-control-center/platform" \
  "$DESTDIR/usr/share/bc250-control-center/tools/system" \
  -type f \( -name '*.pyc' -o -name '*.pyo' \) -delete

install -m644 "$ROOT_DIR/README.md" "$DESTDIR/usr/share/doc/bc250-control-center/README.md"
install -m644 "$ROOT_DIR/LICENSE" "$DESTDIR/usr/share/doc/bc250-control-center/LICENSE"
install -m644 "$ROOT_DIR/daemon/LICENSE" "$DESTDIR/usr/share/doc/bc250-control-center/bc250d-LICENSE"
install -m644 "$ROOT_DIR/docs/THIRD_PARTY_NOTICES.md" "$DESTDIR/usr/share/doc/bc250-control-center/THIRD_PARTY_NOTICES.md"
for doc in README.md PROVENANCE.md; do
  install -Dm644 "$ROOT_DIR/docs/core-unlock/$doc" "$DESTDIR/usr/share/doc/bc250-control-center/core-unlock/$doc"
done
install -Dm644 "$ROOT_DIR/platform/provisioners/core-unlock/LICENSE" "$DESTDIR/usr/share/doc/bc250-control-center/core-unlock/LICENSE"
install -D -m644 "$ROOT_DIR/packaging/arch/50-bc250-system-setup-uninstall.hook" \
  "$DESTDIR/usr/share/libalpm/hooks/50-bc250-system-setup-uninstall.hook"
install -m644 "$ROOT_DIR/packaging/VERSION" "$DESTDIR/usr/share/bc250-control-center/VERSION"
bash "$ROOT_DIR/packaging/build-revision.sh" "$ROOT_DIR" > "$DESTDIR/usr/share/bc250-control-center/BUILD_REVISION"
install -m644 "$ROOT_DIR/apps/web/requirements-web.txt" "$DESTDIR/usr/share/bc250-control-center/requirements-web.txt"
for launcher in bc250-control-center bc250-control-center-cli bc250-control-center-tui bc250-control-centerd; do
  install -m755 "$ROOT_DIR/tools/entrypoints/$launcher" "$DESTDIR/usr/bin/$launcher"
done
install -m755 "$ROOT_DIR/tools/install/install-decky-quick-access.sh" \
  "$DESTDIR/usr/bin/bc250-control-center-decky-install"
install -m755 \
  "$ROOT_DIR/tools/system/bc250-gpu-voltage-lab.sh" \
  "$DESTDIR/usr/libexec/bc250-control-center/bc250-gpu-voltage-lab.sh"
install -m755 \
  "$ROOT_DIR/tools/system/prepare-steamos-telemetry-oc-overlay.py" \
  "$DESTDIR/usr/libexec/bc250-control-center/bc250-steamos-amdgpu-overlay"
install -m755 \
  "$ROOT_DIR/packaging/bc250-package-maintenance" \
  "$DESTDIR/usr/libexec/bc250-control-center/bc250-package-maintenance"
# A previous per-user installation can take precedence in PATH.
sed 's|^Exec=bc250-control-center$|Exec=/usr/bin/bc250-control-center|' \
  "$ROOT_DIR/platform/desktop-entry/io.github.movacx.bc250-control-center.desktop" \
  > "$DESTDIR/usr/share/applications/io.github.movacx.bc250-control-center.desktop"
install -m644 \
  "$ROOT_DIR/platform/desktop-entry/io.github.movacx.bc250-control-center.metainfo.xml" \
  "$DESTDIR/usr/share/metainfo/io.github.movacx.bc250-control-center.metainfo.xml"
install -m644 \
  "$ROOT_DIR/platform/systemd/user/bc250-control-centerd.service" \
  "$DESTDIR/usr/lib/systemd/user/bc250-control-centerd.service"
if [[ "$(uname -m)" != x86_64 ]]; then
  echo "ERROR: BC-250 packages must be built on x86_64." >&2
  exit 69
fi
if [[ -n "${BC250_NATIVE_BIN_DIR:-}" ]]; then
  native_bin_dir="$BC250_NATIVE_BIN_DIR"
else
  if ! command -v cargo >/dev/null 2>&1 || [[ ! -f "$ROOT_DIR/daemon/Cargo.toml" ]]; then
    echo "ERROR: Rust cargo and daemon sources are required to build the package." >&2
    exit 69
  fi
  native_target_dir="$ROOT_DIR/daemon/target"
  cargo build --locked --release --target-dir "$native_target_dir" --manifest-path "$ROOT_DIR/daemon/Cargo.toml"
  native_bin_dir="$native_target_dir/release"
fi
install -Dm755 "$native_bin_dir/bc250d" "$DESTDIR/usr/libexec/bc250-control-center/bc250d"
install -Dm755 "$native_bin_dir/bc250ctl" "$DESTDIR/usr/bin/bc250ctl"
install -Dm644 "$ROOT_DIR/platform/systemd/system/bc250d.service" "$DESTDIR/usr/lib/systemd/system/bc250d.service"
install -Dm644 "$ROOT_DIR/platform/systemd/tmpfiles.d/bc250-control-center.conf" "$DESTDIR/usr/lib/tmpfiles.d/bc250-control-center.conf"
install -m644 \
  "$ROOT_DIR/platform/polkit/io.github.movacx.bc250-control-center.policy" \
  "$DESTDIR/usr/share/polkit-1/actions/io.github.movacx.bc250-control-center.policy"

for helper_pair in \
  "system/bc250-system-setup-helper" \
  "legacy/bc250-cu-helper" \
  "legacy/bc250-fan-pwm-helper" \
  "legacy/bc250-cyan-overlay-preflight" \
  "steamos/bc250-steamos-game-helper" \
  "governor-config/bc250-governor-config-helper" \
  "legacy/bc250-quick-access-helper" \
  "core-unlock/bc250-core-unlock" \
  "core-unlock/bc250-core-unlock-helper" \
  "cpu-oc/bc250-cpu-smu-helper" \
  "legacy/bc250-gddr6-temp-helper" \
  "legacy/bc250-gddr6-temp-reader" \
  "openrc/bc250-openrc-service-helper" \
  "legacy/bc250-service-helper" \
  "legacy/bc250-maintenance-helper"; do
  helper="${helper_pair##*/}"
  install -m755 \
    "$ROOT_DIR/platform/provisioners/$helper_pair" \
    "$DESTDIR/usr/libexec/bc250-control-center/$helper"
done
# The preflight helper is useless unless systemd runs it before Cyan starts.
# install-local.sh has always written this drop-in; packaged installs shipped
# the helper and nothing that calls it, so on every distribution installed from
# a package the stale-bind-mount failure it exists to prevent still happened.
# A vendor drop-in under /usr/lib leaves /etc free for the administrator, and
# systemd ignores it harmlessly when Cyan is not installed.
install -Dm644 \
  "$ROOT_DIR/platform/systemd/system/91-bc250-control-center-overlay-preflight.conf" \
  "$DESTDIR/usr/lib/systemd/system/cyan-skillfish-governor-smu.service.d/91-bc250-control-center-overlay-preflight.conf"

for setup_module in system_setup_web_firewall.py system_setup_quick_auth.py system_setup_mdns.py system_setup_common.py system_setup_memory.py system_setup_acpi.py system_setup_telemetry.py system_setup_kernel_args.py system_setup_bazzite_boot.py system_setup_ttm.py system_setup_vram.py acpi_payload.py; do
  install -m644 "$ROOT_DIR/platform/provisioners/system/$setup_module" "$DESTDIR/usr/libexec/bc250-control-center/lib/$setup_module"
done
install -m644 "$ROOT_DIR/sdk/contract/bc250_contract.py" "$DESTDIR/usr/libexec/bc250-control-center/lib/bc250_contract.py"
install -m644 "$ROOT_DIR/platform/provisioners/legacy/bc250_fan_engine.py" "$DESTDIR/usr/libexec/bc250-control-center/lib/bc250_fan_engine.py"
install -m644 \
  "$ROOT_DIR/platform/provisioners/cpu-oc/bc250_smu_oc_vendor.zip" \
  "$DESTDIR/usr/libexec/bc250-control-center/lib/bc250_smu_oc_vendor.zip"
install -m755 "$ROOT_DIR/tools/system/run-steamos-real-toolkit.py" \
  "$DESTDIR/usr/libexec/bc250-control-center/bc250-steamos-toolkit"
install -m755 "$ROOT_DIR/tools/system/check-steamos-toolkit-conflicts.py" \
  "$DESTDIR/usr/libexec/bc250-control-center/bc250-steamos-toolkit-check"
install -m644 "$ROOT_DIR/platform/provisioners/steamos/bc250_steamos_toolkit_runtime.zip" \
  "$DESTDIR/usr/libexec/bc250-control-center/lib/bc250_steamos_toolkit_runtime.zip"
install -m644 \
  "$ROOT_DIR/platform/provisioners/governor-config/governor_toml.py" \
  "$DESTDIR/usr/libexec/bc250-control-center/lib/governor_toml.py"
# These directories contain root-executed helpers and imported Python modules.
# Set their modes explicitly: when they are created only as intermediate
# install(1) components, a desktop umask such as 0002 can otherwise leave them
# group-writable and the helpers correctly refuse to trust their own payload.
chmod 0755 \
  "$DESTDIR/usr/libexec/bc250-control-center" \
  "$DESTDIR/usr/libexec/bc250-control-center/lib"

for source in "$ROOT_DIR"/assets/icons/bc250-control-center-*.png; do
  size="${source##*-}"
  size="${size%.png}"
  install -D -m644 "$source" \
    "$DESTDIR/usr/share/icons/hicolor/${size}x${size}/apps/bc250-control-center.png"
done
install -D -m644 "$ROOT_DIR/assets/icons/bc250-control-center.png" \
  "$DESTDIR/usr/share/pixmaps/bc250-control-center.png"

python3 -m compileall -q \
  "$DESTDIR/usr/share/bc250-control-center/sdk" \
  "$DESTDIR/usr/share/bc250-control-center/apps" \
  "$DESTDIR/usr/share/bc250-control-center/platform"
find "$DESTDIR/usr/share/bc250-control-center/sdk" "$DESTDIR/usr/share/bc250-control-center/apps" \
  "$DESTDIR/usr/share/bc250-control-center/platform" -type d -name __pycache__ -prune -exec rm -rf -- {} +
find "$DESTDIR/usr/share/bc250-control-center/sdk" "$DESTDIR/usr/share/bc250-control-center/apps" \
  "$DESTDIR/usr/share/bc250-control-center/platform" -type f \( -name '*.pyc' -o -name '*.pyo' \) -delete

# Include the archive root and intermediate system directories. A build under
# umask 0002 must never ship group-writable ancestors of protected helpers.
find "$DESTDIR" -type d -exec chmod 0755 {} +
echo "Package root staged at $DESTDIR"
