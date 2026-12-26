package org.bc250.controlcenter.paginas

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.gestures.detectDragGestures
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.PathEffect
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.StrokeJoin
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.layout.onSizeChanged
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.IntOffset
import androidx.compose.ui.unit.IntSize
import androidx.compose.ui.unit.dp
import kotlinx.serialization.json.*
import org.bc250.controlcenter.componentes.*
import org.bc250.controlcenter.datos.*
import org.bc250.controlcenter.tema.ColoresActuales
import kotlin.math.ceil
import kotlin.math.floor
import kotlin.math.roundToInt

internal fun puntosDe(datos: JsonArray): List<Pair<Int, Int>> {
    return datos.mapNotNull { elemento ->
        val punto = elemento as? JsonArray
        val temperatura = (punto?.getOrNull(0) as? JsonPrimitive)?.content?.toIntOrNull()
        val velocidad = (punto?.getOrNull(1) as? JsonPrimitive)?.content?.toIntOrNull()
        if (temperatura == null || velocidad == null) null else temperatura to velocidad
    }
}

internal fun datosDe(puntos: List<Pair<Int, Int>>): JsonArray {
    return JsonArray(puntos.sortedBy { it.first }.map { (temperatura, velocidad) ->
        JsonArray(listOf(JsonPrimitive(temperatura), JsonPrimitive(velocidad)))
    })
}

private fun calcularRangoTemperatura(puntos: List<Pair<Int, Int>>, temperaturaActual: Double?): Pair<Float, Float> {
    val valores = puntos.map { it.first.toFloat() }.toMutableList()
    if (temperaturaActual != null) valores.add(temperaturaActual.toFloat())
    val minBase = ( listOf(30f) + valores.map { it - 5f } ).minOrNull() ?: 30f
    val maxBase = ( listOf(95f) + valores.map { it + 5f } ).maxOrNull() ?: 95f
    val bajo = (floor(minBase / 5f) * 5f).coerceAtLeast(0f)
    val alto = (ceil(maxBase / 5f) * 5f).coerceAtMost(120f)
    return bajo to alto.coerceAtLeast(bajo + 10f)
}

private fun evaluarCurva(puntos: List<Pair<Int, Int>>, temp: Double): Int {
    if (puntos.isEmpty()) return 0
    if (temp <= puntos.first().first) return puntos.first().second
    if (temp >= puntos.last().first) return puntos.last().second
    for (i in 1 until puntos.size) {
        val (t0, p0) = puntos[i - 1]
        val (t1, p1) = puntos[i]
        if (temp <= t1) {
            val span = (t1 - t0).coerceAtLeast(1)
            val frac = (temp - t0) / span
            return (p0 + frac * (p1 - p0)).roundToInt().coerceIn(0, 100)
        }
    }
    return puntos.last().second
}

@Composable
internal fun PuntosVentilador(
    datos: JsonArray,
    disponible: Boolean,
    temperatura: Double?,
    salida: Double?,
    alCambiar: (JsonArray) -> Unit,
    pwmNumero: Int = 0,
    sensorNombre: String = "",
) {
    val puntos = puntosDe(datos).ifEmpty { listOf(40 to 30, 60 to 50, 72 to 75, 82 to 100) }
    val actuales by rememberUpdatedState(puntos)
    val cambiar by rememberUpdatedState(alCambiar)
    val paleta = ColoresActuales.current
    val densidad = LocalDensity.current

    var rangoArrastre by remember { mutableStateOf<Pair<Float, Float>?>(null) }
    val rango = rangoArrastre ?: calcularRangoTemperatura(puntos, temperatura)
    val tempMin = rango.first
    val tempMax = rango.second
    val spanTemp = (tempMax - tempMin).coerceAtLeast(10f)

    // Live callout pill above chart (matching Desktop's "PWM 2: VRM 62.0 °C -> 57%")
    if (temperatura != null) {
        val tempTexto = ((temperatura * 10.0).roundToInt() / 10.0).toString()
        val objetivo = salida?.roundToInt() ?: evaluarCurva(puntos, temperatura)
        val prefijoPwm = if (pwmNumero > 0) "PWM $pwmNumero: " else ""
        val prefijoSensor = if (sensorNombre.isNotEmpty()) "$sensorNombre " else ""
        val etiquetaVivo = "$prefijoPwm$prefijoSensor$tempTexto °C → $objetivo%"
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.Center) {
            Box(
                Modifier
                    .background(paleta.color("orange_soft"), RoundedCornerShape(6.dp))
                    .border(1.dp, paleta.naranja, RoundedCornerShape(6.dp))
                    .padding(horizontal = 10.dp, vertical = 3.dp),
            ) {
                Texto(etiquetaVivo, 11, peso = 650, color = paleta.texto)
            }
        }
    }

    // Plot area with Y-axis labels on the left and X-axis labels at the bottom
    var tamanoLienzo by remember { mutableStateOf(IntSize.Zero) }
    Column(Modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(4.dp)) {
        Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
            // Y-axis ticks (100% .. 0%)
            Column(
                Modifier.width(36.dp).height(210.dp),
                verticalArrangement = Arrangement.SpaceBetween,
                horizontalAlignment = Alignment.End,
            ) {
                for (duty in listOf(100, 80, 60, 40, 20, 0)) {
                    Texto("$duty%", 10, color = paleta.sutil, alineado = TextAlign.End)
                }
            }
            Spacer(Modifier.width(8.dp))
            Box(
                Modifier
                    .weight(1f)
                    .height(210.dp)
                    .onSizeChanged { tamanoLienzo = it },
            ) {
                Canvas(
                    Modifier
                        .fillMaxSize()
                        .pointerInput(disponible) {
                            var elegido = -1
                            detectDragGestures(
                                onDragStart = { posicion ->
                                    val r = calcularRangoTemperatura(actuales, temperatura)
                                    val bMin = r.first
                                    val bSpan = (r.second - r.first).coerceAtLeast(10f)
                                    val mejor = actuales.indices.minByOrNull { indice ->
                                        val punto = actuales[indice]
                                        val x = ((punto.first - bMin) / bSpan).coerceIn(0f, 1f) * size.width
                                        val y = (1f - punto.second / 100f) * size.height
                                        (x - posicion.x) * (x - posicion.x) + (y - posicion.y) * (y - posicion.y)
                                    } ?: -1
                                    if (mejor >= 0) {
                                        elegido = mejor
                                        rangoArrastre = r
                                    }
                                },
                                onDragEnd = {
                                    elegido = -1
                                    rangoArrastre = null
                                },
                                onDragCancel = {
                                    elegido = -1
                                    rangoArrastre = null
                                },
                            ) { cambio, _ ->
                                val activoRango = rangoArrastre ?: (tempMin to tempMax)
                                val bMin = activoRango.first
                                val bSpan = (activoRango.second - activoRango.first).coerceAtLeast(10f)
                                if (disponible && elegido in actuales.indices && size.width > 0 && size.height > 0) {
                                    cambio.consume()
                                    val nuevos = actuales.toMutableList()
                                    val minimo = if (elegido == 0) 0 else actuales[elegido - 1].first + 1
                                    val maximo = if (elegido == actuales.lastIndex) 120 else actuales[elegido + 1].first - 1
                                    if (minimo <= maximo) {
                                        val grados = (bMin + (cambio.position.x / size.width).coerceIn(0f, 1f) * bSpan)
                                            .roundToInt()
                                            .coerceIn(minimo, maximo)
                                        val porcentaje = ((1f - (cambio.position.y / size.height).coerceIn(0f, 1f)) * 100f)
                                            .roundToInt()
                                            .coerceIn(0, 100)
                                        nuevos[elegido] = grados to porcentaje
                                        cambiar(datosDe(nuevos))
                                    }
                                }
                            }
                        },
                ) {
                    val ancho = size.width
                    val alto = size.height
                    fun xDe(grados: Float): Float = ((grados.coerceIn(tempMin, tempMax) - tempMin) / spanTemp) * ancho
                    fun yDe(porcentaje: Float): Float = (1f - (porcentaje.coerceIn(0f, 100f) / 100f)) * alto

                    // Horizontal grid every 10% (major every 20%)
                    for (duty in 0..100 step 10) {
                        val y = yDe(duty.toFloat())
                        val colorLinea = if (duty % 20 == 0) paleta.borde else paleta.bordeSuave.copy(alpha = 0.55f)
                        drawLine(colorLinea, Offset(0f, y), Offset(ancho, y), 1f)
                    }

                    // Vertical grid every 5 °C (major every 10 °C)
                    var marca = (ceil(tempMin / 5f) * 5f).toInt()
                    while (marca <= tempMax.toInt()) {
                        val x = xDe(marca.toFloat())
                        val colorLinea = if (marca % 10 == 0) paleta.borde else paleta.bordeSuave.copy(alpha = 0.55f)
                        drawLine(colorLinea, Offset(x, 0f), Offset(x, alto), 1f)
                        marca += 5
                    }

                    // Response curve: flat before first point, straight segments, flat after last point + shaded fill
                    val colorCurva = if (disponible) paleta.acento else paleta.sutil
                    val primero = puntos.first()
                    val ultimo = puntos.last()
                    val trazo = Path().apply {
                        moveTo(0f, yDe(primero.second.toFloat()))
                        for ((t, p) in puntos) {
                            lineTo(xDe(t.toFloat()), yDe(p.toFloat()))
                        }
                        lineTo(ancho, yDe(ultimo.second.toFloat()))
                    }
                    val relleno = Path().apply {
                        addPath(trazo)
                        lineTo(ancho, alto)
                        lineTo(0f, alto)
                        close()
                    }
                    drawPath(relleno, colorCurva.copy(alpha = if (disponible) 0.13f else 0.07f))
                    drawPath(
                        trazo,
                        colorCurva,
                        style = Stroke(width = 2.2.dp.toPx(), cap = StrokeCap.Round, join = StrokeJoin.Round),
                    )

                    // Live dashed vertical line + orange dot on curve
                    if (temperatura != null) {
                        val xVivo = xDe(temperatura.toFloat())
                        drawLine(
                            paleta.naranja,
                            Offset(xVivo, 0f),
                            Offset(xVivo, alto),
                            strokeWidth = 1.2.dp.toPx(),
                            pathEffect = PathEffect.dashPathEffect(floatArrayOf(5.dp.toPx(), 4.dp.toPx())),
                        )
                        val yVivo = yDe((salida ?: evaluarCurva(puntos, temperatura).toDouble()).toFloat())
                        drawCircle(paleta.panel, 5.dp.toPx(), Offset(xVivo, yVivo))
                        drawCircle(paleta.naranja, 3.8.dp.toPx(), Offset(xVivo, yVivo))
                    }
                }

                // Numbered circular handles (1, 2, 3, 4...) overlaid cleanly at each point position
                if (tamanoLienzo.width > 0 && tamanoLienzo.height > 0) {
                    val radioPx = with(densidad) { 9.dp.roundToPx() }
                    val colorAnillo = if (disponible) paleta.acento else paleta.sutil
                    for ((indice, punto) in puntos.withIndex()) {
                        val cx = (((punto.first.toFloat().coerceIn(tempMin, tempMax) - tempMin) / spanTemp) * tamanoLienzo.width).roundToInt()
                        val cy = ((1f - punto.second.coerceIn(0, 100) / 100f) * tamanoLienzo.height).roundToInt()
                        Box(
                            Modifier
                                .offset { IntOffset(cx - radioPx, cy - radioPx) }
                                .size(18.dp)
                                .background(paleta.panel, CircleShape)
                                .border(2.dp, colorAnillo, CircleShape),
                            contentAlignment = Alignment.Center,
                        ) {
                            Texto("${indice + 1}", 9, peso = 800, color = colorAnillo, alineado = TextAlign.Center)
                        }
                    }
                }
            }
        }

        // X-axis temperature ticks aligned with plot area
        Row(Modifier.fillMaxWidth().padding(start = 44.dp), horizontalArrangement = Arrangement.SpaceBetween) {
            val pasoEtiqueta = if (spanTemp > 50f) 10 else 5
            val inicioTick = (ceil(tempMin / pasoEtiqueta) * pasoEtiqueta).toInt()
            val finTick = (floor(tempMax / pasoEtiqueta) * pasoEtiqueta).toInt()
            for (grados in inicioTick..finTick step pasoEtiqueta) {
                Texto("$grados °C", 10, color = paleta.sutil)
            }
        }
    }

    Spacer(Modifier.height(4.dp))

    // Table headers matching Desktop: TEMPERATURE °C | PWM %
    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp), verticalAlignment = Alignment.CenterVertically) {
        Texto(t("Temperature °C").uppercase(), 10, Modifier.weight(1f), peso = 750, color = paleta.apagado)
        Texto("PWM %", 10, Modifier.weight(1f), peso = 750, color = paleta.apagado)
        Spacer(Modifier.width(74.dp))
    }

    for ((indice, punto) in puntos.withIndex()) {
        Row(
            Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.spacedBy(8.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            CampoNumero(
                punto.first,
                { valor ->
                    val nuevos = puntos.toMutableList()
                    nuevos[indice] = valor to punto.second
                    alCambiar(datosDe(nuevos))
                },
                if (indice == 0) 0 else puntos[indice - 1].first + 1,
                if (indice == puntos.lastIndex) 120 else puntos[indice + 1].first - 1,
                Modifier.weight(1f).height(34.dp),
                sufijo = "°C",
                activo = disponible,
            )
            CampoNumero(
                punto.second,
                { valor ->
                    val nuevos = puntos.toMutableList()
                    nuevos[indice] = punto.first to valor
                    alCambiar(datosDe(nuevos))
                },
                0,
                100,
                Modifier.weight(1f).height(34.dp),
                sufijo = "%",
                activo = disponible,
            )
            Box(Modifier.width(74.dp)) {
                AccionSupervision(t("Remove"), disponible && puntos.size > 2) {
                    alCambiar(datosDe(puntos.filterIndexed { i, _ -> i != indice }))
                }
            }
        }
    }
    AccionSupervision(t("Add point"), disponible && puntos.size < 8) {
        val hueco = (30..115).firstOrNull { candidato -> puntos.none { it.first == candidato } }
            ?: (0..120).firstOrNull { candidato -> puntos.none { it.first == candidato } }
        if (hueco != null) alCambiar(datosDe(puntos + (hueco to 50)))
    }
}

@Composable
internal fun VelocidadVentilador(valor: Int, disponible: Boolean, alCambiar: (Int) -> Unit) {
    val actual by rememberUpdatedState(valor)
    val cambiar by rememberUpdatedState(alCambiar)
    val paleta = ColoresActuales.current
    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(12.dp),
        verticalAlignment = Alignment.CenterVertically) {
        Texto(t("Speed"), 12, Modifier.width(92.dp), color = paleta.apagado)
        Canvas(Modifier.weight(1f).height(27.dp).pointerInput(disponible) {
            detectDragGestures(onDragStart = { posicion ->
                if (disponible) cambiar((posicion.x / size.width * 100).roundToInt().coerceIn(0, 100))
            }) { cambio, _ ->
                if (disponible) {
                    cambio.consume()
                    cambiar((cambio.position.x / size.width * 100).roundToInt().coerceIn(0, 100))
                }
            }
        }.pointerInput(disponible) {
            detectTapGestures { posicion ->
                if (disponible) cambiar((posicion.x / size.width * 100).roundToInt().coerceIn(0, 100))
            }
        }) {
            val centro = size.height / 2
            val final = size.width * actual / 100f
            drawLine(paleta.pista, Offset(0f, centro), Offset(size.width, centro), 3.dp.toPx())
            drawLine(paleta.acento, Offset(0f, centro), Offset(final, centro), 3.dp.toPx())
            drawCircle(if (disponible) paleta.acento else paleta.textoInactivo, 6.dp.toPx(), Offset(final, centro))
        }
        CampoNumero(valor, alCambiar, 0, 100, Modifier.width(96.dp).height(30.dp), sufijo = "%", activo = disponible)
    }
}
