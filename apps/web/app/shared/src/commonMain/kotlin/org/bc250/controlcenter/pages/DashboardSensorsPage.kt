package org.bc250.controlcenter.paginas

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import kotlinx.serialization.json.JsonObject
import org.bc250.controlcenter.componentes.Boton
import org.bc250.controlcenter.componentes.Leyenda
import org.bc250.controlcenter.componentes.Texto
import org.bc250.controlcenter.componentes.marco
import org.bc250.controlcenter.datos.Aplicacion
import org.bc250.controlcenter.datos.entero
import org.bc250.controlcenter.datos.logico
import org.bc250.controlcenter.datos.numero
import org.bc250.controlcenter.datos.objeto
import org.bc250.controlcenter.datos.objetos
import org.bc250.controlcenter.datos.t
import org.bc250.controlcenter.datos.texto
import org.bc250.controlcenter.tema.ColoresActuales
import org.bc250.controlcenter.tema.Medidas
import org.bc250.controlcenter.tema.MedidasPanelRendimiento as M

@Composable
internal fun MemoriaPanel(aplicacion: Aplicacion, datos: JsonObject) {
    val paleta = ColoresActuales.current
    val muestra = datos.objeto("sample")
    val chips = muestra.objetos("chips")
    val activo = datos.logico("active")
    val externo = datos.logico("passive")
    val esperando = datos.logico("waiting")
    val listo = datos.logico("repository_ready") || activo || datos.logico("kernel_driver")
    val libre = aplicacion.puedeControlar && aplicacion.trabajo.libre
    val fahrenheit = aplicacion.preferencias.texto("temperature_unit") == "fahrenheit"
    fun temperatura(valor: Double?): String {
        if (valor == null) return "--"
        val lectura = kotlin.math.round((if (fahrenheit) valor * 1.8 + 32 else valor) * 10) / 10
        return "$lectura ${if (fahrenheit) "°F" else "°C"}"
    }
    Column(Modifier.fillMaxWidth().marco(paleta.panel, paleta.borde, 8.dp).padding(12.dp, 9.dp),
        Arrangement.spacedBy(7.dp)) {
        BoxWithConstraints(Modifier.fillMaxWidth()) {
            @Composable fun resumen() {
                Texto(t("GDDR6 memory temperature").uppercase(), tamano = 10, peso = 700, color = paleta.apagado)
                Texto(if (chips.isNotEmpty()) temperatura(muestra.numero("average_c"))
                    else t(if (activo || externo) "Waiting for sample" else "Off"), tamano = 14, peso = 700)
                if (chips.isNotEmpty()) {
                    Texto(if (esperando) t("Waiting for sample")
                        else t("Hotspot {value}", "value" to temperatura(muestra.numero("hotspot_c"))),
                        tamano = 11, color = paleta.apagado)
                }
            }
            @Composable fun accion() {
                if (!externo) {
                    when {
                        !listo -> Boton(t("Prepare readings"), { prepararMemoriaPanel(aplicacion) },
                            activo = libre, alto = 34.dp, tamano = 12)
                        activo -> Boton(t("Stop monitoring"), { aplicacion.interrumpirTrabajo() },
                            clase = org.bc250.controlcenter.componentes.ClaseBoton.EXITO, alto = 34.dp, tamano = 12,
                            activo = aplicacion.puedeControlar && (activo || (!aplicacion.trabajo.terminado &&
                                (aplicacion.trabajo.accion == "gddr6.monitor" || aplicacion.trabajo.titulo == t("GDDR6 memory temperature")))))
                        else -> Boton(t("Monitor live"), { monitorizarMemoriaPanel(aplicacion, datos) },
                            activo = libre && datos.logico("can_monitor"), alto = 34.dp, tamano = 12)
                    }
                }
            }
            if (maxWidth < M.anchoMovil) {
                Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
                    resumen()
                    accion()
                }
            } else {
                Row(Modifier.fillMaxWidth(), Arrangement.spacedBy(10.dp), Alignment.CenterVertically) {
                    resumen()
                    Spacer(Modifier.weight(1f))
                    accion()
                }
            }
        }
        if (externo) Leyenda(t(if (datos.texto("passive_source") == "kernel") "Read by the kernel driver (bc250_memory)" else "Read by BC250-Telemetry"))
        if (!esperando && datos.texto("blocker").isNotEmpty()) Texto(datos.texto("blocker"), tamano = 11, color = paleta.apagado)
        if (!esperando && muestra.texto("error").isNotEmpty()) Leyenda(muestra.texto("error"))
        if (chips.isNotEmpty()) {
            BoxWithConstraints(Modifier.fillMaxWidth()) {
                val columnas = (maxWidth.value / 150).toInt().coerceIn(1, 8)
                Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
                    for (inicio in chips.indices step columnas) {
                        Row(Modifier.fillMaxWidth(), Arrangement.spacedBy(6.dp)) {
                            for (columna in 0 until columnas) {
                                val chip = chips.getOrNull(inicio + columna)
                                Column(Modifier.weight(1f)) {
                                    if (chip != null) {
                                        org.bc250.controlcenter.componentes.LineaDivisoria(color = paleta.bordeSuave)
                                        Column(Modifier.padding(horizontal = 8.dp, vertical = 5.dp), Arrangement.spacedBy(1.dp)) {
                                            Texto(t("Chip {chip}", "chip" to chip.entero("chip", chip.entero("index")).toString()),
                                                tamano = 11, peso = 500, color = paleta.apagado)
                                            Row(horizontalArrangement = Arrangement.spacedBy(4.dp), verticalAlignment = Alignment.CenterVertically) {
                                                Texto(temperatura(chip.numero("temperature_c")), tamano = 13, peso = 700)
                                                if (chip.numero("temperature_c") != null && chip.numero("code") != null) {
                                                    val codigo = chip.entero("code").toString(16).uppercase().padStart(2, '0')
                                                    Texto("· MR3 0x$codigo", tamano = 12, peso = 500, color = paleta.apagado)
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}

@Composable
internal fun AlimentacionPanel(aplicacion: Aplicacion, datos: JsonObject, alAyuda: () -> Unit) {
    val paleta = ColoresActuales.current
    val presente = datos.logico("vrm_present")
    Column(Modifier.fillMaxWidth().marco(paleta.panel, paleta.borde, 8.dp).padding(18.dp, 14.dp)) {
        Row(Modifier.fillMaxWidth(), Arrangement.spacedBy(8.dp), Alignment.CenterVertically) {
            Texto(t("Power delivery").uppercase(), tamano = 13, peso = 800, modifier = Modifier.weight(1f))
            if (datos.logico("vrm_waiting")) Texto(t("Waiting for sample"), tamano = 11, color = paleta.apagado)
            if (datos.logico("vrm_repair")) {
                Boton(t("Repair sensor"), { repararAlimentacionPanel(aplicacion) },
                    activo = aplicacion.puedeControlar && aplicacion.trabajo.libre, alto = 34.dp, tamano = 12)
            }
            if (!presente) {
                Boton(t("How to enable"), alAyuda, alto = 34.dp, tamano = 12)
            }
        }
        if (presente || aplicacion.preferencias.logico("vrm_manual")) {
            BoxWithConstraints(Modifier.fillMaxWidth()) {
                val columnas = if (maxWidth >= M.anchoColumnas) 4 else if (maxWidth >= M.anchoMovil) 2 else 1
                val filas = datos.objetos("rails")
                Column {
                    for (inicio in filas.indices step columnas) {
                        Row(Modifier.fillMaxWidth(), Arrangement.spacedBy(Medidas.espacio)) {
                            for (columna in 0 until columnas) {
                                val fila = filas.getOrNull(inicio + columna)
                                Column(Modifier.weight(1f)) { if (fila != null) LecturaPanel(fila) }
                            }
                        }
                    }
                }
            }
        }
    }
}

internal fun prepararMemoriaPanel(aplicacion: Aplicacion) {
    aplicacion.preguntarYEjecutar("gddr6.prepare", t("Prepare readings"))
}

internal fun monitorizarMemoriaPanel(aplicacion: Aplicacion, datos: JsonObject) {
    aplicacion.preguntarYEjecutar("gddr6.monitor", t("GDDR6 memory temperature"),
        datos.texto("blocker").ifEmpty { t("Monitor live") }, peligro = true)
}

internal fun repararAlimentacionPanel(aplicacion: Aplicacion) {
    aplicacion.preguntarYEjecutar("panel.repair_vrm", t("Repair sensor"))
}
