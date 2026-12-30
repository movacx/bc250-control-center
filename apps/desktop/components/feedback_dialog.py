"""The problem report form, answered inside the app.

Asks only what the app cannot know, with what it can already filled in
(version, distribution, BIOS, installation, the diagnosis), and sends the
report to the maintainer's report service with one press. Opened from the
dashboard footer, from Settings › Diagnostics, from every red error window
(which passes its code along) and from a failed workflow in the terminal.
"""

from __future__ import annotations

import json
import re

from bc250cc.application.system.feedback import reports as form
from bc250cc.shared.version import application_version
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QAbstractScrollArea,
    QButtonGroup,
    QCheckBox,
    QDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPlainTextEdit,
    QScrollArea,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from ..core.diagnostic_history import record_diagnosis
from ..core.error_diagnostics import diagnose_error, explain_code
from ..core.report_facts import read_report_facts as _read_report
from ..i18n import (
    canonical_source,
    current_language,
    localize_widget_tree,
    tr,
    tr_format,
)
from ..theme import COLORS, application_stylesheet
from .async_tools import BackgroundExecutor
from .buttons import WrappingButton as QPushButton
from .dialogs import center_dialog, enable_adaptive_dialog
from .wheel_guard import GuardedComboBox
from .widgets import IconBadge, dialog_card, dialog_header

#: Shown in a choice box before anything is picked; never sent.
UNANSWERED = "Choose…"


def _needs_password() -> bool:
    """Whether reading the kernel log will make Linux ask for a password."""
    try:
        from bc250cc.application.system.feedback import kernel_log_needs_password

        return bool(kernel_log_needs_password())
    except Exception:  # noqa: BLE001 - a note is never worth a failed form
        return False


class _Choice(GuardedComboBox):
    """A form choice: the English label is the data, the text is translated."""

    def __init__(self, choices: tuple[str, ...], *, editable: bool = False):
        super().__init__()
        self.setEditable(editable)
        # Sized by the form's columns, not by the longest choice: a translated
        # "CPU (frequencies, profiles, core unlock)" pushed the right column
        # past the edge of the dialog.
        self.setSizeAdjustPolicy(GuardedComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.setMinimumContentsLength(8)
        self.addItem(tr(UNANSWERED), "")
        for label in choices:
            self.addItem(tr(label), label)
        if editable and self.lineEdit() is not None:
            self.lineEdit().setPlaceholderText(tr(UNANSWERED))
            self.setCurrentIndex(-1)

    def value(self) -> str:
        if self.isEditable():
            text = self.currentText().strip()
            index = self.findText(text)
            return str(self.itemData(index) or "") if index >= 0 else text
        return str(self.currentData() or "")

    def set_value(self, label: str) -> None:
        index = self.findData(label)
        if index >= 0:
            self.setCurrentIndex(index)
        elif self.isEditable() and label:
            self.setEditText(label)


class _Checks(QWidget):
    def __init__(self, choices: tuple[str, ...], columns: int = 2):
        super().__init__()
        grid = QGridLayout(self)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setHorizontalSpacing(16)
        grid.setVerticalSpacing(6)
        self.boxes: list[tuple[str, QCheckBox]] = []
        for index, label in enumerate(choices):
            box = QCheckBox(tr(label))
            box.setProperty("feedbackCheck", True)
            grid.addWidget(box, index // columns, index % columns)
            self.boxes.append((label, box))
        for column in range(columns):
            grid.setColumnStretch(column, 1)

    def values(self) -> list[str]:
        return [label for label, box in self.boxes if box.isChecked()]

    def check(self, label: str) -> None:
        for name, box in self.boxes:
            if name == label:
                box.setChecked(True)


class _ChoiceOther(QWidget):
    """A choice whose "Other (not listed)" opens a box to type the answer."""

    def __init__(self, choices: tuple[str, ...], placeholder: str):
        super().__init__()
        column = QVBoxLayout(self)
        column.setContentsMargins(0, 0, 0, 0)
        column.setSpacing(6)
        self.choice = _Choice(choices)
        self.other = _line(placeholder)
        self.other.hide()
        column.addWidget(self.choice)
        column.addWidget(self.other)
        self.choice.currentIndexChanged.connect(self._changed)

    def _changed(self, *_args) -> None:
        typed = self.choice.value() == form.OTHER
        self.other.setVisible(typed)
        if typed:
            self.other.setFocus()

    def value(self) -> str:
        chosen = self.choice.value()
        if chosen == form.OTHER:
            return self.other.text().strip()
        return chosen

    def set_value(self, label: str) -> None:
        if not label:
            return
        if self.choice.findData(label) >= 0:
            self.choice.set_value(label)
            return
        self.choice.set_value(form.OTHER)
        self.other.setText(label)
        self.other.setVisible(True)


def _field(label: str, widget: QWidget, *, hint: str = "", required: bool = False) -> QWidget:
    holder = QWidget()
    column = QVBoxLayout(holder)
    column.setContentsMargins(0, 0, 0, 0)
    column.setSpacing(3)
    title = QLabel(tr(label) + (" *" if required else ""))
    title.setProperty("feedbackLabel", True)
    column.addWidget(title)
    if hint:
        note = QLabel(tr(hint))
        note.setProperty("feedbackHint", True)
        note.setWordWrap(True)
        column.addWidget(note)
    column.addWidget(widget)
    return holder


def _text_box(placeholder: str, height: int) -> QPlainTextEdit:
    box = QPlainTextEdit()
    box.setProperty("feedbackText", True)
    box.setPlaceholderText(tr(placeholder))
    box.setTabChangesFocus(True)
    box.setFixedHeight(height)
    return box


def _hint() -> QLabel:
    label = QLabel()
    label.setProperty("feedbackHint", True)
    label.setWordWrap(True)
    label.hide()
    return label


def _with_hint(field_widget: QWidget, hint: QLabel) -> QWidget:
    """A field with what the app detected written under it."""
    field_widget.layout().addWidget(hint)
    return field_widget


def _line(placeholder: str = "") -> QLineEdit:
    line = QLineEdit()
    line.setPlaceholderText(tr(placeholder))
    line.setMaxLength(form.MAX_SHORT_TEXT)
    return line


def _row(*widgets: QWidget) -> QWidget:
    holder = QWidget()
    row = QHBoxLayout(holder)
    row.setContentsMargins(0, 0, 0, 0)
    row.setSpacing(14)
    for widget in widgets:
        # Top-aligned: a field with a "Detected" line under it is taller.
        row.addWidget(widget, 1, Qt.AlignmentFlag.AlignTop)
    return holder


def _group(title: str) -> tuple[QFrame, QVBoxLayout]:
    frame = QFrame()
    frame.setProperty("feedbackGroup", True)
    column = QVBoxLayout(frame)
    column.setContentsMargins(16, 14, 16, 16)
    column.setSpacing(12)
    heading = QLabel(tr(title))
    heading.setProperty("feedbackGroupTitle", True)
    column.addWidget(heading)
    return frame, column


def _breakable(text: str) -> str:
    """Let long paths and function names wrap.

    An origin such as ``gpu_governor_state.py:1053 · ...report_failure`` has no
    space to break at, so the label claimed its whole width and pushed the
    form under the scroll bar. A zero-width space after each separator gives
    Qt a place to wrap without changing what is shown.
    """
    return re.sub(r"([._/:<>])", "\\1\u200b", str(text))


def _scrolled(page: QWidget) -> QScrollArea:
    scroll = QScrollArea()
    scroll.setObjectName("DialogContentScroll")
    scroll.setWidgetResizable(True)
    scroll.setFrameShape(QFrame.Shape.NoFrame)
    scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    scroll.setSizeAdjustPolicy(QAbstractScrollArea.SizeAdjustPolicy.AdjustToContents)
    scroll.setWidget(page)
    return scroll


class FeedbackDialog(QDialog):
    """Report a problem or send an idea, without leaving the app.

    ``embedded`` puts the same form inside another page (Settings > Support)
    instead of a window of its own: no frame, no header, and ``closed`` is
    emitted where the window would have closed.
    """

    closed = pyqtSignal()

    def __init__(
        self,
        parent: QWidget | None = None,
        *,
        idea: bool = False,
        code: str = "",
        summary: str = "",
        context: str = "",
        area_hint: str = "",
        terminal: str = "",
        reference: str = "",
        where: str = "",
        raw: str = "",
        opened_from: str = "",
        workflow_details=None,
        read_report=_read_report,
        needs_password=_needs_password,
        submit=form.submit,
        embedded: bool = False,
    ):
        super().__init__(parent)
        self._embedded = embedded
        self._workflow_details = dict(workflow_details or {})
        self._submit = submit
        self._facts: dict[str, object] = {}
        self._reading = True
        # From the error window that opened the form, when one did.
        self._reference = reference.strip()
        self._where = where.strip()
        self._raw = raw.strip()
        self._code = code.strip()
        self._title = summary.strip() if (reference or raw or terminal) else ""
        self._opened_from = opened_from or ("Error window" if reference else "Report button")
        self._executor = BackgroundExecutor(self)
        self.setObjectName("InfoDialog")
        outer = QVBoxLayout(self)
        if embedded:
            self.setWindowFlags(Qt.WindowType.Widget)
            outer.setContentsMargins(0, 0, 0, 0)
            card = QFrame()
        else:
            self.setModal(True)
            self.setWindowTitle(tr("Report a problem or suggest an idea"))
            self.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.FramelessWindowHint)
            self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
            self.setStyleSheet(application_stylesheet())
            enable_adaptive_dialog(self, preferred_width=680, preferred_height=760, minimum_width=420, minimum_height=420)
            outer.setContentsMargins(24, 24, 24, 24)
            card = dialog_card(self)
        card.setProperty("feedbackForm", True)
        outer.addWidget(card)

        frame = QVBoxLayout(card)
        frame.setContentsMargins(0, 0, 0, 0)
        frame.setSpacing(0)
        if not embedded:
            frame.addWidget(dialog_header(
                self,
                tr("Report a problem or suggest an idea"),
                tr("Goes straight to the developer. Only the developer sees it."),
            ))
        body = QWidget()
        layout = QVBoxLayout(body)
        if embedded:
            layout.setContentsMargins(0, 8, 0, 8)
            layout.setSpacing(10)
        else:
            layout.setContentsMargins(18, 12, 18, 12)
            layout.setSpacing(10)
        frame.addWidget(body, 1)

        self.kind_problem = QPushButton(tr("Report a problem"))
        self.kind_idea = QPushButton(tr("Suggest an idea"))
        kinds = QHBoxLayout()
        kinds.setSpacing(0)
        self._kinds = QButtonGroup(self)
        for position, button in (("first", self.kind_problem), ("last", self.kind_idea)):
            button.setCheckable(True)
            button.setProperty("feedbackKind", position)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            self._kinds.addButton(button)
            kinds.addWidget(button, 1)
        layout.addLayout(kinds)

        # Each form scrolls on its own: in one shared scroll area the short
        # idea page took the height of the long problem page.
        self.pages = QStackedWidget()
        self.scroll = _scrolled(self._problem_page())
        self.pages.addWidget(self.scroll)
        self.pages.addWidget(_scrolled(self._idea_page()))
        self.pages.addWidget(self._sent_page())
        layout.addWidget(self.pages, 1)

        self.status = QLabel()
        self.status.setProperty("feedbackStatus", "info")
        self.status.setWordWrap(True)
        self.status.hide()
        layout.addWidget(self.status)
        frame.addWidget(self._footer())

        self.kind_problem.toggled.connect(self._kind_changed)
        (self.kind_idea if idea else self.kind_problem).setChecked(True)
        self._kind_changed()
        self._prefill(code=code, summary=summary, context=context, area_hint=area_hint, terminal=terminal)
        self._show_captured()
        localize_widget_tree(self)
        # Sending waits for the automatic report: a quick press used to post
        # it with no specifications and no recent errors.
        self.polkit_note.setVisible(needs_password())
        self._reading = True
        self.send_button.setEnabled(False)
        self.send_button.setText(tr("Reading system…"))
        self.send_button.setToolTip(tr("Still reading this system…"))
        sleep_report = "bc250-native-sleep" in (summary + " " + terminal).lower()
        collect = (lambda: read_report(sleep_diagnostics=True)) if sleep_report else read_report
        self._executor.start("report", collect, self._report_ready, lambda _message: self._report_ready({}))

    # --- Layout -------------------------------------------------------------------

    def _problem_page(self) -> QWidget:
        page = QWidget()
        column = QVBoxLayout(page)
        column.setContentsMargins(0, 0, 10, 0)
        column.setSpacing(10)

        self.summary = _line('Example: "GPU governor stops after a few seconds"')
        self.summary.setToolTip(tr(form.SUMMARY_HINT))
        column.addWidget(_field("What went wrong?", self.summary, required=True))
        self.area = _ChoiceOther(form.AREAS, "Type the part of the app")
        self.code = _line("BC250-…")
        column.addWidget(_row(_field("Which part of the app?", self.area), _field("Error code", self.code)))
        self.frequency = _Choice(form.FREQUENCIES)
        self.worked_before = _Choice(form.WORKED_BEFORE)
        # From an error window the app already knows what failed and where; the
        # one thing only the person knows is what came before it. Few filled in
        # the long form (5 steps in 147 reports), so it stays for the reports
        # people start by themselves.
        self._from_error = bool(self._reference or self._raw or self._title)
        history = _row(
            _field("How often does it happen?", self.frequency),
            _field("Did it work before?", self.worked_before),
        )
        history.setVisible(not self._from_error)
        column.addWidget(history)
        self.seen = _Checks(form.SEEN, columns=2)
        column.addWidget(_field("What did you see?", self.seen))
        self.steps = _text_box("1. Open …  2. Press …  3. …", 84)
        column.addWidget(_field(
            "What were you doing just before?" if self._from_error else "Steps to reproduce", self.steps))
        self.expected = _text_box('Example: "The governor keeps running after a restart"', 64)
        expected = _field("What did you expect to happen?", self.expected)
        expected.setVisible(not self._from_error)
        column.addWidget(expected)

        system, rows = _group("Your system")
        note = QLabel(tr("Filled in from this system. Change anything that is wrong."))
        note.setProperty("feedbackHint", True)
        note.setWordWrap(True)
        rows.addWidget(note)
        self.distribution = _ChoiceOther(form.DISTRIBUTIONS, "Type your distribution")
        self.distribution_detected = _hint()
        self.version = _line()
        rows.addWidget(_row(
            _with_hint(_field("Distribution", self.distribution), self.distribution_detected),
            _field("Control Center version", self.version),
        ))
        self.install = _Choice(form.INSTALLS)
        self.bios = _ChoiceOther(form.BIOSES, "Type your BIOS")
        self.bios_detected = _hint()
        rows.addWidget(_row(
            _field("How did you install it?", self.install),
            _with_hint(_field("BIOS", self.bios), self.bios_detected),
        ))
        self.cores = _Choice(form.CORES)
        self.cus = _Choice(form.CUS)
        rows.addWidget(_row(_field("CPU cores", self.cores), _field("GPU compute units", self.cus)))
        self.other_tools = _Checks(form.OTHER_TOOLS, columns=1)
        rows.addWidget(_field("Other BC-250 tools you used on this system", self.other_tools))
        column.addWidget(system)

        logs, rows = _group("Logs")
        self.terminal = _text_box("Paste terminal output here, if there is any.", 84)
        rows.addWidget(_field("Terminal output", self.terminal))
        self.media = _line("https://…")
        rows.addWidget(_field("Screenshot or video link", self.media))
        column.addWidget(logs)

        # What the app captured by itself: shown, never typed, and one click
        # away from the exact text that leaves the machine.
        automatic, rows = _group("Automatic report")
        note = QLabel(tr("Captured by Control Center. Nothing here needs to be written by you."))
        note.setProperty("feedbackHint", True)
        note.setWordWrap(True)
        rows.addWidget(note)
        self.captured = QFrame()
        self.captured.setObjectName("DialogIdentity")
        self._captured_grid = QGridLayout(self.captured)
        self._captured_grid.setContentsMargins(14, 11, 14, 11)
        self._captured_grid.setHorizontalSpacing(16)
        self._captured_grid.setVerticalSpacing(6)
        self._captured_grid.setColumnStretch(1, 1)
        rows.addWidget(self.captured)
        attach = QHBoxLayout()
        attach.setSpacing(10)
        self.attach = QCheckBox(tr("Send the automatic report"))
        self.attach.setProperty("feedbackCheck", True)
        self.attach.setChecked(True)
        self.attach.setToolTip(tr("The error, where it happened, this system's specifications and the recent errors."))
        self.preview = QPushButton(tr("See what is sent"))
        self.preview.setProperty("dialogLink", True)
        self.preview.setCursor(Qt.CursorShape.PointingHandCursor)
        self.preview.clicked.connect(self._show_report)
        attach.addWidget(self.attach)
        attach.addWidget(self.preview)
        attach.addStretch(1)
        rows.addLayout(attach)
        # Shown before the report is read, so the password dialog that may
        # follow is not a surprise.
        self.polkit_note = QLabel(tr(
            "Linux may ask for your password once to read the kernel log for this report. "
            "If you cancel it, the report is still sent, without that log."
        ))
        self.polkit_note.setProperty("feedbackHint", True)
        self.polkit_note.setWordWrap(True)
        self.polkit_note.hide()
        rows.addWidget(self.polkit_note)
        column.addWidget(automatic)

        self.problem_contact = _line("@name")
        self.problem_ideas = _text_box("Anything else you would like to add.", 64)
        contact, rows = _group("Contact and ideas")
        rows.addWidget(_field(
            "Telegram or Discord username", self.problem_contact,
            hint="Optional. Only if you want an answer.",
        ))
        rows.addWidget(_field("Suggestions and ideas", self.problem_ideas))
        column.addWidget(contact)
        column.addStretch(1)
        return page

    def _idea_page(self) -> QWidget:
        page = QWidget()
        column = QVBoxLayout(page)
        column.setContentsMargins(0, 0, 10, 0)
        column.setSpacing(10)
        self.ideas = _text_box("What would make Control Center better for you?", 180)
        column.addWidget(_field("Suggestions and ideas", self.ideas, required=True))
        self.idea_contact = _line("@name")
        column.addWidget(_field(
            "Telegram or Discord username", self.idea_contact,
            hint="Optional. Only if you want an answer.",
        ))
        column.addStretch(1)
        return page

    def _sent_page(self) -> QWidget:
        page = QWidget()
        column = QVBoxLayout(page)
        column.setContentsMargins(24, 0, 24, 0)
        column.setSpacing(10)
        column.addStretch(1)
        column.addWidget(IconBadge("check_green", COLORS["green_soft"], 52), 0, Qt.AlignmentFlag.AlignHCenter)
        title = QLabel(tr("Thanks, it was sent"))
        title.setObjectName("DialogTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        body = QLabel(tr("The developer reads every report. If you left a username, the answer arrives there."))
        body.setObjectName("DialogBody")
        body.setWordWrap(True)
        body.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        column.addWidget(title)
        column.addWidget(body)
        column.addStretch(2)
        return page

    def _footer(self) -> QFrame:
        footer_frame = QFrame()
        footer_frame.setObjectName("DialogFooter")
        footer = QHBoxLayout(footer_frame)
        footer.setContentsMargins(22, 12, 22, 12)
        footer.setSpacing(8)
        footer.addStretch(1)
        self.cancel_button = QPushButton(tr("Cancel"))
        self.cancel_button.setObjectName("DialogSecondary")
        self.cancel_button.setProperty("gamepadCancel", True)
        self.cancel_button.clicked.connect(self.reject)
        self.send_button = QPushButton(tr("Send"))
        self.send_button.setObjectName("DialogPrimary")
        self.send_button.setMinimumWidth(96)
        self.send_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.send_button.clicked.connect(self._send)
        for button in (self.cancel_button, self.send_button):
            footer.addWidget(button)
        return footer_frame

    # --- Behaviour ----------------------------------------------------------------

    def _prefill(self, *, code: str, summary: str, context: str, area_hint: str = "", terminal: str = "") -> None:
        self.version.setText(application_version())
        if code:
            self.code.setText(code)
        # A failed workflow is reported from the terminal, even when its log
        # carries a code; only an error window shows one by itself.
        if terminal:
            self.seen.check(form.SEEN[1])
        elif code:
            self.seen.check(form.SEEN[0])
        if summary:
            self.summary.setText(summary)
        # The section the error came from is exact; the window's words a guess.
        # A terminal report has no section: its workflow's name says the part.
        area = (
            form.suggested_area(code) or form.AREA_BY_SECTION.get(area_hint)
            or form.suggested_area(context) or form.suggested_area(summary)
        )
        if area:
            self.area.set_value(area)
        earlier = form.earlier_report(code, summary, application_version()) if self._from_error else None
        if earlier:
            self._set_status(tr_format(
                "You already sent this one: {id}. Send it again only if something changed.", id=earlier["id"]))
        if terminal:
            self.terminal.setPlainText(form.clean_log(terminal))

    def _report_ready(self, facts: object) -> None:
        facts = facts if isinstance(facts, dict) else {}
        self._facts = facts
        self._reading = False
        if not getattr(self, "_sending", False):
            self.send_button.setText(tr("Send"))
            self.send_button.setEnabled(True)
            self.send_button.setToolTip("")
        if not self.version.text():
            self.version.setText(str(facts.get("version") or ""))
        for choice, key in (
            (self.install, "install"),
            (self.cores, "cores"),
            (self.cus, "cus"),
            (self.distribution, "distribution"),
            (self.bios, "bios"),
        ):
            if not choice.value() and facts.get(key):
                choice.set_value(str(facts[key]))
        system = facts.get("system") or {}
        detected_os = " · ".join(
            part for part in (str(system.get("Operating system") or ""), str(system.get("Kernel") or "")) if part
        )
        firmware = facts.get("firmware") or {}
        detected_bios = " · ".join(
            part for part in (firmware.get("version"), firmware.get("date"), firmware.get("variant")) if part
        )
        for label, value in ((self.distribution_detected, detected_os), (self.bios_detected, detected_bios)):
            label.setText(tr_format("Detected: {value}", value=value))
            label.setVisible(bool(value))
        self._show_captured()

    def _kind_changed(self, *_args) -> None:
        if self.pages.currentIndex() == 2:
            return
        self.pages.setCurrentIndex(0 if self.kind_problem.isChecked() else 1)
        self._set_status("")

    def report(self) -> form.Report:
        automatic = self.attach.isChecked()
        common = {
            "version": self.version.text() or str(self._facts.get("version") or application_version()),
            "opened_from": self._opened_from,
            "language": current_language(),
        }
        if not self.kind_problem.isChecked():
            return form.Report(
                kind=form.KIND_IDEA, notes=self.ideas.toPlainText(), contact=self.idea_contact.text(), **common,
            )
        terminal = self.terminal.toPlainText()
        return form.Report(
            kind=form.KIND_PROBLEM,
            summary=self.summary.text(),
            area=self.area.value(),
            seen=self.seen.values(),
            frequency=self.frequency.value(),
            worked_before=self.worked_before.value(),
            steps=self.steps.toPlainText(),
            expected=self.expected.toPlainText(),
            media=self.media.text(),
            contact=self.problem_contact.text(),
            notes=self.problem_ideas.toPlainText(),
            distribution=self.distribution.value(),
            install=self.install.value(),
            bios=self.bios.value(),
            cores=self.cores.value(),
            cus=self.cus.value(),
            other_tools=self.other_tools.values(),
            error=self._error_evidence(),
            workflow_title=(self._title or self.summary.text()) if terminal.strip() else "",
            workflow_log=form.clean_log(terminal),
            workflow_details=self._workflow_details,
            diagnostics_status=(self._facts.get("diagnostics_status") or ("included" if self._facts.get("attachments") else "unavailable")) if automatic else "not_included",
            **common,
            **(self._automatic() if automatic else {}),
        )

    def _error_evidence(self) -> form.ErrorEvidence:
        """The error the report is about, explained by its code."""
        code = self.code.text().strip()
        message = self._raw or self._title or self.summary.text()
        what = cause = fix = ""
        if not code and self._raw:
            code = diagnose_error(message).code
        # By its code, from the catalog or the window rules alike: a raw
        # traceback matched as text can fall to a different rule.
        known = explain_code(code) if code else None
        if known is not None:
            what, cause, fix = known.summary, known.cause, known.action
        return form.ErrorEvidence(
            code=code, title=self._title, what=what, cause=cause, fix=fix,
            reference=self._reference, where=self._where, raw=self._raw,
        )

    def _automatic(self) -> dict[str, object]:
        """What the app read by itself; left out when the owner unticked it."""
        return {
            "identity": dict(self._facts.get("identity") or {}),
            "system": dict(self._facts.get("system") or {}),
            "os_release": dict(self._facts.get("os_release") or {}),
            "firmware": dict(self._facts.get("firmware") or {}),
            "history": [
                # Recorded in the interface language; the report is English.
                {**item, "title": canonical_source(item["title"])}
                for item in form.history_items(
                    self._facts.get("history") or (), exclude_raw=self._raw, exclude_title=self._title,
                )
            ],
            "attachments": [(str(name), str(text)) for name, text in self._facts.get("attachments") or ()],
        }

    def _show_captured(self) -> None:
        rows = []
        if self._code or self._title:
            rows.append(("Error code", " · ".join(part for part in (self._code, self._title) if part)))
        for line in self._where.splitlines():
            label, _, value = line.partition(": ")
            rows.append((label, value or line))
        if self._raw:
            rows.append(("Raw error", self._raw.strip().splitlines()[-1]))
        system = self._facts.get("system") or {}
        rows.append(("System specifications", tr("Included") if system else "…"))
        attachments = self._facts.get("attachments") or ()
        size = sum(len(str(text)) for _name, text in attachments) // 1024
        rows.append((
            "Hardware diagnostics",
            tr_format("{count} sections · {size} KB", count=len(attachments), size=size) if attachments else ("…" if self._reading else tr("Diagnostics unavailable")),
        ))
        if self._facts.get("diagnostics_status") == "partial":
            rows.append(("Diagnostics", tr("Some diagnostics could not be collected")))
        if not self._facts:
            rows.append(("Recent errors", "…"))
        else:
            earlier = form.history_items(self._facts.get("history") or (), exclude_raw=self._raw, exclude_title=self._title)
            rows.append(("Recent errors", str(len(earlier)) if earlier else tr("None recorded")))
        grid = self._captured_grid
        while grid.count():
            item = grid.takeAt(0)
            if item.widget() is not None:
                item.widget().deleteLater()
        for row, (label, value) in enumerate(rows):
            name = QLabel(tr(label))
            name.setObjectName("DialogIdentityLabel")
            data = QLabel(_breakable(value))
            data.setObjectName("DialogIdentityValue")
            data.setWordWrap(True)
            data.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            grid.addWidget(name, row, 0, Qt.AlignmentFlag.AlignTop)
            grid.addWidget(data, row, 1)

    def _set_status(self, text: str, tone: str = "info") -> None:
        self.status.setText(text)
        self.status.setVisible(bool(text))
        self.status.setProperty("feedbackStatus", tone)
        self.status.style().unpolish(self.status)
        self.status.style().polish(self.status)

    def _send(self) -> None:
        report = self.report()
        missing = report.missing()
        if missing:
            message = tr(form.SUMMARY_HINT) if report.is_problem else tr_format("Answer this first: {question}", question=tr(missing))
            self._set_status(message, "warning")
            (self.summary if report.is_problem else self.ideas).setFocus()
            return
        self.send_button.setEnabled(False)
        self.send_button.setText(tr("Sending…"))
        self._sending = True
        self.cancel_button.setEnabled(False)
        self._set_status("")
        self._executor.start(
            "send",
            lambda: self._submit(report),
            lambda _result: self._sent(),
            lambda message: self._failed(message, report),
        )

    def reject(self) -> None:  # noqa: D401 - Qt API
        # A report on its way cannot be called back: closing would only hide
        # that it was still sent.
        if getattr(self, "_sending", False):
            return
        if self._embedded:
            self.closed.emit()
            return
        super().reject()

    def accept(self) -> None:  # noqa: D401 - Qt API
        if self._embedded:
            self.closed.emit()
            return
        super().accept()

    def _sent(self) -> None:
        self._sending = False
        self.pages.setCurrentIndex(2)
        for widget in (self.kind_problem, self.kind_idea, self.cancel_button):
            widget.hide()
        self.send_button.setEnabled(True)
        self.send_button.setText(tr("Close"))
        self.send_button.clicked.disconnect()
        self.send_button.clicked.connect(self.accept)
        self._set_status("")

    def _failed(self, message: str, report: form.Report | None = None) -> None:
        # Kept in Settings › Diagnostics like any other failure, with its code.
        record_diagnosis(diagnose_error(message), source="window", title="Report form", detail=message)
        self._sending = False
        self.cancel_button.setEnabled(True)
        self.send_button.setEnabled(True)
        self.send_button.setText(tr("Send"))
        text = tr_format("It was not sent: {reason}. What you wrote is still here.", reason=tr(message).rstrip("."))
        saved = form.saved_directory() / f"{report.id}.json" if report is not None else None
        if saved is not None and saved.exists():
            text += " " + tr_format("A copy was saved to {path}.", path=form.redact_machine(str(saved)))
        self._set_status(text, "error")

    def preview_text(self) -> str:
        """Exactly the document that is sent, as JSON."""
        return json.dumps(form.payload(self.report()), ensure_ascii=False, indent=2) + "\n"

    def _show_report(self) -> None:
        from ..pages.settings import TextDetailsDialog

        TextDetailsDialog("See what is sent", self.preview_text(), self).exec()

    def showEvent(self, event) -> None:  # noqa: N802 - Qt API name
        super().showEvent(event)
        if not self._embedded:
            center_dialog(self)


def open_feedback(parent: QWidget | None = None, **kwargs) -> int:
    return FeedbackDialog(parent, **kwargs).exec()
