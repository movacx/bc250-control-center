"""Sleep reports preserve useful evidence without exposing mount details."""
from bc250cc.infrastructure.reports import problem_report, report_attachments

from apps.desktop.core.error_diagnostics import diagnose_error
from apps.tui import report_form


def test_sleep_boot_readonly_is_specific_but_unrelated_errors_are_not():
    error = 'ERROR: no se pudo abrir /boot/bc250-s3.cpio.tmp.12095: Read-only file system (os error 30)'
    assert diagnose_error(error).code == 'BC250-SLEEP-001'
    assert diagnose_error('ERROR: /boot/other: Read-only file system').code != 'BC250-SLEEP-001'


def test_sleep_snapshot_hides_device_and_mount_options(monkeypatch):
    monkeypatch.setattr(report_attachments.shutil, 'which', lambda name: '/bin/' + name)
    monkeypatch.setattr(report_attachments.os.path, 'exists', lambda path: False)
    def run(args, **kwargs):
        if args[0] == 'findmnt':
            return '/boot ext4 ro,secret=private,uuid=1234'
        return 'loaded\ninactive'
    monkeypatch.setattr(report_attachments.diag, '_run', run)
    monkeypatch.setattr(report_attachments.diag, '_read', lambda path, limit: '[s2idle] deep' if path.endswith('mem_sleep') else '')
    text = report_attachments.sleep_diagnostics()
    assert 'boot mount: /boot type=ext4 access=ro' in text
    assert 'secret' not in text and '1234' not in text
    assert 'kernel suspend modes: [s2idle] deep' in text


def test_sleep_progress_is_condensed_without_losing_failure():
    log = '\n'.join(['bc250-native-sleep', 'Copying blob abcdef [----] 2 MiB', 'Copying blob abcdef [----] 3 MiB', 'ERROR: read-only'])
    condensed = problem_report.condense_log(log)
    assert '2 container progress lines omitted' in condensed
    assert 'ERROR: read-only' in condensed
    assert problem_report.condense_log('other\nCopying blob abcdef [----]') == 'other\nCopying blob abcdef [----]'


def test_tui_and_web_drafts_honor_attachment_choice(monkeypatch):
    import apps.desktop.core.report_facts as facts
    called = []
    def read_report_facts(**kwargs):
        called.append(kwargs)
        return {'attachments': [('Native sleep diagnostics', 'boot mount: / access=ro')]}
    monkeypatch.setattr(facts, 'read_report_facts', read_report_facts)
    for origin in ('tui', 'web'):
        draft = report_form.Draft(values={'summary': 'Sleep (bc250-native-sleep) failed'})
        report_form.read_all_facts(draft)
        report = report_form.report_of(draft, opened_from=origin)
        assert report.diagnostics_status == 'included'
        assert report.attachments[0][0] == 'Native sleep diagnostics'
        draft.attach = False
        report = report_form.report_of(draft, opened_from=origin)
        assert report.diagnostics_status == 'not_included' and not report.attachments
    assert all(x == {'sleep_diagnostics': True} for x in called)


def test_terminal_wrapper_reports_readonly_boot_error(tmp_path):
    import subprocess

    from bc250cc.infrastructure.terminal.terminal_plan import workflow_wrapper

    command = "echo 'ERROR: no se pudo abrir /boot/bc250-s3.cpio.tmp.12095: Read-only file system (os error 30)' >&2; exit 1"
    wrapped = workflow_wrapper(command, tmp_path / 'status', tmp_path / 'log', hold=False)
    result = subprocess.run(['bash', '-c', wrapped], capture_output=True, text=True, check=False)
    assert result.returncode == 1
    assert 'BC250-SLEEP-001' in result.stdout


def test_desktop_sleep_report_collects_context_and_respects_opt_out(qtbot):
    from apps.desktop.components.feedback_dialog import FeedbackDialog

    calls = []
    def read_report(**kwargs):
        calls.append(kwargs)
        return {'attachments': [('Native sleep diagnostics', 'boot mount: /boot type=ext4 access=ro')]}
    dialog = FeedbackDialog(summary='Sleep (bc250-native-sleep) failed', terminal='ERROR: /boot/bc250-s3.cpio: Read-only file system',
                            read_report=read_report, needs_password=lambda: False)
    qtbot.addWidget(dialog)
    qtbot.waitUntil(lambda: not dialog._reading)
    assert calls == [{'sleep_diagnostics': True}]
    assert dialog.report().attachments[0][0] == 'Native sleep diagnostics'
    dialog.attach.setChecked(False)
    document = problem_report.payload(dialog.report())
    assert 'attachments' not in document and document['diagnostics']['status'] == 'not_included'


def test_web_sleep_report_collects_only_when_enabled(monkeypatch):
    from apps.desktop.core import report_facts
    from apps.web.modules import soporte

    calls = []
    def read_report_facts(**kwargs):
        calls.append(kwargs)
        return {'attachments': [('Native sleep diagnostics', 'boot mount: / access=ro')]}
    monkeypatch.setattr(report_facts, 'read_report_facts', read_report_facts)
    payload = {'kind': 'problem', 'values': {'summary': 'Sleep (bc250-native-sleep) failed'}, 'seen': [], 'other_tools': [], 'attach': True}
    document = problem_report.payload(soporte._documento(soporte._borrador(payload)))
    assert document['attachments'][0]['name'] == 'Native sleep diagnostics'
    payload['attach'] = False
    document = problem_report.payload(soporte._documento(soporte._borrador(payload)))
    assert 'attachments' not in document and document['diagnostics']['status'] == 'not_included'
    assert calls == [{'sleep_diagnostics': True}]


def test_reviewed_sleep_revision_reaches_report():
    log = 'BC250_UPSTREAM movacx/bc250-native-sleep 123456789abcdef\nERROR: failure'
    document = problem_report.payload(problem_report.Report(summary='Sleep failed', workflow_log=log))
    assert document['workflow']['upstreams'] == {'movacx/bc250-native-sleep': '123456789abcdef'}


def test_sleep_diagnostics_includes_s4_state_dead_cpus_and_sleep_log(monkeypatch):
    monkeypatch.setattr(report_attachments.shutil, 'which', lambda name: '/bin/' + name)
    monkeypatch.setattr(
        report_attachments.os.path,
        'exists',
        lambda path: path in {'/sys/module/bc250_pm', '/boot/bc250-s3.cpio', '/etc/systemd/system/bc250-native-sleep-boot.service'},
    )

    def run(args, **kwargs):
        if args[0] == 'findmnt':
            return '/boot ext4 ro,relatime'
        if args[0] == 'journalctl':
            return '12.345 bc250-native-sleep: preflight ok'
        return 'loaded\nactive'

    files = {
        '/sys/power/state': 'freeze mem disk',
        '/sys/power/mem_sleep': 's2idle [deep]',
        '/sys/power/disk': '[platform] shutdown reboot',
        '/etc/bc250-native-sleep/mode': 'hibernate',
        '/etc/bc250-native-sleep/hibernate-mode': 'platform',
        '/var/lib/bc250-native-sleep/s3-dead-cpus': '6-7,14-15',
        '/sys/module/bc250_pm/parameters/fch': 'Y',
        '/sys/module/bc250_pm/parameters/gpe': '11',
        '/sys/module/bc250_pm/parameters/gpe_s5': 'N',
        '/sys/module/bc250_pm/parameters/rwdt': '0',
        '/var/lib/bc250-native-sleep/sleep.log': '[1700 12:00:00.000] Entrando en hibernacion S4 (disk=platform)\n',
    }
    monkeypatch.setattr(report_attachments.diag, '_run', run)
    monkeypatch.setattr(report_attachments.diag, '_read', lambda path, limit=8192: files.get(str(path), ''))

    text = report_attachments.sleep_diagnostics()
    assert 'acpi s3 cpio: yes' in text
    assert 'kernel hibernate disk mode: [platform] shutdown reboot' in text
    assert 'native hibernate mode: platform' in text
    assert 's3 dead cpus: 6-7,14-15' in text
    assert 'bc250_pm params: fch=Y gpe=11 gpe_s5=N rwdt=0' in text
    assert 'systemd-hibernate.service: loaded / active' in text
    assert '[bc250-native-sleep sleep.log]' in text
    assert 'Entrando en hibernacion S4' in text
    assert '[sleep systemd journal]' in text
