package org.bc250.controlcenter

import androidx.compose.animation.AnimatedVisibility
import androidx.compose.animation.Crossfade
import androidx.compose.animation.core.tween
import androidx.compose.animation.expandVertically
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.shrinkVertically
import androidx.compose.animation.slideInVertically
import androidx.compose.animation.slideOutVertically
import androidx.compose.foundation.background
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.input.key.Key
import androidx.compose.ui.input.key.KeyEvent
import androidx.compose.ui.input.key.KeyEventType
import androidx.compose.ui.input.key.key
import androidx.compose.ui.input.key.onPreviewKeyEvent
import androidx.compose.ui.input.key.type
import androidx.compose.ui.layout.onSizeChanged
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.unit.Density
import androidx.compose.ui.unit.dp
import org.bc250.controlcenter.componentes.BalizaConsola
import org.bc250.controlcenter.componentes.BarraLateral
import org.bc250.controlcenter.componentes.DialogoConfirmacion
import org.bc250.controlcenter.componentes.DialogoTexto
import org.bc250.controlcenter.componentes.LocalPaletas
import org.bc250.controlcenter.componentes.NavegacionMando
import org.bc250.controlcenter.componentes.PanelConsola
import org.bc250.controlcenter.componentes.Texto
import org.bc250.controlcenter.componentes.marco
import org.bc250.controlcenter.datos.Aplicacion
import org.bc250.controlcenter.datos.Aviso
import org.bc250.controlcenter.datos.BarraDelSistema
import org.bc250.controlcenter.datos.EstadoSesion
import org.bc250.controlcenter.datos.entero
import org.bc250.controlcenter.datos.logico
import org.bc250.controlcenter.datos.t
import org.bc250.controlcenter.datos.vigilarPrimerPlano
import org.bc250.controlcenter.movil.AnchoMovil
import org.bc250.controlcenter.movil.LocalTelefono
import org.bc250.controlcenter.movil.PaginaAccesoRemotoMovil
import org.bc250.controlcenter.movil.PaginaAjustesAdicionalesMovil
import org.bc250.controlcenter.movil.PaginaCajaNegraMovil
import org.bc250.controlcenter.movil.PaginaConfiguracionMovil
import org.bc250.controlcenter.movil.PaginaCpuMovil
import org.bc250.controlcenter.movil.PaginaFirmwareMovil
import org.bc250.controlcenter.movil.PaginaGpuMovil
import org.bc250.controlcenter.movil.PaginaPanelMovil
import org.bc250.controlcenter.movil.PaginaProcesosMovil
import org.bc250.controlcenter.movil.PaginaRendimientoMovil
import org.bc250.controlcenter.movil.PaginaUnidadesMovil
import org.bc250.controlcenter.movil.PaginaVentiladoresMovil
import org.bc250.controlcenter.movil.VentanaMovil
import org.bc250.controlcenter.paginas.PaginaAccesoRemoto
import org.bc250.controlcenter.paginas.PaginaAjustesAdicionales
import org.bc250.controlcenter.paginas.PaginaCajaNegra
import org.bc250.controlcenter.paginas.PaginaCpu
import org.bc250.controlcenter.paginas.PaginaFirmware
import org.bc250.controlcenter.paginas.PaginaGpu
import org.bc250.controlcenter.paginas.PaginaIngreso
import org.bc250.controlcenter.paginas.PaginaPanel
import org.bc250.controlcenter.paginas.PaginaProcesos
import org.bc250.controlcenter.paginas.PaginaRendimiento
import org.bc250.controlcenter.paginas.PaginaUnidades
import org.bc250.controlcenter.paginas.PaginaVentiladores
import org.bc250.controlcenter.paginas.VentanaActualizacion
import org.bc250.controlcenter.paginas.VentanaBienvenida
import org.bc250.controlcenter.paginas.VentanaConfiguracion
import org.bc250.controlcenter.paginas.VentanaRecorrido
import org.bc250.controlcenter.tema.ColoresActuales
import org.bc250.controlcenter.tema.LetrasActuales
import org.bc250.controlcenter.tema.Medidas
import org.bc250.controlcenter.tema.cargarLetras
import org.bc250.controlcenter.tema.letrasListas

@Composable
fun App() {
    val tareas = rememberCoroutineScope()
    val aplicacion = remember { Aplicacion(tareas) }
    LaunchedEffect(Unit) {
        vigilarPrimerPlano()
        aplicacion.iniciar()
    }
    aplicacion.sistemaOscuro = isSystemInDarkTheme()
    LaunchedEffect(aplicacion.paleta.esClaro) {
        BarraDelSistema.alCambiarTema(aplicacion.paleta.esClaro)
    }
    val paleta = remember(aplicacion.paleta, aplicacion.enTelefono) {
        if (aplicacion.enTelefono) aplicacion.paleta.paraTelefono() else aplicacion.paleta
    }
    val escala = aplicacion.preferencias.entero("scale", 100) / 100f
    val densidad = LocalDensity.current
    CompositionLocalProvider(
        ColoresActuales provides paleta,
        LetrasActuales provides cargarLetras(),
        LocalPaletas provides aplicacion.paletas,
        LocalTelefono provides aplicacion.enTelefono,
        LocalDensity provides Density(densidad.density * escala, densidad.fontScale),
    ) {
        val sePuedeDibujar = letrasListas(aplicacion.idioma)
        Box(
            Modifier
                .fillMaxSize()
                .background(paleta.ventana)
                .onSizeChanged { medida -> aplicacion.enTelefono = medida.width < AnchoMovil.value * densidad.density * escala }
                .onPreviewKeyEvent { evento -> atenderTecla(evento, aplicacion) },
        ) {
            if (sePuedeDibujar) {
                when (aplicacion.sesion) {
                    EstadoSesion.DENTRO -> Ventana(aplicacion)
                    else -> PaginaIngreso(aplicacion)
                }
                VentanasEncima(aplicacion)
            }
            NavegacionMando(aplicacion)
            val confirmacion = aplicacion.confirmacion
            if (confirmacion != null) {
                DialogoConfirmacion(confirmacion, aplicacion)
            }
            AnimatedVisibility(
                visible = !aplicacion.enTelefono && !aplicacion.consolaVisible && !aplicacion.trabajo.terminado && !aplicacion.trabajo.enSegundoPlano,
                enter = fadeIn(tween(140)) + slideInVertically(tween(160)) { it / 2 },
                exit = fadeOut(tween(110)) + slideOutVertically(tween(120)) { it / 2 },
                modifier = Modifier.align(Alignment.BottomEnd),
            ) {
                BalizaConsola(aplicacion, Modifier)
            }
            val aviso = aplicacion.aviso
            AnimatedVisibility(
                visible = aviso != null,
                enter = fadeIn(tween(150)) + slideInVertically(tween(170)) { it / 2 },
                exit = fadeOut(tween(120)) + slideOutVertically(tween(130)) { it / 2 },
                modifier = Modifier.align(Alignment.BottomEnd),
            ) {
                if (aviso != null) {
                    CuadroAviso(aviso, Modifier)
                }
            }
        }
    }
}

/** Lo que se abre sobre la página: Configuración, actualización, recorrido y textos largos. */
@Composable
private fun VentanasEncima(aplicacion: Aplicacion) {
    if (aplicacion.sesion != EstadoSesion.DENTRO) {
        return
    }
    if (aplicacion.seccionAjustes.isNotEmpty() && !aplicacion.enTelefono) {
        VentanaConfiguracion(aplicacion)
    }
    if (aplicacion.actualizacionAbierta) {
        VentanaActualizacion(aplicacion)
    }
    val falta = aplicacion.preferencias.isNotEmpty() && !aplicacion.preferencias.logico("welcome_done")
    if (falta && aplicacion.puedeControlar) {
        VentanaBienvenida(aplicacion)
    }
    if (aplicacion.recorridoAbierto) {
        VentanaRecorrido(aplicacion)
    }
    val texto = aplicacion.textoAbierto
    if (texto != null) {
        DialogoTexto(texto) { aplicacion.textoAbierto = null }
    }
}

/** En una pantalla ancha, la barra lateral y la página; en un teléfono, su propio diseño. */
@Composable
private fun Ventana(aplicacion: Aplicacion) {
    BoxWithConstraints(Modifier.fillMaxSize()) {
        val telefono = maxWidth < AnchoMovil
        aplicacion.enTelefono = telefono
        if (telefono) {
            VentanaMovil(aplicacion) { PaginaElegidaMovil(aplicacion) }
        } else {
            VentanaAncha(aplicacion)
        }
    }
}

/** La barra lateral y, a su lado, la página elegida. */
@Composable
private fun VentanaAncha(aplicacion: Aplicacion) {
    Row(
        modifier = Modifier.fillMaxSize().padding(Medidas.margenVentana),
        horizontalArrangement = Arrangement.spacedBy(Medidas.margenVentana),
    ) {
        BarraLateral(aplicacion, Modifier.padding(top = 8.dp))
        Column(Modifier.weight(1f), Arrangement.spacedBy(Medidas.espacio)) {
            Box(Modifier.weight(1f)) {
                Crossfade(targetState = aplicacion.pagina, animationSpec = tween(140)) { destino ->
                    PaginaElegida(aplicacion, destino)
                }
            }
            AnimatedVisibility(
                visible = aplicacion.consolaVisible,
                enter = expandVertically(tween(180)) + fadeIn(tween(140)),
                exit = shrinkVertically(tween(150)) + fadeOut(tween(110)),
            ) {
                PanelConsola(aplicacion)
            }
        }
    }
}

/** La página elegida con el diseño de teléfono. */
@Composable
private fun PaginaElegidaMovil(aplicacion: Aplicacion) {
    if (aplicacion.seccionAjustes.isNotEmpty()) {
        PaginaConfiguracionMovil(aplicacion)
        return
    }
    when (aplicacion.pagina) {
        "dashboard" -> PaginaPanelMovil(aplicacion)
        "cpu" -> PaginaCpuMovil(aplicacion)
        "cu" -> PaginaUnidadesMovil(aplicacion)
        "gpu" -> PaginaGpuMovil(aplicacion)
        "fans" -> PaginaVentiladoresMovil(aplicacion)
        "performance" -> PaginaRendimientoMovil(aplicacion)
        "processes" -> PaginaProcesosMovil(aplicacion)
        "black_box" -> PaginaCajaNegraMovil(aplicacion)
        "extras" -> PaginaAjustesAdicionalesMovil(aplicacion)
        "memory" -> PaginaAjustesAdicionalesMovil(aplicacion, soloMemoria = true)
        "remote" -> PaginaAccesoRemotoMovil(aplicacion)
        "firmware" -> PaginaFirmwareMovil(aplicacion)
    }
}

@Composable
private fun PaginaElegida(aplicacion: Aplicacion, destino: String = aplicacion.pagina) {
    when (destino) {
        "cpu" -> PaginaCpu(aplicacion)
        "dashboard" -> PaginaPanel(aplicacion)
        "cu" -> PaginaUnidades(aplicacion)
        "gpu" -> PaginaGpu(aplicacion)
        "extras" -> PaginaAjustesAdicionales(aplicacion)
        "memory" -> PaginaAjustesAdicionales(aplicacion, soloMemoria = true)
        "performance" -> PaginaRendimiento(aplicacion)
        "fans" -> PaginaVentiladores(aplicacion)
        "processes" -> PaginaProcesos(aplicacion)
        "black_box" -> PaginaCajaNegra(aplicacion)
        "remote" -> PaginaAccesoRemoto(aplicacion)
        "firmware" -> PaginaFirmware(aplicacion)
    }
}

@Composable
private fun CuadroAviso(aviso: Aviso, modifier: Modifier) {
    val paleta = ColoresActuales.current
    val borde = if (aviso.error) paleta.rojoBorde else paleta.acentoBorde
    Box(modifier.padding(24.dp).marco(paleta.panelElevado, borde, Medidas.radioPanel).padding(14.dp)) {
        Texto(t(aviso.texto), tamano = 13)
    }
}

/** F4 muestra u oculta la consola; sin ninguna operación no hay nada que enseñar. */
private fun atenderTecla(evento: KeyEvent, aplicacion: Aplicacion): Boolean {
    if (evento.key != Key.F4 || evento.type != KeyEventType.KeyDown) {
        return false
    }
    aplicacion.consolaVisible = !aplicacion.consolaVisible && aplicacion.trabajos.isNotEmpty()
    return true
}
