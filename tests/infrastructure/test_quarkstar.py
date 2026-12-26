"""QuarkStar lifecycle through the commands exposed by Control Center."""
from __future__ import annotations

import hashlib
import os
import subprocess
import tarfile
from pathlib import Path

import pytest

from bc250cc.infrastructure.gpu.stack import quarkstar
from bc250cc.application.preparation.advanced_tools import run_tool, tool_rows


@pytest.mark.parametrize(("family", "package_commands"), [
    ("fedora", ["dnf install glslc"]),
    ("debian", ["apt-get update", "apt-get install glslc"]),
    ("ubuntu", ["apt-get update", "apt-get install glslc"]),
])
def test_native_quarkstar_preserves_runtime_and_models(family, package_commands, tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
    monkeypatch.setattr(quarkstar.platform, "machine", lambda: "x86_64")
    source = tmp_path / "q36-source"
    source.mkdir()
    (source / "LICENSE").write_text("license")
    archive = tmp_path / "source.tar.gz"
    with tarfile.open(archive, "w:gz") as stream:
        stream.add(source, arcname=source.name)
    monkeypatch.setattr(quarkstar, "SOURCE_DIGEST", hashlib.sha256(archive.read_bytes()).hexdigest())
    monkeypatch.setenv("ARCHIVE", str(archive))

    fake_bin = tmp_path / "bin"
    fake_bin.mkdir()
    package_log = tmp_path / "packages"
    monkeypatch.setenv("PACKAGE_LOG", str(package_log))
    monkeypatch.setenv("PATH", f"{fake_bin}:{os.environ['PATH']}")
    for name, script in {
        "id": "echo 1000",
        "cc": "exit 0",
        "dnf": "exit 0",
        "apt-get": "exit 0",
        "glslc": "exit 0",
        "sudo": 'echo "$*" >> "$PACKAGE_LOG"',
        "rpm": 'test "$4" != glslc',
        "dpkg-query": 'if [ "$3" != glslc ]; then printf "install ok installed"; fi',
        "curl": 'while [ "$1" != --output ]; do shift; done; cp "$ARCHIVE" "$2"',
        "make": r'''cd "$2"
mkdir vulkan
touch vulkan/test.spv
printf '#!/bin/sh\nexit 0\n' > q36
printf '#!/bin/sh\nexit %s\n' "${NEW_TEST_STATUS:-0}" > q36_test''',
        "vulkaninfo": """cat <<'GPU'
GPU0:
    apiVersion = 1.3.0
    vendorID = 0x1002
    deviceID = 0x13fe
    driverID = DRIVER_ID_MESA_RADV
    driverInfo = Mesa 25.1.3
GPU""",
    }.items():
        executable = fake_bin / name
        executable.write_text("#!/bin/sh\n" + script)
        executable.chmod(0o755)

    def run(action, status=0):
        script = quarkstar.command(family=family, immutable=False, action=action)
        assert subprocess.run(["bash", "-n"], input=script, text=True).returncode == 0
        script = script.replace("/run/ostree-booted", str(tmp_path / "ostree-booted"))
        result = subprocess.run(["bash", "-c", script], capture_output=True, text=True, timeout=15)
        assert result.returncode == status, result.stdout + result.stderr

    run("install")
    assert package_log.read_text().splitlines() == package_commands
    state = quarkstar.inventory(family=family, immutable=False)
    assert state["installed"] and not state["outdated"]
    runtime = Path(state["path"])
    run("check")

    (runtime / ".bc250-quarkstar").write_text("e8444bf854e1c6b89c55c153788009124e2e714f\n")
    old = quarkstar.inventory(family=family, immutable=False)
    row = next(row for row in tool_rows({"quarkstar": old}) if row[0] == "q36")
    assert old["outdated"] and row[1] == "Update available" and "update" in row[3]
    calls = []
    service = type("Service", (), {"gestionar_computo_bc250": lambda self, key, action: calls.append((key, action))})()
    run_tool(service, "q36", "update")
    assert calls == [("q36", "install")]

    monkeypatch.setenv("NEW_TEST_STATUS", "7")
    run("install", status=7)
    assert quarkstar.inventory(family=family, immutable=False)["outdated"]
    run("check")
    model = runtime / "unmanaged.gguf"
    model.write_text("user data")
    run("remove", status=73)
    assert model.read_text() == "user data"
    saved_model = runtime.parent / model.name
    model.rename(saved_model)
    run("remove")
    assert not quarkstar.inventory(family=family, immutable=False)["installed"]
    assert saved_model.read_text() == "user data"


def test_install_requires_a_supported_mutable_system(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    monkeypatch.setattr(quarkstar.platform, "machine", lambda: "x86_64")
    for family, immutable in (("fedora", True), ("suse", False)):
        with pytest.raises(ValueError):
            quarkstar.command(family=family, immutable=immutable, action="install")


@pytest.mark.parametrize(("message", "expected", "status"), [
    ("compilation succeeded but failed to optimize: Invalid capability operand: 6030", "-O0", 0),
    ("extension not supported: GL_EXT_integer_dot_product", "-V -Od -S comp", 0),
    ("", "-O0", 0),
    ("std::bad_alloc", "-O0", 0),
    ("shader syntax error", "", 17),
])
def test_shader_compiler_recovers_from_only_known_toolchain_failures(message, expected, status, tmp_path, monkeypatch):
    source = tmp_path / "source"
    source.mkdir()
    compiler = tmp_path / "glslc"
    compiler.write_text('#!/bin/sh\nif [ "$1" = -O0 ]; then echo "$*"; exit 0; fi\necho "$ERROR" >&2; exit 17\n')
    compiler.chmod(0o755)
    fallback = source / "bc250-glslang"
    fallback.write_text('#!/bin/sh\necho "$*"\n')
    fallback.chmod(0o755)
    monkeypatch.setenv("ERROR", message)
    monkeypatch.setenv("PATH", f"{tmp_path}:{os.environ['PATH']}")
    monkeypatch.setenv("bc250_stage", str(tmp_path))
    subprocess.run(["bash", "-c", quarkstar._SHADER_COMPILER], check=True)
    result = subprocess.run(
        ["./bc250-glslc", "-O", "--target-env=vulkan1.1", "-o", "test.spv", "test.comp"],
        cwd=source, capture_output=True, text=True,
    )
    assert result.returncode == status
    if expected:
        assert result.stdout.startswith(expected)
    else:
        assert result.stdout == ""


def test_old_radv_is_identified_as_a_driver_requirement(tmp_path, monkeypatch):
    vulkaninfo = tmp_path / "vulkaninfo"
    vulkaninfo.write_text("""#!/bin/sh
cat <<'GPU'
GPU0:
    apiVersion = 1.3.0
    vendorID = 0x1002
    deviceID = 0x13fe
    driverID = DRIVER_ID_MESA_RADV
    driverInfo = Mesa 25.0.7
GPU1:
    apiVersion = 1.3.0
    vendorID = 0x1002
    deviceID = 0x744c
    driverID = DRIVER_ID_MESA_RADV
    driverInfo = Mesa 26.0.0
GPU
""")
    vulkaninfo.chmod(0o755)
    monkeypatch.setenv("PATH", f"{tmp_path}:{os.environ['PATH']}")
    result = subprocess.run(
        ["bash", "-c", quarkstar._VULKAN_CHECK + "\nbc250_check_vulkan"],
        capture_output=True, text=True,
    )
    assert result.returncode == 69
    assert "found a BC-250 using RADV, but needs Mesa 25.1.3" in result.stdout
