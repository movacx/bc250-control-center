import subprocess
import sys
from types import SimpleNamespace

import pytest
from bc250cc.application.preparation.advanced_tools import AI_HELP_ACTIONS, tool_rows
from bc250cc.infrastructure.distros.common import batocera_tools
from bc250cc.infrastructure.distros.steamos import image_recovery


def test_steamos_uses_valve_bootable_images_and_leaves_restart_to_the_user(monkeypatch, tmp_path):
    bootconf = tmp_path / "steamos-bootconf"
    bootconf.touch()
    monkeypatch.setattr(image_recovery, "BOOTCONF", str(bootconf))
    replies = {
        ("list-images",): "+ A *\n+ B",
        ("this-image",): "A", ("selected-image",): "A",
        ("config", "--image", "A", "--get", "comment"): "3.9.8",
        ("config", "--image", "B", "--get", "comment"): "comment: 3.9.5",
    }
    monkeypatch.setattr(image_recovery, "_read", lambda *args: replies.get(args, ""))
    state = image_recovery.inventory("steamos")
    assert state["can_stage"] and state["alternate_build"] == "3.9.5"
    command = image_recovery.command("steamos", "stage")
    assert "set-mode reboot-other" in command
    assert "systemctl reboot" not in command
    assert "sudo systemctl reboot" in image_recovery.command("steamos", "reboot")
    assert subprocess.run(["bash", "-n"], input=command, text=True).returncode == 0
    replies[("list-images",)] = "+ A *\n- B"
    assert not image_recovery.inventory("steamos")["can_stage"]
    with pytest.raises(ValueError):
        image_recovery.command("steamos", "stage")


def test_batocera_scripts_are_scoped_and_syntax_valid():
    for name in batocera_tools.TOOLS:
        for action in ("install", "remove"):
            command = batocera_tools.command("batocera", name, action)
            assert "/userdata/system" in command and "batocera-services" in command
            assert subprocess.run(["bash", "-n"], input=command, text=True).returncode == 0
    assert "$marker.in-progress" in batocera_tools.command("batocera", "cores", "remove")
    assert 'rm -f -- "$payload/autoreboot"' in batocera_tools.command("batocera", "cores", "install")
    with pytest.raises(ValueError):
        batocera_tools.command("fedora", "cores", "install")


def test_compatibility_lists_only_available_actions():
    tools = {
        "masta_bc250_stack": {"supported": True, "extras_installed": {"pytorch": True}},
        "steamos_images": {"available": True, "can_stage": False},
        "batocera_tools": {"available": True, "tools": {"cores": {"installed": True}, "cu": {"interrupted": True}}},
    }
    rows = {key: actions for key, _, _, actions in tool_rows(tools)}
    assert rows == {"q36": ("install", *AI_HELP_ACTIONS), "pytorch": ("check", "remove", *AI_HELP_ACTIONS), "images": ("status",),
                    "cores": (), "cu": ("remove",)}


def test_local_rocm_and_hdr_show_their_checks_without_package_actions():
    from bc250cc.application.preparation.advanced_tools import run_tool

    tools = {"rocm_external_check": True, "hdr10_dynamic": {"kernel": False}}
    assert "hdr_dynamic" not in {key for key, *_ in tool_rows(tools)}
    tools["hdr10_dynamic"]["kernel"] = True
    rows = {key: actions for key, _, _, actions in tool_rows(tools)}
    assert rows == {"rocm_check": ("check", "prepare", *AI_HELP_ACTIONS), "hdr_dynamic": ("check", *AI_HELP_ACTIONS)}
    calls = []
    service = SimpleNamespace(gestionar_computo_bc250=lambda *args: calls.append(args),
                              verificar_hdr10_dynamic=lambda: calls.append(("hdr",)))
    run_tool(service, "rocm_check", "check")
    run_tool(service, "rocm_check", "prepare")
    run_tool(service, "hdr_dynamic", "check")
    assert calls == [("pytorch", "check"), ("pytorch", "prepare"), ("hdr",)]


def test_hdr_check_only_prints_a_steam_option_for_the_patched_build(tmp_path, monkeypatch):
    import os

    from bc250cc.infrastructure.gpu.stack import experimental

    parameter = tmp_path / "bc250_hdr10plus_vsif"
    binary = tmp_path / "gamescope build"
    argv = [sys.executable, "-I", "-c", experimental.HDR_PROBE,
            str(binary), str(parameter), experimental.HDR_FLAG]
    monkeypatch.delenv("GAMESCOPE_WAYLAND_DISPLAY", raising=False)
    monkeypatch.delenv("SteamGamepadUI", raising=False)
    assert subprocess.run(argv, capture_output=True).returncode != 0
    parameter.touch()
    binary.write_bytes(b"stock gamescope")
    stock = subprocess.run(argv, capture_output=True, text=True)
    assert stock.returncode != 0 and "%command%" not in stock.stdout
    binary.write_bytes(b"gamescope\0GAMESCOPE_HDR10PLUS_DYNAMIC\0")
    patched = subprocess.run(argv, capture_output=True, text=True, check=True)
    assert f"GAMESCOPE_HDR10PLUS_DYNAMIC=1 '{binary}' --hdr-enabled -- %command%" in patched.stdout
    gaming = subprocess.run(argv, env={**os.environ, "GAMESCOPE_WAYLAND_DISPLAY": "gamescope-0"},
                            capture_output=True, text=True, check=True)
    assert "%command%" not in gaming.stdout and "outer Gamescope session" in gaming.stdout

    # R-dfd2ed0a: read-only Check status in TUI/Desktop/Web exits 0 with [INFO] instead of crashing.
    status_argv = [sys.executable, "-I", "-c", experimental.HDR_PROBE, "--status-only",
                   str(tmp_path / "missing-gamescope"), str(tmp_path / "missing-param"), experimental.HDR_FLAG]
    status_res = subprocess.run(status_argv, capture_output=True, text=True)
    assert status_res.returncode == 0
    assert "[INFO]" in status_res.stdout and "[ERROR]" not in status_res.stderr
    assert "--status-only" in experimental.hdr_command()


def test_rocm_check_rejects_cpu_build_and_compares_the_correct_gpu(monkeypatch, capsys):
    from bc250cc.infrastructure.gpu.stack import experimental

    class Matrix:
        def reshape(self, *_shape):
            return self

        def __mod__(self, _modulo):
            return self

        def __matmul__(self, _other):
            return self

        def cpu(self):
            return self

    devices = []
    props = [SimpleNamespace(gcnArchName="gfx1100", name="Other GPU"),
             SimpleNamespace(gcnArchName="gfx1013:xnack-", name="BC-250")]
    torch = SimpleNamespace(
        version=SimpleNamespace(hip=None), __version__="test", float32="float32",
        cuda=SimpleNamespace(is_available=lambda: True, device_count=lambda: 2,
                             get_device_properties=props.__getitem__, synchronize=devices.append),
        device=lambda kind, index: (kind, index), arange=lambda *args, **kwargs: Matrix(),
        allclose=lambda *args, **kwargs: True,
    )
    monkeypatch.setitem(sys.modules, "torch", torch)
    with pytest.raises(SystemExit, match="CPU or CUDA"):
        exec(experimental.ROCM_PROBE, {})
    torch.version.hip = "6.4"
    exec(experimental.ROCM_PROBE, {})
    assert devices == [("cuda", 1)]
    assert "matched the CPU reference" in capsys.readouterr().out
    torch.allclose = lambda *args, **kwargs: False
    with pytest.raises(SystemExit, match="differs from the CPU reference"):
        exec(experimental.ROCM_PROBE, {})


def test_rocm_status_distinguishes_missing_torch_from_a_failed_install(monkeypatch, capsys):
    import sys

    from bc250cc.infrastructure.gpu.stack import experimental

    monkeypatch.delitem(sys.modules, "torch", raising=False)
    monkeypatch.setattr(sys, "path", [])
    monkeypatch.setattr(sys, "argv", ["-c", "--status-only"])
    with pytest.raises(SystemExit) as result:
        exec(experimental.ROCM_PROBE, {})
    assert result.value.code == 0
    assert "NOT INSTALLED" in capsys.readouterr().out
    monkeypatch.setattr(sys, "argv", ["-c"])
    with pytest.raises(SystemExit, match="PyTorch is missing"):
        exec(experimental.ROCM_PROBE, {})


def test_rocm_preparation_keeps_only_a_verified_offline_install(tmp_path, monkeypatch):
    import sys
    import venv

    from bc250cc.infrastructure.gpu.stack import experimental

    destination = tmp_path / "data/rocm"
    wheelhouse = tmp_path / "local wheels"
    wheelhouse.mkdir()
    (wheelhouse / "torch-1.0-cp314-cp314-linux_x86_64.whl").touch()
    monkeypatch.setattr("builtins.input", lambda _prompt: str(wheelhouse))
    monkeypatch.setattr(sys, "argv", ["-c", str(destination), experimental.ROCM_PROBE])
    monkeypatch.setattr(venv, "EnvBuilder", lambda **kwargs: SimpleNamespace(create=lambda target: None))
    calls = []

    def run(args, **kwargs):
        calls.append(args)
        if len(calls) == 3:
            raise subprocess.CalledProcessError(1, args)

    monkeypatch.setattr(subprocess, "run", run)
    with pytest.raises(SystemExit, match="could not be prepared"):
        exec(experimental.ROCM_PREPARE, {})
    assert not destination.exists() and not list(destination.parent.iterdir())
    assert "--no-index" in calls[0] and "--no-deps" in calls[0]

    monkeypatch.setattr(subprocess, "run", lambda *args, **kwargs: None)
    exec(experimental.ROCM_PREPARE, {})
    assert destination.is_symlink() and destination.resolve().is_dir()
    with pytest.raises(SystemExit, match="already exists"):
        exec(experimental.ROCM_PREPARE, {})


def test_vulkan_runtimes_expose_actions_and_valid_workflows(monkeypatch, tmp_path):
    from bc250cc.infrastructure.gpu.stack import ai_runtime

    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "path with spaces"))
    monkeypatch.setattr(ai_runtime.platform, "machine", lambda: "x86_64")
    monkeypatch.setattr(ai_runtime.platform, "libc_ver", lambda: ("glibc", "2.42"))
    for key, release in ai_runtime.RELEASES.items():
        runtime = ai_runtime._root() / key / "runtime"
        runtime.mkdir(parents=True)
        (runtime / ".bc250-release").write_text(release.digest + "\n")
        executable = runtime / release.executable
        executable.touch(mode=0o755)
    for family in ("fedora", "arch", "debian", "ubuntu"):
        tools = {"ai_runtimes": ai_runtime.inventory(family=family, immutable=False)}
        for key, status, _, actions in tool_rows(tools):
            assert status == "Installed" and "launch" in actions
            for action in ("install", *actions):
                if action in AI_HELP_ACTIONS:
                    continue
                script = ai_runtime.command(key, action, family=family, immutable=False)
                assert subprocess.run(["bash", "-n"], input=script, text=True).returncode == 0
    stale_marker = ai_runtime._root() / "llama" / "runtime" / ".bc250-release"
    stale_marker.write_text("a" * 64 + "\n")
    tools = {"ai_runtimes": ai_runtime.inventory(family="fedora", immutable=False)}
    llama = next(row for row in tool_rows(tools) if row[0] == "llama")
    assert llama[1] == "Update available" and "update" in llama[3]
    with pytest.raises(ValueError):
        ai_runtime.command("llama", "install", family="fedora", immutable=True)
    monkeypatch.setattr(ai_runtime.platform, "libc_ver", lambda: ("glibc", "2.36"))
    assert not ai_runtime.inventory(family="debian", immutable=False)["llama"]["supported"]
    assert ai_runtime.inventory(family="debian", immutable=False)["whisper"]["supported"]



def test_vulkan_check_does_not_report_success_after_an_smu_failure():
    from bc250cc.infrastructure.gpu.stack import ai_runtime

    script = "\n".join((
        "set -e",
        "bc250_find_board() { return 0; }",
        "bc250_require_responsive_smu() { return 69; }",
        'bc250_select_device() { echo "GPU reached"; }',
        ai_runtime._probe("diffusion", "./sd-cli"),
        'echo "Runtime check completed."',
    ))
    result = subprocess.run(["bash", "-c", script], capture_output=True, text=True)
    assert result.returncode == 69
    assert not result.stdout


def test_file_prompt_launches_a_downloaded_model_and_cancels_when_missing(tmp_path):
    import shlex

    from bc250cc.infrastructure.gpu.stack import ai_runtime

    model = tmp_path / "a model.gguf"
    script = ai_runtime._READ_FILES + f'\nbc250_file "GGUF path: " {shlex.quote(str(model))}\nprintf "Selected %s" "$file"'
    cancelled = subprocess.run(["bash", "-c", script], input="\n", capture_output=True, text=True)
    assert cancelled.returncode == 0
    assert "Download starter model" in cancelled.stdout and "Cancelled" in cancelled.stdout
    assert "Selected " not in cancelled.stdout
    model.write_bytes(b"test")
    selected = subprocess.run(["bash", "-c", script], input="\n", capture_output=True, text=True)
    assert selected.returncode == 0
    assert f"Selected {model}" in selected.stdout
