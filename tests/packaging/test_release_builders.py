import os
import re
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VERSION = (ROOT / "packaging/VERSION").read_text(encoding="utf-8").strip()


def _run(*argv, env=None, timeout=60):
    completed = subprocess.run(
        [str(item) for item in argv],
        cwd=ROOT,
        env=env,
        text=True,
        capture_output=True,
        timeout=timeout,
        check=False,
    )
    assert completed.returncode == 0, completed.stdout + completed.stderr
    return completed


def test_release_builder_shell_is_valid():
    builders = sorted((ROOT / "packaging").rglob("*.sh"))

    assert builders
    _run("bash", "-n", *builders)


def test_package_license_metadata_matches_project_license():
    license_text = (ROOT / "LICENSE").read_text(encoding="utf-8")
    appstream = (ROOT / "platform/desktop-entry/io.github.movacx.bc250-control-center.metainfo.xml").read_text(encoding="utf-8")
    arch_builder = (ROOT / "packaging/build-local-pkg.sh").read_text(encoding="utf-8")
    rpm_builder = (ROOT / "packaging/rpm/build-rpm.sh").read_text(encoding="utf-8")
    deb_builder = (ROOT / "packaging/deb/build-deb.sh").read_text(encoding="utf-8")

    assert license_text.startswith("MIT License\n")
    assert "<project_license>MIT</project_license>" in appstream
    assert "license = MIT" in arch_builder
    assert "License:        MIT" in rpm_builder
    assert "python3-pyqt6" in rpm_builder
    assert "python3-qt6" not in rpm_builder
    assert "_buildhost bc250-control-center.invalid" in rpm_builder
    assert "use_source_date_epoch_as_buildtime 1" in rpm_builder
    assert "Architecture: amd64" in deb_builder
    assert "bc250-package-maintenance post-install" in deb_builder
    assert f'<release version="{VERSION}"' in appstream


def test_package_post_install_repairs_legacy_privileged_directory_modes():
    deb_builder = (ROOT / "packaging/deb/build-deb.sh").read_text(encoding="utf-8")
    maintenance = (ROOT / "packaging/bc250-package-maintenance").read_text(encoding="utf-8")

    assert "install -d -o 0 -g 0 -m 0755" in deb_builder
    assert "/usr/libexec/bc250-control-center/lib" in deb_builder
    assert "old 0775 directory" in deb_builder
    assert "install -d -o 0 -g 0 -m0755" not in maintenance


def test_package_removal_clears_bytecode_caches_root_left_behind():
    maintenance = (ROOT / "packaging/bc250-package-maintenance").read_text(encoding="utf-8")
    pre_remove = maintenance.split("pre-remove)", 1)[1].split(";;", 1)[0]

    assert "for tree in /usr/libexec/bc250-control-center /usr/share/bc250-control-center" in pre_remove
    assert "-name __pycache__ -prune -exec rm -rf" in pre_remove
    # The removal gate still runs first and can still stop the removal.
    assert pre_remove.index('"$helper" uninstall-check') < pre_remove.index("__pycache__")
    assert pre_remove.index('"$helper" uninstall-check') < pre_remove.index("disable --now bc250d.service")


def test_package_staging_contains_runtime_and_no_generated_or_retired_code(tmp_path):
    stage = tmp_path / "root"

    stage.mkdir(mode=0o775)
    (stage / "usr").mkdir(mode=0o775)
    stage.chmod(0o775)
    (stage / "usr").chmod(0o775)
    _run("bash", "-c", 'umask 0002; exec bash "$1" "$2"', "stage",
         ROOT / "packaging/stage-package-root.sh", stage)
    assert all(directory.stat().st_mode & 0o022 == 0 for directory in [stage, *stage.rglob("*")] if directory.is_dir())

    # The menu must bypass a stale per-user launcher earlier in PATH.
    desktop = stage / "usr/share/applications/io.github.movacx.bc250-control-center.desktop"
    assert "Exec=/usr/bin/bc250-control-center" in desktop.read_text().splitlines()
    assert (stage / "usr/bin/bc250-control-center").stat().st_mode & 0o111
    assert (stage / "usr/bin/bc250-control-center-cli").stat().st_mode & 0o111
    assert (stage / "usr/bin/bc250-control-center-tui").stat().st_mode & 0o111
    # Keep an older user install first in PATH and in XDG_DATA_HOME.
    stale = tmp_path / "old"
    (stale / "bin").mkdir(parents=True)
    for entry in ("apps/tui/app.py", "apps/web/server.py"):
        old_file = stale / "share/bc250-control-center" / entry
        old_file.parent.mkdir(parents=True, exist_ok=True)
        old_file.touch()
    for name in ("bc250-control-center", "bc250-control-center-tui"):
        old_launcher = stale / "bin" / name
        old_launcher.write_text("#!/bin/sh\nexit 1\n")
        old_launcher.chmod(0o755)
    # Inspect the selected working directory without starting a server or TUI.
    probe = stale / "bin/python3"
    probe.write_text('#!/bin/sh\nif [ "$1" = -c ]; then exit 0; fi\npwd\n')
    probe.chmod(0o755)
    env = dict(os.environ, PATH=f"{probe.parent}:{os.environ['PATH']}", XDG_DATA_HOME=str(stale / "share"))
    env.pop("BC250_CONTROL_CENTER_DIR", None)
    env.pop("MODO_JUEGO_RAM_DIR", None)
    for args in (("bc250-control-center-tui",), ("bc250-control-center", "tui"), ("bc250-control-center", "web")):
        result = _run(stage / "usr/bin" / args[0], *args[1:], env=env)
        assert Path(result.stdout.strip()) == stage / "usr/share/bc250-control-center"
    assert (stage / "usr/libexec/bc250-control-center/bc250-cpu-smu-helper").stat().st_mode & 0o111
    assert (stage / "usr/libexec/bc250-control-center/bc250-service-helper").stat().st_mode & 0o111
    assert (stage / "usr/libexec/bc250-control-center/bc250-maintenance-helper").stat().st_mode & 0o111
    assert (stage / "usr/libexec/bc250-control-center/bc250-package-maintenance").stat().st_mode & 0o111
    privileged_root = stage / "usr/libexec/bc250-control-center"
    payload = privileged_root / "bc250-core-unlock"
    assert payload.stat().st_mode & 0o777 == 0o755
    assert payload.read_bytes() == (ROOT / "platform/provisioners/core-unlock/bc250-core-unlock").read_bytes()
    for doc in ("README.md", "PROVENANCE.md", "LICENSE"):
        assert (stage / "usr/share/doc/bc250-control-center/core-unlock" / doc).is_file()
    privileged_lib = privileged_root / "lib"
    assert privileged_root.stat().st_mode & 0o022 == 0
    assert privileged_lib.stat().st_mode & 0o022 == 0
    assert (stage / "usr/share/polkit-1/actions/io.github.movacx.bc250-control-center.policy").is_file()
    assert (stage / "usr/share/bc250-control-center/requirements-web.txt").is_file()
    assert (stage / "usr/share/bc250-control-center/VERSION").read_text(encoding="utf-8").strip() == VERSION
    assert (stage / "usr/share/bc250-control-center/sdk/bc250cc/__init__.py").is_file()
    app = stage / "usr/share/bc250-control-center"
    assert (app / "packaging/bc250-package-maintenance").read_bytes() == (
        ROOT / "packaging/bc250-package-maintenance"
    ).read_bytes()
    _run(sys.executable, "-I", "-B", "-c",
         f"import sys; sys.path.insert(0, {str(app / 'sdk')!r}); "
         "from bc250cc.infrastructure.security.helper_permissions import recovery_preflight; "
         "assert 'BC250_PERMISSION_REPAIR_PROTOCOL=1' in recovery_preflight()")
    assert (stage / "usr/share/bc250-control-center/apps/desktop/features/gpu/presenter.py").is_file()
    assert (stage / "usr/share/bc250-control-center/platform/provisioners/legacy/README.md").is_file()
    assert not (stage / "usr/share/bc250-control-center/src/src").exists()
    assert not (stage / "usr/share/bc250-control-center/sdk/bc250cc/infrastructure/core_unlock.py").exists()
    assert not list(stage.rglob("__pycache__"))
    assert not list(stage.rglob("*.pyc"))


def test_deb_dependencies_support_split_and_legacy_polkit_packages(tmp_path):
    if shutil.which("dpkg-deb") is None:
        return
    output = tmp_path / "dist"

    _run("bash", ROOT / "packaging/deb/build-deb.sh", output)
    package = output / f"bc250-control-center_{VERSION}_amd64.deb"
    depends = _run("dpkg-deb", "--field", package, "Depends").stdout.strip()

    assert "python3-pyqt6" in depends
    assert "python3-pyqt6.qtsvg" in depends
    assert "python3-pip" in depends and "python3-venv" in depends
    assert "python3-cheroot" not in depends
    assert "libqt6svg6" in depends
    assert "pkexec | policykit-1" in depends


def test_source_tarball_is_reproducible_and_excludes_qa_payload(tmp_path):
    environment = dict(os.environ, SOURCE_DATE_EPOCH="1786579200")
    output = tmp_path / "dist"

    _run("bash", ROOT / "packaging/build-tarball.sh", output, env=environment)
    archive = output / f"bc250-control-center-{VERSION}.tar.gz"
    first = archive.read_bytes()
    _run("bash", ROOT / "packaging/build-tarball.sh", output, env=environment)

    assert archive.read_bytes() == first
    with tarfile.open(archive, "r:gz") as bundle:
        names = bundle.getnames()
    assert any(name.endswith("/tools/install/install-local.sh") for name in names)
    assert any(name.endswith("/packaging/VERSION") for name in names)
    assert any(name.endswith("/apps/web/requirements-web.txt") for name in names)
    assert any(name.endswith("/tools/dev/run.sh") for name in names)
    assert any(name.endswith("/docs/SECURITY.md") for name in names)
    assert any(name.endswith("/docs/core-unlock/README.md") for name in names)
    assert any(name.endswith("/platform/provisioners/core-unlock/bc250-core-unlock") for name in names)
    assert any(name.endswith("/packaging/rpm/build-rpm.sh") for name in names)
    assert any(name.endswith("/packaging/deb/build-deb.sh") for name in names)
    assert any(name.endswith("/sdk/bc250cc/__init__.py") for name in names)
    assert any(name.endswith("/apps/desktop/features/gpu/presenter.py") for name in names)
    assert any(name.endswith("/platform/provisioners/legacy/README.md") for name in names)
    assert not any("/tests/" in name or "/archive/" in name for name in names)
    assert not any("__pycache__" in name or name.endswith(".pyc") for name in names)


def test_source_tarball_carries_every_file_its_installers_copy(tmp_path):
    """install-local.sh from the 1.19 tarball rolled back: docs/ was not in it."""
    output = tmp_path / "dist"
    _run("bash", ROOT / "packaging/build-tarball.sh", output)
    archive = output / f"bc250-control-center-{VERSION}.tar.gz"
    with tarfile.open(archive, "r:gz") as bundle:
        unreadable = [member.name for member in bundle.getmembers() if not member.mode & 0o004]
        bundle.extractall(tmp_path / "unpacked", filter="data")
    unpacked = tmp_path / "unpacked" / f"bc250-control-center-{VERSION}"
    # The 1.23.1 updater invokes this path from the extracted release.
    assert (unpacked / "scripts/install-local.sh").samefile(unpacked / "tools/install-local.sh")
    legacy = subprocess.run(
        ["bash", "scripts/install-local.sh", "--help"], cwd=unpacked,
        capture_output=True, text=True, timeout=10, check=True,
    )
    assert "Usage: install-local.sh" in legacy.stdout
    # A 0600 file in the builder's tree broke root installs from the tarball.
    assert not unreadable, unreadable
    if (ROOT / ".git").exists():
        assert (unpacked / "packaging/BUILD_REVISION").read_text().strip() == _run("git", "rev-parse", "HEAD").stdout.strip()
        assert _run("bash", unpacked / "packaging/build-revision.sh", unpacked, "--type").stdout.strip() == "release"

    for installer in ("tools/install/install-local.sh", "packaging/stage-package-root.sh"):
        text = (ROOT / installer).read_text(encoding="utf-8")
        referenced = set(re.findall(r'"\$ROOT_DIR/([^"$]+)"', text))
        assert referenced, installer
        missing = sorted(
            path for path in referenced
            if path != "daemon/target" and not path.startswith("daemon/target/") and not (unpacked / path).exists()
        )
        assert not missing, f"{installer} copies files the tarball lacks: {missing}"
    _run("bash", unpacked / "tools/qa/validate-install-source.sh", unpacked, "--structure-only")


def test_every_archive_builder_pins_the_gnu_tar_format():
    """openSUSE's GNU tar defaults to pax, whose headers carry atime/ctime."""
    for name in ("build-tarball.sh", "build-local-pkg.sh", "rpm/build-rpm.sh"):
        script = (ROOT / "packaging" / name).read_text(encoding="utf-8")
        for line in script.splitlines():
            if line.startswith("tar --create"):
                assert "--format=gnu" in line, (name, line)


def test_arch_package_has_canonical_metadata_and_is_accepted_by_pacman(tmp_path):
    if shutil.which("zstd") is None or shutil.which("pacman") is None:
        return

    output = tmp_path / "dist"
    revision = "7"
    _run("bash", ROOT / "packaging/build-local-pkg.sh", output, env=dict(os.environ, BC250_PKG_RELEASE=revision))
    package = output / f"bc250-control-center-{VERSION}-x86_64.pkg.tar.zst"

    # pacman translates its field labels, so the assertions below only hold
    # under a C locale. Without this the test passed on an English developer
    # machine and failed on, say, a Spanish one ("Nombre", "Versión").
    query = _run(
        "pacman", "-Qip", package,
        env={**os.environ, "LANG": "C", "LC_ALL": "C"},
    ).stdout
    assert "Name            : bc250-control-center" in query
    assert f"Version         : {VERSION}-{revision}" in query

    archive_names = _run("bsdtar", "-tf", package).stdout.splitlines()
    assert ".PKGINFO" in archive_names
    assert "./.PKGINFO" not in archive_names


def _rpm_raw_payload(package: Path) -> bytes:
    """The payload as rpm-ostree hands it to libarchive: decompressed, not re-encoded."""
    import gzip
    import struct

    data = package.read_bytes()

    def header_end(offset: int, pad: bool) -> int:
        assert data[offset:offset + 3] == b"\x8e\xad\xe8"
        count, size = struct.unpack(">II", data[offset + 8:offset + 16])
        total = 16 + 16 * count + size
        return offset + total + ((-total) % 8 if pad else 0)

    payload = data[header_end(header_end(96, True), False):]
    if payload[:2] == b"\x1f\x8b":
        return gzip.decompress(payload)
    return subprocess.run(["zstd", "-dc"], input=payload, capture_output=True, check=True).stdout


def test_the_rpm_payload_is_standard_cpio_that_rpm_ostree_can_unpack(tmp_path):
    """Reported on a clean Bazzite (2026-09-29): an RPM built on Arch failed with
    "Reading rpm2cpio: Unrecognized archive format". rpm 6 writes the v6 format,
    whose payload is rpm's own cpio (07070X); rpm-ostree reads it with libarchive.
    """
    if shutil.which("rpmbuild") is None or shutil.which("zstd") is None:
        return
    builder = (ROOT / "packaging/rpm/build-rpm.sh").read_text(encoding="utf-8")
    assert '--define "_rpmformat 4"' in builder

    output = tmp_path / "dist"
    _run("bash", ROOT / "packaging/rpm/build-rpm.sh", output, timeout=180)
    package = output / f"bc250-control-center-{VERSION}.x86_64.rpm"
    assert package.read_bytes()[4] == 3, "the lead must say v4"
    payload = _rpm_raw_payload(package)
    assert payload[:6] == b"070701"
    if shutil.which("bsdtar"):
        listing = subprocess.run(["bsdtar", "-tf", "-"], input=payload, capture_output=True, check=False)
        assert listing.returncode == 0, listing.stderr
        assert b"./usr/bin/bc250-control-center" in listing.stdout


def test_release_builder_rejects_a_conflicting_version_override(tmp_path):
    environment = dict(os.environ, BC250_VERSION="999.0.0")
    completed = subprocess.run(
        ["bash", str(ROOT / "packaging/build-tarball.sh"), str(tmp_path)],
        cwd=ROOT,
        env=environment,
        text=True,
        capture_output=True,
        timeout=60,
        check=False,
    )

    assert completed.returncode == 64
    assert f"must match the release VERSION file ({VERSION})" in completed.stderr
