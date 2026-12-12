"""Rebuild the audited payload from the repository root.

Usage: python tools/development/patch-cpu-vendor-range.py /path/to/bc250_smu_oc
"""

import argparse
import hashlib
import io
import pathlib
import re
import subprocess
import tempfile
import zipfile

ZIP = pathlib.Path("platform/provisioners/cpu-oc/bc250_smu_oc_vendor.zip")
HELPER = pathlib.Path("platform/provisioners/cpu-oc/bc250-cpu-smu-helper")
PATCH = pathlib.Path(__file__).resolve().with_name("bc250-smu-oc.patch")

PATCH_NOTE = """Base upstream commit: {commit}

Local audited patches:

1. Poll the mailbox every 1 ms for up to five seconds using a monotonic
   deadline. Upstream still stops after 100 reads. A timeout reports the
   message ID and last status.
   https://github.com/keyboardspecialist/bc250-steamos/blob/0d567d3264faae02006b7324caf4b76fbc2b15c6/smu-oc-patches/0004-time-based-mailbox-timeout.patch

2. Lower freq_min from 3500 to 3100 MHz. Start detection at the requested
   frequency for below-stock targets so the detector applies and records
   that frequency. Keep the upstream search above stock.

Upstream #8 supplies the flock across the complete 0xB8/0xBC pair.
"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("clone", type=pathlib.Path)
    args = parser.parse_args()
    helper = HELPER.read_text(encoding="utf-8")
    match = re.search(r"^EXPECTED_VENDOR_COMMIT = '([0-9a-f]{40})'$", helper, re.M)
    if match is None:
        raise ValueError("Expected a pinned upstream commit in the helper")
    commit = match.group(1)
    git = ["git", "-C", str(args.clone)]
    members = subprocess.check_output([
        *git, "ls-tree", "-r", "--name-only", commit, "--", "bc250_smu",
    ], text=True).splitlines()
    members = [name for name in members if name.endswith(".py")]
    members.extend(("LICENSE", "bc250_apply.py", "bc250_detect.py", "bc250_limits.py", "stress_helper.py"))

    payload = io.BytesIO()
    with tempfile.TemporaryDirectory() as directory:
        root = pathlib.Path(directory)
        for name in members:
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(subprocess.check_output([*git, "show", f"{commit}:{name}"]))
        subprocess.run(["patch", "--batch", "--fuzz=0", "-p1", "-i", str(PATCH)], cwd=root, check=True)
        (root / "UPSTREAM_COMMIT").write_text(commit + "\n", encoding="utf-8")
        (root / "BC250CC_PATCHES").write_text(PATCH_NOTE.format(commit=commit), encoding="utf-8")
        with zipfile.ZipFile(payload, "w") as archive:
            for name in sorted([*members, "UPSTREAM_COMMIT", "BC250CC_PATCHES"]):
                info = zipfile.ZipInfo(name, (2026, 8, 9, 22, 57, 0))
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                archive.writestr(info, (root / name).read_bytes(), zipfile.ZIP_DEFLATED)

    digest = hashlib.sha256(payload.getvalue()).hexdigest()
    helper, count = re.subn(
        r"^EXPECTED_VENDOR_SHA256 = '[0-9a-f]{64}'$",
        f"EXPECTED_VENDOR_SHA256 = '{digest}'", helper, flags=re.M,
    )
    if count != 1:
        raise ValueError("Expected one helper SHA-256 pin")
    ZIP.write_bytes(payload.getvalue())
    HELPER.write_text(helper, encoding="utf-8")
    print("sha256:", digest)


if __name__ == "__main__":
    main()
