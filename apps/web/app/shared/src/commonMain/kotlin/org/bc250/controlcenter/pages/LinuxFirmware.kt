package org.bc250.controlcenter.paginas

import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Image
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.offset
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.width
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalClipboardManager
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.AnnotatedString
import androidx.compose.ui.unit.dp
import androidx.compose.ui.graphics.ImageBitmap
import org.jetbrains.compose.resources.decodeToImageBitmap
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.serialization.json.JsonNull
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.JsonPrimitive
import org.bc250.controlcenter.componentes.Boton
import org.bc250.controlcenter.componentes.BotonIcono
import org.bc250.controlcenter.componentes.CampoTexto
import org.bc250.controlcenter.componentes.ClaseBoton
import org.bc250.controlcenter.componentes.Dialogo
import org.bc250.controlcenter.componentes.Icono
import org.bc250.controlcenter.componentes.marco
import org.bc250.controlcenter.componentes.pulsable
import org.bc250.controlcenter.componentes.Leyenda
import org.bc250.controlcenter.componentes.LineaDivisoria
import org.bc250.controlcenter.componentes.Texto
import org.bc250.controlcenter.datos.Aplicacion
import org.bc250.controlcenter.datos.logico
import org.bc250.controlcenter.datos.objetos
import org.bc250.controlcenter.datos.t
import org.bc250.controlcenter.datos.texto
import org.bc250.controlcenter.datos.textos
import org.bc250.controlcenter.recursos.Res
import org.bc250.controlcenter.recursos.chevron_right_gray
import org.bc250.controlcenter.recursos.copy_gray
import org.bc250.controlcenter.recursos.guide_book_blue
import org.bc250.controlcenter.recursos.logs_gray
import org.bc250.controlcenter.recursos.refresh_gray
import org.bc250.controlcenter.tema.ColoresActuales

@Composable
internal fun LinuxFirmware(app: Aplicacion, data: JsonObject, selection: EleccionFirmware,
                           openConsole: () -> Unit = { app.consolaVisible = true }) {
    val ready = app.puedeControlar && app.trabajo.libre
    val pending = data.logico("pending")
    val canCheck = data.logico("can_check")
    val backup = data.texto("backup")
    val error = data.texto("error")
    val missing = data.textos("missing")

    val palette = ColoresActuales.current
    val scope = rememberCoroutineScope()
    val clipboard = LocalClipboardManager.current
    val bounce = remember { Animatable(0f) }
    LaunchedEffect(selection.guide) {
        if (selection.guide) return@LaunchedEffect
        while (true) {
            bounce.animateTo(-5f, tween(190))
            bounce.animateTo(0f, tween(190))
            delay(155)
            bounce.animateTo(-2f, tween(155))
            bounce.animateTo(0f, tween(176))
            delay(1334)
        }
    }
    fun request(op: String, title: String, details: String, danger: Boolean = false) {
        app.preguntarYEjecutar("firmware.linux", t(title), details, mapOf("operation" to JsonPrimitive(op)), danger)
    }
    Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
        Texto(t("Installation from Linux").uppercase(), 11, Modifier.weight(1f), peso = 800)
        BotonIcono(Res.drawable.refresh_gray, { scope.launch { app.leerPagina("firmware") } },
            Modifier.semantics { contentDescription = t("Check again") }, lado = 34.dp)
        Spacer(Modifier.width(8.dp))
        Texto(t("Read first →").removeSuffix("→").trimEnd(), 12, peso = 700, color = palette.apagado)
        Icono(Res.drawable.chevron_right_gray, 12.dp, color = palette.apagado)
        Spacer(Modifier.width(6.dp))
        Box(Modifier.size(34.dp).marco(palette.control, palette.bordeSuave, 5.dp)
            .semantics { contentDescription = t("Installation and recovery guide") }
            .pulsable { selection.guide = true }, contentAlignment = Alignment.Center) {
            Icono(Res.drawable.guide_book_blue, 18.dp, modifier = Modifier.offset(y = bounce.value.dp))
        }
    }
    Texto(t("System requirements").uppercase(), 11, peso = 800)
    Row(Modifier.fillMaxWidth(), Arrangement.spacedBy(12.dp)) {
        HechoFirmware(t("Board"), data.texto("board"), true, Modifier.weight(1f))
        HechoFirmware(t("Version"), data.texto("version"), true, Modifier.weight(1f))
        HechoFirmware(t("Tools"), missing.joinToString().ifEmpty { t("Available") }, true, Modifier.weight(1f))
    }
    if (!canCheck && !pending) {
        val hint = when {
            error.isNotEmpty() -> error
            !data.logico("supported") -> t("Checking requires an AMD BC-250 with P3.00.")
            missing.isNotEmpty() -> data.texto("command").ifEmpty { t("Install these tools with your distribution’s package manager.") }
            data["secure_boot"] == JsonNull || data["lockdown"] == JsonNull ->
                "Secure Boot / ${t("Kernel lockdown")} · ${t("Unknown")}"
            else -> t("Boot the regular kernel with Secure Boot off before checking the chip.")
        }
        Texto(hint, 12, color = ColoresActuales.current.naranja)
    }
    if (!pending && data.texto("command").isNotEmpty()) {
        Boton(t("Install missing tools"), {
            request("tools", "Install missing tools", data.texto("command"))
        }, Modifier.fillMaxWidth(), ClaseBoton.PRINCIPAL, ready)
        if (data.logico("restart")) Leyenda(t("Restart to activate the packages."))
    }
    LineaDivisoria(Modifier.padding(vertical = 10.dp))
    Texto(t("Current boot").uppercase(), 11, peso = 800)
    val rows = data.objetos("security")
    for (group in rows.chunked(2)) {
        Row(Modifier.fillMaxWidth(), Arrangement.spacedBy(12.dp)) {
            for (row in group) {
                val label = row.texto("label")
                val value = if (label == "IOMMU") {
                    when (row.texto("detail")) {
                        "identity" -> t("Active · identity")
                        "" -> if (row.texto("value") == t("Disabled")) t("No group") else t("Unknown")
                        else -> row.texto("detail")
                    }
                } else row.texto("value")
                HechoFirmware(t(if (label == "IOMMU") "IOMMU · GPU" else label), value, true, Modifier.weight(1f))
            }
            val label = if (group.size == 1) "GPU driver" else "Kernel lockdown"
            val value = if (group.size == 1) data.texto("driver") else t(when (data.texto("lockdown")) {
                "true" -> "Enabled"
                "false" -> "Disabled"
                else -> "Unknown"
            })
            HechoFirmware(t(label), value, true, Modifier.weight(1f))
        }
    }
    LineaDivisoria(Modifier.padding(vertical = 10.dp))
    Texto(t("Preparation").uppercase(), 11, peso = 800)
    Row(Modifier.fillMaxWidth()) {
        val author = if (data.texto("project").contains("/MastaG/")) "MastaG" else "Ciphay"
        HechoFirmware(t("Project"), "$author · " + data.texto("revision"), true, Modifier.weight(1f))
        if (!pending) {
            HechoFirmware(t("Download"), if (data.logico("cached")) t("Already downloaded") else "16.8 MB", true, Modifier.weight(1f))
        }
    }
    if (!pending) {
        Boton(t("Check chip and back up"), {
            selection.chooseBackup = true
        }, Modifier.fillMaxWidth(), if (backup.isEmpty()) ClaseBoton.PRINCIPAL else ClaseBoton.NORMAL, ready && canCheck)
    }
    if (!pending && backup.isEmpty()) Leyenda(t("Two reads, one verified backup. The chip stays unchanged."))
    if (backup.isEmpty() && data.logico("has_log") && ready) {
        Boton(t("View log"), {
            app.ejecutar("firmware.linux", t("View log"), mapOf("operation" to JsonPrimitive("log")))
            openConsole()
        })
    }
    if (backup.isNotEmpty()) {
        LineaDivisoria(Modifier.padding(vertical = 8.dp))
        Texto(t("BIOS check").uppercase(), 11, peso = 800)
        Row(Modifier.fillMaxWidth()) {
            HechoFirmware(t("Result"), t(if (data.logico("compatible")) "Compatible" else "Incompatible"), true, Modifier.weight(1f))
            HechoFirmware("SPI", data.texto("chip"), true, Modifier.weight(1f))
            HechoFirmware(t("Backup"), t("Verified"), true, Modifier.weight(1f))
        }
        Row(Modifier.fillMaxWidth(), Arrangement.spacedBy(8.dp), Alignment.CenterVertically) {
            Texto(backup, 12, Modifier.weight(1f))
            BotonIcono(Res.drawable.copy_gray, {
                clipboard.setText(AnnotatedString(backup))
                app.avisar(t("Copied to clipboard"))
            }, Modifier.semantics { contentDescription = t("Copy backup path") }, lado = 34.dp)
            if (app.trabajo.accion == "firmware.linux" || (ready && data.logico("has_log"))) {
                BotonIcono(Res.drawable.logs_gray, {
                    if (app.trabajo.accion != "firmware.linux") {
                        app.ejecutar("firmware.linux", t("View log"), mapOf("operation" to JsonPrimitive("log")))
                    }
                    openConsole()
                }, Modifier.semantics { contentDescription = t("View log") }, lado = 34.dp)
            }
        }
        if (!pending) Leyenda(t("Copy the backup to another device before installing."))
        Leyenda(data.texto("detail"))
        if (pending) Texto(t("Do not power off or restart. Restore the original backup first."), 13, color = palette.naranja)
        if (data.logico("compatible")) {
            val label = if (pending) "Restore backup" else "Install firmware"
            Boton(t(label), { selection.confirmation = if (pending) "RESTORE" else "FLASH" },
                Modifier.fillMaxWidth(), if (pending) ClaseBoton.PELIGRO else ClaseBoton.PRINCIPAL, ready && (if (pending) data.logico("can_restore") else canCheck))
        }
    }
    if (!pending) {
        LineaDivisoria(Modifier.padding(vertical = 10.dp))
        val fix = data.texto("fix")
        val install = fix == "not-installed"
        val label = if (install) "Install IOMMU fix" else "Remove IOMMU fix"
        Texto(t("IOMMU · GPU passthrough").uppercase(), 11, peso = 800)
        Row(Modifier.fillMaxWidth(), Arrangement.spacedBy(12.dp)) {
            HechoFirmware(t("Fix status"), t(when (fix) {
                "active" -> "Active"
                "installed" -> "Installed"
                "pending-reboot" -> "Restart needed"
                "failed" -> "Service failed"
                else -> "Not installed"
            }), true, Modifier.weight(1f))
            HechoFirmware(t("Next step"), data.texto("fix_step"), true, Modifier.weight(1f))
        }
        Boton(t(label), {
            request(if (install) "iommu-install" else "iommu-remove", label,
                data.texto("fix_notice"), true)
        }, Modifier.fillMaxWidth(), activo = ready && data.logico("supported") && data.logico("can_change_fix"))
        if (fix == "pending-reboot" || fix == "failed") {
            Leyenda(t("Keep IOMMU disabled in the BIOS, review the terminal output above and send a report with the log."))
        } else if (data.logico("can_change_fix")) {
            Leyenda(data.texto("fix_notice"))
        }
        LineaDivisoria(Modifier.padding(vertical = 10.dp))
        Texto("SECURE BOOT", 11, peso = 800)
        Row(Modifier.fillMaxWidth(), Arrangement.spacedBy(12.dp)) {
            val mode = when (data.texto("setup_mode")) {
                "true" -> "Setup Mode"
                "false" -> "User Mode"
                else -> t("Unknown")
            }
            HechoFirmware(t("BIOS mode"), mode, true, Modifier.weight(1f))
            val signer = when {
                data.logico("distribution_keys") -> t("Distribution keys")
                data.logico("sbctl") -> t("sbctl ready")
                else -> t("sbctl missing")
            }
            HechoFirmware(t("Signer"), signer, true, Modifier.weight(1f))
            val loader = data.texto("bootloader")
            HechoFirmware(t("Bootloader"), if (loader == "limine") "Limine" else loader, true, Modifier.weight(1f))
        }
        if (!data.logico("distribution_keys") && data.logico("sbctl")) {
            Row(Modifier.fillMaxWidth(), Arrangement.spacedBy(8.dp)) {
                Boton(t("Enroll keys & sign boot"), {
                    request("enroll-and-sign", "Enroll keys & sign boot", data.texto("sign_notice"), true)
                }, Modifier.weight(1f), activo = ready && data.logico("can_sign"))
                Boton(t("Verify signatures"), { request("verify", "Verify signatures", "sbctl verify") },
                    Modifier.weight(1f), activo = ready)
            }
        } else if (!data.logico("distribution_keys") && data.texto("sbctl_command").isNotEmpty()) {
            Boton(t("Install sbctl"), { request("install-sbctl", "Install sbctl", data.texto("sbctl_command")) },
                Modifier.fillMaxWidth(), activo = ready)
        }
        Leyenda(data.texto("signer_hint"))
    }
}

@Composable
internal fun LinuxFirmwareDialogs(app: Aplicacion, data: JsonObject, selection: EleccionFirmware) {
    val ready = app.puedeControlar && app.trabajo.libre
    val canCheck = data.logico("can_check")
    val backup = data.texto("backup")
    val confirmation = selection.confirmation
    var recoveryGuide by remember { mutableStateOf(false) }
    var photo by remember { mutableStateOf("") }
    if (selection.chooseBackup) Dialogo({ selection.chooseBackup = false }) {
        Texto(t("Backup folder"), 17, peso = 800)
        Texto(data.texto("check_notice"), 13)
        Leyenda(t("Use the regular kernel with Secure Boot off."))
        for (folder in data.objetos("destinations")) {
            Boton(folder.texto("path"), {
                selection.chooseBackup = false
                app.preguntarYEjecutar("firmware.linux", t("Check chip and back up"),
                    data.texto("check_notice") + "\n\n" + folder.texto("path"),
                    mapOf("operation" to JsonPrimitive("check"), "destination" to JsonPrimitive(folder.texto("id"))))
            }, Modifier.fillMaxWidth(), activo = ready && canCheck && !data.logico("pending"))
        }
        Boton(t("Cancel"), { selection.chooseBackup = false })
    }
    if (selection.guide) Dialogo({ selection.guide = false }, ancho = 980.dp) {
        Texto(t("Installation and recovery guide"), 17, peso = 800)
        Row(Modifier.fillMaxWidth(), Arrangement.spacedBy(8.dp)) {
            Boton(t("User manual"), { recoveryGuide = false }, Modifier.weight(1f),
                if (recoveryGuide) ClaseBoton.NORMAL else ClaseBoton.PRINCIPAL)
            Boton(t("Recovery and technical notes"), { recoveryGuide = true }, Modifier.weight(1f),
                if (recoveryGuide) ClaseBoton.PRINCIPAL else ClaseBoton.NORMAL)
        }
        for (step in data.objetos(if (recoveryGuide) "recovery" else "guide")) {
            Texto(step.texto("title"), 14, peso = 800)
            Texto(step.texto("body"), 12)
        }
        if (!recoveryGuide) {
            for (entry in data.objetos("photos")) {
                val file = entry.texto("file")
                var image by remember(file) { mutableStateOf<ImageBitmap?>(null) }
                LaunchedEffect(file) {
                    image = runCatching { Res.readBytes("files/secure-boot-guide/$file").decodeToImageBitmap() }.getOrNull()
                }
                val bitmap = image
                if (bitmap != null) {
                    Boton(entry.texto("caption"), { photo = if (photo == file) "" else file }, Modifier.fillMaxWidth())
                    if (photo == file) Image(bitmap, entry.texto("caption"), Modifier.fillMaxWidth())
                }
            }
        }
        val author = if (data.texto("project").contains("/MastaG/")) "MastaG" else "Ciphay"
        Boton("$author · GitHub", { app.abrirEnlace(data.texto("project")) })
        Boton(t("Close"), { selection.guide = false })
    }
    if (confirmation.isNotEmpty()) {
        val reference = data.texto("reference")
        val restoring = confirmation == "RESTORE"
        val valid = data.logico("compatible") && data.logico("pending") == restoring &&
            (if (restoring) data.logico("can_restore") else canCheck)
        var typed by remember(reference, confirmation) { mutableStateOf("") }
        val title = t(if (confirmation == "RESTORE") "Restore backup" else "Install firmware")
        Dialogo({ selection.confirmation = "" }) {
            Texto(title, 17, peso = 800)
            Texto(data.texto("chip") + "\n" + backup, 13)
            val warning = if (confirmation == "RESTORE") {
                t("Keep the board powered on. Control Center will save the current chip separately, then restore the four regions from your original backup and verify them.")
            } else {
                t("This writes four BIOS regions. A power loss may prevent booting. Keep the board powered on until verification ends.")
            }
            val notice = if (confirmation == "RESTORE") {
                t("You may be asked to authorize reading and writing separately. Type RESTORE to confirm.")
            } else {
                t("Copy the backup to another device and have a 3.3 V SPI programmer ready. Suspend BitLocker if used. Type FLASH to confirm.")
            }
            Texto(warning, 13, color = ColoresActuales.current.naranja)
            Leyenda(notice)
            CampoTexto(typed, { typed = it }, ayuda = confirmation)
            Row(Modifier.fillMaxWidth(), Arrangement.spacedBy(8.dp)) {
                Boton(t("Cancel"), { selection.confirmation = "" }, Modifier.weight(1f))
                Boton(title, {
                    val operation = if (confirmation == "RESTORE") "restore" else "install"
                    app.ejecutar("firmware.linux", title, mapOf("operation" to JsonPrimitive(operation),
                        "reference" to JsonPrimitive(reference), "confirmation" to JsonPrimitive(typed)), confirmada = true)
                    selection.confirmation = ""
                }, Modifier.weight(1f), ClaseBoton.PELIGRO, ready && valid && typed == confirmation)
            }
        }
    }
}
