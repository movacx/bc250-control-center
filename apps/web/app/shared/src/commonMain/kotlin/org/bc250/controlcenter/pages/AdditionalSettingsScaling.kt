package org.bc250.controlcenter.paginas

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableStateMapOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalClipboardManager
import androidx.compose.ui.text.AnnotatedString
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
import org.bc250.controlcenter.datos.ObjetoVacio
import org.bc250.controlcenter.datos.logico
import org.bc250.controlcenter.datos.numero
import org.bc250.controlcenter.datos.objeto
import org.bc250.controlcenter.datos.objetos
import org.bc250.controlcenter.datos.t
import org.bc250.controlcenter.datos.texto
import org.bc250.controlcenter.tema.ColoresActuales

private val RadioTarjeta = 4.dp
private val RadioTabla = 3.dp

private fun Modifier.tarjetaRecta(fondo: Color, borde: Color) =
    this.clip(RoundedCornerShape(RadioTarjeta))
        .background(fondo)
        .border(1.dp, borde, RoundedCornerShape(RadioTarjeta))

private fun Modifier.tablaRecta(fondo: Color, borde: Color) =
    this.clip(RoundedCornerShape(RadioTabla))
        .background(fondo)
        .border(1.dp, borde, RoundedCornerShape(RadioTabla))

@Composable
internal fun EscaladoExtras(estado: EstadoExtras, datos: JsonObject, paneles: List<JsonObject>) {
    val herramientas = paneles.firstOrNull()?.objetos("rows").orEmpty()
    val juegos = paneles.getOrNull(1)?.takeIf { it.texto("title") == t("Games") }
    val filasJuegos = juegos?.objetos("rows").orEmpty()
    val otrosPaneles = paneles.drop(if (juegos != null) 2 else 1)
    val panelComunidad = otrosPaneles.firstOrNull { it.texto("title") == t("Community game presets") }
    val restoPaneles = otrosPaneles.filter { it !== panelComunidad }
    val tools = datos.objeto("tools")
    val comunidad = tools.objeto("community_presets")
    val ajustesHelix = datos.objetos("helixsr_settings")

    Column(Modifier.fillMaxWidth().padding(top = 4.dp), Arrangement.spacedBy(12.dp)) {
        BoxWithConstraints(Modifier.fillMaxWidth()) {
            val ancho = maxWidth >= 820.dp
            if (ancho) {
                Row(Modifier.fillMaxWidth(), Arrangement.spacedBy(12.dp)) {
                    herramientas.forEachIndexed { indice, fila ->
                        val tool = if (indice == 0) "fsr4" else "helixsr"
                        TarjetaHerramienta(estado, fila, tools.objeto(tool), filasJuegos, tool, Modifier.weight(1f))
                    }
                }
            } else {
                Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
                    herramientas.forEachIndexed { indice, fila ->
                        val tool = if (indice == 0) "fsr4" else "helixsr"
                        TarjetaHerramienta(estado, fila, tools.objeto(tool), filasJuegos, tool, Modifier.fillMaxWidth())
                    }
                }
            }
        }
        if (juegos != null) {
            TablaEscalado(estado, herramientas, tools.objeto("fsr4"), filasJuegos)
        }
        if (panelComunidad != null || comunidad.isNotEmpty()) {
            SeccionPresetsComunitarios(estado, panelComunidad, comunidad)
        }
        restoPaneles.forEach { PanelExtras(estado, "upscaling", it) }
        if (ajustesHelix.isNotEmpty()) {
            AjustesHelixEnPagina(estado, ajustesHelix)
        }
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun TarjetaHerramienta(
    estado: EstadoExtras,
    fila: JsonObject,
    inventario: JsonObject,
    juegos: List<JsonObject>,
    tool: String,
    modifier: Modifier,
) {
    val paleta = ColoresActuales.current
    val libre = estado.aplicacion.puedeControlar && estado.aplicacion.trabajo.libre
    val acciones = fila.objetos("actions")
    val version = acciones.firstOrNull { it.texto("placement") == "version" }
    val releases = acciones.firstOrNull { it.texto("placement") == "releases" }
    val opciones = inventario.objetos("releases").mapNotNull { release ->
        val tag = release.texto("tag")
        val nombre = release.texto("version")
        if (tag.isEmpty() || nombre.isEmpty()) null else Eleccion(
            tag,
            when {
                release.logico("default") -> t("{version} (recommended)", "version" to nombre)
                release.logico("prerelease") -> t("{version} (pre-release)", "version" to nombre)
                else -> nombre
            },
        )
    }
    val accionesPie = acciones.filter { it.texto("placement").isEmpty() && it.texto("label") != t("Steam launch option") }
    val activos = juegos.count { it.texto("upscaler") == tool && it.texto("tone") == "ok" }
    val total = juegos.count { it.texto("upscaler") == tool }
    val titulo = if (tool == "fsr4") t("FSR4 INT8") else "HelixSR"
    val guia = fila.objetos("links").firstOrNull()
    var mas by remember(fila.texto("id")) { mutableStateOf(false) }

    Column(modifier.tarjetaRecta(paleta.panel, paleta.borde)) {
        // Banda superior igual que en escritorio: título + subtítulo a la izquierda, versión + botón + guía a la derecha
        Row(
            Modifier.fillMaxWidth()
                .background(paleta.panelAlterno)
                .padding(horizontal = 16.dp, vertical = 11.dp),
            Arrangement.spacedBy(12.dp),
            Alignment.CenterVertically,
        ) {
            Column(Modifier.weight(1f), Arrangement.spacedBy(2.dp)) {
                Texto(titulo, tamano = 14, peso = 700)
                if (fila.texto("detail").isNotEmpty()) {
                    Texto(fila.texto("detail"), tamano = 11, color = paleta.apagado, lineas = 2)
                }
            }
            if (opciones.isNotEmpty() && version != null) {
                val tag = inventario.texto("tag", opciones.first().valor)
                Desplegable(
                    opciones = opciones,
                    elegida = tag,
                    alElegir = { seleccionado ->
                        if (libre && tag != seleccionado) {
                            estado.abrirConRespuesta("upscaling", fila, JsonPrimitive(seleccionado), version)
                        }
                    },
                    modifier = Modifier.width(178.dp),
                )
            }
            if (releases != null) {
                BotonHerramienta(estado, fila, releases, esPrimera = false, libre = libre, etiqueta = t("Check"))
            }
            if (guia != null) {
                Texto(
                    t("Guide"),
                    tamano = 12,
                    peso = 600,
                    color = paleta.acento,
                    modifier = Modifier
                        .clip(RoundedCornerShape(RadioTabla))
                        .clickable { estado.aplicacion.abrirEnlace(guia.texto("url")) }
                        .padding(horizontal = 6.dp, vertical = 4.dp),
                )
            }
        }
        LineaDivisoria()
        // Lecturas horizontales (Estado | Juegos activos | extra HelixSR si existe)
        Row(
            Modifier.fillMaxWidth().heightIn(min = 66.dp).padding(horizontal = 16.dp, vertical = 12.dp),
            Arrangement.spacedBy(20.dp),
            Alignment.CenterVertically,
        ) {
            Column(Modifier.weight(1f), Arrangement.spacedBy(3.dp)) {
                Texto(t("Status"), tamano = 11, color = paleta.apagado)
                Texto(fila.texto("value"), tamano = 13, peso = 700, color = colorExtras(fila.texto("tone")))
            }
            Column(Modifier.weight(1f), Arrangement.spacedBy(3.dp)) {
                Texto(t("Active games"), tamano = 11, color = paleta.apagado)
                Texto(if (total == 0) "—" else "$activos / $total", tamano = 13, peso = 700)
            }
            if (tool == "helixsr" && inventario.isNotEmpty()) {
                val hlxListo = inventario.logico("network_ready")
                Column(Modifier.weight(1f), Arrangement.spacedBy(3.dp)) {
                    Texto("HLX FSR 4", tamano = 11, color = paleta.apagado)
                    Texto(
                        if (hlxListo) t("Ready") else t("Not built"),
                        tamano = 13,
                        peso = 700,
                        color = if (hlxListo) paleta.verde else paleta.apagado,
                    )
                }
            }
        }
        if (fila.texto("blocked").isNotEmpty()) {
            Texto(
                fila.texto("blocked"),
                tamano = 12,
                color = paleta.naranja,
                modifier = Modifier.padding(start = 16.dp, end = 16.dp, bottom = 10.dp),
            )
        }
        if (accionesPie.isNotEmpty()) {
            LineaDivisoria()
            Column(Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 10.dp), Arrangement.spacedBy(8.dp)) {
                Row(
                    Modifier.fillMaxWidth(),
                    Arrangement.spacedBy(8.dp),
                    Alignment.CenterVertically,
                ) {
                    if (accionesPie.size > 1) {
                        Boton(
                            t(if (mas) "Close" else "More"),
                            { mas = !mas },
                            clase = ClaseBoton.CONTORNO,
                            alto = 30.dp,
                            tamano = 12,
                        )
                    }
                    Spacer(Modifier.weight(1f))
                    BotonHerramienta(estado, fila, accionesPie.first(), esPrimera = true, libre = libre)
                }
                if (mas) {
                    FlowRow(
                        horizontalArrangement = Arrangement.spacedBy(8.dp),
                        verticalArrangement = Arrangement.spacedBy(6.dp),
                    ) {
                        accionesPie.drop(1).forEach {
                            BotonHerramienta(estado, fila, it, esPrimera = false, libre = libre)
                        }
                    }
                }
            }
        }
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun TablaEscalado(
    estado: EstadoExtras,
    herramientas: List<JsonObject>,
    fsr4: JsonObject,
    juegos: List<JsonObject>,
) {
    val paleta = ColoresActuales.current
    val libre = estado.aplicacion.puedeControlar && estado.aplicacion.trabajo.libre
    val filas = juegos.groupBy { it.texto("game_id", it.texto("id")) }
    val opcion = fsr4.texto("steam_launch_option", fsr4.texto("launch_option"))
    val accionesJuegos = herramientas.flatMap { fila ->
        fila.objetos("actions").filter { it.texto("placement") == "games" }.map { fila to it }
    }
    val accionTodosSteam = accionesJuegos.firstOrNull { (_, accion) ->
        accion.texto("label") == t("Add to every Steam game")
    }
    val accionesHeader = accionesJuegos.filter { it !== accionTodosSteam }

    Column(Modifier.fillMaxWidth().tarjetaRecta(paleta.panel, paleta.borde)) {
        // Banda de encabezado igual que en escritorio
        Row(
            Modifier.fillMaxWidth()
                .background(paleta.panelAlterno)
                .padding(horizontal = 16.dp, vertical = 11.dp),
            Arrangement.spacedBy(12.dp),
            Alignment.CenterVertically,
        ) {
            Column(Modifier.weight(1f), Arrangement.spacedBy(2.dp)) {
                Texto(t("Games"), tamano = 14, peso = 700)
                Texto(
                    t("Steam games and folders you added, with the state of each upscaler."),
                    tamano = 11,
                    color = paleta.apagado,
                )
            }
            FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                accionesHeader.forEach { (fila, accion) ->
                    BotonHerramienta(estado, fila, accion, esPrimera = false, libre = libre)
                }
            }
        }
        LineaDivisoria()
        Column(Modifier.fillMaxWidth().padding(16.dp), Arrangement.spacedBy(12.dp)) {
            if (opcion.isNotEmpty()) {
                FranjaOpcionLanzamiento(estado, opcion, accionTodosSteam, libre)
            }
            if (filas.isEmpty()) {
                Texto(t("No games detected"), tamano = 12, color = paleta.apagado)
            } else {
                BoxWithConstraints(Modifier.fillMaxWidth().tablaRecta(paleta.panelElevado, paleta.borde)) {
                    val tabla = maxWidth >= 600.dp
                    Column(Modifier.fillMaxWidth()) {
                        if (tabla) {
                            Row(
                                Modifier.fillMaxWidth()
                                    .background(paleta.panelAlterno)
                                    .padding(horizontal = 14.dp, vertical = 8.dp),
                                verticalAlignment = Alignment.CenterVertically,
                            ) {
                                Texto(t("Game"), 11, Modifier.weight(2.2f), peso = 650, color = paleta.apagado)
                                Texto("FSR4 INT8", 11, Modifier.weight(1.2f), peso = 650, color = paleta.apagado)
                                Texto("HelixSR", 11, Modifier.weight(1.6f), peso = 650, color = paleta.apagado)
                                Spacer(Modifier.width(120.dp))
                            }
                            LineaDivisoria()
                        }
                        filas.values.forEachIndexed { idx, celdas ->
                            if (idx > 0) LineaDivisoria()
                            FilaJuegoEscalado(estado, celdas, tabla, libre)
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun FranjaOpcionLanzamiento(
    estado: EstadoExtras,
    opcion: String,
    accionTodosSteam: Pair<JsonObject, JsonObject>?,
    libre: Boolean,
) {
    val paleta = ColoresActuales.current
    val clipboard = LocalClipboardManager.current
    var copiado by remember(opcion) { mutableStateOf(false) }
    Row(
        Modifier.fillMaxWidth()
            .tablaRecta(paleta.panelAlterno, paleta.bordeSuave)
            .padding(horizontal = 12.dp, vertical = 8.dp),
        Arrangement.spacedBy(10.dp),
        Alignment.CenterVertically,
    ) {
        Column(Modifier.weight(1f), Arrangement.spacedBy(2.dp)) {
            Texto(t("Steam launch option"), tamano = 12, peso = 650)
            Texto(t("For games with OptiScaler or HelixSR Scaler"), tamano = 11, color = paleta.apagado)
        }
        Box(
            Modifier.width(260.dp)
                .tablaRecta(paleta.panel, paleta.bordeSuave)
                .padding(horizontal = 8.dp, vertical = 6.dp),
        ) {
            Texto(opcion, tamano = 11, color = paleta.apagado, lineas = 1)
        }
        Boton(
            t(if (copiado) "Copied" else "Copy"),
            {
                clipboard.setText(AnnotatedString(opcion))
                copiado = true
            },
            clase = ClaseBoton.CONTORNO,
            alto = 29.dp,
            tamano = 12,
        )
        if (accionTodosSteam != null) {
            BotonHerramienta(estado, accionTodosSteam.first, accionTodosSteam.second, esPrimera = false, libre = libre)
        }
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun FilaJuegoEscalado(
    estado: EstadoExtras,
    celdas: List<JsonObject>,
    tabla: Boolean,
    libre: Boolean,
) {
    val paleta = ColoresActuales.current
    val juego = celdas.first().texto("game_name")
    val fsr4 = celdas.firstOrNull { it.texto("upscaler") == "fsr4" } ?: ObjetoVacio
    val helix = celdas.firstOrNull { it.texto("upscaler") == "helixsr" } ?: ObjetoVacio
    val acciones = celdas.flatMap { fila -> fila.objetos("actions").map { fila to it } }
    var mas by remember(celdas.first().texto("game_id")) { mutableStateOf(false) }

    Column(Modifier.fillMaxWidth().padding(horizontal = 14.dp, vertical = 9.dp), Arrangement.spacedBy(7.dp)) {
        if (tabla) {
            Row(Modifier.fillMaxWidth(), Arrangement.spacedBy(10.dp), Alignment.CenterVertically) {
                Texto(juego, 13, Modifier.weight(2.2f), peso = 650, lineas = 1)
                Texto(
                    fsr4.texto("value", "-"),
                    12,
                    Modifier.weight(1.2f),
                    color = colorExtras(fsr4.texto("tone")),
                    lineas = 1,
                )
                Texto(
                    helix.texto("value", "-"),
                    12,
                    Modifier.weight(1.6f),
                    color = colorExtras(helix.texto("tone")),
                    lineas = 1,
                )
                Row(Modifier.width(120.dp), Arrangement.End) {
                    if (acciones.isNotEmpty()) {
                        Boton(
                            t(if (mas) "Close" else "More"),
                            { mas = !mas },
                            clase = ClaseBoton.CONTORNO,
                            alto = 28.dp,
                            tamano = 12,
                        )
                    }
                }
            }
        } else {
            Texto(juego, tamano = 13, peso = 650)
            Texto(
                "FSR4 INT8: ${fsr4.texto("value", "-")}   /   HelixSR: ${helix.texto("value", "-")}",
                tamano = 12,
                color = paleta.apagado,
            )
            if (acciones.isNotEmpty()) {
                Boton(
                    t(if (mas) "Close" else "More"),
                    { mas = !mas },
                    clase = ClaseBoton.CONTORNO,
                    alto = 28.dp,
                    tamano = 12,
                )
            }
        }
        if (mas) {
            FlowRow(
                horizontalArrangement = Arrangement.spacedBy(8.dp),
                verticalArrangement = Arrangement.spacedBy(6.dp),
            ) {
                acciones.forEach { (fila, accion) ->
                    BotonHerramienta(estado, fila, accion, esPrimera = false, libre = libre)
                }
            }
        }
    }
}

@Composable
private fun SeccionPresetsComunitarios(
    estado: EstadoExtras,
    panel: JsonObject?,
    comunidad: JsonObject,
) {
    val paleta = ColoresActuales.current
    val libre = estado.aplicacion.puedeControlar && estado.aplicacion.trabajo.libre
    val filaPanel = panel?.objetos("rows")?.firstOrNull()
    val accionesPanel = filaPanel?.objetos("actions").orEmpty()
    val accionConfigurar = accionesPanel.firstOrNull { it.texto("label") == t("Browse game presets") }
    val accionActualizar = accionesPanel.firstOrNull { it.texto("label") == t("Refresh game catalogs") }

    val cargado = comunidad.logico("loaded")
    val conteos = comunidad.objeto("counts")
    val mastagCount = (conteos.numero("mastag") ?: 0.0).toInt()
    val commCount = (conteos.numero("community") ?: 0.0).toInt()
    val juegos = comunidad.objetos("games")
    var busqueda by remember { mutableStateOf("") }
    val filtrados = if (busqueda.isBlank()) {
        juegos
    } else {
        val q = busqueda.trim().lowercase()
        juegos.filter {
            it.texto("name").lowercase().contains(q) || it.texto("appid").lowercase().contains(q)
        }
    }

    Column(Modifier.fillMaxWidth().tarjetaRecta(paleta.panel, paleta.borde)) {
        Row(
            Modifier.fillMaxWidth()
                .background(paleta.panelAlterno)
                .padding(horizontal = 16.dp, vertical = 11.dp),
            Arrangement.spacedBy(12.dp),
            Alignment.CenterVertically,
        ) {
            Column(Modifier.weight(1f), Arrangement.spacedBy(2.dp)) {
                Texto(t("Community game presets"), tamano = 14, peso = 700)
                Texto(
                    t("Proton MastaG upscaling & frame-generation presets and BC-250 community fixes for your installed Steam games."),
                    tamano = 11,
                    color = paleta.apagado,
                )
            }
            Texto(
                if (cargado) "$mastagCount MastaG / $commCount BC-250" else t("Catalogs not downloaded"),
                tamano = 11,
                color = paleta.apagado,
            )
            if (filaPanel != null && accionActualizar != null) {
                BotonHerramienta(estado, filaPanel, accionActualizar, esPrimera = false, libre = libre, etiqueta = t("Refresh catalogs"))
            }
        }
        LineaDivisoria()
        Column(Modifier.fillMaxWidth().padding(16.dp), Arrangement.spacedBy(10.dp)) {
            if (juegos.size > 6) {
                CampoTexto(busqueda, { busqueda = it }, Modifier.fillMaxWidth(), alto = 34.dp, ayuda = t("Search games"))
            }
            if (filtrados.isEmpty()) {
                Texto(
                    if (cargado) {
                        t("No matching presets for your installed Steam games.")
                    } else {
                        t("Press Refresh catalogs to download Proton MastaG and BC-250 community game presets.")
                    },
                    tamano = 12,
                    color = paleta.apagado,
                )
            } else {
                BoxWithConstraints(Modifier.fillMaxWidth().tablaRecta(paleta.panelElevado, paleta.borde)) {
                    val tabla = maxWidth >= 600.dp
                    Column(Modifier.fillMaxWidth()) {
                        if (tabla) {
                            Row(
                                Modifier.fillMaxWidth()
                                    .background(paleta.panelAlterno)
                                    .padding(horizontal = 14.dp, vertical = 8.dp),
                                verticalAlignment = Alignment.CenterVertically,
                            ) {
                                Texto(t("Game"), 11, Modifier.weight(2.2f), peso = 650, color = paleta.apagado)
                                Texto("Proton MastaG", 11, Modifier.weight(1.4f), peso = 650, color = paleta.apagado)
                                Texto(t("BC-250 community fix"), 11, Modifier.weight(1.6f), peso = 650, color = paleta.apagado)
                                Spacer(Modifier.width(120.dp))
                            }
                            LineaDivisoria()
                        }
                        filtrados.forEachIndexed { idx, juego ->
                            if (idx > 0) LineaDivisoria()
                            FilaPresetComunitario(estado, filaPanel, accionConfigurar, juego, tabla, libre)
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun FilaPresetComunitario(
    estado: EstadoExtras,
    filaPanel: JsonObject?,
    accionConfigurar: JsonObject?,
    juego: JsonObject,
    tabla: Boolean,
    libre: Boolean,
) {
    val paleta = ColoresActuales.current
    val appid = juego.texto("appid")
    val nombre = juego.texto("name", appid)
    val actual = juego.objeto("current")
    val compatTool = actual.texto("compat_tool")
    val subtitulo = if (compatTool.isNotEmpty()) "AppID $appid, $compatTool" else "AppID $appid"

    val tieneMastag = juego.logico("mastag")
    val modoMastag = actual.texto("mastag_mode", "automatic")
    val detallesMastag = juego.objeto("mastag_details")
    val tieneFg = detallesMastag.logico("has_frame_gen")
    val textoMastag = when {
        !tieneMastag -> "-"
        modoMastag == "matching" -> t("Active (matching)")
        modoMastag == "everything" -> t("Active (all settings)")
        modoMastag == "off" -> t("Disabled in Steam")
        tieneFg -> t("Automatic (upscale + FG)")
        else -> t("Automatic")
    }
    val colorMastag = when {
        modoMastag == "matching" || modoMastag == "everything" -> paleta.verde
        modoMastag == "off" -> paleta.naranja
        else -> paleta.apagado
    }

    val variantes = juego.objetos("community")
    val primaria = variantes.firstOrNull()
    val aplicada = actual.texto("applied_variant")
    val tieneRadv = actual.logico("radv")
    val textoComunidad = when {
        primaria == null -> "-"
        aplicada.isNotEmpty() || tieneRadv -> t("Applied ({label})", "label" to (aplicada.ifEmpty { primaria.texto("label", t("Recommended")) }))
        else -> {
            val partes = buildList {
                val proton = primaria.texto("proton", primaria.texto("compat_tool"))
                if (proton.isNotEmpty()) add(proton)
                val reqs = primaria.objeto("requires")
                val umaMb = (reqs.numero("uma_min_mb") ?: 0.0).toInt()
                if (umaMb > 0) {
                    add(if (umaMb >= 1024) "UMA >= ${umaMb / 1024} GB" else "UMA >= $umaMb MB")
                } else {
                    val stab = primaria.texto("stability")
                    if (stab.isNotEmpty()) add(stab.replaceFirstChar { it.uppercase() })
                }
            }
            partes.joinToString(", ").ifEmpty { t("Available") }
        }
    }
    val colorComunidad = if (aplicada.isNotEmpty() || tieneRadv) paleta.verde else paleta.apagado

    val abrirConfig = {
        if (filaPanel != null && accionConfigurar != null) {
            estado.abrirConRespuesta("upscaling", filaPanel, JsonPrimitive(appid), accionConfigurar)
        }
    }

    if (tabla) {
        Row(
            Modifier.fillMaxWidth().padding(horizontal = 14.dp, vertical = 9.dp),
            Arrangement.spacedBy(10.dp),
            Alignment.CenterVertically,
        ) {
            Column(Modifier.weight(2.2f), Arrangement.spacedBy(2.dp)) {
                Texto(nombre, tamano = 13, peso = 650, lineas = 1)
                Texto(subtitulo, tamano = 11, color = paleta.apagado, lineas = 1)
            }
            Texto(textoMastag, 12, Modifier.weight(1.4f), color = colorMastag, lineas = 1)
            Texto(textoComunidad, 12, Modifier.weight(1.6f), color = colorComunidad, lineas = 1)
            Row(Modifier.width(120.dp), Arrangement.End) {
                if (filaPanel != null && accionConfigurar != null) {
                    Boton(
                        t("Configure"),
                        abrirConfig,
                        clase = ClaseBoton.CONTORNO,
                        activo = libre,
                        alto = 28.dp,
                        tamano = 12,
                    )
                }
            }
        }
    } else {
        Column(Modifier.fillMaxWidth().padding(horizontal = 14.dp, vertical = 9.dp), Arrangement.spacedBy(6.dp)) {
            Texto(nombre, tamano = 13, peso = 650)
            Texto(subtitulo, tamano = 11, color = paleta.apagado)
            Texto("MastaG: $textoMastag   /   BC-250: $textoComunidad", tamano = 12, color = paleta.apagado)
            if (filaPanel != null && accionConfigurar != null) {
                Boton(t("Configure"), abrirConfig, clase = ClaseBoton.CONTORNO, activo = libre, alto = 28.dp, tamano = 12)
            }
        }
    }
}

@Composable
private fun BotonHerramienta(
    estado: EstadoExtras,
    fila: JsonObject,
    operacion: JsonObject,
    esPrimera: Boolean,
    libre: Boolean,
    etiqueta: String = "",
) {
    val clase = when {
        operacion.logico("danger") -> ClaseBoton.PELIGRO
        esPrimera -> ClaseBoton.PRINCIPAL
        else -> ClaseBoton.CONTORNO
    }
    Boton(
        texto = etiqueta.ifEmpty { operacion.texto("label") },
        alPulsar = { estado.abrir("upscaling", fila, operacion) },
        clase = clase,
        activo = libre && operacion.logico("enabled", defecto = true),
        alto = 30.dp,
        tamano = 12,
        peso = 650,
    )
}

@Composable
private fun AjustesHelixEnPagina(estado: EstadoExtras, ajustes: List<JsonObject>) {
    val cambios = remember { mutableStateMapOf<String, JsonElement>() }
    val abiertos = remember { mutableStateMapOf<String, Boolean>() }
    var revision by remember { mutableStateOf(0) }
    val paleta = ColoresActuales.current
    val libre = estado.aplicacion.puedeControlar && estado.aplicacion.trabajo.libre

    val grupos = remember(ajustes) {
        ajustes.groupBy { it.texto("section").ifEmpty { it.texto("label").substringBefore(" · ").ifEmpty { "General" } } }
    }

    Column(Modifier.fillMaxWidth().tarjetaRecta(paleta.panel, paleta.borde)) {
        Column(
            Modifier.fillMaxWidth()
                .background(paleta.panelAlterno)
                .padding(horizontal = 16.dp, vertical = 11.dp),
            Arrangement.spacedBy(2.dp),
        ) {
            Texto(t("HelixSR settings"), tamano = 14, peso = 700)
            Texto(
                t("Saved into every game with HelixSR. Restart a game after changing a setting."),
                tamano = 11,
                color = paleta.apagado,
            )
        }
        LineaDivisoria()
        Column(Modifier.fillMaxWidth().padding(16.dp), Arrangement.spacedBy(8.dp)) {
            grupos.forEach { (seccion, lista) ->
                val abierto = abiertos[seccion] == true
                val resumen = lista.take(6).joinToString(" · ") { item ->
                    val v = cambios[item.texto("id")] ?: item["value"]
                    (v as? JsonPrimitive)?.content ?: v?.toString().orEmpty()
                }
                Column(Modifier.fillMaxWidth().tablaRecta(paleta.panelElevado, paleta.borde)) {
                    Row(
                        Modifier.fillMaxWidth()
                            .clickable { abiertos[seccion] = !abierto }
                            .padding(horizontal = 14.dp, vertical = 10.dp),
                        Arrangement.spacedBy(10.dp),
                        Alignment.CenterVertically,
                    ) {
                        Texto(if (abierto) "v" else ">", tamano = 11, peso = 700, color = paleta.apagado)
                        Texto(seccion, tamano = 13, peso = 650, modifier = Modifier.weight(1f))
                        if (!abierto && resumen.isNotEmpty()) {
                            Texto(
                                resumen,
                                tamano = 11,
                                color = paleta.apagado,
                                lineas = 1,
                            )
                        }
                    }
                    if (abierto) {
                        LineaDivisoria()
                        Column(Modifier.fillMaxWidth().padding(14.dp), Arrangement.spacedBy(8.dp)) {
                            lista.forEach { ajuste ->
                                val clave = ajuste.texto("id")
                                val nombre = ajuste.texto("key").ifEmpty { ajuste.texto("label").substringAfter(" · ", ajuste.texto("label")) }
                                Row(Modifier.fillMaxWidth(), Arrangement.spacedBy(14.dp), Alignment.CenterVertically) {
                                    Texto(nombre, 13, Modifier.weight(1f))
                                    key(clave, revision) {
                                        ControlHelix(ajuste, cambios[clave]) { valor -> cambios[clave] = valor }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
        LineaDivisoria()
        Row(
            Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 10.dp),
            Arrangement.spacedBy(8.dp, Alignment.End),
            Alignment.CenterVertically,
        ) {
            Boton(t("Cancel"), { cambios.clear(); revision++ }, clase = ClaseBoton.CONTORNO, activo = cambios.isNotEmpty())
            Boton(
                t("Save settings"),
                {
                    guardarHelix(estado, cambios.toMap())
                    cambios.clear()
                },
                clase = ClaseBoton.PRINCIPAL,
                activo = libre && cambios.isNotEmpty(),
            )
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
    CampoTexto(escrito, ::escribir, Modifier.width(120.dp), alto = 34.dp)
}

internal fun guardarHelix(estado: EstadoExtras, cambios: Map<String, JsonElement>) {
    val parametros = mapOf<String, JsonElement>("values" to JsonObject(cambios))
    estado.aplicacion.preguntarYEjecutar("extras.helixsr_settings", t("HelixSR settings"), parametros = parametros)
}
