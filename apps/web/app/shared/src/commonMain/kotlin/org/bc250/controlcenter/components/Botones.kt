package org.bc250.controlcenter.componentes

import androidx.compose.animation.animateColorAsState
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Image
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.hoverable
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.interaction.collectIsFocusedAsState
import androidx.compose.foundation.interaction.collectIsHoveredAsState
import androidx.compose.foundation.interaction.collectIsPressedAsState
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.drawWithContent
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.ColorFilter
import androidx.compose.ui.graphics.FilterQuality
import androidx.compose.ui.input.InputMode
import androidx.compose.ui.input.pointer.PointerIcon
import androidx.compose.ui.input.pointer.pointerHoverIcon
import androidx.compose.ui.platform.LocalInputModeManager
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import org.bc250.controlcenter.movil.LocalTelefono
import org.bc250.controlcenter.recursos.Res
import org.bc250.controlcenter.recursos.logo
import org.bc250.controlcenter.tema.ColoresActuales
import org.bc250.controlcenter.tema.Medidas
import org.jetbrains.compose.resources.DrawableResource
import org.jetbrains.compose.resources.imageResource
import org.jetbrains.compose.resources.painterResource

/** Las clases de botón que existen en el escritorio. */
enum class ClaseBoton { PRINCIPAL, NORMAL, PELIGRO, EXITO, COMPACTO, ACENTO, CONTORNO, PELIGRO_SUAVE }

private class ColoresBoton(val fondo: Color, val borde: Color, val texto: Color)

@Composable
private fun coloresDe(clase: ClaseBoton, activo: Boolean, encima: Boolean): ColoresBoton {
    val paleta = ColoresActuales.current
    if (!activo && clase == ClaseBoton.CONTORNO) {
        return ColoresBoton(Color.Transparent, paleta.bordeSuave, paleta.textoInactivo)
    }
    if (!activo) {
        return ColoresBoton(paleta.fondoInactivo, paleta.fondoInactivo, paleta.textoInactivo)
    }
    return when (clase) {
        ClaseBoton.PRINCIPAL -> {
            val fondo = if (encima) paleta.acentoEncima else paleta.acento
            ColoresBoton(fondo, fondo, paleta.sobreAcento)
        }
        ClaseBoton.PELIGRO -> ColoresBoton(paleta.peligroSolido, paleta.peligroSolido, Color.White)
        ClaseBoton.EXITO -> ColoresBoton(paleta.exitoSolido, paleta.exitoSolido, Color.White)
        ClaseBoton.NORMAL -> {
            val fondo = if (encima) paleta.controlEncima else paleta.panelAlterno
            val borde = if (encima) paleta.bordeFuerte else paleta.borde
            ColoresBoton(fondo, borde, paleta.texto)
        }
        ClaseBoton.CONTORNO -> {
            val fondo = if (encima) paleta.controlEncima else Color.Transparent
            val borde = if (encima) paleta.bordeFuerte else paleta.borde
            ColoresBoton(fondo, borde, paleta.texto)
        }
        ClaseBoton.PELIGRO_SUAVE -> ColoresBoton(paleta.color("red_soft"), paleta.rojoBorde, paleta.rojo)
        ClaseBoton.ACENTO -> {
            val fondo = if (encima) paleta.controlEncima else paleta.panelAlterno
            ColoresBoton(fondo, paleta.acentoBorde, paleta.acento)
        }
        ClaseBoton.COMPACTO -> {
            val fondo = if (encima) paleta.controlEncima else paleta.panelElevado
            ColoresBoton(fondo, paleta.borde, paleta.apagado)
        }
    }
}

/** Hace de cualquier zona un botón: clic, teclado y la mano del cursor. */
@Composable
fun Modifier.pulsable(activo: Boolean = true, fuente: MutableInteractionSource? = null, alPulsar: () -> Unit): Modifier {
    val interaccion = fuente ?: remember { MutableInteractionSource() }
    val cursor = if (activo) PointerIcon.Hand else PointerIcon.Default
    val conFoco by interaccion.collectIsFocusedAsState()
    val conTeclado = LocalInputModeManager.current.inputMode == InputMode.Keyboard
    val pulsado by interaccion.collectIsPressedAsState()
    val enTelefono = LocalTelefono.current
    val sombra = ColoresActuales.current.texto
    val anillo = if (conFoco && conTeclado) ColoresActuales.current.color("focus") else Color.Transparent
    return this
        .border(2.dp, anillo, RoundedCornerShape(4.dp))
        .drawWithContent {
            drawContent()
            if (pulsado) {
                drawRoundRect(
                    sombra,
                    alpha = if (enTelefono) 0.09f else 0.06f,
                    cornerRadius = CornerRadius(if (enTelefono) 8.dp.toPx() else 4.dp.toPx()),
                )
            }
        }
        .hoverable(interaccion, enabled = activo)
        .pointerHoverIcon(cursor)
        .clickable(
            interactionSource = interaccion,
            indication = null,
            enabled = activo,
            role = Role.Button,
            onClick = alPulsar,
        )
}

@Composable
fun Boton(
    texto: String,
    alPulsar: () -> Unit,
    modifier: Modifier = Modifier,
    clase: ClaseBoton = ClaseBoton.NORMAL,
    activo: Boolean = true,
    alto: Dp = 38.dp,
    tamano: Int = 13,
    peso: Int = 720,
    icono: DrawableResource? = null,
    iconoDetras: Boolean = false,
    radio: Dp? = null,
) {
    val interaccion = remember { MutableInteractionSource() }
    val encima by interaccion.collectIsHoveredAsState()
    val colores = coloresDe(clase, activo, encima)
    val fondoAnimado by animateColorAsState(colores.fondo, tween(100))
    val bordeAnimado by animateColorAsState(colores.borde, tween(100))
    val textoAnimado by animateColorAsState(colores.texto, tween(100))
    val esquina = radio ?: if (clase == ClaseBoton.PRINCIPAL) Medidas.radioPanel else Medidas.radioBoton
    Row(
        modifier = modifier
            .height(alto)
            .marco(fondoAnimado, bordeAnimado, esquina)
            .pulsable(activo, interaccion, alPulsar)
            .padding(horizontal = if (clase == ClaseBoton.CONTORNO) 17.dp else 14.dp),
        horizontalArrangement = Arrangement.spacedBy(4.dp, Alignment.CenterHorizontally),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        if (icono != null && !iconoDetras) {
            Icono(icono, tamano = 14.dp)
        }
        Texto(texto, tamano = tamano, peso = peso, color = textoAnimado, alineado = TextAlign.Center)
        if (icono != null && iconoDetras) {
            Icono(icono, tamano = 11.dp, color = textoAnimado)
        }
    }
}

/** Un botón cuadrado con solo un icono. */
@Composable
fun BotonIcono(
    icono: DrawableResource,
    alPulsar: () -> Unit,
    modifier: Modifier = Modifier,
    lado: Dp = 24.dp,
    tamano: Dp = 16.dp,
    conMarco: Boolean = true,
    color: Color? = null,
) {
    val paleta = ColoresActuales.current
    val interaccion = remember { MutableInteractionSource() }
    val encima by interaccion.collectIsHoveredAsState()
    var caja = modifier.size(lado)
    if (conMarco) {
        val fondo by animateColorAsState(if (encima) paleta.controlEncima else paleta.control, tween(100))
        val borde by animateColorAsState(if (encima) paleta.acentoBorde else paleta.bordeSuave, tween(100))
        caja = caja.marco(fondo, borde, Medidas.radioChico)
    }
    Box(caja.pulsable(true, interaccion, alPulsar), contentAlignment = Alignment.Center) {
        Icono(icono, tamano, color)
    }
}

@Composable
fun Icono(icono: DrawableResource, tamano: Dp, color: Color? = null, modifier: Modifier = Modifier) {
    val filtro = if (color == null) null else ColorFilter.tint(color)
    Image(
        painter = painterResource(icono),
        contentDescription = null,
        modifier = modifier.size(tamano),
        colorFilter = filtro,
    )
}

/** El logotipo de la aplicación. */
@Composable
fun Logotipo(lado: Dp) {
    Image(
        bitmap = imageResource(Res.drawable.logo),
        contentDescription = null,
        modifier = Modifier.size(lado),
        filterQuality = FilterQuality.High,
    )
}
