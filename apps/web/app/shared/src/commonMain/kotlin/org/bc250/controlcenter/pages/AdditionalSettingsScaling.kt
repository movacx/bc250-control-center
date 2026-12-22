package org.bc250.controlcenter.paginas

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.heightIn
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableStateMapOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import kotlinx.serialization.json.JsonArray
import kotlinx.serialization.json.JsonElement
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.JsonPrimitive
import org.bc250.controlcenter.componentes.Boton
import org.bc250.controlcenter.componentes.CampoTexto
import org.bc250.controlcenter.componentes.Casilla
import org.bc250.controlcenter.componentes.ClaseBoton
import org.bc250.controlcenter.componentes.Desplegable
import org.bc250.controlcenter.componentes.Eleccion
import org.bc250.controlcenter.componentes.LineaDivisoria
import org.bc250.controlcenter.componentes.Texto
import org.bc250.controlcenter.componentes.marco
import org.bc250.controlcenter.datos.logico
import org.bc250.controlcenter.datos.ObjetoVacio
import org.bc250.controlcenter.datos.numero
import org.bc250.controlcenter.datos.objeto
import org.bc250.controlcenter.datos.objetos
import org.bc250.controlcenter.datos.t
import org.bc250.controlcenter.datos.texto
import org.bc250.controlcenter.tema.ColoresActuales
import org.bc250.controlcenter.tema.Medidas

@Composable
internal fun EscaladoExtras(estado: EstadoExtras, datos: JsonObject, paneles: List<JsonObject>) {
    val herramientas = paneles.firstOrNull()?.objetos("rows").orEmpty()
    val juegos = paneles.getOrNull(1)?.takeIf { it.texto("title") == t("Games") }
    val filas = juegos?.objetos("rows").orEmpty()
    val tools = datos.objeto("tools")
    val ajustesHelix = datos.objetos("helixsr_settings")
    BoxWithConstraints(Modifier.fillMaxWidth()) {
        val ancho = maxWidth >= 840.dp
        if (ancho) {
            Row(Modifier.fillMaxWidth(), Arrangement.spacedBy(12.dp)) {
                herramientas.forEachIndexed { indice, fila ->
                    val tool = if (indice == 0) "fsr4" else "helixsr"
                    TarjetaHerramienta(estado, fila, tools.objeto(tool), filas, tool, Modifier.weight(1f))
                }
            }
        } else {
            Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
                herramientas.forEachIndexed { indice, fila ->
                    val tool = if (indice == 0) "fsr4" else "helixsr"
                    TarjetaHerramienta(estado, fila, tools.objeto(tool), filas, tool, Modifier.fillMaxWidth())
                }
            }
        }
    }
    if (juegos != null) TablaEscalado(estado, herramientas, tools.objeto("fsr4"), filas)
    paneles.drop(if (juegos != null) 2 else 1).forEach { PanelExtras(estado, "upscaling", it) }
    if (ajustesHelix.isNotEmpty()) AjustesHelixEnPagina(estado, ajustesHelix)
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun TarjetaHerramienta(
    estado: EstadoExtras, fila: JsonObject, inventario: JsonObject,
    juegos: List<JsonObject>, tool: String, modifier: Modifier,
) {
    val paleta = ColoresActuales.current
    val libre = estado.aplicacion.puedeControlar && estado.aplicacion.trabajo.terminado
    val acciones = fila.objetos("actions")
    val version = acciones.firstOrNull { it.texto("placement") == "version" }
    val releases = acciones.firstOrNull { it.texto("placement") == "releases" }
    val opciones = inventario.objetos("releases").mapNotNull { release ->
        val tag = release.texto("tag")
        val nombre = release.texto("version")
        if (tag.isEmpty() || nombre.isEmpty()) null else Eleccion(tag, when {
            release.logico("default") -> t("{version} (recommended)", "version" to nombre)
            release.logico("prerelease") -> t("{version} (pre-release)", "version" to nombre)
            else -> nombre
        })
    }
    val accionesPie = acciones.filter { it.texto("placement").isEmpty() && it.texto("label") != t("Steam launch option") }
    val activos = juegos.count { it.texto("upscaler") == tool && it.texto("tone") == "ok" }
    val total = juegos.count { it.texto("upscaler") == tool }
    var mas by remember(fila.texto("id")) { mutableStateOf(false) }
    Column(modifier.marco(paleta.panel, paleta.borde, Medidas.radioPanel)) {
        Column(Modifier.fillMaxWidth().padding(14.dp), Arrangement.spacedBy(8.dp)) {
            Row(Modifier.fillMaxWidth(), Arrangement.spacedBy(8.dp), Alignment.CenterVertically) {
                Texto(if (tool == "fsr4") t("FSR4 INT8") else "HelixSR", 14, Modifier.weight(1f), peso = 750)
                fila.objetos("links").firstOrNull()?.let { enlace ->
                    Boton(t("Guide"), { estado.aplicacion.abrirEnlace(enlace.texto("url")) }, alto = 29.dp, tamano = 12)
                }
            }
            Texto(fila.texto("detail"), tamano = 12, color = paleta.apagado)
            if (opciones.isNotEmpty() && version != null) {
                Row(Modifier.fillMaxWidth(), Arrangement.spacedBy(8.dp), Alignment.CenterVertically) {
                    val tag = inventario.texto("tag", opciones.first().valor)
                    Desplegable(opciones, tag, { seleccionado ->
                        if (libre && tag != seleccionado) {
                            estado.abrirConRespuesta("upscaling", fila, JsonPrimitive(seleccionado), version)
                        }
                    }, modifier = Modifier.weight(1f))
                    if (releases != null) BotonHerramienta(estado, fila, releases, esPrimera = false, libre = libre)
                }
            } else if (releases != null) {
                BotonHerramienta(estado, fila, releases, esPrimera = false, libre = libre)
            }
        }
        LineaDivisoria()
        Column(Modifier.fillMaxWidth().heightIn(min = 74.dp).padding(14.dp), Arrangement.spacedBy(8.dp)) {
            Row(Modifier.fillMaxWidth(), Arrangement.spacedBy(12.dp)) {
                Column(Modifier.weight(1f), Arrangement.spacedBy(4.dp)) {
                    Texto(t("Status"), tamano = 11, color = paleta.apagado)
                    Texto(fila.texto("value"), tamano = 13, peso = 650, color = colorExtras(fila.texto("tone")))
                }
                Column(Modifier.weight(1f), Arrangement.spacedBy(4.dp)) {
                    Texto(t("Active games"), tamano = 11, color = paleta.apagado)
                    Texto(if (total == 0) "—" else "$activos / $total", tamano = 13, peso = 650)
                }
            }
            if (fila.texto("blocked").isNotEmpty()) Texto(fila.texto("blocked"), tamano = 12, color = paleta.naranja)
        }
        if (accionesPie.isNotEmpty()) {
            LineaDivisoria()
            Column(Modifier.fillMaxWidth().padding(10.dp), Arrangement.spacedBy(8.dp)) {
                Row(Modifier.fillMaxWidth(), Arrangement.spacedBy(8.dp, Alignment.End), Alignment.CenterVertically) {
                    if (accionesPie.size > 1) Boton(t(if (mas) "Close" else "More"), { mas = !mas }, alto = 30.dp, tamano = 12)
                    BotonHerramienta(estado, fila, accionesPie.first(), esPrimera = true, libre = libre)
                }
                if (mas) FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                    accionesPie.drop(1).forEach { BotonHerramienta(estado, fila, it, esPrimera = false, libre = libre) }
                }
            }
        }
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun TablaEscalado(estado: EstadoExtras, herramientas: List<JsonObject>, fsr4: JsonObject, juegos: List<JsonObject>) {
    val paleta = ColoresActuales.current
    val libre = estado.aplicacion.puedeControlar && estado.aplicacion.trabajo.terminado
    val filas = juegos.groupBy { it.texto("game_id", it.texto("id")) }
    val opcion = fsr4.texto("steam_launch_option", fsr4.texto("launch_option"))
    Column(Modifier.fillMaxWidth().padding(top = 6.dp).marco(paleta.panel, paleta.borde, Medidas.radioPanel)) {
        Column(Modifier.fillMaxWidth().padding(14.dp), Arrangement.spacedBy(10.dp)) {
            Texto(t("Games"), tamano = 14, peso = 750)
            FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                herramientas.forEach { fila ->
                    fila.objetos("actions").filter { it.texto("placement") == "games" }.forEach { accion ->
                        BotonHerramienta(estado, fila, accion, esPrimera = false, libre = libre)
                    }
                }
            }
            if (opcion.isNotEmpty()) OpcionLanzamientoExtras(opcion, t("For games with OptiScaler or HelixSR Scaler"))
        }
        LineaDivisoria()
        if (filas.isEmpty()) Texto(t("No games detected"), tamano = 12, color = paleta.apagado, modifier = Modifier.padding(14.dp))
        else BoxWithConstraints(Modifier.fillMaxWidth()) {
            val tabla = maxWidth >= 590.dp
            Column(Modifier.fillMaxWidth()) {
                if (tabla) Row(Modifier.fillMaxWidth().padding(horizontal = 14.dp, vertical = 8.dp)) {
                    Texto(t("Game"), 11, Modifier.weight(2f), color = paleta.apagado)
                    Texto("FSR4 INT8", 11, Modifier.weight(1f), color = paleta.apagado)
                    Texto("HelixSR", 11, Modifier.weight(1f), color = paleta.apagado)
                    Texto(t("Actions"), 11, Modifier.weight(1f), color = paleta.apagado)
                }
                filas.values.forEach { celdas ->
                    LineaDivisoria()
                    FilaJuegoEscalado(estado, celdas, tabla, libre)
                }
            }
        }
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun FilaJuegoEscalado(estado: EstadoExtras, celdas: List<JsonObject>, tabla: Boolean, libre: Boolean) {
    val juego = celdas.first().texto("game_name")
    val fsr4 = celdas.firstOrNull { it.texto("upscaler") == "fsr4" } ?: ObjetoVacio
    val helix = celdas.firstOrNull { it.texto("upscaler") == "helixsr" } ?: ObjetoVacio
    val acciones = celdas.flatMap { fila -> fila.objetos("actions").map { fila to it } }
    var mas by remember(celdas.first().texto("game_id")) { mutableStateOf(false) }
    Column(Modifier.fillMaxWidth().padding(horizontal = 14.dp, vertical = 8.dp), Arrangement.spacedBy(7.dp)) {
        if (tabla) Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
            Texto(juego, 13, Modifier.weight(2f), peso = 650)
            Texto(fsr4.texto("value", "—"), 12, Modifier.weight(1f), color = colorExtras(fsr4.texto("tone")))
            Texto(helix.texto("value", "—"), 12, Modifier.weight(1f), color = colorExtras(helix.texto("tone")))
            Box(Modifier.weight(1f)) {
                if (acciones.isNotEmpty()) Boton(t(if (mas) "Close" else "More"), { mas = !mas }, alto = 28.dp, tamano = 12)
            }
        } else {
            Texto(juego, tamano = 13, peso = 650)
            Texto("FSR4 INT8 · ${fsr4.texto("value", "—")}  /  HelixSR · ${helix.texto("value", "—")}", tamano = 12)
            if (acciones.isNotEmpty()) Boton(t(if (mas) "Close" else "More"), { mas = !mas }, alto = 28.dp, tamano = 12)
        }
        if (mas) FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
            acciones.forEach { (fila, accion) -> BotonHerramienta(estado, fila, accion, esPrimera = false, libre = libre) }
        }
    }
}

@Composable
private fun BotonHerramienta(estado: EstadoExtras, fila: JsonObject, operacion: JsonObject, esPrimera: Boolean, libre: Boolean) {
    val clase = when {
        operacion.logico("danger") -> ClaseBoton.PELIGRO
        esPrimera -> ClaseBoton.PRINCIPAL
        else -> ClaseBoton.NORMAL
    }
    Boton(
        texto = operacion.texto("label"),
        alPulsar = { estado.abrir("upscaling", fila, operacion) },
        clase = clase,
        activo = libre && operacion.logico("enabled", defecto = true),
        alto = 31.dp,
        tamano = 12,
        peso = 650,
    )
}

@Composable
private fun AjustesHelixEnPagina(estado: EstadoExtras, ajustes: List<JsonObject>) {
    val cambios = remember { mutableStateMapOf<String, JsonElement>() }
    var revision by remember { mutableStateOf(0) }
    val paleta = ColoresActuales.current
    val libre = estado.aplicacion.puedeControlar && estado.aplicacion.trabajo.terminado
    Column(Modifier.fillMaxWidth().padding(top = 6.dp).marco(paleta.panel, paleta.borde, Medidas.radioPanel)) {
        Texto(t("HelixSR settings"), tamano = 14, peso = 750, modifier = Modifier.padding(14.dp))
        LineaDivisoria()
        Column(Modifier.fillMaxWidth().padding(14.dp), Arrangement.spacedBy(8.dp)) {
            for (ajuste in ajustes) {
                val clave = ajuste.texto("id")
                Row(Modifier.fillMaxWidth(), Arrangement.spacedBy(14.dp), Alignment.CenterVertically) {
                    Texto(ajuste.texto("label"), 13, Modifier.weight(1f))
                    key(clave, revision) {
                        ControlHelix(ajuste, cambios[clave]) { valor -> cambios[clave] = valor }
                    }
                }
            }
        }
        LineaDivisoria()
        Row(Modifier.fillMaxWidth().padding(10.dp), Arrangement.spacedBy(8.dp, Alignment.End)) {
            Boton(t("Cancel"), { cambios.clear(); revision++ }, activo = cambios.isNotEmpty())
            Boton(t("Save"), {
                guardarHelix(estado, cambios.toMap())
                cambios.clear()
            }, clase = ClaseBoton.PRINCIPAL, activo = libre && cambios.isNotEmpty())
        }
    }
}

@Composable
private fun ControlHelix(ajuste: JsonObject, cambiado: JsonElement?, alCambiar: (JsonElement) -> Unit) {
    val actual = cambiado ?: ajuste["value"]
    val elecciones = ajuste["choices"] as? JsonArray ?: JsonArray(emptyList())
    when {
        ajuste.texto("kind") == "bool" -> {
            val marcado = actual is JsonPrimitive && actual.content == "true"
            Casilla(marcado, { nuevo -> alCambiar(JsonPrimitive(nuevo)) })
        }
        elecciones.isNotEmpty() -> {
            val opciones = elecciones.map { eleccion -> Eleccion(eleccion.toString(), (eleccion as JsonPrimitive).content) }
            Desplegable(
                opciones = opciones,
                elegida = actual.toString(),
                alElegir = { elegido -> elecciones.firstOrNull { eleccion -> eleccion.toString() == elegido }?.let(alCambiar) },
                modifier = Modifier.width(220.dp),
            )
        }
        else -> CampoNumeroHelix(ajuste, actual, alCambiar)
    }
}

@Composable
private fun CampoNumeroHelix(ajuste: JsonObject, actual: JsonElement?, alCambiar: (JsonElement) -> Unit) {
    var escrito by remember { mutableStateOf((actual as? JsonPrimitive)?.content ?: "") }
    fun escribir(nuevo: String) {
        escrito = nuevo
        val numero = nuevo.replace(',', '.').toDoubleOrNull() ?: return
        val menor = ajuste.numero("min") ?: 0.0
        val mayor = ajuste.numero("max") ?: 1.0
        if (numero in menor..mayor) {
            alCambiar(JsonPrimitive(numero))
        }
    }
    CampoTexto(escrito, ::escribir, Modifier.width(120.dp), alto = 36.dp)
}

internal fun guardarHelix(estado: EstadoExtras, cambios: Map<String, JsonElement>) {
    val parametros = mapOf<String, JsonElement>("values" to JsonObject(cambios))
    estado.aplicacion.preguntarYEjecutar("extras.helixsr_settings", t("HelixSR settings"), parametros = parametros)
}
