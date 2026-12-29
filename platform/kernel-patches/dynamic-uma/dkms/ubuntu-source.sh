# Use the distribution's exact source version, including its ABI updates.
use_ubuntu_source() {
  [[ "$KVER" =~ ^[0-9]+\.[0-9]+\.[0-9]+-[0-9]+-generic$ ]] || return 1
  [[ -r /etc/os-release ]] || return 1
  (source /etc/os-release; [[ " ${ID:-} ${ID_LIKE:-} " == *" ubuntu "* ]])
}

ubuntu_uma_source() {
  local tree="$1" patch="$2" package version archive
  local ubuntu_temp
  read -r package version < <(dpkg-query -W -f='${source:Package} ${source:Version}\n' "linux-headers-$KVER")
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
      apt-get source --only-source "$package=$version"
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
