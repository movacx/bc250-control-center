#!/usr/bin/env bash
set -Eeuo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=steamos-root.sh
source "$SCRIPT_DIR/steamos-root.sh"

cleanup_cyan_root() {
  local status=$?
  trap - EXIT
  if bc250_steamos_restore_root "$status"; then exit 0; else exit $?; fi
}
trap cleanup_cyan_root EXIT

# Install the reviewed, checksummed Cyan SMU release, unmodified, as a
# reversible init-service override whenever Control Center prepares Cyan. The
# official release binary is used wherever it runs; a host whose C library is
# older than the one it was built against gets the same reviewed commit built
# from source, still unmodified. Compatibility switches are user-controlled:
# updates validate but never overwrite gpu.set-method, gpu-usage.method,
# gpu-usage.fix-metrics, or gpu-usage.fix-freq.

SOURCE_DIR="${1:-}"
SERVICE="cyan-skillfish-governor-smu.service"
CONFIG="/etc/cyan-skillfish-governor-smu/config.toml"
target_family="${BC250_CYAN_TARGET_FAMILY:-unknown}"
MANAGED_BINARY="/usr/local/bin/cyan-skillfish-governor-smu"
DROPIN_DIR="/etc/systemd/system/${SERVICE}.d"
DROPIN="${DROPIN_DIR}/90-bc250-control-center-upstream.conf"
OPENRC_SERVICE="/etc/init.d/cyan-skillfish-governor-smu"
STATE_DIR="/var/lib/bc250-control-center/cyan-governor"
FALLBACK_UNIT="/usr/local/lib/systemd/system/${SERVICE}"
FALLBACK_UNIT_MARKER="${STATE_DIR}/managed-fallback-unit"
DBUS_POLICY="/etc/dbus-1/system.d/com.cyanskillfish.Governor.conf"
PERFORMANCE_MODE="/usr/local/bin/cyan-skillfish-performance-mode"
# Atomic desktops may have /usr/local itself on the read-only deployment.
# Use its persistent backing directory directly, retaining the usual SELinux
# labeling and leaving the distribution-managed /usr tree untouched.
if [[ "$target_family" == "bazzite" ]]; then
  MANAGED_BINARY="/var/usrlocal/bin/cyan-skillfish-governor-smu"
  PERFORMANCE_MODE="/var/usrlocal/bin/cyan-skillfish-performance-mode"
  FALLBACK_UNIT="/etc/systemd/system/${SERVICE}"
fi
# v0.4.15: upstream's unit binds Cyan to this device, which only its udev rule
# creates once amdgpu has registered the GPU.
GPU_DEVICE_UNIT="dev-cyan_skillfish_gpu.device"
UDEV_RULE_NAME="70-cyan-skillfish-governor.rules"
# Where udev reads rules; the first one is where a missing rule is added.
UDEV_RULE_DIRS=(/etc/udev/rules.d /run/udev/rules.d /usr/lib/udev/rules.d /lib/udev/rules.d)
UDEV_RULE="${UDEV_RULE_DIRS[0]}/${UDEV_RULE_NAME}"
REPOSITORY="https://github.com/filippor/cyan-skillfish-governor"
MARKER="GPU frequency fix enabled"
REVIEWED_RELEASE_TAG="v0.4.15"
REVIEWED_COMMIT="34cea69cdf617d1ad05edc71c4c61df501a13c8e"
REVIEWED_ARCHIVE_SHA256="69e6a9eb485cce7db98a7e03189d68c30b987dbcac6e810c428ea170778f0822"
# The official release binary needs this C library or newer (GLIBC_2.39 is the
# newest symbol version it imports): Debian 12 and Ubuntu 22.04 are older.
RELEASE_MIN_GLIBC="2.39"
# Left by releases before 1.21.2, which built Cyan with a Control Center patch.
LEGACY_STATE_FILES=(runtime-revision upstream-commit patcher-sha256 binary-sha256)

info() { printf '[INFO] %s\n' "$*"; }
error() { printf '[ERROR] %s\n' "$*" >&2; }
have() { command -v "$1" >/dev/null 2>&1; }
is_openrc() {
  [[ -f /run/openrc/softlevel ]] && have openrc-run && have rc-service && have rc-update
}

as_root() {
  if [[ ${EUID:-$(id -u)} -eq 0 ]]; then
    "$@"
  elif have sudo; then
    sudo "$@"
  elif [[ "${BC250_TERMINAL_AUTH:-0}" != "1" ]] && have pkexec; then
    pkexec "$@"
  else
    die "Administrator authentication is required for: $*"
  fi
}

die() {
  error "$*"
  exit 61
}

supports_frequency_fix() {
  local binary="$1"
  [[ -f "$binary" ]] && LC_ALL=C grep -aFq "$MARKER" "$binary"
}

# A configuration left by an older Cyan package can lack switches the reviewed
# release needs: without [dbus] enabled the governor runs with no D-Bus
# controls, and without fix-freq or [gpu] the verification refused it. Only a missing
# key is added, with upstream's default-config.toml value; a value the user
# set is never changed.
complete_missing_switches() {
  [[ -f "$CONFIG" ]] || return 0
  local completed
  completed="$(mktemp /tmp/bc250-cyan-config.XXXXXX)"
  if python3 - "$CONFIG" "$completed" <<'PY'
import re, sys, tomllib
source, target = sys.argv[1], sys.argv[2]
text = open(source, encoding="utf-8").read()
# Older Control Center versions appended [gpu-usage] once per missing key.
# Recover only those flat compatibility tables; never guess conflicting values
# or merge safe-point arrays. Validate the entire result before publishing it.
lines = text.splitlines(keepends=True)
blocks = []
for index, value in enumerate(lines):
    if re.match(r"^[ \t]*\[", value):
        blocks.append(index)
blocks.append(len(lines))
groups = {}
for start, end in zip(blocks, blocks[1:]):
    header = re.fullmatch(r"[ \t]*\[(gpu-usage|gpu_usage)\][ \t]*(?:#.*)?", lines[start].rstrip("\r\n"))
    if header:
        groups.setdefault(header[1], []).append((start, end))
replacements = {}
removed = set()
repaired = False
for section, chunks in groups.items():
    if len(chunks) < 2:
        continue
    merged, values = [], {}
    for start, end in chunks:
        for line in lines[start + 1:end]:
            if not line.strip() or line.lstrip().startswith("#"):
                merged.append(line)
                continue
            entry = tomllib.loads(line)
            if len(entry) != 1 or not set(entry) <= {"fix-metrics", "fix-freq", "fix_freq", "method", "temp-read", "temp_read", "flush-every"}:
                raise SystemExit(f"Cannot safely repair duplicate [{section}] table")
            key, value = next(iter(entry.items()))
            canonical = key.replace("_", "-")
            if canonical in values:
                previous = values[canonical]
                if type(previous) is not type(value) or previous != value:
                    raise SystemExit(f"Conflicting [{section}] {key}; correct the duplicate values before retrying")
                continue
            values[canonical] = value
            merged.append(line if line.endswith("\n") else line + "\n")
    first = chunks[0][0]
    replacements[first] = lines[first].rstrip("\r\n") + "\n" + "".join(merged)
    for start, end in chunks:
        removed.update(range(start, end))
    repaired = True
text = "".join(replacements.get(index, "" if index in removed else line) for index, line in enumerate(lines))
# The same key twice inside one table stops every TOML reader, the governor
# included. An identical repeat loses nothing, so it is dropped; a repeat with
# another value is the owner's choice and is left for them (R-7850733e, R-911909d3).
kept, section, values = [], "", {}
for line in text.splitlines(keepends=True):
    header = re.fullmatch(r"[ \t]*\[([^\[\]]+)\][ \t]*(?:#.*)?", line.rstrip("\r\n"))
    if header:
        section, values = header[1].strip(), {}
    elif section in {"gpu-usage", "gpu_usage"} and re.match(r"[ \t]*[A-Za-z0-9_-]+[ \t]*=", line):
        entry = tomllib.loads(line.strip() + "\n")
        key, value = next(iter(entry.items()))
        canonical = key.replace("_", "-")
        if canonical in values:
            previous = values[canonical]
            if type(previous) is not type(value) or previous != value:
                raise SystemExit(f"Conflicting [{section}] {key}; correct the duplicate values before retrying")
            repaired = True
            continue
        values[canonical] = value
    kept.append(line)
text = "".join(kept)
config = tomllib.loads(text)
# (section names, key names, line written when it is missing)
wanted = (
    (("gpu-usage", "gpu_usage"), ("fix-metrics",), "fix-metrics = true"),
    (("gpu-usage", "gpu_usage"), ("fix-freq", "fix_freq"), "fix-freq = false"),
    (("gpu",), ("set-method",), 'set-method = "smu"'),
    (("dbus",), ("enabled",), "enabled = true"),
)
added = ["repaired duplicate compatibility entries"] if repaired else []
for sections, keys, line in wanted:
    present = next((name for name in sections if isinstance(config.get(name), dict)), None)
    if present is not None and any(key in config[present] for key in keys):
        continue
    if present is None:
        text = text.rstrip("\n") + f"\n\n[{sections[0]}]\n{line}\n"
    else:
        header = re.compile(rf"^[ \t]*\[{re.escape(present)}\][ \t]*(#.*)?$", re.M)
        match = header.search(text)
        if match is None:
            raise SystemExit(f"cannot place {line!r} in [{present}]")
        text = text[:match.end()] + "\n" + line + text[match.end():]
    added.append(f"[{present or sections[0]}] {line}")
    # The next switch can belong to the section just written.
    config = tomllib.loads(text)
if not added:
    raise SystemExit(3)
tomllib.loads(text)
open(target, "w", encoding="utf-8").write(text)
print("; ".join(added))
PY
  then
    info "Cyan configuration repaired; existing compatibility values and safe-points preserved"
    as_root install -m 0644 "$completed" "$CONFIG"
  fi
  rm -f -- "$completed"
}

# A failed check says so as an [ERROR] line: a bare SystemExit message was not
# recognised as the cause, so the terminal went looking in the last lines of the
# log and reported a D-Bus fault for a configuration problem (R-df49405e).
validate_compatibility_switches() {
  local output
  if output="$(validate_compatibility_switches_python 2>&1)"; then
    return 0
  fi
  error "Cyan configuration is not usable: $(printf '%s\n' "$output" | tail -n 1) ($CONFIG)"
  return 1
}

validate_compatibility_switches_python() {
  python3 - "$CONFIG" <<'PY'
import sys, tomllib
with open(sys.argv[1], "rb") as handle:
    config = tomllib.load(handle)
usage = config.get("gpu-usage", config.get("gpu_usage"))
gpu = config.get("gpu")
if not isinstance(usage, dict) or not isinstance(gpu, dict):
    raise SystemExit("Cyan config requires [gpu-usage] and [gpu] sections")
if not isinstance(usage.get("fix-metrics"), bool):
    raise SystemExit("gpu-usage.fix-metrics must be true or false")
frequency_fix = usage.get("fix-freq", usage.get("fix_freq"))
if not isinstance(frequency_fix, bool):
    raise SystemExit("gpu-usage.fix-freq must be true or false")
if usage.get("method", "busy-flag") not in {"busy-flag", "process", "kernel"}:
    raise SystemExit("gpu-usage.method must be busy-flag, process or kernel")
if gpu.get("set-method", "smu") not in {"smu", "kernel"}:
    raise SystemExit("gpu.set-method must be smu or kernel")
PY
}

require_source_checkout() {
  [[ -d "$SOURCE_DIR/.git" ]] || die "Cyan source directory is missing or not a Git checkout: $SOURCE_DIR"
  [[ -f "$SOURCE_DIR/src/gpu_frequency_fix.rs" ]] ||
    die "The official Cyan checkout does not contain src/gpu_frequency_fix.rs"
  LC_ALL=C grep -Fq 'GPU frequency fix enabled' "$SOURCE_DIR/src/main.rs" ||
    die "The checked-out SMU branch does not contain the GPU frequency-reporting fix"
  local head dirty
  head="$(git -C "$SOURCE_DIR" rev-parse HEAD 2>/dev/null || true)"
  [[ "$head" == "$REVIEWED_COMMIT" ]] ||
    die "Cyan checkout is not the reviewed commit $REVIEWED_COMMIT (found ${head:-unknown})"
  # The reviewed commit is only meaningful if Cargo sees that exact tree.
  # checkout --force resets tracked files, but Git deliberately leaves
  # untracked files behind; an old .cargo/config.toml or build helper could
  # otherwise influence the privileged runtime build without changing HEAD.
  dirty="$(git -C "$SOURCE_DIR" status --porcelain --untracked-files=all 2>/dev/null || true)"
  [[ -z "$dirty" ]] ||
    die "Cyan checkout contains local/untracked files before the reviewed patch; clean the source tree and retry"
}

prepare_native_build_tools() {
  # Native builds link against the target distro's libc, not Fedora's libc.
  # Never replace a user's Rust toolchain if it already exists.  Ubuntu 24.04
  # (and therefore Mint 22.x) ships Rust 1.75, while the reviewed Cyan source
  # requires Rust 1.88 or newer.  In that case rustup provides a user-scoped,
  # pinned toolchain; do not change the system Rust package or rustup's global
  # default toolchain.
  local rust_packages=()
  if ! have cargo || ! have rustc; then
    case "$target_family" in
      arch|cachyos|manjaro|steamos) rust_packages=(rust) ;;
      fedora) rust_packages=(cargo rust) ;;
      *) rust_packages=(cargo rustc) ;;
    esac
  fi
  if ! have cc || ! have pkg-config || ! pkg-config --exists libdrm libdrm_amdgpu || ((${#rust_packages[@]})); then
    case "$target_family" in
      arch|cachyos|manjaro)
        # Never start with a full system update: on CachyOS it replaces the
        # running kernel (see arch/prepare-dependencies.sh). Update only when
        # the local database cannot provide the packages.
        as_root pacman -S --needed --noconfirm base-devel libdrm "${rust_packages[@]}" ||
          as_root pacman -Syu --needed --noconfirm base-devel libdrm "${rust_packages[@]}" ;;
      steamos)
        as_root pacman -S --needed --noconfirm base-devel libdrm "${rust_packages[@]}" ;;
      debian|ubuntu)
        as_root apt-get update
        as_root apt-get install -y build-essential pkg-config libdrm-dev "${rust_packages[@]}" ;;
      fedora)
        as_root dnf install -y gcc pkgconf-pkg-config libdrm-devel "${rust_packages[@]}" ;;
      *) die "No reviewed native Cyan build route for $target_family" ;;
    esac
  fi
  have cargo && have rustc || die "Cyan requires Cargo and Rust 1.88 or newer"
  if cyan_rust_is_supported; then
    return 0
  fi
  # A rustup-provided rustc/cargo (for example the Arch/CachyOS "rustup"
  # package, which a previous AUR build may have pulled in as a makedepend)
  # is only a shim: without a configured default toolchain it prints nothing
  # useful and fails.  Treat both "too old" and "no toolchain" the same way.
  case "$target_family" in
    debian|ubuntu)
      info "The distribution Rust toolchain is too old; installing rustup"
      as_root apt-get update
      as_root apt-get install -y rustup ;;
  esac
  if have rustup; then
    info "Installing the pinned user Rust 1.88.0 toolchain"
    rustup toolchain install 1.88.0 --profile minimal ||
      die "Could not install the user Rust 1.88.0 toolchain; verify network access and retry"
    export PATH="${CARGO_HOME:-$HOME/.cargo}/bin:$PATH"
    # Select this toolchain only for the current preparation process.  This
    # works even when the user has never configured a rustup default, while
    # preserving any default toolchain they already use elsewhere.
    export RUSTUP_TOOLCHAIN=1.88.0
  else
    die "Cyan requires Rust >= 1.88, but $(rustc --version 2>/dev/null || echo 'no usable toolchain') is installed. Update the user toolchain and retry; the existing governor was not replaced."
  fi
  cyan_rust_is_supported ||
    die "Rust 1.88.0 was not selected after installation; the existing governor was not replaced."
}

cyan_rust_is_supported() {
  have rustc || return 1
  local version
  version="$(rustc --version 2>/dev/null)" || return 1
  python3 - "$version" <<'PY'
import re, sys
match = re.match(r"rustc (\d+)\.(\d+)\.(\d+)", sys.argv[1])
if not match or tuple(map(int, match.groups())) < (1, 88, 0):
    raise SystemExit(1)
PY
}

build_upstream_source() (
  # The reviewed commit, built as upstream builds it, for a C library too old
  # for the official binary. Nothing in the source is changed.
  local workdir source_copy binary version
  [[ ${EUID:-$(id -u)} -ne 0 ]] || die "Run preparation as your desktop user; only installation uses administrator privileges"
  [[ "$target_family" != "bazzite" ]] || die "This Bazzite deployment's C library is older than the official Cyan release needs"
  prepare_native_build_tools
  have git || die "git is required to materialize the reviewed Cyan source tree"
  have tar || die "tar is required to materialize the reviewed Cyan source tree"

  # Never build in the user's checkout: an exact git-archive copy of the
  # reviewed commit keeps repeated Prepare runs idempotent and the checkout
  # clean and auditable.
  workdir="$(mktemp -d /tmp/bc250-cyan-build.XXXXXX)"
  trap 'rm -rf -- "$workdir"' EXIT
  source_copy="$workdir/source"
  mkdir -p "$source_copy" "$workdir/output"
  git -C "$SOURCE_DIR" archive --format=tar "$REVIEWED_COMMIT" | tar -xf - -C "$source_copy" ||
    die "The reviewed Cyan source tree could not be materialized"

  info "This C library is older than ${RELEASE_MIN_GLIBC}: building the official Cyan ${REVIEWED_RELEASE_TAG} source, unmodified"
  (
    cd "$source_copy"
    # Upstream's build.rs reads this variable for the version it reports, as
    # its own release builds do.
    CARGO_TARGET_DIR="$workdir/output" \
    CYAN_SKILLFISH_GOVERNOR_VERSION="$REVIEWED_RELEASE_TAG" \
      cargo build --locked --release
  ) || die "The Cyan build failed; the existing governor was not replaced"

  binary="$workdir/output/release/cyan-skillfish-governor-smu"
  [[ -x "$binary" ]] || die "The Cyan build did not produce a governor binary"
  supports_frequency_fix "$binary" ||
    die "The Cyan build lacks the upstream GPU frequency-reporting fix"
  version="$($binary --version 2>&1 || true)"; version="${version%%$'\n'*}"
  [[ "$version" == *"${REVIEWED_RELEASE_TAG}"* ]] ||
    die "The built binary version does not match ${REVIEWED_RELEASE_TAG}: ${version}"
  stage_managed_binary "$binary" "$REVIEWED_RELEASE_TAG" "source build of ${REVIEWED_COMMIT}"
)

forget_legacy_runtime() {
  # A runtime built by an older Control Center with its own patch: the state
  # it left describes a binary that is about to be replaced.
  local name
  for name in "${LEGACY_STATE_FILES[@]}"; do
    [[ -e "$STATE_DIR/$name" ]] && as_root rm -f -- "$STATE_DIR/$name"
  done
  return 0
}

ensure_managed_dropin() (
  is_openrc && return 0
  local workdir
  workdir="$(mktemp -d /tmp/bc250-cyan-unit.XXXXXX)"
  trap 'rm -rf -- "$workdir"' EXIT
  # Older Bazzite installs can have the current binary and an obsolete ExecStart.
  printf '%s\n' \
    '# Managed by BC250 Control Center. The distro package and TOML are preserved.' \
    '[Service]' \
    'ExecStart=' \
    "ExecStart=$MANAGED_BINARY $CONFIG" >"$workdir/override.conf"
  if ! cmp -s "$workdir/override.conf" "$DROPIN"; then
    as_root install -d -m 0755 "$DROPIN_DIR"
    as_root install -m 0644 "$workdir/override.conf" "$DROPIN"
    as_root systemctl daemon-reload
  fi
)

stage_managed_binary() (
  # Install the checked binary as the one the service runs, keeping the
  # distribution package and the TOML exactly as they are.
  local binary="$1" release_tag="$2" origin="$3" workdir config_before=""
  workdir="$(mktemp -d /tmp/bc250-cyan-stage.XXXXXX)"
  trap 'rm -rf -- "$workdir"' EXIT
  if [[ -f "$CONFIG" ]]; then
    config_before="$(sha256sum "$CONFIG" | awk '{print $1}')"
  fi
  as_root install -D -m 0755 "$binary" "$MANAGED_BINARY"
  as_root install -d -m 0755 "$STATE_DIR"
  ensure_managed_dropin
  printf '%s\n' "$release_tag" >"$workdir/release"
  printf '%s\n' "$REPOSITORY/tree/smu ($origin)" >"$workdir/source"
  as_root install -m 0644 "$workdir/release" "$STATE_DIR/release"
  as_root install -m 0644 "$workdir/source" "$STATE_DIR/source"
  forget_legacy_runtime
  ensure_base_installation "$MANAGED_BINARY"
  if [[ -n "$config_before" ]]; then
    [[ "$(sha256sum "$CONFIG" | awk '{print $1}')" == "$config_before" ]] ||
      die "The governor TOML changed during the binary update"
  fi
  supports_frequency_fix "$MANAGED_BINARY" ||
    die "The installed Cyan binary failed the frequency-fix capability check"
  info "Cyan ${release_tag} staged (${origin}); the existing TOML and service enable state were preserved"
)
ensure_base_installation() (
  local binary="$1" workdir load_state
  [[ -x "$binary" ]] || die "The Cyan governor binary is unavailable: $binary"
  [[ -f "$SOURCE_DIR/default-config.toml" ]] ||
    die "The official Cyan checkout does not contain default-config.toml"
  [[ -f "$SOURCE_DIR/com.cyanskillfish.Governor.conf" ]] ||
    die "The official Cyan checkout does not contain its D-Bus policy"
  workdir="$(mktemp -d /tmp/bc250-cyan-base.XXXXXX)"
  trap 'rm -rf -- "$workdir"' EXIT

  # Never replace a user's governor configuration.  A default is installed
  # only when the package/archive left no configuration at all.
  if [[ ! -f "$CONFIG" ]]; then
    info "Installing the missing official Cyan default configuration"
    as_root install -D -m 0644 "$SOURCE_DIR/default-config.toml" "$CONFIG"
  fi
  if [[ ! -f "$DBUS_POLICY" ]]; then
    info "Installing the missing official Cyan D-Bus policy"
    as_root install -D -m 0644 "$SOURCE_DIR/com.cyanskillfish.Governor.conf" "$DBUS_POLICY"
  fi
  # D-Bus does not necessarily rescan policy files immediately when a new
  # policy is dropped into /etc/dbus-1/system.d.  A fresh SteamOS install can
  # therefore start Cyan successfully while the bus still rejects ownership of
  # com.cyanskillfish.Governor.  Upstream's own installer explicitly reloads
  # the system-bus configuration after installing this policy, so mirror that
  # contract here before the service can be enabled from the GUI.
  grep -Fq '<allow own="com.cyanskillfish.Governor"/>' "$DBUS_POLICY" ||
    die "The installed Cyan D-Bus policy does not authorize com.cyanskillfish.Governor"
  if have busctl; then
    info "Reloading the system D-Bus policy for Cyan"
    as_root busctl --system call org.freedesktop.DBus /org/freedesktop/DBus       org.freedesktop.DBus ReloadConfig >/dev/null
  else
    die "busctl is required to reload the Cyan D-Bus policy"
  fi
  # Refreshed, not only added: /usr/local/bin shadows a package's /usr/bin
  # copy, and v0.4.15 fixed performance mode staying on after a wrapped
  # command exits.
  if [[ -f "$SOURCE_DIR/tools/cyan-skillfish-performance-mode" ]] &&
     ! cmp -s "$SOURCE_DIR/tools/cyan-skillfish-performance-mode" "$PERFORMANCE_MODE"; then
    as_root install -D -m 0755 "$SOURCE_DIR/tools/cyan-skillfish-performance-mode" "$PERFORMANCE_MODE"
  fi

  if is_openrc; then
    if [[ ! -f "$OPENRC_SERVICE" ]]; then
      info "Installing the BC250 OpenRC Cyan service"
      printf '%s\n' \
        '#!/sbin/openrc-run' \
        '# Managed by BC250 Control Center (OpenRC)' \
        'description="Cyan Skillfish GPU Governor"' \
        "command=$binary" \
        "command_args=$CONFIG" \
        'command_background=yes' \
        'pidfile=/run/cyan-skillfish-governor-smu.pid' \
        '' \
        'depend() {' \
        '  need dbus' \
        '  after localmount' \
        '}' >"$workdir/openrc-service"
      as_root install -D -m 0755 "$workdir/openrc-service" "$OPENRC_SERVICE"
    fi
    # Preparation installs a reviewed binary/configuration, but it must not
    # silently make an optional governor persistent.  GPU control activates
    # it through the protected OpenRC service helper after the user requests
    # that action explicitly.
    return 0
  fi

  load_state="$(systemctl show "$SERVICE" -p LoadState --value 2>/dev/null || true)"
  if [[ "$load_state" == "masked" ]]; then
    info "Removing the stale Cyan service mask; the service remains disabled"
    as_root systemctl unmask "$SERVICE"
    as_root systemctl daemon-reload
    load_state="$(systemctl show "$SERVICE" -p LoadState --value 2>/dev/null || true)"
  fi
  if [[ "$load_state" == "not-found" || -z "$load_state" ]]; then
    info "Installing the missing official Cyan systemd service"
    printf '%s\n' \
      '[Unit]' \
      'Description=Cyan Skillfish GPU Governor' \
      'Conflicts=cyan-skillfish-governor.service cyan-skillfish-governor-tt.service oberon-governor.service' \
      '' \
      '[Service]' \
      "ExecStart=$binary $CONFIG" \
      'ManagedOOMPreference=avoid' \
      'OOMScoreAdjust=-1000' \
      'Restart=on-failure' \
      'RestartSec=5' \
      '' \
      '[Install]' \
      'WantedBy=default.target' >"$workdir/service"
    as_root install -D -m 0644 "$workdir/service" "$FALLBACK_UNIT"
    printf '%s\n' "$FALLBACK_UNIT" >"$workdir/managed-fallback-unit"
    as_root install -D -m 0644 "$workdir/managed-fallback-unit" "$FALLBACK_UNIT_MARKER"
    as_root systemctl daemon-reload
  fi

  systemctl cat "$SERVICE" >/dev/null 2>&1 ||
    die "The Cyan systemd service is still unavailable after repair"
  ensure_gpu_device_unit
)

ensure_gpu_device_unit() {
  # Upstream's v0.4.15 unit (Debian package, AUR, COPR, its install.sh) has
  # BindsTo=dev-cyan_skillfish_gpu.device. That device exists only through
  # upstream's udev rule, and only after udev has seen the GPU with the rule
  # in place: pacman runs no trigger, so an AUR update leaves Cyan unable to
  # start until the next boot. Control Center's own fallback unit has no
  # BindsTo, and then nothing here runs.
  local candidate found=0
  systemctl show "$SERVICE" -p BindsTo --value 2>/dev/null | grep -qw "$GPU_DEVICE_UNIT" || return 0
  for candidate in "${UDEV_RULE_DIRS[@]}"; do
    [[ -f "$candidate/$UDEV_RULE_NAME" ]] && found=1
  done
  if ! have udevadm; then
    info "udevadm is unavailable; Cyan starts once the GPU device appears at the next boot"
    return 0
  fi
  if [[ "$found" -eq 0 ]]; then
    [[ -f "$SOURCE_DIR/$UDEV_RULE_NAME" ]] ||
      die "The Cyan service needs ${UDEV_RULE_NAME}, and the reviewed checkout does not contain it"
    info "Installing the official Cyan udev rule its service depends on"
    as_root install -D -m 0644 "$SOURCE_DIR/$UDEV_RULE_NAME" "$UDEV_RULE"
    as_root udevadm control --reload-rules
  fi
  if ! systemctl is-active --quiet "$GPU_DEVICE_UNIT"; then
    as_root udevadm trigger --action=change --subsystem-match=drm || true
    as_root udevadm settle --timeout=30 || true
  fi
  systemctl is-active --quiet "$GPU_DEVICE_UNIT" ||
    info "The BC-250 GPU device is not registered yet; Cyan starts once amdgpu has registered it"
  return 0
}

install_release() (
  local release_tag="$1"
  local archive_name base_url workdir extracted binary version actual_sha256
  archive_name="cyan-skillfish-governor-smu-${release_tag}-x86_64-linux.tar.gz"
  base_url="$REPOSITORY/releases/download/${release_tag}"
  workdir="$(mktemp -d /tmp/bc250-cyan-release.XXXXXX)"
  trap 'rm -rf -- "$workdir"' EXIT

  info "Downloading official Cyan SMU ${release_tag} release"
  curl --fail --location --retry 3 --output "$workdir/$archive_name" \
    "$base_url/$archive_name"
  actual_sha256="$(sha256sum "$workdir/$archive_name" | awk '{print $1}')"
  [[ "$actual_sha256" == "$REVIEWED_ARCHIVE_SHA256" ]] ||
    die "The reviewed Cyan release digest did not match; nothing was installed"

  mkdir -p "$workdir/extracted"
  tar -xzf "$workdir/$archive_name" -C "$workdir/extracted"
  mapfile -t binaries < <(find "$workdir/extracted" -type f \
    -name cyan-skillfish-governor-smu -print)
  [[ ${#binaries[@]} -eq 1 ]] ||
    die "The Cyan release archive did not contain exactly one governor binary"
  binary="${binaries[0]}"
  supports_frequency_fix "$binary" ||
    die "The reviewed Cyan release does not contain the required GPU frequency-reporting fix"
  version="$($binary --version 2>&1)"
  [[ "$version" == *"${release_tag}"* ]] ||
    die "The downloaded binary version does not match ${release_tag}: ${version}"

  stage_managed_binary "$binary" "$release_tag" "official release archive"
)

[[ "$(uname -m)" == "x86_64" ]] || die "The official Cyan release is available only for x86_64"
have curl || die "curl is required to obtain the reviewed Cyan release"
have sha256sum || die "sha256sum is required to verify the upstream release"
have tar || die "tar is required to unpack the upstream release"
if [[ "$SOURCE_DIR" == "--fetch-reviewed-source" ]]; then
  have git || die "git is required to download the reviewed Cyan source"
  (
    checkout="$(mktemp -d)"
    trap 'rm -rf -- "$checkout"' EXIT
    git -C "$checkout" init -q
    git -C "$checkout" fetch --depth=1 "$REPOSITORY" "$REVIEWED_COMMIT" ||
      die "Unable to download the reviewed Cyan source from github.com."
    git -C "$checkout" checkout -q --detach FETCH_HEAD
    bash "${BASH_SOURCE[0]}" "$checkout"
  )
  exit
fi
require_source_checkout
if have steamos-readonly; then
  bc250_steamos_unlock_root
fi

restore_config_read_access() {
  # Upstream ships the TOML 0644 in a 0755 directory, and this script, the
  # runtime check and the GPU page all read it as the desktop user. A
  # root-only copy (R-7f9500f0) stopped the install at its first read with
  # "Permission denied". Only read access is added back; nothing else changes.
  local directory
  directory="$(dirname -- "$CONFIG")"
  if [[ -d "$directory" && ! -x "$directory" ]]; then
    info "The Cyan configuration folder was not readable by your user; restoring read access"
    as_root chmod go+rx -- "$directory"
  fi
  if [[ -f "$CONFIG" && ! -r "$CONFIG" ]]; then
    info "The Cyan configuration was readable by root only; restoring read access (0644 as upstream ships it)"
    as_root chmod go+r -- "$CONFIG"
  fi
  return 0
}
restore_config_read_access

logical_cpus="$(getconf _NPROCESSORS_ONLN 2>/dev/null || printf '0')"
[[ "$logical_cpus" =~ ^[0-9]+$ ]] || logical_cpus=0
info "${logical_cpus} logical CPUs detected; preserving the selected Cyan compatibility switches"

if [[ -n "${BC250_CYAN_RELEASE_TAG:-}" && "$BC250_CYAN_RELEASE_TAG" != "$REVIEWED_RELEASE_TAG" ]]; then
  die "BC250_CYAN_RELEASE_TAG must match the reviewed Cyan release $REVIEWED_RELEASE_TAG"
fi
release_tag="$REVIEWED_RELEASE_TAG"
info "Using Control Center reviewed Cyan release $release_tag"
release_runs_here() {
  # The official binary links against the host's glibc.
  local version
  version="$(getconf GNU_LIBC_VERSION 2>/dev/null | awk '{print $2}')"
  [[ -n "$version" ]] || return 1
  [[ "$(printf '%s\n' "$RELEASE_MIN_GLIBC" "$version" | sort -V | head -n 1)" == "$RELEASE_MIN_GLIBC" ]]
}

managed_version="$("$MANAGED_BINARY" --version 2>/dev/null | head -n 1 || true)"
legacy_runtime=0
for legacy_file in "${LEGACY_STATE_FILES[@]}"; do
  [[ -e "$STATE_DIR/$legacy_file" ]] && legacy_runtime=1
done
if supports_frequency_fix "$MANAGED_BINARY" && \
   [[ "$legacy_runtime" -eq 0 ]] && \
   [[ -r "$STATE_DIR/release" ]] && \
   [[ "$(<"$STATE_DIR/release")" == "$release_tag" ]] && \
   [[ "$managed_version" == *"$release_tag"* ]]; then
  info "Cyan ${release_tag} is already staged; checking service configuration"
  ensure_managed_dropin
  ensure_base_installation "$MANAGED_BINARY"
elif release_runs_here; then
  install_release "$release_tag"
else
  build_upstream_source
fi
complete_missing_switches
validate_compatibility_switches

printf 'BC250_CYAN_RELEASE=%s\n' "$release_tag"
printf 'BC250_CYAN_BINARY=%s\n' "$MANAGED_BINARY"
printf 'BC250_CYAN_RUNTIME_REVISION=%s\n' upstream
