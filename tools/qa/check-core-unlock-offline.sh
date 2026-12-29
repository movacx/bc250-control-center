#!/usr/bin/env bash
# Exercise the packaged helper and boot tool without exposing the host's
# systemctl, hardware, network, Git, home, or writable system directories.
set -euo pipefail

if [[ $# != 1 ]]; then
  echo "Usage: $0 STAGED_PACKAGE_ROOT" >&2
  exit 64
fi
payload="$(realpath -e -- "$1/usr/libexec/bc250-control-center")"
work="$(mktemp -d)"
trap 'rm -rf -- "$work"' EXIT
cat > "$work/systemctl" <<'PY'
#!/usr/bin/python3 -I
import sys
with open("/run/calls", "a") as log:
    print(*sys.argv[1:], file=log)
PY
chmod 755 "$work/systemctl"

cat > "$work/check.py" <<'PY'
import subprocess
from pathlib import Path

tool = Path("/usr/libexec/bc250-control-center/bc250-core-unlock")
helper = tool.with_name(tool.name + "-helper")
unit = Path("/etc/systemd/system/bc250-core-unlock.service")
installed = Path("/var/lib/bc250-core-unlock/bin/bc250-core-unlock")
calls = Path("/run/calls")
Path("/proc/cpuinfo").write_text("AMD BC-250")
Path("/proc/cmdline").write_text("quiet")
for threads in (12, 16):
    Path("/sys/devices/system/cpu/present").write_text(f"0-{threads - 1}")
    subprocess.run([helper, "--persist-install"], check=True)
    assert installed.read_bytes() == tool.read_bytes()
    assert f"/usr/bin/python3 -I {installed} apply --boot" in unit.read_text()
    expected = ["daemon-reload", "enable bc250-core-unlock.service"]
    if threads == 12:
        expected.append("reboot")
    assert calls.read_text().splitlines() == expected
    subprocess.run([helper, "--persist-uninstall"], check=True)
    assert not unit.exists() and not installed.exists()
    calls.unlink()
PY

# Map the staging user's files to uid 0 inside the namespace. The helper
# still enforces its production ownership, permissions and digest checks.
bwrap --unshare-user --uid 0 --gid 0 --unshare-net --unshare-pid --clearenv \
  --dev /dev --dir /proc --dir /sys/devices/system/cpu --dir /run/systemd/system \
  --dir /etc/systemd/system --dir /var/lib --dir /tmp \
  --ro-bind /usr/lib /usr/lib --ro-bind-try /usr/lib64 /usr/lib64 \
  --symlink usr/lib /lib --symlink usr/lib64 /lib64 \
  --ro-bind /usr/bin/python3 /usr/bin/python3 \
  --ro-bind "$work/systemctl" /usr/bin/systemctl \
  --ro-bind "$payload" /usr/libexec/bc250-control-center \
  --ro-bind "$work/check.py" /check.py /usr/bin/python3 -I /check.py
