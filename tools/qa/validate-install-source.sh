#!/usr/bin/env bash
set -euo pipefail

SCRIPT_PATH="$(readlink -f "${BASH_SOURCE[0]}")"
PROJECT_ROOT="${1:-$(dirname "$(dirname "$(dirname "$SCRIPT_PATH")")")}" 
MODE="${2:-full}"

if [[ "$MODE" != "full" && "$MODE" != "--structure-only" ]]; then
  echo "Usage: validate-install-source.sh [PROJECT_ROOT] [--structure-only]" >&2
  exit 2
fi

required=(
  apps/web/requirements-web.txt
  packaging/VERSION
  packaging/BUILD_REVISION
  tools/dev/run.sh
  README.md
  LICENSE
  docs/THIRD_PARTY_NOTICES.md
  docs/core-unlock/README.md
  docs/core-unlock/PROVENANCE.md
  apps/desktop/main.py
  apps/web/web-build.json
  tools/lib/fetch_web.py
  sdk/bc250cc/__init__.py
  apps/desktop/features/gpu/presenter.py
  apps/desktop/console/__init__.py
  apps/desktop/console/pty_session.py
  apps/desktop/console/terminal_screen.py
  platform/provisioners/legacy/README.md
  platform/provisioners/system/bc250-system-setup-helper
  platform/provisioners/system/system_setup_common.py
  platform/provisioners/system/system_setup_web_firewall.py
  platform/provisioners/system/system_setup_quick_auth.py
  platform/provisioners/system/system_setup_mdns.py
  platform/provisioners/system/system_setup_memory.py
  platform/provisioners/system/system_setup_acpi.py
  platform/provisioners/system/system_setup_telemetry.py
  platform/provisioners/system/system_setup_kernel_args.py
  platform/provisioners/system/system_setup_ttm.py
  platform/provisioners/system/system_setup_vram.py
  platform/provisioners/system/acpi_payload.py
  platform/provisioners/governor-config/governor_toml.py
  platform/provisioners/legacy/bc250_fan_engine.py
  platform/provisioners/cpu-oc/bc250_smu_oc_vendor.zip
  platform/provisioners/steamos/bc250_steamos_toolkit_runtime.zip
  tools/dev/generate_steamos_toolkit_runtime.py
  platform/desktop-entry/io.github.movacx.bc250-control-center.desktop
  platform/desktop-entry/io.github.movacx.bc250-control-center.metainfo.xml
  platform/polkit/io.github.movacx.bc250-control-center.policy
  platform/systemd/user/bc250-control-centerd.service
  platform/systemd/tmpfiles.d/bc250-control-center.conf
  platform/provisioners/core-unlock/bc250-core-unlock
  platform/provisioners/core-unlock/LICENSE
  platform/provisioners/core-unlock/bc250-core-unlock-helper
  platform/provisioners/cpu-oc/bc250-cpu-smu-helper
  platform/provisioners/legacy/bc250-gddr6-temp-helper
  platform/provisioners/legacy/bc250-gddr6-temp-reader
  platform/provisioners/legacy/bc250-cyan-overlay-preflight
  platform/provisioners/legacy/bc250-fan-pwm-helper
  platform/provisioners/governor-config/bc250-governor-config-helper
  platform/provisioners/openrc/bc250-openrc-service-helper
  platform/provisioners/legacy/bc250-quick-access-helper
  platform/provisioners/legacy/bc250-service-helper
  platform/provisioners/legacy/bc250-maintenance-helper
  platform/provisioners/steamos/bc250-steamos-game-helper
  platform/provisioners/legacy/bc250-cu-helper
  platform/kernel-patches/dynamic-uma/0001-drm-amdgpu-cyan-skillfish-fix-512mb-dynamic-uma-scanout.patch
  platform/kernel-patches/dynamic-uma/LICENSE
  platform/kernel-patches/dynamic-uma/build-and-test-bc250.sh
  platform/kernel-patches/dynamic-uma/dkms/ubuntu-source.sh
  platform/kernel-patches/dynamic-uma/dkms/dkms.conf
  platform/kernel-patches/dynamic-uma/dkms/dkms-build.sh
  platform/kernel-patches/dynamic-uma/dkms/install-dkms.sh
  tools/system/bc250-dynamic-uma.sh
  tools/system/bc250-gpu-voltage-lab.sh
  tools/system/prepare-steamos-cu-backend.py
  tools/system/prepare-steamos-telemetry-oc-overlay.py
  tools/system/repair-steamos-umr-database.py
  tools/system/steamos-root.sh
  tools/entrypoints/bc250-control-center
  tools/entrypoints/bc250-control-center-cli
  tools/entrypoints/bc250-control-center-tui
  tools/entrypoints/bc250-control-centerd
  tools/install-local.sh
  tools/install-decky-quick-access.sh
  tools/uninstall-local.sh
  tools/install/install-local.sh
  tools/install/uninstall-local.sh
  tools/install/install-tui.sh
  tools/install/install-web.sh
  tools/install/install-decky-quick-access.sh
  tools/maintenance/update-local.sh
  tools/lib/user-paths.sh
  packaging/bc250-package-maintenance
  packaging/arch/bc250-control-center.install
  packaging/build-local-pkg.sh
  packaging/deb/build-deb.sh
  packaging/rpm/build-rpm.sh
)
for size in 32 48 64 128 256 512 1024; do
  required+=("assets/icons/bc250-control-center-${size}.png")
done

expected_root_scripts=(
  install-decky-quick-access.sh
  install-local.sh
  install-tui.sh
  install-web.sh
  uninstall-local.sh
)
# Plain Bash rather than GNU find -printf: BusyBox find (Alpine) has no
# -printf, and this check runs before install-local.sh can install anything.
mapfile -t actual_root_scripts < <(
  shopt -s dotglob nullglob
  for entry in "$PROJECT_ROOT"/tools/*; do
    if [[ -f "$entry" && ! -L "$entry" ]]; then
      printf '%s\n' "${entry##*/}"
    fi
  done | LC_ALL=C sort
)
if [[ "${actual_root_scripts[*]}" != "${expected_root_scripts[*]}" ]]; then
  echo "ERROR: tools/ root must contain only the public installers." >&2
  printf 'Expected: %s\n' "${expected_root_scripts[*]}" >&2
  printf 'Found:    %s\n' "${actual_root_scripts[*]}" >&2
  exit 10
fi

for relative in "${required[@]}"; do
  if [[ ! -f "$PROJECT_ROOT/$relative" ]]; then
    echo "ERROR: required installation source is missing: $relative" >&2
    exit 10
  fi
done

for relative in \
  platform/provisioners/system/bc250-system-setup-helper \
  platform/provisioners/system/system_setup_common.py \
  platform/provisioners/system/system_setup_memory.py \
  platform/provisioners/system/system_setup_acpi.py \
  platform/provisioners/system/system_setup_telemetry.py \
  platform/provisioners/system/system_setup_kernel_args.py \
  platform/provisioners/system/system_setup_ttm.py \
  platform/provisioners/system/system_setup_vram.py \
  platform/provisioners/system/acpi_payload.py \
  platform/provisioners/core-unlock/bc250-core-unlock \
  platform/provisioners/core-unlock/bc250-core-unlock-helper \
  platform/provisioners/cpu-oc/bc250-cpu-smu-helper \
  platform/provisioners/legacy/bc250-gddr6-temp-helper \
  platform/provisioners/legacy/bc250-gddr6-temp-reader \
  platform/provisioners/legacy/bc250-cyan-overlay-preflight \
  platform/provisioners/legacy/bc250-fan-pwm-helper \
  platform/provisioners/governor-config/bc250-governor-config-helper \
  platform/provisioners/openrc/bc250-openrc-service-helper \
  platform/provisioners/legacy/bc250-quick-access-helper \
  platform/provisioners/legacy/bc250-service-helper \
  platform/provisioners/legacy/bc250-maintenance-helper \
  platform/provisioners/steamos/bc250-steamos-game-helper \
  platform/provisioners/legacy/bc250-cu-helper \
  packaging/bc250-package-maintenance \
  platform/provisioners/cpu-oc/bc250_smu_oc_vendor.zip; do
  if [[ -L "$PROJECT_ROOT/$relative" ]]; then
    echo "ERROR: privileged installation source must not be a symbolic link: $relative" >&2
    exit 11
  fi
done

for relative in \
  tools/install-local.sh tools/uninstall-local.sh tools/maintenance/update-local.sh \
  tools/install-decky-quick-access.sh tools/install-tui.sh tools/install-web.sh \
  tools/install/install-local.sh tools/install/uninstall-local.sh \
  tools/install/install-tui.sh tools/install/install-web.sh tools/install/install-decky-quick-access.sh \
  tools/dev/run.sh tools/qa/validate-install-source.sh tools/qa/smoke-install-layout.sh \
  tools/system/steamos-root.sh tools/system/bc250-dynamic-uma.sh \
  platform/kernel-patches/dynamic-uma/build-and-test-bc250.sh \
  platform/kernel-patches/dynamic-uma/dkms/ubuntu-source.sh \
  platform/kernel-patches/dynamic-uma/dkms/dkms-build.sh \
  platform/kernel-patches/dynamic-uma/dkms/install-dkms.sh \
  tools/lib/user-paths.sh \
  packaging/bc250-package-maintenance \
  packaging/build-local-pkg.sh \
  packaging/rpm/build-rpm.sh \
  packaging/deb/build-deb.sh \
  packaging/build-tarball.sh \
  packaging/stage-package-root.sh \
  platform/distros/common/prepare-fan-pwm-dkms.sh \
  platform/distros/alpine/prepare-dependencies.sh \
  platform/distros/alpine/prepare-fan-pwm.sh \
  platform/distros/gentoo/prepare-dependencies.sh \
  platform/distros/gentoo/prepare-fan-pwm.sh; do
  bash -n "$PROJECT_ROOT/$relative"
done

if [[ "$MODE" == "--structure-only" ]]; then
  echo "OK: BC250 installation source structure and shell syntax are valid."
  exit 0
fi

command -v python3 >/dev/null 2>&1 || {
  echo "ERROR: python3 is required for the complete installation-source preflight." >&2
  exit 12
}

python3 -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 11) else 1)' || {
  echo "ERROR: BC250 Control Center needs Python 3.11 or newer; this system has $(python3 -V 2>&1)." >&2
  exit 13
}

python3 - "$PROJECT_ROOT" <<'PY'
import ast
import pathlib
import re
import sys
import zipfile

root = pathlib.Path(sys.argv[1]).resolve()
for tree in (root / "sdk", root / "apps", root / "platform"):
    for source in sorted(tree.rglob("*.py")):
        ast.parse(source.read_text(encoding="utf-8"), filename=str(source))
for source in sorted((root / "platform" / "provisioners").rglob("bc250-*-helper")):
    if source.is_file() and not source.is_symlink():
        ast.parse(source.read_text(encoding="utf-8"), filename=str(source))

archive = root / "platform" / "provisioners" / "cpu-oc" / "bc250_smu_oc_vendor.zip"
required_vendor = {"UPSTREAM_COMMIT", "LICENSE", "bc250_apply.py", "bc250_detect.py"}
with zipfile.ZipFile(archive) as bundle:
    corrupt = bundle.testzip()
    if corrupt:
        raise SystemExit(f"ERROR: corrupt CPU/SMU vendor member: {corrupt}")
    names = set(bundle.namelist())
    unsafe = [name for name in names if name.startswith("/") or ".." in pathlib.PurePosixPath(name).parts]
    if unsafe:
        raise SystemExit(f"ERROR: unsafe CPU/SMU vendor member: {unsafe[0]}")
    missing = sorted(required_vendor - names)
    if missing:
        raise SystemExit(f"ERROR: incomplete CPU/SMU vendor archive: {', '.join(missing)}")

license_text = (root / "LICENSE").read_text(encoding="utf-8")
if not license_text.startswith("MIT License\n"):
    raise SystemExit("ERROR: unsupported or unrecognized project LICENSE text")
import xml.etree.ElementTree as ET  # imported here: minimal Pythons (Photon) ship without xml
metadata = ET.parse(
    root / "platform/desktop-entry/io.github.movacx.bc250-control-center.metainfo.xml"
).getroot()
if metadata.findtext("project_license") != "MIT":
    raise SystemExit("ERROR: AppStream project license does not match LICENSE (expected MIT)")
version = (root / "packaging" / "VERSION").read_text(encoding="utf-8").strip()
if not re.fullmatch(r"[0-9]+(?:[.][0-9A-Za-z]+)*(?:-[0-9A-Za-z.]+)?", version):
    raise SystemExit("ERROR: VERSION is malformed")
latest_release = metadata.find("./releases/release")
if latest_release is None or latest_release.get("version") != version:
    raise SystemExit("ERROR: VERSION does not match the latest AppStream release")
packaging_markers = {
    "packaging/build-local-pkg.sh": ("license = MIT", "license = GPL-2.0-only"),
    "packaging/rpm/build-rpm.sh": ("License:        MIT AND GPL-2.0-only",),
    "packaging/deb/build-deb.sh": ("Package: bc250-control-center", "libc6 (>= $glibc_floor)"),
    "packaging/stage-package-root.sh": ("daemon/LICENSE", "bc250d-LICENSE"),
}
for relative, markers in packaging_markers.items():
    source = (root / relative).read_text(encoding="utf-8")
    for marker in markers:
        if marker not in source:
            raise SystemExit(f"ERROR: package metadata in {relative} is missing {marker}")
rpm_builder = (root / "packaging/rpm/build-rpm.sh").read_text(encoding="utf-8")
for marker in (
    "python3-pyqt6",
    "_buildhost bc250-control-center.invalid",
    "use_source_date_epoch_as_buildtime 1",
):
    if marker not in rpm_builder:
        raise SystemExit(f"ERROR: RPM release contract is incomplete: {marker}")
PY

decky_source="$PROJECT_ROOT/apps/decky"
for relative in plugin.json main.py package.json rollup.config.js tsconfig.json README.md src/index.tsx dist/index.js \
    bc250cc/__init__.py bc250cc/domain/__init__.py \
    bc250cc/domain/gpu/__init__.py bc250cc/domain/gpu/profiles.py; do
  if [[ ! -f "$decky_source/$relative" ]]; then
    echo "ERROR: required Decky Quick Access source is missing: apps/decky/$relative" >&2
    exit 13
  fi
done
python3 - "$decky_source" <<'PY'
import json
import pathlib
import sys

root = pathlib.Path(sys.argv[1])
metadata = json.loads((root / "plugin.json").read_text(encoding="utf-8"))
if (
    metadata.get("name") != "BC250 Quick Access"
    or "root" not in metadata.get("flags", [])
    or "_root" not in metadata.get("flags", [])
):
    raise SystemExit("ERROR: Decky Quick Access plugin metadata is incomplete")
package = json.loads((root / "package.json").read_text(encoding="utf-8"))
if package.get("type") != "module" or not isinstance(package.get("version"), str):
    raise SystemExit("ERROR: Decky Quick Access package metadata must select the ESM loader")
bundle = (root / "dist/index.js").read_text(encoding="utf-8")
if not bundle.strip():
    raise SystemExit("ERROR: Decky Quick Access bundle is empty")
for operation in (
    "apply_gpu_profile",
    "apply_gpu_safe_point",
    "apply_cu_table",
    "save_cu_table",
    "install_cu_service",
    "remove_cu_service",
    "apply_fan_channel",
    "apply_cpu_tuning",
    "apply_cpu_scale",
    "install_cpu_service",
    "remove_cpu_service",
):
    if operation not in bundle:
        raise SystemExit(f"ERROR: Decky Quick Access bundle is stale or incomplete: {operation}")
PY

python3 -I "$PROJECT_ROOT/tools/dev/generate_steamos_toolkit_runtime.py" --check

echo "OK: BC250 installation source passed structure, syntax and vendor checks."
