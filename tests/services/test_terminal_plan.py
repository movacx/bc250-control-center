import os
import subprocess
from pathlib import Path

import bc250cc.infrastructure.terminal.terminal_repository as terminal_repository
import pytest
from bc250cc.infrastructure.terminal.terminal_plan import (
    terminal_candidates,
    workflow_wrapper,
)
from bc250cc.infrastructure.terminal.terminal_repository import (
    TerminalLaunchResult,
    TerminalRepository,
)
from bc250cc.shared.operation_contract import OperationExit


def test_wrapper_preserves_command_exit_status_and_logs_quoted_text(tmp_path):
    status = tmp_path / "result status"
    log = tmp_path / "workflow log"
    wrapped = workflow_wrapper(
        "printf '%s\\n' \"literal ; \\\"quoted\\\" $HOME\"; exit 7",
        status,
        log,
    )
    assert "PIPESTATUS" not in wrapped
    assert "status=$?" in wrapped
    result = subprocess.run(
        ["/usr/bin/bash", "-c", wrapped],
        check=False,
        capture_output=True,
        text=True,
        env=os.environ | {"HOME": "/tmp/fixed-home"},
    )
    assert result.returncode == 7
    assert status.read_text(encoding="utf-8") == "7\n"
    evidence = log.read_text(encoding="utf-8")
    assert 'literal ; "quoted" /tmp/fixed-home' in evidence
    # Status 7 is not a status any helper emits, so it resolves to the generic
    # entry with actionable guidance instead of a bare number.
    assert "The workflow did not finish successfully." in evidence
    assert "Diagnostic code: BC250-GENERAL-001" in evidence
    assert "What happened:" in evidence
    assert "How to fix it:" in evidence


def test_wrapper_does_not_read_a_helper_meaning_into_a_workflow_status(tmp_path):
    """65 is DATA-001 for a helper; for a workflow it is whatever ran last."""
    status = tmp_path / "status"
    log = tmp_path / "log"
    wrapped = workflow_wrapper("exit 65", status, log)
    result = subprocess.run(
        ["/usr/bin/bash", "-c", wrapped],
        input="\n",
        check=False,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 65
    assert "rejected an existing or inconsistent configuration" not in result.stdout
    assert "Diagnostic code: BC250-GENERAL-001" in result.stdout


def test_a_command_not_found_keeps_the_shells_own_meaning(tmp_path):
    result = _run_wrapper(tmp_path, "exit 127")
    assert "Diagnostic code: BC250-CMD-001" in result.stdout


def _run_wrapper(tmp_path, command):
    wrapped = workflow_wrapper(command, tmp_path / "status", tmp_path / "log")
    return subprocess.run(["/usr/bin/bash", "-c", wrapped], input="\n", check=False, capture_output=True, text=True)


@pytest.mark.parametrize(("command", "status"), [
    ("echo ':: Proceed with installation? [Y/n] n'; exit 1", OperationExit.CANCELLED),
    ("printf '\\033[1m:: Proceed with installation? [Y/n] N\\033[0m\\n'; "
     "echo '[ERROR] Operation failed at line 12 with exit code 1'; exit 1", OperationExit.CANCELLED),
    ("echo ':: Proceed with installation? [Y/n] y'; echo 'error: failed to commit transaction'; exit 1", 1),
    ("echo ':: Proceed with installation? [Y/n]'; exit 1", 1),
    ("echo ':: Proceed with installation? [Y/n] n'; echo 'error: failed to roll back'; exit 1", 1),
    ("echo ':: Proceed with installation? [Y/n] n'; exit 0", 0),
    ("echo 'Error executing command as another user: Request dismissed'; exit 126", OperationExit.CANCELLED),
    ("echo 'Permission denied'; exit 126", 126),
    ("echo 'Do you want to continue? [Y/n] n'; echo Abort.; exit 1", OperationExit.CANCELLED),
    ("echo 'Is this ok [y/N]: n'; echo 'Operation aborted by the user.'; exit 1", OperationExit.CANCELLED),
])
def test_wrapper_only_classifies_explicit_terminal_cancellation(tmp_path, command, status):
    result = _run_wrapper(tmp_path, command)
    assert result.returncode == status
    assert int((tmp_path / "status").read_text()) == status
    if status == OperationExit.CANCELLED:
        assert "Cancelled:" in result.stdout
        assert "Diagnostic code" not in result.stdout
        assert "You can share" not in result.stdout
    elif status:
        assert "Diagnostic code" in result.stdout


def test_workflow_scopes_locale_to_package_tools_and_keeps_prompt_input(tmp_path, monkeypatch):
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    package = bin_dir / "pacman"
    package.write_text(
        '#!/bin/sh\nIFS= read -r answer\nprintf "package=%s/%s answer=%s\\n" "$LC_ALL" "$LANGUAGE" "$answer"\n'
    )
    sudo = bin_dir / "sudo"
    sudo.write_text('#!/bin/sh\nexec env "$@"\n')
    package.chmod(0o755)
    sudo.chmod(0o755)
    monkeypatch.setenv("PATH", f"{bin_dir}:{os.environ['PATH']}")
    command = (
        'export LANGUAGE=es; printf "workflow=%s\\n" "$LANGUAGE"; '
        'printf "y\\n" | pacman; printf "n\\n" | sudo pacman; '
        'printf "workflow=%s\\n" "$LANGUAGE"'
    )
    wrapped = workflow_wrapper(command, tmp_path / "status", tmp_path / "log", hold=False, inherit_tty=True)
    result = subprocess.run(["bash", "-c", wrapped], check=True, capture_output=True, text=True)
    assert "package=C.UTF-8/C answer=y" in result.stdout
    assert "package=C.UTF-8/C answer=n" in result.stdout
    assert result.stdout.count("workflow=es") == 2


def test_wrapper_explains_the_error_that_stopped_the_workflow(tmp_path):
    # The AUR build failed and was recovered from; Cyan failed later.
    result = _run_wrapper(tmp_path, (
        "echo '[ERROR] AUR/makepkg builds must run as a regular user, not root.'; "
        "echo '[WARN] The AUR build failed; the official Cyan release is installed next instead'; "
        "echo 'ERROR: active init service is not prepared to use the validated Cyan binary'; exit 61"
    ))
    explanation = result.stdout.split("What happened:")[1].split("Last lines from the workflow output:")[0]
    assert "active init service is not prepared" in explanation
    assert "makepkg" not in explanation


def test_wrapper_keeps_the_scripts_own_remediation_lines(tmp_path):
    result = _run_wrapper(tmp_path, "echo '[ERROR] Headers do not match 7.1'; echo '[ERROR] Install linux-headers'; exit 61")
    assert "What happened: Headers do not match 7.1" in result.stdout
    assert "  Install linux-headers" in result.stdout


def test_a_corrupt_download_is_explained_as_one(tmp_path):
    result = _run_wrapper(tmp_path, "echo 'sha256sum: WARNING: 1 computed checksum did NOT match'; exit 1")
    assert "Diagnostic code: BC250-NET-001" in result.stdout


@pytest.mark.parametrize(
    ("terminal_env", "prefix"),
    (
        ("konsole --fullscreen", ("konsole", "--fullscreen", "--new-tab")),
        ("gnome-terminal", ("gnome-terminal", "--")),
        ("kitty", ("kitty", "--title")),
        ("alacritty", ("alacritty", "-T")),
        ("wezterm", ("wezterm", "start")),
        ("foot", ("foot", "-T")),
        ("custom-term --flag", ("custom-term", "--flag", "-e")),
    ),
)
def test_terminal_environment_is_tokenized_into_expected_argv(terminal_env, prefix):
    candidates = terminal_candidates(
        "echo wrapped", "BC250 title", terminal_env=terminal_env, home=Path("/home/test")
    )
    assert candidates[0][:len(prefix)] == prefix
    assert all(isinstance(candidate, tuple) for candidate in candidates)
    assert len(candidates) == len(set(candidates))


def test_malformed_terminal_environment_falls_back_without_raising():
    candidates = terminal_candidates(
        "true", "title", terminal_env="'unterminated", home=Path("/home/test")
    )
    assert candidates[0][0] == "xdg-terminal-exec"


def test_repository_launches_first_available_healthy_candidate(tmp_path, monkeypatch):
    repository = TerminalRepository()
    monkeypatch.setenv("XDG_STATE_HOME", str(tmp_path))
    monkeypatch.setenv("TERMINAL", "kitty")
    monkeypatch.setattr(terminal_repository.shutil, "which", lambda name: f"/usr/bin/{name}")

    class Process:
        pid = 1234

        @staticmethod
        def poll():
            return None

    calls = []
    monkeypatch.setattr(
        terminal_repository.subprocess,
        "Popen",
        lambda argv, **kwargs: calls.append((argv, kwargs)) or Process(),
    )
    monkeypatch.setattr(terminal_repository.time, "sleep", lambda _seconds: None)
    result = repository._abrir_terminal("true", "Fixture")
    assert isinstance(result, TerminalLaunchResult)
    assert result.terminal == "kitty"
    assert result.pid == 1234
    assert calls[0][1] == {"start_new_session": True}
    launched = " ".join(calls[0][0])
    assert "launch-" in launched
    assert "PIPESTATUS" not in launched


def test_no_terminal_creates_private_manual_script(tmp_path, monkeypatch):
    repository = TerminalRepository()
    monkeypatch.setenv("XDG_STATE_HOME", str(tmp_path))
    monkeypatch.delenv("TERMINAL", raising=False)
    monkeypatch.setattr(terminal_repository.shutil, "which", lambda _name: None)
    with pytest.raises(RuntimeError, match="Run it manually with: bash") as captured:
        repository._abrir_terminal("printf safe", "Manual")
    script_text = str(captured.value).split("bash ", 1)[1].rstrip(".")
    script = Path(script_text)
    assert script.is_file()
    assert script.stat().st_mode & 0o077 == 0
    assert "printf safe" in script.read_text(encoding="utf-8")


def test_empty_workflow_is_rejected_before_any_launch(tmp_path, monkeypatch):
    repository = TerminalRepository()
    monkeypatch.setenv("XDG_STATE_HOME", str(tmp_path))
    monkeypatch.setattr(
        terminal_repository.subprocess,
        "Popen",
        lambda *_args, **_kwargs: pytest.fail("empty workflow must not launch"),
    )
    with pytest.raises(RuntimeError, match="empty"):
        repository._abrir_terminal("  ")


def test_a_package_the_repositories_do_not_have_is_explained_as_one(tmp_path):
    result = _run_wrapper(tmp_path, "echo ' - nothing provides python3-sounddevice needed by trcc-linux'; exit 1")
    assert "Diagnostic code: BC250-PKG-004" in result.stdout


def test_a_locked_package_database_is_explained_as_busy(tmp_path):
    result = _run_wrapper(tmp_path, "echo 'error: failed to init transaction (unable to lock database)'; exit 1")
    assert "Diagnostic code: BC250-PKG-001" in result.stdout


@pytest.mark.parametrize(("output", "status"), [
    ("curl: (7) Failed to connect to github.com:443 after 94 ms: Could not connect to server", 7),
    ("Your network have problems accessing Github Api(probably rate-limited), please wait for a while and try again.", 1),
])
def test_github_connection_failures_are_reported_as_network_errors(tmp_path, output, status):
    result = _run_wrapper(tmp_path, f"echo '{output}'; exit {status}")
    assert "Diagnostic code: BC250-NET-001" in result.stdout


def test_a_system_out_of_processes_is_explained_as_one(tmp_path):
    result = _run_wrapper(tmp_path, "echo 'bash: fork: retry: Resource temporarily unavailable'; exit 254")
    assert "Diagnostic code: BC250-RESOURCE-001" in result.stdout


def test_web_workflow_logs_and_keeps_the_parent_authorization_tty(tmp_path):
    """A workflow must not create a second tty and lose sudo's session cache."""
    import shlex

    from apps.tui.console import Console
    command = "python3 -c 'import os; print(\"same tty:\", os.ttyname(0) == os.environ[\"BC250_EXPECTED_TTY\"]); raise SystemExit(7)'"
    log, status = tmp_path / "workflow.log", tmp_path / "status"
    wrapped = workflow_wrapper(command, status, log, hold=False, inherit_tty=True)
    script = 'export BC250_EXPECTED_TTY="$(tty)"; exec bash -c ' + shlex.quote(wrapped)
    console = Console("harmless tty check")
    assert console.run(["bash", "-c", script]) == 7
    assert "same tty: True" in log.read_text()
    assert status.read_text().strip() == "7"
    assert "Diagnostic code:" in log.read_text()


def test_dpkg_names_the_pending_package_that_stopped_apt(tmp_path):
    result = _run_wrapper(tmp_path, "echo 'dpkg: error processing package kuninstaller (--configure):'; exit 100")
    assert result.returncode == 100
    assert "What happened: dpkg: error processing package kuninstaller" in result.stdout


def test_the_exact_cause_is_found_behind_a_parallel_build(tmp_path):
    """R-6d239d09: 75 lines after the cause; R-12c6bac6: the compiler, not UMR."""
    glibc = "ImportError: /usr/lib/libm.so.6: version `GLIBC_2.44' not found (required by x.so)"
    tail = "for i in $(seq 1 80); do echo \"  CC  file$i.o\"; done; echo 'make: *** [Makefile:248: all] Error 2'; exit 2"
    output = _run_wrapper(tmp_path, f'echo "{glibc.replace("`", chr(92) + "`")}"; {tail}').stdout
    assert "BC250-RUNTIME-001" in output and "GLIBC_2.44" in output.split("Last lines")[1]
    output = _run_wrapper(
        tmp_path, f"echo 'ld.lld: error: unable to find library -lgcc_s'; {tail.replace('exit 2', '')} "
        "echo '[ERROR] UMR still does not start after rebuilding it:'; exit 1").stdout
    assert "BC250-BUILD-004" in output


def test_a_leftover_lock_is_not_contradicted_by_the_general_advice(tmp_path, monkeypatch):
    lock = tmp_path / "db.lck"
    lock.touch()
    fake = tmp_path / "bin"
    fake.mkdir()
    (fake / "pgrep").write_text("#!/bin/sh\nexit 1\n")
    (fake / "pgrep").chmod(0o755)
    monkeypatch.setenv("BC250_PACMAN_LOCK", str(lock))
    monkeypatch.setenv("PATH", f"{fake}:{__import__('os').environ['PATH']}")
    output = _run_wrapper(tmp_path, "echo 'error: could not lock database: File exists'; exit 1").stdout
    assert "sudo rm /var/lib/pacman/db.lck" in output and "BC250-PKG-001" in output
    assert "by hand" not in output and output.count("sudo rm /var/lib/pacman/db.lck") == 1


def test_parus_words_for_a_repeated_repository(tmp_path):
    output = _run_wrapper(tmp_path, "echo ' -> Database should be null: failed to register sync database'; exit 1").stdout
    assert "BC250-PKG-007" in output


@pytest.mark.parametrize(("message", "code"), [
    ("ERROR: 10 GiB is more than the 9.3 GiB of system memory the next boot will have", "BC250-TTM-002"),
    ("Can't set EAC's kernel arguments. Secure Boot is off", "BC250-EAC-001"),
    ("ERROR: Easy Anti-Cheat Linux v2 requires TPM 2.0, IOMMU and Secure Boot", "BC250-EAC-001"),
    ("ERROR: bc250_memory: SMU debug access is locked", "BC250-VRAM-002"),
    ("error: loading sysroot: Malformed overlay initrd filename: initramfs.img", "BC250-OSTREE-001"),
    ("ERROR: rpm-ostree returned invalid deployment data.", "BC250-OSTREE-001"),
    ("ERROR: rpm-ostree cannot verify the signature of wine-core", "BC250-OSTREE-002"),
    ("sudo: timed out reading password\nERROR: Administrator authorization failed", "BC250-AUTH-002"),
    ("curl: (56) Recv failure: Connection reset by peer\nERROR: NVIDIA DLSS download failed", "BC250-NET-001"),
])
def test_release_201_terminal_diagnostics(tmp_path, message, code):
    import shlex

    result = _run_wrapper(tmp_path, f"printf '%s\\n' {shlex.quote(message)}; exit 1")
    assert f"Diagnostic code: {code}" in result.stdout
