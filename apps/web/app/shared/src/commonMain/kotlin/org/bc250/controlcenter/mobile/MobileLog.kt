package org.bc250.controlcenter.movil

import androidx.compose.foundation.background
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.text.BasicText
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.SideEffect
import androidx.compose.runtime.derivedStateOf
import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import org.bc250.controlcenter.componentes.Texto
import org.bc250.controlcenter.componentes.pulsable
import org.bc250.controlcenter.componentes.estiloTexto
import org.bc250.controlcenter.datos.Aplicacion
import org.bc250.controlcenter.datos.Trabajo
import org.bc250.controlcenter.datos.t
import org.bc250.controlcenter.tema.ColoresActuales

@Composable
internal fun RegistroMovil(trabajo: Trabajo, aplicacion: Aplicacion) {
    key(trabajo.id) {
        var prefijo by remember(trabajo.epoca) { mutableStateOf(trabajo.prefijo) }
        var intento by remember { mutableIntStateOf(0) }
        var incompleto by remember { mutableStateOf(false) }
        LaunchedEffect(trabajo.epoca, trabajo.paginas, trabajo.prefijo, intento) {
            incompleto = false
            if (trabajo.prefijo.size > prefijo.size) prefijo = trabajo.prefijo
            if (prefijo.size < trabajo.paginas) {
                prefijo = aplicacion.completarRegistro(trabajo.copy(prefijo = prefijo)).prefijo
                incompleto = prefijo.size < trabajo.paginas
            }
        }
        if (incompleto) {
            NotaMovil(t("Earlier output is unavailable."))
            AccionRegistro(t("Retry")) { intento++ }
        }
        val anteriores = remember(prefijo) { prefijo.flatMap { it.lines() } }
        val cola = remember(trabajo.texto, trabajo.solapadas, prefijo.size, trabajo.paginas) {
            val lineas = trabajo.texto.lines()
            if (prefijo.size == trabajo.paginas) lineas.drop(trabajo.solapadas) else lineas
        }
        val lineas = remember(anteriores, cola, trabajo.paginas) {
            if (prefijo.size == trabajo.paginas) anteriores + cola else cola
        }
        TerminalMovil(lineas)
    }
}

@Composable
private fun TerminalMovil(lineas: List<String>) {
    val paleta = ColoresActuales.current
    val estilo = estiloTexto(14, color = paleta.color("console_text"), deConsola = true)
    val lista = rememberLazyListState()
    // Mientras lee arriba conserva la misma salida, incluso si la placa rota su historial.
    val alFinal by remember { derivedStateOf { !lista.canScrollBackward } }
    var mostradas by remember { mutableStateOf(lineas) }
    val visibles = if (alFinal) lineas else mostradas
    SideEffect { if (alFinal) mostradas = lineas }
    Box(Modifier.fillMaxWidth().height(280.dp).background(paleta.color("console_bg")).padding(10.dp)) {
        LazyColumn(
            modifier = Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()),
            state = lista,
            reverseLayout = true,
            verticalArrangement = Arrangement.Top,
        ) {
            items(visibles.size) { indice ->
                BasicText(visibles[visibles.lastIndex - indice], style = estilo, softWrap = false)
            }
        }
    }
}

/** Acciones discretas, con el área de toque de un botón y sin otra caja. */
@Composable
internal fun AccionRegistro(texto: String, activo: Boolean = true, alPulsar: () -> Unit) {
    val paleta = ColoresActuales.current
    Box(
        Modifier.height(44.dp).pulsable(activo, alPulsar = alPulsar).padding(horizontal = 8.dp),
        contentAlignment = Alignment.Center,
    ) {
        Texto(texto, tamano = 13, peso = 500, color = if (activo) paleta.apagado else paleta.textoInactivo)
    }
}
