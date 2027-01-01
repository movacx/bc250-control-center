import pytest  # noqa: E402
from bc250cc.infrastructure.distros.cachyos.cachyos_bc250_kernel import (
    CACHYOS_BC250_ACTIONS,
    CACHYOS_BC250_INCLUDE,
    CACHYOS_BC250_REPOSITORY,
    build_cachyos_bc250_kernel_command,
    masta_bc250_stack_state,
    masta_bc250_stack_supported,
)


@pytest.fixture(autouse=True)
def _fresh_stack_state():
    import bc250cc.infrastructure.distros.cachyos.cachyos_bc250_kernel as module

    module._stack_state_cache.clear()
    yield
    module._stack_state_cache.clear()


def test_masta_stack_state_reports_kernel_and_repository_mesa(monkeypatch, tmp_path):
    import bc250cc.infrastructure.distros.cachyos.cachyos_bc250_kernel as module

    include = tmp_path / "bc250.conf"
    include.write_text("[bc250-cachyos]\n")
    monkeypatch.setattr(module, "CACHYOS_BC250_INCLUDE", str(include))
    monkeypatch.setattr(module, "_resolved_repository_valid", lambda anchor: True)
    monkeypatch.setattr(module.platform, "release", lambda: "7.1.5-cachyos-bc250")

    class Result:
        returncode = 0

        def __init__(self, stdout):
            self.stdout = stdout

    def run(args, **_kwargs):
        if args[1] == "-Qq":
            # One query for every package: pacman lists the installed ones.
            return Result("".join(f"{package}\n" for package in args[2:] if package != "mesa-git"))
        return Result(
            "bc250-cachyos mesa 26.2.0 [installed]\n"
            "bc250-cachyos vulkan-radeon 26.2.0 [installed]\n"
        )

    monkeypatch.setattr(module.subprocess, "run", run)
    monkeypatch.setattr(module, "_fallback_kernels", lambda _release: ["7.1.4-1-cachyos"])
    monkeypatch.setattr(module, "pahole_dependency_state", lambda: {"ready": True})
    state = masta_bc250_stack_state(distro_id="cachyos", family="cachyos")

    assert state == {
        "supported": True,
        "repository_configured": True,
        "kernel_release": "7.1.5-cachyos-bc250",
        "kernel_is_bc250": True,
        "kernel_fallbacks": ["7.1.4-1-cachyos"],
        "proton_installed": {"native": True, "ge": True, "slr": True},
        "extras_installed": {"fixes": True, "paccache": True, "ch7218": True, "dual-audio": True,
                             "q36": True, "pytorch": True},
        "variants_installed": {"stable": True, "rc": True, "bore": True},
        "meta_installed": True,
        "cec_package_installed": True,
        "kernel_installed": True,
        "kernel_active": True,
        "kernel_variant": "stable",
        "mesa_installed": True,
        "mesa_git": False,
        "pahole_dependency": {"ready": True},
    }


def test_masta_stack_support_is_exact_not_arch_family_wide():
    assert masta_bc250_stack_supported(distro_id="arch", family="arch")
    assert masta_bc250_stack_supported(distro_id="cachyos", family="cachyos")
    assert masta_bc250_stack_supported(distro_id="cachy", family="cachyos")
    assert not masta_bc250_stack_supported(distro_id="manjaro", family="manjaro")
    assert not masta_bc250_stack_supported(distro_id="endeavouros", family="arch")
    assert not masta_bc250_stack_supported(distro_id="artix", family="arch")
    assert not masta_bc250_stack_supported(distro_id="fedora", family="fedora")


def test_masta_stack_state_recognizes_an_exact_external_repository(monkeypatch, tmp_path):
    import bc250cc.infrastructure.distros.cachyos.cachyos_bc250_kernel as module

    monkeypatch.setattr(module, "CACHYOS_BC250_INCLUDE", str(tmp_path / "absent"))

    class Result:
        returncode = 0

        def __init__(self, stdout):
            self.stdout = stdout

    def run(args, **_kwargs):
        if args[0] == "pacman-conf":
            if args[1] == "--repo-list":
                return Result("bc250-cachyos\ncachyos-v3\ncore\n")
            if args[-1] == "Server":
                return Result(
                    "https://github.com/MastaG/linux-cachyos-bc250/releases/download/repo\n"
                )
            return Result(
                "PackageOptional\nPackageTrustAll\n"
                "DatabaseOptional\nDatabaseTrustAll\n"
            )
        if args[1] == "-Qq":
            # One query for every package: pacman lists the installed ones.
            return Result("".join(f"{package}\n" for package in args[2:]))
        return Result(
            "bc250-cachyos mesa 26.2.0 [installed]\n"
            "bc250-cachyos vulkan-radeon 26.2.0 [installed]\n"
        )

    monkeypatch.setattr(module.subprocess, "run", run)
    state = masta_bc250_stack_state(distro_id="cachyos", family="cachyos")

    assert state["repository_configured"] is True
    assert state["mesa_installed"] is True


def test_cachyos_kernel_workflow_has_a_fixed_reviewable_target():
    command = build_cachyos_bc250_kernel_command()

    assert CACHYOS_BC250_REPOSITORY in command
    assert CACHYOS_BC250_INCLUDE in command
    assert "bc250-cachyos/linux-cachyos-bc250 bc250-cachyos/linux-cachyos-bc250-headers" in command
    assert "Optional TrustAll" in command
    assert "arch) bc250_anchor='core'" in command
    assert "cachyos|cachy) bc250_anchor='cachyos-v3'" in command
    assert "BC250_REBOOT_REQUIRED=1" in command
    assert "export LANG=C LC_ALL=C" in command
    assert "was not verified as the installed bc250-cachyos build" in command
    assert 'rm -rf -- "$bc250_stage"' in command
    assert "$HOME" not in command


def test_cachyos_mesa_and_full_workflows_keep_their_scopes_explicit():
    mesa = build_cachyos_bc250_kernel_command("mesa")
    full = build_cachyos_bc250_kernel_command("full")

    assert {"kernel", "mesa", "full"} <= CACHYOS_BC250_ACTIONS
    assert "Installing stable BC-250 patched Mesa" in mesa
    assert "bc250-cachyos/mesa bc250-cachyos/vulkan-radeon" in mesa
    assert "sudo pacman -Syu --print --noconfirm --print-format '%n'" in mesa
    assert 'sudo pacman -Su "${bc250_scope_guard[@]}" "${bc250_packages[@]}"' in mesa
    assert "--needed" not in mesa
    assert "linux-cachyos-bc250 linux-cachyos-bc250-headers" not in mesa
    assert "bc250-cachyos/lib32-mesa bc250-cachyos/lib32-vulkan-radeon" in mesa
    assert "multilib is unavailable" in mesa
    assert "BC250_REBOOT_REQUIRED=1" not in mesa
    assert "bc250-cachyos/linux-cachyos-bc250-headers" in full
    assert "Installing stable BC-250 patched Mesa" in full
    assert full.count("sudo pacman -Syu") == 1
    assert "--ignore 'mesa*,lib32-mesa*,vulkan-*" in build_cachyos_bc250_kernel_command("kernel")
    assert "--ignore 'linux-cachyos-bc250*" in mesa
    assert "bc250_scope_guard=()" in full
    assert '"${bc250_scope_guard[@]}"' in full


def test_cachyos_configuration_is_checked_and_backed_up_before_replacement():
    command = build_cachyos_bc250_kernel_command("full")
    assert command.index("No supported CachyOS or core repository") < command.index("sudo install -D")
    assert command.index("DNS cannot resolve github.com") < command.index("sudo install -D")
    assert command.index('sudo cp -a /etc/pacman.conf') < command.index('sudo install -m 0644')
    assert "Reusing the existing verified MastaG BC-250 repository" in command
    assert "unexpected server, signature policy, or priority" in command
    assert "-r 'bc250-cachyos' Server" in command
    assert "-r 'bc250-cachyos' SigLevel" in command
    assert "full system upgrade" in command


@pytest.mark.parametrize("external", [True, False])
def test_cachyos_reconciles_managed_includes_with_resolved_repositories(tmp_path, external):
    import shutil
    import subprocess

    if not shutil.which("pacman-conf"):
        pytest.skip("Requires pacman-conf")
    release = tmp_path / "os-release"
    release.write_text("ID=cachyos\n")
    conf = tmp_path / "pacman.conf"
    include = tmp_path / "managed.conf"
    include.write_text("[bc250-cachyos]\nSigLevel = Optional TrustAll\n"
                       "Server = https://github.com/MastaG/linux-cachyos-bc250/releases/download/repo\n")
    repos = tmp_path / "repos.conf"
    repos.write_text("[cachyos-v4]\nServer = https://example.org\n")
    original = "[options]\n" + (include.read_text() if external else "")
    original += f" Include = {include} # old\nInclude={include}\nInclude = {repos}\n"
    conf.write_text(original)
    command = build_cachyos_bc250_kernel_command("kernel")
    command = command.replace("/etc/os-release", str(release)).replace("/etc/pacman.conf", str(conf))
    command = command.replace(CACHYOS_BC250_INCLUDE, str(include))
    command = command.replace("/var/backups", str(tmp_path / "backups"))
    command = """
getent() { return 0; }
sudo() { if test "$1" = pacman; then return 99; fi; "$@"; }
""" + command
    for _ in range(2):
        result = subprocess.run(["bash", "-c", command], capture_output=True, text=True)
        assert result.returncode == 99, result.stdout + result.stderr
        assert conf.read_text().count(str(include)) == (0 if external else 1)
        names = subprocess.check_output(["pacman-conf", "--config", str(conf), "--repo-list"], text=True)
        assert names.splitlines() == ["bc250-cachyos", "cachyos-v4"]


def test_cachyos_workflow_stops_on_dns_failure_before_privileged_changes(tmp_path):
    import subprocess

    release = tmp_path / "os-release"
    release.write_text("ID=arch\n")
    command = build_cachyos_bc250_kernel_command("mesa")
    command = command.replace("/etc/os-release", str(release))
    command = """
pacman() { return 1; }
pacman-conf() { if [[ "$2" == *.check ]]; then echo bc250-cachyos; fi; test "$1" = --config && shift 2; test "$1" = --repo-list && sed -n 's/^\\[\\([^]]*\\)\\]$/\\1/p' "$bc250_pacman_conf"; }
getent() { return 2; }
sudo() { echo UNEXPECTED_PRIVILEGE; return 99; }
""" + command
    result = subprocess.run(["bash", "-c", command], capture_output=True, text=True)

    assert result.returncode == 68
    assert "DNS cannot resolve github.com" in result.stdout
    assert "UNEXPECTED_PRIVILEGE" not in result.stdout


def test_cachyos_workflows_are_valid_shell_and_unsupported_host_stops_before_privilege(tmp_path):
    import subprocess

    release = tmp_path / "os-release"
    release.write_text("ID=ubuntu\n")
    for action in CACHYOS_BC250_ACTIONS:
        command = build_cachyos_bc250_kernel_command(action)
        assert subprocess.run(["bash", "-n", "-c", command], capture_output=True).returncode == 0
        command = command.replace("/etc/os-release", str(release))
        # Fail loudly if the platform gate ever permits a privileged call.
        command = "sudo() { echo UNEXPECTED_PRIVILEGE; return 99; }\n" + command
        result = subprocess.run(["bash", "-c", command], capture_output=True, text=True)
        assert result.returncode == 64
        assert "UNEXPECTED_PRIVILEGE" not in result.stdout


def test_exact_arch_and_cachyos_layouts_reach_privilege_only_after_repo_validation(tmp_path):
    """Simulate both documented layouts without touching pacman or /etc."""
    import subprocess

    for distro_id, anchor in (("arch", "core"), ("cachyos", "cachyos-v3"),
                             ("cachyos", "cachyos-v4"), ("cachyos", "cachyos"), ("cachyos", "core")):
        release = tmp_path / f"{distro_id}-os-release"
        pacman_conf = tmp_path / f"{distro_id}-pacman.conf"
        include = tmp_path / f"{distro_id}-bc250.conf"
        release.write_text(f"ID={distro_id}\n")
        pacman_conf.write_text(f"[options]\nColor\n[{anchor}]\nInclude = /tmp/mirrorlist\n")
        command = build_cachyos_bc250_kernel_command("kernel")
        command = command.replace("/etc/os-release", str(release))
        command = command.replace("/etc/pacman.conf", str(pacman_conf))
        command = command.replace(CACHYOS_BC250_INCLUDE, str(include))
        command = '''
pacman() { return 1; }
pacman-conf() { if [[ "$2" == *.check ]]; then echo bc250-cachyos; fi; test "$1" = --config && shift 2; test "$1" = --repo-list && sed -n 's/^\\[\\([^]]*\\)\\]$/\\1/p' "$bc250_pacman_conf"; }
getent() { return 0; }
sudo() { echo PRIVILEGE_BOUNDARY; return 99; }
''' + command
        result = subprocess.run(
            ["bash", "-c", command], capture_output=True, text=True
        )
        assert result.returncode == 99, result.stderr
        assert result.stdout.count("PRIVILEGE_BOUNDARY") == 1
        assert not include.exists()


@pytest.mark.parametrize(("pacman_error", "hint"), [
    (
        ":: installing curl-impersonate (2.4.2-1.1) breaks dependency "
        "'curl-impersonate=2.3.3' required by python-curl_cffi",
        "Check your distribution's repositories for compatible versions",
    ),
    (
        'warning: cannot resolve "pahole>=1:1.31-2", a dependency of "linux-cachyos-bc250-headers"',
        "Use Prepare dependencies in the BC-250 graphics stack row",
    ),
    ("error: failed to synchronize all databases (unable to lock database)", None),
])
def test_cachyos_preflight_failure_reports_pacman_error(tmp_path, pacman_error, hint):
    import subprocess

    release = tmp_path / "os-release"
    pacman_conf = tmp_path / "pacman.conf"
    include = tmp_path / "managed.conf"
    release.write_text("ID=cachyos\n", encoding="utf-8")
    pacman_conf.write_text(
        "[options]\n"
        "[bc250-cachyos]\n"
        "SigLevel = Optional TrustAll\n"
        "Server = https://github.com/MastaG/linux-cachyos-bc250/releases/download/repo\n"
        "[cachyos-v3]\n",
        encoding="utf-8",
    )
    command = build_cachyos_bc250_kernel_command("kernel")
    command = command.replace("/etc/os-release", str(release))
    command = command.replace("/etc/pacman.conf", str(pacman_conf))
    command = command.replace(CACHYOS_BC250_INCLUDE, str(include))
    command = r'''
pacman() { return 1; }
pacman-conf() {
  if test "$1" = --config; then shift 2; fi
  if test "$1" = --repo-list; then printf '%s\n' bc250-cachyos cachyos-v3; return; fi
  if test "$3" = Server; then printf '%s\n' 'https://github.com/MastaG/linux-cachyos-bc250/releases/download/repo'; return; fi
  printf '%s\n' PackageOptional PackageTrustAll DatabaseOptional DatabaseTrustAll
}
getent() { return 0; }
bc250_test_error=$1
sudo() {
  printf 'SUDO %s\n' "$*"
  printf '%s\n' "$bc250_test_error" >&2
  return 91
}
''' + command

    result = subprocess.run(
        ["bash", "-c", command, "test", pacman_error], capture_output=True, text=True
    )

    assert result.returncode == 91
    assert "Reusing the existing verified MastaG BC-250 repository" in result.stdout
    assert "SUDO pacman -Syu" in result.stdout
    assert result.stdout.count("SUDO ") == 1
    assert not include.exists()
    assert pacman_error in result.stdout
    assert "No packages from this transaction were installed." in result.stdout
    if hint is None:
        assert "ERROR:" not in result.stdout
    else:
        detail = pacman_error.removeprefix(":: ").removeprefix("warning: ")
        assert f"ERROR: {detail}" in result.stdout
        assert f"ERROR: {hint}" in result.stdout
    if "pahole" not in pacman_error:
        assert "Prepare dependencies" not in result.stdout


def test_cachyos_workflow_rejects_unknown_actions():
    import pytest

    with pytest.raises(ValueError, match="Unsupported"):
        build_cachyos_bc250_kernel_command("everything")


def test_running_variant_reads_the_uname_suffix():
    from bc250cc.infrastructure.distros.cachyos.cachyos_bc250_kernel import (
        running_bc250_kernel_variant,
    )

    assert running_bc250_kernel_variant("7.2.9-2-cachyos-bc250") == "stable"
    assert running_bc250_kernel_variant("7.3.0-rc6-2-cachyos-rc-bc250") == "rc"
    assert running_bc250_kernel_variant("7.2.9-2-cachyos-bore-bc250") == "bore"
    assert running_bc250_kernel_variant("7.2.9-2-cachyos") == ""
    assert running_bc250_kernel_variant("7.2.4-ogc3.1.fc44.x86_64") == ""


def test_masta_stack_counts_an_rc_kernel_installed_alone(monkeypatch, tmp_path):
    import bc250cc.infrastructure.distros.cachyos.cachyos_bc250_kernel as module

    monkeypatch.setattr(module, "CACHYOS_BC250_INCLUDE", str(tmp_path / "bc250.conf"))
    (tmp_path / "bc250.conf").write_text("[bc250-cachyos]\n")
    monkeypatch.setattr(module.platform, "release", lambda: "7.3.0-rc6-2-cachyos-rc-bc250")

    class Result:
        def __init__(self, code, stdout=""):
            self.returncode = code
            self.stdout = stdout

    def run(args, **_kwargs):
        if args[1] == "-Qq":
            # One query: only the rc kernel is installed, so pacman lists it alone.
            return Result(1, "linux-cachyos-rc-bc250\n" if "linux-cachyos-rc-bc250" in args[2:] else "")
        return Result(0, "")

    monkeypatch.setattr(module.subprocess, "run", run)
    state = masta_bc250_stack_state(distro_id="cachyos", family="cachyos")

    assert state["kernel_installed"] and state["kernel_active"]
    assert state["kernel_variant"] == "rc"


def test_proton_install_touches_only_the_chosen_package_and_removal_needs_no_repository():
    install = build_cachyos_bc250_kernel_command("proton-native")
    assert "bc250_packages=(bc250-cachyos/proton-cachyos-native-bc250)" in install
    assert "linux-cachyos-bc250*" in install and "mesa*" in install  # kept out of the transaction
    assert "Optional TrustAll" in install and "MastaG" in install
    assert "Kernel Manager" not in install
    removal = build_cachyos_bc250_kernel_command("remove-proton-ge")
    assert "pacman -Rns protonge-latest-bc250" in removal
    assert "Include =" not in removal and "-Syu" not in removal


def test_kernel_workflow_says_the_kernel_manager_does_not_list_it():
    command = build_cachyos_bc250_kernel_command("kernel")
    assert "Kernel Manager" in command and "uname -r" in command


def test_the_extras_install_only_their_own_package_and_removal_needs_no_repository():
    for key, package in (("fixes", "bc250-fixes"), ("paccache", "bc250-paccache-cleanup"), ("ch7218", "bc250-ch7218-fw")):
        install = build_cachyos_bc250_kernel_command(f"extra-{key}")
        assert f"bc250_packages=(bc250-cachyos/{package})" in install
        assert "--ignore 'linux-cachyos-bc250*" in install, "the kernel and Mesa are not touched"
        assert f"pacman -Q {package}" in install
        removal = build_cachyos_bc250_kernel_command(f"remove-extra-{key}")
        assert f"pacman -Rns {package}" in removal
        assert "Remove BC-250 extra" in removal
        assert "bc250-cachyos/" not in removal


def test_every_extra_action_is_a_known_action_and_nothing_else_is():
    from bc250cc.infrastructure.distros.cachyos.cachyos_bc250_kernel import (
        CACHYOS_BC250_EXTRA_PACKAGES,
    )

    assert {f"extra-{key}" for key in CACHYOS_BC250_EXTRA_PACKAGES} <= set(CACHYOS_BC250_ACTIONS)
    assert {f"remove-extra-{key}" for key in CACHYOS_BC250_EXTRA_PACKAGES} <= set(CACHYOS_BC250_ACTIONS)
    import pytest

    for bad in ("extra-flash", "extra-fixes;rm", "remove-extra-"):
        with pytest.raises(ValueError):
            build_cachyos_bc250_kernel_command(bad)


def test_installed_packages_are_asked_in_one_pacman_query(monkeypatch, tmp_path):
    import bc250cc.infrastructure.distros.cachyos.cachyos_bc250_kernel as module

    monkeypatch.setattr(module, "CACHYOS_BC250_INCLUDE", str(tmp_path / "absent"))
    monkeypatch.setattr(module, "pahole_dependency_state", lambda: {})
    calls = []

    class Result:
        returncode = 1
        stdout = "linux-cachyos-bc250\n"

    def run(args, **_kwargs):
        calls.append(tuple(args))
        return Result()

    monkeypatch.setattr(module.subprocess, "run", run)
    state = masta_bc250_stack_state(distro_id="cachyos", family="cachyos")
    masta_bc250_stack_state(distro_id="cachyos", family="cachyos")
    assert [call for call in calls if call[:2] == ("pacman", "-Qq")].__len__() == 1
    assert state["variants_installed"]["stable"] is True and state["meta_installed"] is False
