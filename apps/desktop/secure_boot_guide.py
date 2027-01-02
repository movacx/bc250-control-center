"""Desktop guide and step-by-step manual for Ciphay's fTPM 2.0 & Secure Boot BIOS."""

from __future__ import annotations

from pathlib import Path

from bc250cc.application.firmware.guide import (
    BIOS_PHOTOS,
    CIPHAY_URL,
    MANUAL_STEPS,
    RECOVERY_NOTES,
)
from bc250cc.application.firmware.secure_boot import MASTAG_TITLE, MASTAG_URL, TITLE
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import (
    QButtonGroup,
    QDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QScrollArea,
    QSizePolicy,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from .components.buttons import WrappingButton as QPushButton
from .components.dialogs import center_dialog, enable_adaptive_dialog
from .components.widgets import (
    command_box,
    dialog_card,
    icon,
)
from .core.external_links import open_external_url
from .i18n import current_language, tr
from .theme import COLORS, application_stylesheet

IMAGES = Path(__file__).resolve().parents[2] / "assets" / "secure-boot-guide"
def text(english: str, spanish: str = "") -> str:
    translated = tr(english)
    if translated != english:
        return translated
    return spanish if spanish and current_language().startswith("es") else english


def instructions(kit: Path | None, check: bool) -> tuple[str, str]:
    folder = str(kit) if kit else tr("Choose a folder to prepare the files.")
    parts = [
        tr("Preparation"),
        folder,
        "",
        tr("Boot the regular kernel with Secure Boot off. Have a 3.3 V SPI programmer and stable power."),
    ]
    if kit and not check:
        parts.extend([
            "",
            tr("Check unavailable. Use a regular user session on AMD BC-250 with P3.00, flashrom, Python 3, Polkit and system tools."),
        ])
    parts.extend([
        "",
        tr("Two reads, one verified backup. The chip stays unchanged."),
    ])
    guide = "\n\n".join(f"{tr(title)}\n{tr(body)}" for title, body in (*MANUAL_STEPS, *RECOVERY_NOTES))
    return "\n".join(parts), guide


def _tab_stylesheet() -> str:
    c = COLORS
    return f"""
QFrame[guideTabRail='true'] {{
    background: transparent; border: none; border-bottom: 1px solid {c['border_soft']};
}}
QPushButton[guideTab='true'] {{
    background: transparent; border: none; border-bottom: 2px solid transparent;
    border-radius: 0px; min-height: 0px; padding: 8px 2px 7px 2px;
    color: {c['muted']}; font-size: 12px; font-weight: 700;
}}
QPushButton[guideTab='true']:hover {{ color: {c['text']}; }}
QPushButton[guideTab='true']:checked {{
    color: {c['text']}; border-bottom: 2px solid {c['blue']}; font-weight: 780;
}}
"""


class _PhotoTile(QFrame):
    """Clickable BIOS reference photo; clicking opens full-size preview."""

    def __init__(self, filename: str, caption_text: str, parent: QWidget | None = None):
        super().__init__(parent)
        self.path = IMAGES / filename
        self.caption_text = caption_text
        self.setObjectName("GuidePhotoTile")
        self.setStyleSheet(
            f"QFrame#GuidePhotoTile {{ background: {COLORS.get('surface', COLORS.get('card', 'transparent'))}; "
            f"border: 1px solid {COLORS['border_soft']}; border-radius: 8px; }}"
        )
        box = QVBoxLayout(self)
        box.setContentsMargins(8, 8, 8, 8)
        box.setSpacing(6)
        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_label.setCursor(Qt.CursorShape.PointingHandCursor)
        pix = QPixmap(str(self.path))
        if not pix.isNull():
            scaled = pix.scaled(360, 220, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            self.image_label.setPixmap(scaled)
        self.image_label.mousePressEvent = self._open_full
        box.addWidget(self.image_label)
        cap = QLabel(caption_text)
        cap.setWordWrap(True)
        cap.setStyleSheet(f"color: {COLORS['muted']}; font-size: 11px; border: none; background: transparent;")
        box.addWidget(cap)

    def _open_full(self, _event) -> None:
        pix = QPixmap(str(self.path))
        if pix.isNull():
            return
        preview = QDialog(self.window())
        preview.setWindowTitle(self.caption_text)
        preview.setModal(True)
        preview.setStyleSheet(application_stylesheet())
        layout = QVBoxLayout(preview)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)
        img = QLabel()
        img.setAlignment(Qt.AlignmentFlag.AlignCenter)
        img.setPixmap(pix.scaled(900, 680, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        layout.addWidget(img)
        cap = QLabel(self.caption_text)
        cap.setWordWrap(True)
        cap.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(cap)
        close_btn = QPushButton(tr("Close"))
        close_btn.setObjectName("DialogPrimary")
        close_btn.clicked.connect(preview.accept)
        layout.addWidget(close_btn, 0, Qt.AlignmentFlag.AlignRight)
        center_dialog(preview)
        preview.exec()


class SecureBootGuideDialog(QDialog):
    """Adaptive tabbed dialog: User manual with BIOS photos + Recovery & technical notes."""

    def __init__(self, kit: Path | None, parent: QWidget | None = None, *, mastag=False):
        super().__init__(parent)
        self.setObjectName("InfoDialog")
        self.mastag = mastag
        title = MASTAG_TITLE if mastag else TITLE
        self.setWindowTitle(title)
        self.setModal(True)
        self.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setStyleSheet(application_stylesheet() + _tab_stylesheet())
        enable_adaptive_dialog(self, preferred_width=980, preferred_height=740, minimum_width=760, minimum_height=520)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(24, 24, 24, 24)
        card = dialog_card(self)
        outer.addWidget(card)
        body = QVBoxLayout(card)
        body.setContentsMargins(0, 0, 0, 0)
        body.setSpacing(0)

        header = QFrame()
        header.setObjectName("DialogHeader")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(22, 16, 16, 10)
        title_box = QVBoxLayout()
        title_box.setSpacing(2)
        title_lbl = QLabel(title)
        title_lbl.setObjectName("DialogTitle")
        eyebrow_lbl = QLabel(tr("Control Center").upper())
        eyebrow_lbl.setObjectName("DialogEyebrow")
        title_box.addWidget(title_lbl)
        title_box.addWidget(eyebrow_lbl)
        header_layout.addLayout(title_box, 1)
        x_btn = QPushButton()
        x_btn.setIcon(icon("close_gray"))
        x_btn.setFixedSize(30, 30)
        x_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        x_btn.setToolTip(tr("Close"))
        x_btn.setStyleSheet(
            f"QPushButton {{ background: transparent; border: none; border-radius: 6px; padding: 0; }}"
            f"QPushButton:hover {{ background: {COLORS['border_soft']}; }}"
        )
        x_btn.clicked.connect(self.reject)
        header_layout.addWidget(x_btn, 0, Qt.AlignmentFlag.AlignTop)
        body.addWidget(header)

        rail = QFrame()
        rail.setProperty("guideTabRail", True)
        rail_layout = QHBoxLayout(rail)
        rail_layout.setContentsMargins(22, 2, 22, 0)
        rail_layout.setSpacing(20)

        self.stack = QStackedWidget()
        self.tabs = QButtonGroup(self)
        self.tabs.setExclusive(True)
        tab_specs = (
            (tr("User manual"), self._build_manual_tab()),
            (tr("Recovery and technical notes"), self._build_recovery_tab(kit)),
        )
        for idx, (label, widget) in enumerate(tab_specs):
            btn = QPushButton(label)
            btn.setCheckable(True)
            btn.setProperty("guideTab", True)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            self.tabs.addButton(btn, idx)
            rail_layout.addWidget(btn)
            self.stack.addWidget(widget)
            if idx == 0:
                btn.setChecked(True)
        rail_layout.addStretch(1)
        self.tabs.idClicked.connect(self.stack.setCurrentIndex)
        body.addWidget(rail)
        body.addWidget(self.stack, 1)

        footer_frame = QFrame()
        footer_frame.setObjectName("DialogFooter")
        footer = QHBoxLayout(footer_frame)
        footer.setContentsMargins(22, 12, 22, 12)
        footer.setSpacing(8)
        url = MASTAG_URL if mastag else CIPHAY_URL
        github_btn = QPushButton("MastaG · GitHub" if mastag else "Ciphay · GitHub")
        github_btn.setIcon(icon("external_gray"))
        github_btn.setObjectName("DialogSecondary")
        github_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        github_btn.setToolTip(url)
        github_btn.clicked.connect(lambda: open_external_url(url))
        footer.addWidget(github_btn)
        footer.addStretch(1)
        close_btn = QPushButton(tr("Close"))
        close_btn.setObjectName("DialogPrimary")
        close_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        close_btn.clicked.connect(self.accept)
        footer.addWidget(close_btn)
        body.addWidget(footer_frame)

        center_dialog(self)

    def _scrollable(self, inner: QWidget) -> QScrollArea:
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setWidget(inner)
        return scroll

    def _section_block(self, title: str, text_body: str) -> QWidget:
        wrap = QWidget()
        wrap.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        box = QVBoxLayout(wrap)
        box.setContentsMargins(0, 0, 0, 8)
        box.setSpacing(4)
        head = QLabel(title)
        head.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        head.setStyleSheet(f"color: {COLORS['text']}; font-size: 13px; font-weight: 700; padding: 0; margin: 0;")
        desc = QLabel(text_body)
        desc.setWordWrap(True)
        desc.setProperty("naturalHeight", True)
        desc.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        desc.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        desc.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        desc.setStyleSheet(f"color: {COLORS['muted']}; font-size: 12px; padding: 0; margin: 0;")
        box.addWidget(head)
        box.addWidget(desc)
        return wrap

    def _build_manual_tab(self) -> QScrollArea:
        inner = QWidget()
        box = QVBoxLayout(inner)
        box.setAlignment(Qt.AlignmentFlag.AlignTop)
        box.setContentsMargins(20, 16, 20, 18)
        box.setSpacing(10)

        if self.mastag:
            steps = (
                ("Before flashing", "Antes de flashear",
                 "Test release for P3.00. Update the kernel first. linux-cachyos-bc250 requires 7.4.0-6.560 or later. "
                 "Disable the old bc250-smu-metrics-patch service if present. Leave IOMMU off and Secure Boot off.",
                 "Versión de prueba para P3.00. Actualiza el kernel primero. linux-cachyos-bc250 requiere 7.4.0-6.560 "
                 "o posterior. Desactiva el servicio antiguo bc250-smu-metrics-patch si existe. Deja IOMMU y Secure Boot desactivados."),
                ("Check and back up", "Comprobar y guardar",
                 "Use a stable power supply and keep a 3.3 V SPI programmer ready. Close other flashrom sessions. "
                 "Check the chip and copy the verified backup to another device. Continue only if compatible.",
                 "Usa una fuente estable y ten a mano una programadora SPI de 3,3 V. Cierra otras sesiones de flashrom. "
                 "Comprueba el chip y copia el respaldo verificado a otro dispositivo. Continúa solo si es compatible."),
                ("Installation", "Instalación",
                 "Confirm with FLASH. Wait for verification. If it fails, keep the board powered and use recovery. "
                 "On success, shut down and unplug power for 10 seconds. Check GPU temperature before playing.",
                 "Confirma con FLASH. Espera la verificación. Si falla, mantén la placa encendida y usa la recuperación. "
                 "Si termina bien, apaga y desconecta la alimentación 10 segundos. Comprueba la temperatura de la GPU antes de jugar."),
                ("Secure Boot after installation", "Secure Boot después de instalar",
                 "After restarting, check TPM 2.0. If keys are already enrolled, verify signatures. "
                 "For a first setup, follow your distribution’s instructions. With sbctl and Setup Mode, "
                 "use Enroll keys & sign boot before enabling Secure Boot in the BIOS. Leave IOMMU off unless needed.",
                 "Después de reiniciar, comprueba TPM 2.0. Si ya hay claves registradas, comprueba las firmas. "
                 "Para la primera configuración, sigue la guía de tu distribución. Con sbctl y Setup Mode, "
                 "usa Crear claves y firmar arranque antes de activar Secure Boot en la BIOS. Deja IOMMU desactivado salvo que lo necesites."),
                ("Compute units", "Unidades de cómputo",
                 "Start with the factory setting. Use Custom to exclude faulty pairs. 40 working CUs are not guaranteed.",
                 "Empieza con el ajuste de fábrica. Usa Custom para excluir pares defectuosos. Cada placa admite un número distinto de CU."),
            )
            for en, es, body_en, body_es in steps:
                box.addWidget(self._section_block(text(en, es), text(body_en, body_es)))
            return self._scrollable(inner)

        intro = QLabel(tr(
            "Complete installation flow inside BC250 Control Center. Follow the steps in order so your backup, IOMMU fix and Secure Boot signatures are ready before enabling BIOS options."
        ))
        intro.setWordWrap(True)
        intro.setStyleSheet(f"color: {COLORS['text']}; font-size: 12.5px;")
        box.addWidget(intro)

        for title, body_text in MANUAL_STEPS:
            box.addWidget(self._section_block(tr(title), tr(body_text)))

        gallery_title = QLabel(tr("BIOS reference screens (click any image to enlarge)"))
        gallery_title.setStyleSheet(f"color: {COLORS['text']}; font-size: 13px; font-weight: 700; margin-top: 8px;")
        box.addWidget(gallery_title)

        grid = QGridLayout()
        grid.setHorizontalSpacing(12)
        grid.setVerticalSpacing(12)
        for idx, (filename, caption_text) in enumerate(BIOS_PHOTOS):
            if (IMAGES / filename).is_file():
                grid.addWidget(_PhotoTile(filename, tr(caption_text), inner), idx // 2, idx % 2)
        box.addLayout(grid)
        box.addStretch(1)
        return self._scrollable(inner)

    def _build_recovery_tab(self, kit: Path | None) -> QScrollArea:
        inner = QWidget()
        box = QVBoxLayout(inner)
        box.setAlignment(Qt.AlignmentFlag.AlignTop)
        box.setContentsMargins(20, 16, 20, 18)
        box.setSpacing(12)

        if kit is not None:
            box.addWidget(self._section_block(tr("Verified kit folder"), str(kit)))

        if self.mastag:
            box.addWidget(self._section_block(text("Interrupted write", "Escritura interrumpida"), text(
                "Keep the board powered on. Restore the original backup in this boot. If recovery fails, "
                "use the verified backup with a 3.3 V SPI programmer. Read the MastaG release notes before proceeding.",
                "Mantén la placa encendida. Restaura el respaldo original en este mismo arranque. Si falla la recuperación, "
                "usa la copia verificada con una programadora SPI de 3,3 V. Consulta las notas de MastaG antes de continuar.",
            )))
            return self._scrollable(inner)

        for title, body_text in RECOVERY_NOTES:
            box.addWidget(self._section_block(tr(title), tr(body_text)))

        diag_title = QLabel(tr("Chip identification command (read-only)"))
        diag_title.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        diag_title.setStyleSheet(f"color: {COLORS['text']}; font-size: 13px; font-weight: 700; margin-top: 4px;")
        box.addWidget(diag_title)
        box.addWidget(command_box("sudo flashrom -p internal:laptop=this_is_not_a_laptop"))

        diag_note = QLabel(tr(
            "If chip detection fails, share your distribution, uname -r, flashrom --version and the output of the command above."
        ))
        diag_note.setWordWrap(True)
        diag_note.setProperty("naturalHeight", True)
        diag_note.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        diag_note.setStyleSheet(f"color: {COLORS['muted']}; font-size: 12px;")
        box.addWidget(diag_note)
        box.addStretch(1)
        return self._scrollable(inner)
