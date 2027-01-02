"""The receiver and the TV: Dolby Digital 5.1 over HDMI and HDMI-CEC.

AC-3 selects PipeWire's own AC-3 profile set for the BC-250's audio function;
CEC runs Valve's cecd, built here from one reviewed commit where the system
does not ship it. Nothing here touches real audio, udev or systemd.
"""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

import pytest
from bc250cc.infrastructure import accessories
from bc250cc.infrastructure.accessories import hdmi_ac3, hdmi_cec

FAMILIES = ("arch", "manjaro", "cachyos", "fedora", "bazzite", "debian", "ubuntu", "steamos")


# ------------------------------------------------------------------ AC-3


@pytest.fixture
def ac3(tmp_path, monkeypatch):
    """A BC-250 with WirePlumber 0.5 and PipeWire's AC-3 profile set."""
    monkeypatch.setattr(hdmi_ac3, "audio_function_present", lambda: True)
    monkeypatch.setattr(hdmi_ac3, "wireplumber_version", lambda output=None: (0, 5))
    monkeypatch.setattr(hdmi_ac3.shutil, "which", lambda name: f"/usr/bin/{name}")
    profile = tmp_path / "hdmi-ac3.conf"
    profile.write_text(".include default.conf\n", encoding="utf-8")
    monkeypatch.setattr(hdmi_ac3, "PROFILE_SET", profile)
    monkeypatch.setattr(hdmi_ac3, "UDEV_RULE", tmp_path / "udev" / "91-bc250-control-center-hdmi-ac3.rules")
    monkeypatch.setattr(hdmi_ac3, "FOREIGN_SYSTEM", (tmp_path / "udev" / "91-bc250-hdmi-ac3.rules",))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    monkeypatch.setattr(hdmi_ac3, "receiver_takes_ac3", lambda: False)
    monkeypatch.setattr(hdmi_ac3, "a52_plugin_present", lambda dirs=None: True)
    monkeypatch.setattr(hdmi_ac3, "command_output", lambda argv, **kwargs: "")
    return tmp_path


def _configure(tmp_path: Path) -> None:
    rule = hdmi_ac3.UDEV_RULE
    rule.parent.mkdir(parents=True, exist_ok=True)
    rule.write_text(hdmi_ac3.UDEV_TEXT, encoding="utf-8")
    hdmi_ac3.wireplumber_path().parent.mkdir(parents=True, exist_ok=True)
    hdmi_ac3.wireplumber_path().write_text(hdmi_ac3.WIREPLUMBER_TEXT, encoding="utf-8")


def test_ac3_waits_for_apt_to_release_the_package_lock():
    for required in (("pulseaudio-utils",), None):
        lines = hdmi_ac3._package_lines("ubuntu", required)
        install = next(line for line in lines if "apt-get" in line and "install -y" in line)
        assert "DPkg::Lock::Timeout=120" in install


def test_ac3_is_offered_only_with_the_audio_function_and_wireplumber_05():
    assert hdmi_ac3.supported("arch", version=(0, 5), audio=False)[0] is False
    ok, reason = hdmi_ac3.supported("arch", version=(0, 4), audio=True)
    assert not ok and "0.5" in reason
    assert hdmi_ac3.supported("alpine", version=(0, 5), audio=True)[0] is False


def test_the_wireplumber_version_is_read_from_its_own_banner():
    banner = "wireplumber\nCompiled with libwireplumber 0.5.17\nLinked with libwireplumber 0.5.17\n"
    assert hdmi_ac3.wireplumber_version(banner) == (0, 5)
    assert hdmi_ac3.wireplumber_version("") is None


def test_a_receiver_is_recognised_by_the_formats_its_eld_lists(tmp_path):
    card = tmp_path / "card1"
    card.mkdir()
    (card / "eld#0.0").write_text(
        "monitor_present\t\t1\neld_valid\t\t1\nsad0_coding_type\t[0x1] LPCM\n", encoding="utf-8"
    )
    assert not hdmi_ac3.receiver_takes_ac3(tmp_path)
    (card / "eld#0.1").write_text(
        "monitor_present\t\t1\nsad1_coding_type\t[0x2] AC-3\n", encoding="utf-8"
    )
    assert hdmi_ac3.receiver_takes_ac3(tmp_path)
    (card / "eld#0.1").write_text("monitor_present\t\t0\nsad1_coding_type\t[0x2] AC-3\n", encoding="utf-8")
    assert not hdmi_ac3.receiver_takes_ac3(tmp_path)


def test_ac3_states(ac3, monkeypatch):
    assert hdmi_ac3.inventory("cachyos")["state"] == "not-installed"
    _configure(ac3)
    assert hdmi_ac3.inventory("cachyos")["state"] == "installed"
    monkeypatch.setattr(
        hdmi_ac3, "command_output",
        lambda argv, **kwargs: "alsa_output.pci-0000_01_00.1.hdmi-ac3-surround" if argv[:2] == ["pactl", "get-default-sink"] else "",
    )
    assert hdmi_ac3.inventory("cachyos")["state"] == "active"
    monkeypatch.setattr(hdmi_ac3, "a52_plugin_present", lambda dirs=None: False)
    assert hdmi_ac3.inventory("bazzite")["state"] == "reboot-required"


def test_another_toolkits_ac3_setup_is_left_alone(ac3):
    foreign = hdmi_ac3.FOREIGN_SYSTEM[0]
    foreign.parent.mkdir(parents=True)
    foreign.write_text("keyboardspecialist\n", encoding="utf-8")
    assert hdmi_ac3.inventory("steamos")["state"] == "managed-elsewhere"
    assert str(foreign) in hdmi_ac3.install_command("steamos")


def test_earlier_or_root_only_control_center_ac3_rule_is_recognised_as_ours(ac3):
    """R-57e80572: our own 91-bc250-control-center-hdmi-ac3.rules with prefix or 0600 mode."""
    rule = hdmi_ac3.UDEV_RULE
    rule.parent.mkdir(parents=True, exist_ok=True)
    rule.write_text("# Managed by BC250 Control Center\nSUBSYSTEM==\"sound\"\n", encoding="utf-8")
    hdmi_ac3.wireplumber_path().parent.mkdir(parents=True, exist_ok=True)
    hdmi_ac3.wireplumber_path().write_text(hdmi_ac3.WIREPLUMBER_TEXT, encoding="utf-8")
    assert hdmi_ac3.inventory("bazzite")["state"] == "installed"
    root_script = hdmi_ac3._root_script(False)
    assert f"chmod 0644 {rule}" in root_script
    assert f"grep -qF '{hdmi_ac3.MARKER_PREFIX}'" in root_script


@pytest.mark.parametrize(("family", "expected", "absent"), [
    ("cachyos", "pacman -S --needed --noconfirm alsa-plugins ffmpeg", "rpm-ostree"),
    ("fedora", "dnf install -y alsa-plugins-a52", "pacman"),
    ("debian", "libasound2-plugins", "pacman"),
    ("bazzite", "rpm-ostree install --idempotent alsa-plugins-a52", "dnf install"),
])
def test_ac3_installs_the_distributions_own_encoder(ac3, family, expected, absent):
    command = hdmi_ac3.install_command(family)
    assert expected in command and absent not in command
    assert "/etc/alsa/conf.d/60-a52-encoder.conf" in command
    assert "ACP_PROFILE_SET" in command and "hdmi-ac3.conf" in command
    assert "api.alsa.start-delay = 1536" in command
    assert "session.suspend-timeout-seconds = 3600" in command


def test_steamos_keeps_the_rule_across_updates_and_installs_no_package(ac3):
    command = hdmi_ac3.install_command("steamos")
    assert str(hdmi_ac3.KEEP_FILE) in command
    assert "bc250_require_password" in command
    assert "not part of this SteamOS image" in command


def test_the_a52_link_is_only_taken_back_when_control_center_made_it(ac3):
    command = hdmi_ac3.remove_command("cachyos")
    record = str(hdmi_ac3.A52_LINK_RECORD)
    assert f"[ -f {record} ] && [ -L {hdmi_ac3.A52_LINK} ]" in command
    # The encoder packages stay: other programs may use them.
    assert "pacman -R" not in command and "apt-get remove" not in command


@pytest.mark.skipif(shutil.which("bash") is None, reason="bash is needed to parse the scripts")
@pytest.mark.parametrize("family", FAMILIES)
def test_every_ac3_script_parses(ac3, family):
    for command in (hdmi_ac3.install_command(family), hdmi_ac3.remove_command(family)):
        assert subprocess.run(["bash", "-n"], input=command, text=True).returncode == 0
    for steamos in (True, False):
        assert subprocess.run(["sh", "-n"], input=hdmi_ac3._root_script(steamos), text=True).returncode == 0


_CARDS = """Card #46
\tName: alsa_card.pci-0000_01_00.1
\tProperties:
\t\tdevice.vendor.id = "0x1002"
\t\tdevice.product.id = "0x13ff"
\tProfiles:
\t\toutput:hdmi-stereo: Digital Stereo (HDMI) Output (sinks: 1, sources: 0, priority: 5900, available: no)
\t\toutput:hdmi-stereo-extra1: Digital Stereo (HDMI 2) Output (sinks: 1, sources: 0, priority: 5700, available: yes)
\t\toutput:hdmi-ac3-surround: Digital Surround 5.1 (HDMI/AC3) Output (sinks: 1, sources: 0, priority: 100, available: unknown)
\t\toutput:hdmi-ac3-surround-extra1: Digital Surround 5.1 (HDMI 2/AC3) Output (sinks: 1, sources: 0, priority: 100, available: unknown)
\tActive Profile: @ACTIVE@
Card #47
\tName: alsa_card.usb-Generic
\tProperties:
\t\tdevice.product.id = "0x0b21"
\tActive Profile: output:analog-stereo
"""


@pytest.mark.skipif(shutil.which("bash") is None, reason="bash is needed to run the selection")
@pytest.mark.parametrize(("active", "want", "chosen", "rejected"), [
    # PipeWire lists the AC-3 profiles as "available: unknown" (measured on a
    # BC-250 with spa-acp-tool); the port the sound is on decides.
    ("output:hdmi-stereo-extra1", "ac3", "output:hdmi-ac3-surround-extra1", False),
    ("output:hdmi-ac3-surround-extra1", "stereo", "output:hdmi-stereo-extra1", False),
    # Off: the connected stereo port (extra1) picks the AC-3 port.
    ("off", "ac3", "output:hdmi-ac3-surround-extra1", False),
    ("off", "ac3", "output:hdmi-ac3-surround-extra1", True),
])
def test_the_ac3_profile_stays_on_the_port_the_sound_was_on(tmp_path, active, want, chosen, rejected):
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    (tmp_path / "cards").write_text(_CARDS.replace("@ACTIVE@", active), encoding="utf-8")
    sink = f"alsa_output.pci-0000_01_00.1.{chosen.removeprefix('output:')}"
    pactl = bin_dir / "pactl"
    pactl.write_text(
        "#!/bin/sh\n"
        f'case "$1 $2" in\n'
        '  "info ") echo "Server Name: PulseAudio (on PipeWire)" ;;\n'
        f'  "list cards") cat {tmp_path / "cards"} ;;\n'
        f'  "list sinks") echo "1 alsa_output.pci-0000_01_00.1.old module RUNNING"; echo "2 {sink} module RUNNING" ;;\n'
        f'  "set-card-profile "*) echo "$*" >> {tmp_path / "calls"}; exit {int(rejected)} ;;\n'
        f'  *) echo "$*" >> {tmp_path / "calls"} ;;\n'
        "esac\n",
        encoding="utf-8",
    )
    pactl.chmod(0o755)
    script = hdmi_ac3._SELECT + f"\nif ! bc250_select {want}; then exit 1; fi\n"
    result = subprocess.run(
        ["bash", "-c", script], capture_output=True, text=True, timeout=30,
        env={**os.environ, "PATH": f"{bin_dir}:{os.environ['PATH']}"},
    )
    assert result.returncode == int(rejected), result.stdout + result.stderr
    calls = (tmp_path / "calls").read_text(encoding="utf-8").splitlines()
    assert calls[0] == f"set-card-profile alsa_card.pci-0000_01_00.1 {chosen}"
    if rejected:
        assert len(calls) == 1
        assert "audio server rejected" in result.stdout
        assert "[INFO] Profile:" not in result.stdout
    else:
        assert calls[1] == f"set-default-sink {sink}"


# ------------------------------------------------------------------- CEC


@pytest.fixture
def cec(tmp_path, monkeypatch):
    monkeypatch.setattr(hdmi_cec, "kernel_support", lambda config_gz=None: True)
    monkeypatch.setattr(hdmi_cec, "system_cecd", lambda: False)
    monkeypatch.setattr(hdmi_cec, "CEC_CLASS", tmp_path / "cec")
    monkeypatch.setattr(hdmi_cec, "user_service_state", lambda unit: "missing")
    monkeypatch.setattr(hdmi_cec, "command_output", lambda argv, **kwargs: "")
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
    tools = tmp_path / "tools"
    tools.mkdir()
    return tools


def test_cec_needs_the_kernel_option():
    ok, reason = hdmi_cec.supported("arch", kernel=False)
    assert not ok and "CONFIG_DRM_DISPLAY_DP_AUX_CEC" in reason
    assert hdmi_cec.supported("arch", kernel=None)[0] is True
    assert hdmi_cec.supported("gentoo", kernel=True)[0] is False


def test_cec_adapters_come_from_the_kernels_cec_class(tmp_path):
    (tmp_path / "cec0").mkdir(parents=True)
    assert hdmi_cec.adapters(tmp_path) == ["cec0"]
    assert hdmi_cec.adapters(tmp_path / "missing") == []


def test_a_bundled_cecd_goes_through_its_states(cec, monkeypatch):
    assert hdmi_cec.inventory("arch", cec)["state"] == "not-installed"
    folder = cec / hdmi_cec.FOLDER
    folder.mkdir()
    (folder / "cecd").write_text("", encoding="utf-8")
    (folder / hdmi_cec.VERSION_MARKER).write_text("0.2.0\n", encoding="utf-8")
    assert hdmi_cec.inventory("arch", cec)["state"] == "update-available"
    (folder / hdmi_cec.VERSION_MARKER).write_text(hdmi_cec.VERSION + "\n", encoding="utf-8")
    monkeypatch.setattr(hdmi_cec, "user_service_state", lambda unit: "active")
    assert hdmi_cec.inventory("arch", cec)["state"] == "active"


def test_steamos_uses_its_own_cecd_and_keeps_steams_settings(cec, monkeypatch):
    info = hdmi_cec.inventory("steamos", cec)
    assert info["mode"] == "system" and info["state"] == "not-installed"
    command = hdmi_cec.install_command("steamos", cec)
    assert "cargo" not in command and "sudo" not in command
    assert 'osd_name = \\"BC-250\\"' in command or 'osd_name = "BC-250"' in command
    # Steam's own CEC settings decide when the TV follows the console.
    assert "wake_tv" not in command
    config = hdmi_cec.config_path()
    config.parent.mkdir(parents=True)
    config.write_text(hdmi_cec.config_text(follow_console=False), encoding="utf-8")
    monkeypatch.setattr(hdmi_cec, "command_output", lambda argv, **kwargs: "active")
    assert hdmi_cec.inventory("steamos", cec)["state"] == "active"


def test_cecd_is_built_from_the_reviewed_commit(cec):
    command = hdmi_cec.install_command("arch", cec)
    assert f"fetch -q --depth 1 {hdmi_cec.REPOSITORY}.git {hdmi_cec.REVIEWED_REVISION}" in command
    assert command.index("rev-parse HEAD") < command.index("cargo build --release --locked")
    assert hdmi_cec.MIN_RUST in command
    assert 'export PATH="$HOME/.cargo/bin:$PATH"' in command
    assert 'SUBSYSTEM=="cec", TAG+="uaccess"' in command
    assert "dbus-1/services" in command and hdmi_cec.SERVICE in command
    assert "wake_tv = true" in command and "suspend_tv = true" in command
    assert "LICENSE.linux-cec-sys" in command


def test_bazzite_builds_cecd_in_the_official_rust_image(cec):
    command = hdmi_cec.install_command("bazzite", cec)
    assert hdmi_cec.BUILD_IMAGE in command and "docker.io/library/rust:" in hdmi_cec.BUILD_IMAGE
    # The source is fetched and verified inside the container as well.
    assert hdmi_cec.REVIEWED_REVISION in command and "rev-parse HEAD" in command
    assert "rpm-ostree" not in command and "pacman" not in command
    assert "cargo build --release --locked" in command


def test_the_rust_floor_is_the_locked_dependencies_own():
    # zbus 5.18, in the reviewed Cargo.lock, declares rust-version 1.87.
    assert hdmi_cec.MIN_RUST == "1.87.0"


@pytest.mark.parametrize("family", ["debian", "ubuntu"])
def test_an_old_distribution_rust_falls_back_to_the_container(cec, family):
    command = hdmi_cec.install_command(family, cec)
    # Native only when the installed or offered rustc is new enough.
    assert command.index("bc250_rust_ok") < command.index(hdmi_cec.BUILD_IMAGE)
    assert "apt-cache policy rustc" in command
    assert "sudo apt-get install -y podman" in command


@pytest.mark.skipif(shutil.which("bash") is None, reason="bash is needed to run the check")
@pytest.mark.parametrize(("reported", "ok"), [
    (None, "0"), ("1.75.0", "0"), ("1.85.1", "0"), ("1.87.0", "1"), ("1.99.0", "1"),
])
def test_the_rust_check_survives_pipefail_and_reads_the_version(tmp_path, reported, ok):
    tools = tmp_path / "bin"
    tools.mkdir()
    for name in ("awk", "sort", "head", "sed"):
        (tools / name).symlink_to(shutil.which(name))
    if reported:
        rustc = tools / "rustc"
        rustc.write_text(f"#!/bin/sh\necho 'rustc {reported} (0000000 2026-01-01)'\n", encoding="utf-8")
        rustc.chmod(0o755)
    script = "set -Eeuo pipefail\n" + hdmi_cec._rust_check() + '\necho "ok=$bc250_rust_ok"\n'
    result = subprocess.run(
        [shutil.which("bash"), "-c", script], capture_output=True, text=True,
        env={"PATH": str(tools), "HOME": str(tmp_path)},
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == f"ok={ok}"


def test_the_user_unit_runs_the_bundled_cecd(tmp_path):
    unit = hdmi_cec.unit_text(tmp_path / "cecd")
    assert f"ExecStart={tmp_path}/cecd/cecd -e" in unit
    assert f"BusName={hdmi_cec.BUS_NAME}" in unit


def test_removing_cec_takes_back_only_what_control_center_added(cec):
    command = hdmi_cec.remove_command("arch", cec)
    assert f"grep -qxF '{hdmi_cec.MARKER}'" in command
    assert "rm -rf --" in command and str(cec / hdmi_cec.FOLDER) in command
    steamos = hdmi_cec.remove_command("steamos", cec)
    assert "sudo" not in steamos and "rm -rf" not in steamos


@pytest.mark.skipif(shutil.which("bash") is None, reason="bash is needed to parse the scripts")
@pytest.mark.parametrize("family", FAMILIES)
def test_every_cec_script_parses(cec, family):
    for command in (
        hdmi_cec.install_command(family, cec),
        hdmi_cec.remove_command(family, cec),
    ):
        assert subprocess.run(["bash", "-n"], input=command, text=True).returncode == 0


def test_the_accessory_dispatch_reaches_both(ac3, cec):
    assert "hdmi-ac3.conf" in accessories.accessory_command("hdmi_ac3", "install", family="fedora", tool_dir=cec)
    assert "cecd" in accessories.accessory_command("hdmi_cec", "remove", family="fedora", tool_dir=cec)
    assert {"hdmi_ac3", "hdmi_cec"} <= set(accessories.ACCESSORIES)


def test_a_display_without_ac3_is_warned_about_before_anything_changes(ac3, monkeypatch):
    command = hdmi_ac3.install_command("cachyos")
    assert "plays it as silence" in command
    assert command.index("plays it as silence") < command.index("sudo sh -c")
    monkeypatch.setattr(hdmi_ac3, "receiver_takes_ac3", lambda: True)
    assert "plays it as silence" not in hdmi_ac3.install_command("cachyos")


def test_the_start_delay_is_matched_by_node_name_not_alsa_name():
    """Through the a52 plugin alsa.name is empty; such a rule never fires."""
    text = hdmi_ac3.WIREPLUMBER_TEXT
    assert "alsa.name" not in text.split("monitor.alsa.rules", 1)[1].replace("# by node name: through the a52 plugin alsa.name is empty.", "")
    assert 'node.name = "~alsa_output.pci-.*hdmi-ac3-surround.*"' in text
    assert "api.alsa.start-delay = 1536" in text


def test_a_package_owned_a52_definition_is_never_replaced():
    script = hdmi_ac3._root_script(False)
    assert "ln -sfn" not in script and "ln -s " in script
    assert f"[ ! -e {hdmi_ac3.A52_LINK} ] && [ ! -L {hdmi_ac3.A52_LINK} ]" in script


@pytest.mark.parametrize('manager, expected', [('systemd', 'systemd'), ('openrc', 'openrc'), ('desktop', 'pending')])
def test_ac3_restarts_only_the_user_audio_service(manager, expected, tmp_path):
    run_dir = tmp_path / 'systemd'
    if manager == 'systemd':
        run_dir.mkdir()
    script = hdmi_ac3._RESTART_WIREPLUMBER.replace('/run/systemd/system', str(run_dir))
    mocks = f'''
systemctl() {{ echo systemd; }}
rc-service() {{
  if [ "$2" = --exists ]; then [ "{manager}" = openrc ]; else echo openrc; fi
}}
'''
    result = subprocess.run(['bash', '-c', 'set -e\n' + mocks + script + '\n[ "$bc250_audio_session_restart" = 0 ] || echo pending'],
                            capture_output=True, text=True)
    assert expected in result.stdout


def test_ac3_disconnected_audio_server_is_not_reported_as_missing_hardware():
    result = subprocess.run(
        ['bash', '-c', 'pactl() { return 1; }\n' + hdmi_ac3._SELECT + '\nbc250_select ac3'],
        capture_output=True, text=True,
    )
    assert result.returncode == 1
    assert 'cannot connect to the session audio server' in result.stdout
    assert 'card was not found' not in result.stdout
