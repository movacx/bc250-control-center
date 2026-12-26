package org.bc250.controlcenter.componentes

import androidx.compose.animation.animateColorAsState
import androidx.compose.animation.core.animateDpAsState
import androidx.compose.animation.core.tween
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.interaction.collectIsHoveredAsState
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.offset
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import org.bc250.controlcenter.tema.ColoresActuales

/** El interruptor del escritorio: 44 por 26, con la bola que se desliza. */
@Composable
fun Interruptor(encendido: Boolean, alCambiar: (Boolean) -> Unit, modifier: Modifier = Modifier, activo: Boolean = true) {
    val paleta = ColoresActuales.current
    val interaccion = remember { MutableInteractionSource() }
    val encima by interaccion.collectIsHoveredAsState()
    val forma = RoundedCornerShape(12.dp)
    val fondo by animateColorAsState(
        when {
            !activo -> paleta.fondoInactivo
            encendido -> if (encima) paleta.acentoEncima else paleta.acento
            encima -> paleta.controlEncima
            else -> paleta.color("control_pressed")
        },
        tween(120),
    )
    val borde by animateColorAsState(
        when {
            !activo -> paleta.bordeSuave
            encendido -> paleta.acento
            encima -> paleta.acentoBorde
            else -> paleta.bordeFuerte
        },
        tween(120),
    )
    val bola by animateColorAsState(if (encendido) paleta.sobreAcento else if (encima && activo) paleta.texto else paleta.apagado, tween(120))
    val lugar by animateDpAsState(if (encendido) 20.dp else 3.dp, tween(140))
    Box(
        modifier = modifier.size(44.dp, 26.dp).pulsable(activo, interaccion) { alCambiar(!encendido) },
        contentAlignment = Alignment.Center,
    ) {
        Box(Modifier.size(40.dp, 22.dp).background(fondo, forma).border(1.dp, borde, forma), Alignment.CenterStart) {
            Box(Modifier.offset(x = lugar).size(16.dp).background(bola, CircleShape))
        }
    }
}
