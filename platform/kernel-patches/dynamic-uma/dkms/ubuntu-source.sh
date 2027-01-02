# Use the distribution's exact source version, including its ABI updates.
use_ubuntu_source() {
  [[ "$KVER" =~ ^[0-9]+\.[0-9]+\.[0-9]+-[0-9]+-generic$ ]] || return 1
  [[ -r /etc/os-release ]] || return 1
  (source /etc/os-release; [[ " ${ID:-} ${ID_LIKE:-} " == *" ubuntu "* ]])
}

# Ubuntu normally ships only binary indexes. Keep the temporary source list,
# downloaded metadata and cache inside the build directory, including on DKMS.
ubuntu_uma_private_source() (
  source /etc/os-release
  local suite="${UBUNTU_CODENAME:-${VERSION_CODENAME:-}}" keyring=/usr/share/keyrings/ubuntu-archive-keyring.gpg
  local archive=https://archive.ubuntu.com/ubuntu
  if [[ ! "$suite" =~ ^[a-z][a-z0-9-]*$ || ! -r "$keyring" ]]; then
    echo "ERROR: Cannot identify the Ubuntu release or archive keyring. Enable Ubuntu deb-src and retry." >&2
    exit 1
  fi
  if [[ "$(dpkg --print-architecture)" != amd64 ]]; then
    echo "ERROR: Enable matching Ubuntu deb-src entries for this architecture and retry." >&2
    exit 1
  fi
  echo "==> Fetching signed Ubuntu source indexes for $suite in the temporary build directory."
  mkdir -p lists/partial cache/archives/partial || exit 1
  # Avoid system-wide APT update hooks when DKMS runs as root.
  mkdir -p apt.conf.d || exit 1
  printf 'Dir::Etc::parts "%s/apt.conf.d";\nDir::Etc::main "/dev/null";\n' "$PWD" > apt.conf || exit 1
  export APT_CONFIG="$PWD/apt.conf"
  printf 'deb-src [signed-by=%s] %s %s main\n' "$keyring" "$archive" "$suite" > ubuntu.list
  printf 'deb-src [signed-by=%s] %s %s-updates main\n' "$keyring" "$archive" "$suite" >> ubuntu.list
  printf 'deb-src [signed-by=%s] https://security.ubuntu.com/ubuntu %s-security main\n' "$keyring" "$suite" >> ubuntu.list
  local -a options=(
    -o "Dir::Etc::sourcelist=$PWD/ubuntu.list" -o Dir::Etc::sourceparts=-
    -o "Dir::State::lists=$PWD/lists" -o "Dir::Cache=$PWD/cache"
    -o Acquire::Languages=none -o APT::Update::Error-Mode=any
  )
  apt-get "${options[@]}" update || exit 1
  apt-get "${options[@]}" source --only-source "$1" || {
    echo "ERROR: Ubuntu could not fetch the exact kernel source $1. Check the enabled release and kernel version." >&2
    exit 1
  }
)

ubuntu_uma_source() {
  local tree="$1" patch="$2" package version archive
  local ubuntu_temp
  read -r package version < <(dpkg-query -W -f='${source:Package} ${source:Version}\n' "linux-headers-$KVER") || {
    echo "ERROR: Cannot identify the exact source package for linux-headers-$KVER." >&2
    return 1
  }
  [[ -n "$package" && -n "$version" ]] || return 1
  echo "==> Ubuntu source: $package $version"
  ubuntu_temp="$(mktemp -d "${tree%/*}/ubuntu.XXXXXXXX")"
  trap "rm -rf -- $(printf %q "$ubuntu_temp")" EXIT
  (
    cd "$ubuntu_temp"
    mkdir linux
    if [[ "$package $version" == 'linux 7.0.0-56.56' ]]; then
      # Ubuntu installs binary-only APT sources by default. Pin both files
      # to the SHA256 values in linux_7.0.0-56.56.dsc.
      archive=https://archive.ubuntu.com/ubuntu/pool/main/l/linux
      curl -fsSL --retry 2 "$archive/linux_7.0.0.orig.tar.gz" -o orig.gz
      curl -fsSL --retry 2 "$archive/linux_7.0.0-56.56.diff.gz" -o diff.gz
      sha256sum -c <<'HASHES'
c6343795c8c7e4feff55f5b309365c8e0eaf49cd6abcb412e32315313f149536  orig.gz
94b76ae28e364f27cc4f861d7505c0505d4fdec8b1c633f6f499d28eb4d674b8  diff.gz
HASHES
      tar xzf orig.gz -C linux --strip-components=1 linux-7.0/drivers/gpu/drm/amd
      gzip -dc diff.gz | git -C linux apply -p1 --include='drivers/gpu/drm/amd/**'
    else
      if ! LC_ALL=C apt-get source --only-source "$package=$version" 2>apt-error.log; then
        if ! grep -Fq 'deb-src' apt-error.log; then
          cat apt-error.log >&2
          exit 1
        fi
        ubuntu_uma_private_source "$package=$version" || exit 1
      fi
      mkdir -p linux/drivers/gpu/drm
      mv -- */drivers/gpu/drm/amd linux/drivers/gpu/drm/
    fi
    # Linux 7.0 prints the pin error as an integer. Only adapt that
    # context line, preserving every addition in the upstream patch.
    if ! git -C linux apply --check "$patch" 2>/dev/null; then
      sed 's/Failed to pin framebuffer: %pe\\n", ERR_PTR(r)/Failed to pin framebuffer with error %d\\n", r/' "$patch" > ubuntu.patch
      patch="$ubuntu_temp/ubuntu.patch"
    fi
    git -C linux apply --check "$patch"
    git -C linux apply "$patch"
  )
  rm -rf -- "$tree"
  mv "$ubuntu_temp/linux" "$tree"
  rm -rf -- "$ubuntu_temp"
  trap - EXIT
  ubuntu_make_args=(CONFIG_DEBUG_INFO_BTF= CONFIG_DEBUG_INFO_BTF_MODULES=)
}
