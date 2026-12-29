#!/usr/bin/env bash
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=../common/common.sh
source "$SCRIPT_DIR/../common/common.sh"
# shellcheck source=../common/aur.sh
source "$SCRIPT_DIR/../common/aur.sh"
parse_component "$@"

runtime_packages=(
  python-pip openssl
  python python-pyqt6 qt6-svg python-psutil git pciutils libdrm
  vulkan-tools mesa-utils polkit kmod curl ca-certificates tar zstd
  jq base-devel fakeroot debugedit
)
bc250_fit_packages_to_interface runtime_packages

# Only what is missing, and never the whole system on the way. This step used
# to run ``pacman -Syu`` even when every package was installed: on a CachyOS
# board it upgraded 22 packages including the kernel, removed the running
# kernel's modules and headers, and the fan PWM step right after it failed.
# Arch supports installing from the local database without refreshing it; a
# full update is the fallback only when that database cannot provide a
# missing package, because refreshing without upgrading is a partial upgrade.
install_runtime() {
  bold "${BC250_OS_LABEL:-Arch family}: installing BC250 runtime dependencies"
  local missing=() running_kernel install_log status
  mapfile -t missing < <(pacman -T "${runtime_packages[@]}" 2>/dev/null || true)
  if ((${#missing[@]} == 0)); then
    info "Every runtime package is already installed; the system was not updated."
  else
    info "Installing only what is missing (no system update): ${missing[*]}"
    install_log="$(mktemp)"
    if as_root pacman -S --needed --noconfirm "${missing[@]}" 2>&1 | tee "$install_log"; then
      rm -f "$install_log"
    else
      status=$?
      # A rejected password, a lock or a failed signature is not a stale mirror.
      # Never turn those failures into an unattended full system upgrade.
      if ! grep -Eqi 'target not found:|failed retrieving file .*404|requested URL returned error: 404' "$install_log"; then
        rm -f "$install_log"
        return "$status"
      fi
      rm -f "$install_log"
      warn "The local package database could not provide: ${missing[*]}"
      warn "Arch installs only from an up-to-date database, so this needs a full system update."
      running_kernel="$(bc250_running_kernel_release)"
      as_root pacman -Syu --needed --noconfirm "${missing[@]}"
      if bc250_running_kernel_replaced "$running_kernel"; then
        warn "The update replaced the running kernel ($running_kernel)."
        warn "Reboot before preparing kernel modules such as the fan PWM driver."
      fi
    fi
  fi
  verify_command python3
  verify_command git
  verify_command makepkg
  verify_command fakeroot
  verify_command jq
}

install_governor() {
  # AUR helpers compare the installed package with the current PKGBUILD and
  # update it when needed. --needed keeps an already-current build idempotent.
  # The AUR package builds Cyan with Rust; the reviewed official release that
  # Prepare installs right after this step brings its own binary, unit,
  # D-Bus policy and default configuration. A failed build (a mirror that
  # answered 404 for rust, in one report) must not stop that.
  local aur_status=0 saved_err_trap
  saved_err_trap="$(trap -p ERR)"
  trap - ERR
  set +e
  (set -e; install_aur_package cyan-skillfish-governor-smu)
  aur_status=$?
  set -e
  eval "$saved_err_trap"
  hash -r
  if [[ "$aur_status" -ne 0 ]]; then
    warn "The AUR cyan-skillfish-governor-smu build failed (exit $aur_status); the reviewed official Cyan release is installed next instead"
    return 0
  fi
  verify_command cyan-skillfish-governor-smu
}

# Build a normal pacman package when a derivative (notably Artix) does not
# expose stress in its enabled repositories. Keep stress-ng separate: the CPU
# detector requires the original stress command-line interface.
install_stress_from_source() (
  require_user_build
  ensure_arch_build_toolchain
  export_parallel_build_env
  local build_dir
  build_dir="$(mktemp -d "${TMPDIR:-/tmp}/bc250-stress.XXXXXX")"
  trap 'rm -rf -- "$build_dir"' EXIT
  cat >"$build_dir/PKGBUILD" <<'PKGBUILD'
pkgname=stress
pkgver=1.0.7
pkgrel=1
pkgdesc='Tool for imposing load on computer systems'
arch=('x86_64' 'aarch64')
url='https://github.com/resurrecting-open-source-projects/stress'
license=('GPL-2.0-or-later')
depends=('glibc')
source=("$url/releases/download/$pkgver/$pkgname-$pkgver.tar.gz")
sha256sums=('80d966622c4e8d0981f64f56c06a191ef7c9a32c2660b3b957ef7f014dfd78cd')
build() {
  cd "$srcdir/$pkgname-$pkgver"
  ./configure --prefix=/usr
  make
}
check() {
  cd "$srcdir/$pkgname-$pkgver"
  make check
}
package() {
  cd "$srcdir/$pkgname-$pkgver"
  make DESTDIR="$pkgdir" install
}
PKGBUILD
  cd "$build_dir"
  run makepkg --cleanbuild --clean --syncdeps --install --needed --noconfirm
)

install_stress() {
  if have stress; then
    verify_command stress
    return 0
  fi
  if pacman -Si stress >/dev/null 2>&1; then
    # A failed repository install (network, signature, etc.) must remain an
    # error rather than silently switching to a source build.
    as_root pacman -S --needed --noconfirm stress
  else
    warn "stress is absent from enabled repositories; building upstream 1.0.7 as a pacman package."
    install_stress_from_source
  fi
  hash -r
  verify_command stress
}

install_sensors() {
  as_root pacman -S --needed --noconfirm lm_sensors
  verify_command sensors
}

# umr links against LLVM. When the distribution moves to a new LLVM, a umr that
# was built here (AUR) stays installed and stops starting, and "it is
# installed" is no longer a reason to leave it alone. The package that
# provides it, in the order the AUR names them, is what has to be built again.
rebuild_broken_umr() {
  local package
  if pacman -Qq umr-git >/dev/null 2>&1; then
    package=umr-git
  else
    package=umr
  fi
  warn "UMR is installed but does not start: a library it was built against was replaced (for example CachyOS moving to LLVM 23)."
  warn "Rebuilding $package against the libraries that are installed now."
  install_aur_package "$package" rebuild || true
  hash -r
  if ! binary_runs umr; then
    error "UMR still does not start after rebuilding it:"
    ldd "$(command -v umr)" 2>&1 | grep 'not found' | sed 's/^/  /' >&2 || true
    return 1
  fi
}

install_umr() {
  if [[ "${BC250_FORCE_UMR_FALLBACK:-0}" != "1" ]] && have umr; then
    if binary_runs umr; then
      info "UMR already installed: $(command -v umr)"
      return 0
    fi
    rebuild_broken_umr
    return
  fi
  if ! as_root pacman -S --needed --noconfirm umr; then
    warn "umr is not available from pacman; trying AUR"
    if ! install_aur_package umr; then
      warn "AUR installation did not provide UMR; trying the BC250 live-manager fallback"
    fi
  fi
  if { [[ "${BC250_FORCE_UMR_FALLBACK:-0}" == "1" ]] || ! have umr; } && [[ -n "${BC250_CU_MANAGER_SCRIPT:-}" && -x "${BC250_CU_MANAGER_SCRIPT}" ]]; then
    warn "Package installation did not provide UMR; trying bc250-cu-live-manager fallback"
    run "${BC250_CU_MANAGER_SCRIPT}" install-umr
  fi
  hash -r
  verify_command umr
}

check_runtime() { verify_command python3; verify_command openssl; verify_command git; verify_command lspci; verify_authorization; verify_command jq; verify_python_runtime; }
check_governor() { verify_command cyan-skillfish-governor-smu; }
check_stress() { verify_command stress; }
check_sensors() { verify_command sensors; }
check_umr() {
  verify_command umr || return 1
  binary_runs umr || { error "umr is installed but does not start: a library it needs is missing. Prepare UMR again to rebuild it."; return 1; }
}
plan_runtime() { plan_packages runtime pacman "${runtime_packages[@]}"; }
plan_governor() { plan_packages governor aur cyan-skillfish-governor-smu; }
plan_stress() {
  if have stress || pacman -Si stress >/dev/null 2>&1; then
    plan_packages stress pacman stress
  else
    plan_packages stress makepkg "stress 1.0.7 (checksummed upstream source)"
  fi
}
plan_sensors() { plan_packages sensors pacman lm_sensors; }
plan_umr() { plan_packages umr pacman/aur umr; }

print_credits
component_action runtime install_runtime check_runtime plan_runtime
component_action governor install_governor check_governor plan_governor
component_action stress install_stress check_stress plan_stress
component_action sensors install_sensors check_sensors plan_sensors
component_action umr install_umr check_umr plan_umr

finish_operation "Arch-family"
