#!/usr/bin/env bash
set -Eeuo pipefail
export LC_ALL=C
export PATH=/usr/bin:/bin:/usr/sbin:/sbin

action="${1:-}"
package=kmod-amdgpu-bc250-512mb
kernel="$(uname -r)"
parameter=/sys/module/amdgpu/parameters/cyan_skillfish_dynamic_uma
native_parameter=/sys/module/amdgpu/parameters/bc250_dynamic_uma
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)"
upstream="$root/platform/kernel-patches/dynamic-uma"
state="${XDG_DATA_HOME:-$HOME/.local/share}/bc250-control-center/dynamic-uma/$kernel"

die() { printf 'ERROR: %s\n' "$*" >&2; exit 1; }

case "$action:$#" in
  status:1|build:1|install:1|install-local:2|remove:1) ;;
  *) die "Expected status, build, install, install-local PACKAGE.rpm or remove." ;;
esac

if [[ -e "$native_parameter" ]]; then
  case "$action" in
    status)
      value="$(cat "$native_parameter")"
      printf 'Running kernel: %s\nNative Dynamic UMA (amdgpu.bc250_dynamic_uma): %s\n' "$kernel" "$value"
      echo 'Use the Dynamic UMA boot option in Control Center. Changes apply after reboot.'
      exit 0
      ;;
    build|install|install-local)
      die 'The running kernel already supplies Dynamic UMA. Use its boot option in Control Center.'
      ;;
  esac
fi

source /etc/os-release
route=dkms
if [[ -e /run/ostree-booted ]]; then
  route=readonly
  if command -v rpm-ostree >/dev/null; then route=atomic; fi
else
  for directory in /usr /etc /lib/modules; do
    mount_options="$(findmnt -n -o OPTIONS --target "$directory")"
    if [[ ",$mount_options," == *,ro,* ]]; then route=readonly; break; fi
  done
fi

build_requirements() {
  local tool need_compiler=0
  for tool in "$@"; do
    if [[ "$tool" == gcc ]]; then
      need_compiler=1
      continue
    fi
    command -v "$tool" >/dev/null || printf 'Missing tool: %s\n' "$tool"
  done
  if [[ "$need_compiler" == 1 ]] && ! command -v gcc >/dev/null && ! command -v clang >/dev/null; then
    printf 'Missing tool: gcc (or clang)\n'
  fi
  if [[ ! -d "/lib/modules/$kernel/build" ]]; then
    printf 'Missing kernel build headers for %s (%s).\n' "$kernel" "/lib/modules/$kernel/build"
    if [[ -r "/lib/modules/$kernel/pkgbase" ]]; then
      printf 'Install the matching %s-headers package.\n' "$(cat "/lib/modules/$kernel/pkgbase")"
    else
      case " ${ID:-} ${ID_LIKE:-} " in
        *" fedora "*|*" rhel "*|*" bazzite "*) printf 'Look for kernel-devel-%s.\n' "$kernel" ;;
        *" debian "*|*" ubuntu "*) printf 'Look for linux-headers-%s.\n' "$kernel" ;;
      esac
    fi
  fi
}

printf '== Dynamic UMA (512 MiB): %s ==\nRunning kernel: %s\n' "$action" "$kernel"
printf 'Distribution: %s\nInstallation route: %s\n' "${PRETTY_NAME:-${ID:-unknown}}" "$route"
if [[ "$action" == status ]]; then
  requirements="$(build_requirements git make gcc modinfo flock)"
  if [[ -n "$requirements" ]]; then printf '%s\n' "$requirements"; fi
  if [[ "$route" == atomic ]]; then
    shopt -s nullglob
    built_rpms=("$state/out/$package"-*.rpm)
    shopt -u nullglob
    echo
    echo "== Steps (rpm-ostree) =="
    if [[ "${#built_rpms[@]}" -ge 1 ]]; then
      echo "[DONE]    1. Build UMA module (${built_rpms[0]})"
    else
      echo "[PENDING] 1. Build UMA module"
    fi
    if rpm -q "$package" >/dev/null 2>&1; then
      echo "[DONE]    2. Install UMA module ($package is installed)"
    else
      echo "[PENDING] 2. Install UMA module"
    fi
    if [[ -e "$parameter" ]]; then
      echo "[DONE]    3. Reboot (patch active: cyan_skillfish_dynamic_uma=$(cat "$parameter" 2>/dev/null || echo '?'))"
    else
      echo "[PENDING] 3. Reboot to activate the patched amdgpu module"
    fi
    echo
    for tool in rpm rpm2cpio cpio; do
      command -v "$tool" >/dev/null || printf 'Missing local kmod tool: %s\n' "$tool"
    done
    if [[ -d /sys/firmware/efi ]] && ! command -v mokutil >/dev/null; then
      echo "Missing local kmod tool: mokutil (Secure Boot check)."
    fi
    command -v rpmbuild >/dev/null || command -v podman >/dev/null ||
      echo "Building a kmod package requires rpmbuild or Podman."
    if ! deployment_status="$(rpm-ostree status 2>&1)"; then
      printf '%s\n' "$deployment_status" >&2
      if [[ "$deployment_status" == *"Malformed overlay initrd filename"* ]]; then
        die "rpm-ostree rejected an overlay initrd in the boot configuration. No UMA changes were made. Check the deployment with your distribution before retrying. Do not delete the initramfs."
      fi
      die "Cannot read rpm-ostree deployments. Check systemctl status rpm-ostreed.service before retrying UMA."
    fi
    printf '%s\n' "$deployment_status"
  elif [[ "$route" == dkms ]]; then
    built_ko="$state/out/amdgpu-$kernel.ko"
    dkms_installed=0
    for candidate in \
      "/var/lib/dkms/amdgpu-bc250-512mb/1.0.0/$kernel" \
      "/lib/modules/$kernel/updates/dkms/amdgpu.ko" \
      "/lib/modules/$kernel/updates/dkms/amdgpu.ko.zst" \
      "/lib/modules/$kernel/updates/dkms/amdgpu.ko.xz" \
      "/usr/lib/modules/$kernel/updates/dkms/amdgpu.ko" \
      "/usr/lib/modules/$kernel/updates/dkms/amdgpu.ko.zst" \
      "/usr/lib/modules/$kernel/updates/dkms/amdgpu.ko.xz"; do
      [[ -e "$candidate" ]] || continue
      # A 40 CU DKMS build uses the same module filename without the UMA patch.
      if [[ "$candidate" == /var/lib/dkms/* ]] ||
          modinfo -p "$candidate" 2>/dev/null | grep '^cyan_skillfish_dynamic_uma:' >/dev/null; then
        dkms_installed=1
        break
      fi
    done
    echo
    echo "== Steps (DKMS) =="
    if [[ -f "$built_ko" || "$dkms_installed" == 1 || -e "$parameter" ]]; then
      echo "[DONE]    1. Build UMA module (${built_ko})"
    else
      echo "[PENDING] 1. Build UMA module"
    fi
    if [[ "$dkms_installed" == 1 || -e "$parameter" ]]; then
      echo "[DONE]    2. Install UMA module (DKMS amdgpu-bc250-512mb/1.0.0 + initramfs)"
    else
      echo "[PENDING] 2. Install UMA module"
    fi
    if [[ -e "$parameter" ]]; then
      echo "[DONE]    3. Reboot (patch active: cyan_skillfish_dynamic_uma=$(cat "$parameter" 2>/dev/null || echo '?'))"
    else
      echo "[PENDING] 3. Reboot to activate the patched amdgpu module"
    fi
    echo
    if command -v dkms >/dev/null; then
      dkms status amdgpu-bc250-512mb/1.0.0 || true
    else
      echo "Missing tool: dkms"
    fi
  fi
  bash "$upstream/build-and-test-bc250.sh" --check
  exit 0
fi

[[ "$(cat /sys/class/dmi/id/board_name 2>/dev/null)" == "AMD BC-250" ]] || die "This workflow requires an AMD BC-250."
command -v flock >/dev/null || die "Missing required tool: flock."
mkdir -p -- "$state"
exec 9>"$state/workflow.lock"
flock -n 9 || die "A dynamic UMA operation for this kernel is already running."

if [[ "$action" == build ]]; then
  requirements="$(build_requirements git make gcc modinfo)"
  [[ -z "$requirements" ]] || die "$requirements"
  mode=--build-only
  if [[ "$route" == atomic ]]; then
    command -v rpmbuild >/dev/null || command -v podman >/dev/null ||
      die "Building a kmod package requires rpmbuild or Podman."
    mode=--package-rpm
  fi
  WORK_DIR="$state/build" OUT_DIR="$state/out" bash "$upstream/build-and-test-bc250.sh" "$mode"
  exit 0
fi

if [[ "$route" == dkms ]]; then
  case "$action" in
    install)
      command -v dkms >/dev/null || die "Install DKMS first."
      requirements="$(build_requirements git make modinfo)"
      [[ -z "$requirements" ]] || die "$requirements"
      active_module="$(modinfo -n amdgpu)"
      [[ "$active_module" != "(builtin)" ]] || die "The running kernel has amdgpu built in and cannot use a replacement module."
      if [[ -e "$parameter" && "$active_module" != */updates/* ]]; then
        die "The current kernel already supplies the patch."
      fi
      built_ko="$state/out/amdgpu-$kernel.ko"
      if [[ -f "$built_ko" ]]; then
        sudo env KVER="$kernel" BC250_PREBUILT_AMDGPU_KO="$built_ko" bash "$upstream/dkms/install-dkms.sh"
      else
        sudo env KVER="$kernel" bash "$upstream/dkms/install-dkms.sh"
      fi
      ;;
    remove)
      command -v dkms >/dev/null || die "Install DKMS to remove the registered module."
      registration="$(dkms status amdgpu-bc250-512mb/1.0.0)"
      [[ -n "$registration" ]] || die "The UMA DKMS module is not registered."
      sudo bash "$upstream/dkms/install-dkms.sh" --uninstall
      registration="$(dkms status amdgpu-bc250-512mb/1.0.0)"
      [[ -z "$registration" ]] || die "The UMA DKMS module is still registered."
      ;;
    *) die "This operation is for an rpm-ostree deployment. Use Install or Uninstall for DKMS." ;;
  esac
  exit 0
fi

[[ "$route" == atomic ]] || die "This deployment is read-only and has no rpm-ostree route."

# The first deployment is the next boot. Leave an existing pending deployment alone.
deployment_status="$(rpm-ostree status --json)" ||
  die "Cannot read rpm-ostree deployments. Check systemctl status rpm-ostreed.service before retrying UMA."
regenerate="$(python3 -c '
import json, sys
invalid = "ERROR: rpm-ostree returned invalid deployment data. Check rpm-ostreed.service before retrying."
try:
    status = json.load(sys.stdin)
except ValueError:
    sys.exit(invalid)
deployments = status.get("deployments") if isinstance(status, dict) else None
if not isinstance(deployments, list) or not all(isinstance(dep, dict) for dep in deployments):
    sys.exit(invalid)
if status.get("transaction") or not deployments or not deployments[0].get("booted") or deployments[0].get("staged"):
    sys.exit("ERROR: Finish the pending deployment or transaction before changing the UMA module.")
print("yes" if deployments[0].get("regenerate-initramfs") is True else "no")
' <<< "$deployment_status")"

if [[ "$action" == remove ]]; then
  staged_pkg="$(python3 -c '
import json, sys
pkg = sys.argv[1]
for dep in (json.load(sys.stdin).get("deployments") or []):
    if dep.get("booted"):
        break
    names = set(dep.get("requested-local-packages") or ()) | set(dep.get("requested-packages") or ()) | set(dep.get("packages") or ())
    if any(str(n).startswith(pkg) for n in names):
        print("yes")
        break
' "$package" <<< "$deployment_status")"
  if ! rpm -q "$package" >/dev/null 2>&1 && [[ "$staged_pkg" != yes ]]; then
    die "The kmod is not installed in the booted or pending deployment."
  fi
  sudo rpm-ostree uninstall "$package"
  echo "Removal staged. Reboot to use the previous graphics driver."
  exit 0
fi

[[ ! -e "$parameter" ]] ||
  die "The running module already exposes the dynamic UMA patch. Do not layer a second copy."

if [[ "$action" == install ]]; then
  shopt -s nullglob
  artifacts=("$state/out/$package"-*.rpm)
  [[ "${#artifacts[@]}" == 1 ]] ||
    die "Build the kmod for this kernel first, or choose Install local kmod."
  input="${artifacts[0]}"
else
  input="$2"
fi
[[ -f "$input" ]] || die "Select a local kmod RPM file."
for tool in rpm rpm2cpio cpio modinfo; do
  command -v "$tool" >/dev/null || die "Missing required tool: $tool."
done
stage="$(mktemp -d)"
trap 'rm -rf -- "$stage"' EXIT
artifact="$stage/$package.rpm"
cp -- "$input" "$artifact"

[[ "$(rpm -qp --qf '%{NAME} %{ARCH}' -- "$artifact")" == "$package x86_64" ]] ||
  die "The file is not the x86_64 BC250 dynamic UMA kmod."
rpm -qp --requires -- "$artifact" | grep -Fx "kernel-core = ${kernel%.x86_64}" >/dev/null ||
  die "The RPM is not pinned to the running kernel."
module="/usr/lib/modules/$kernel/updates/amdgpu.ko"
expected="$(printf '%s\n' /etc/depmod.d/bc250-amdgpu.conf "$module" | sort)"
[[ "$(rpm -qpl -- "$artifact" | sort)" == "$expected" ]] ||
  die "The RPM has unexpected files. Select the kmod built from the reviewed source."
rpm2cpio "$artifact" | cpio --quiet -i --to-stdout ".${module}" >"$stage/amdgpu.ko"
[[ "$(modinfo -F name "$stage/amdgpu.ko")" == amdgpu &&
   "$(modinfo -F vermagic "$stage/amdgpu.ko")" == "$kernel "* ]] ||
  die "The module itself does not target the running kernel."
modinfo -p "$stage/amdgpu.ko" | grep '^cyan_skillfish_dynamic_uma:' >/dev/null ||
  die "The module is missing the dynamic UMA parameter."
if [[ -d /sys/firmware/efi ]]; then
  command -v mokutil >/dev/null || die "mokutil is required to check Secure Boot before staging a boot module."
  secure_boot="$(mokutil --sb-state 2>&1 || true)"
  case "$secure_boot" in
    *"SecureBoot enabled"*)
      [[ -n "$(modinfo -F signer "$stage/amdgpu.ko")" ]] ||
        die "Secure Boot is enabled and the module is unsigned. Use a module signed with an enrolled key."
      ;;
    *"SecureBoot disabled"*|*"doesn't support Secure Boot"*|*"does not support Secure Boot"*) ;;
    *) die "Could not establish the Secure Boot state: ${secure_boot:-empty output}" ;;
  esac
fi

sha256sum "$artifact"
sudo rpm-ostree install "$artifact"
if [[ "$regenerate" != yes ]]; then
  echo "== Regenerating the initramfs for the staged UMA module =="
  if ! sudo rpm-ostree initramfs --enable; then
    if sudo rpm-ostree uninstall "$package"; then
      die "Initramfs setup failed. The pending UMA package was removed."
    fi
    die "Initramfs setup failed and the pending UMA package could not be removed. Check rpm-ostree status before rebooting."
  fi
fi
echo "Installation staged. Keep the previous deployment available in the boot menu, then reboot to test."
