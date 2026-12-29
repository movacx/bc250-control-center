package org.bc250.controlcenter.datos

@OptIn(kotlin.js.ExperimentalWasmJsInterop::class)
private fun alCambiarVisibilidad(avisar: (Boolean) -> Unit): Unit =
    js("{ var sync = () => avisar(!document.hidden); document.addEventListener('visibilitychange', sync); window.addEventListener('focus', sync); window.addEventListener('pageshow', sync); sync(); }")

@OptIn(kotlin.js.ExperimentalWasmJsInterop::class)
private fun quitarInicio(): Unit = js("{ var inicio = document.getElementById('inicio'); if (inicio) inicio.remove(); }")

actual fun vigilarPrimerPlano() {
    quitarInicio()
    alCambiarVisibilidad { seVe -> PrimerPlano.visible.value = seVe }
}
