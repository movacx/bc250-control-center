// Deja instalar la web en el teléfono. Sin conexión solo explica qué pasa: nunca guarda datos del equipo.
if ("serviceWorker" in navigator && window.isSecureContext) {
    navigator.serviceWorker.register("/sw.js").catch(() => {
        // Self-signed LAN certificates can reject SW registration after click-through; never block boot.
    });
}

(function () {
    function showBootError(title, detail) {
        const root = document.getElementById("inicio");
        if (!root || root.querySelector(".bc250-boot-error")) return;
        const bar = root.querySelector("i");
        if (bar) bar.remove();
        const box = document.createElement("div");
        box.className = "bc250-boot-error";
        const heading = document.createElement("strong");
        heading.textContent = title;
        const body = document.createElement("span");
        body.textContent =
            "BC250 Control Center Web requires a browser with WebGL2 and WebAssembly GC " +
            "(modern Chrome, Edge, Firefox, or Safari on iOS 18.2+).";
        box.appendChild(heading);
        box.appendChild(body);
        if (detail) {
            const code = document.createElement("code");
            code.textContent = String(detail).slice(0, 240);
            box.appendChild(code);
        }
        root.appendChild(box);
    }

    try {
        const probe = document.createElement("canvas");
        const hasWebGL2 = Boolean(probe && probe.getContext && probe.getContext("webgl2"));
        const hasWasm = typeof WebAssembly === "object" && typeof WebAssembly.instantiate === "function";
        if (!hasWasm) {
            showBootError("WebAssembly is unavailable", "WebAssembly.instantiate is not supported.");
        } else if (!hasWebGL2) {
            showBootError("WebGL2 is unavailable", "canvas.getContext('webgl2') returned null.");
        }
    } catch (err) {
        showBootError("Browser graphics probe failed", err && err.message ? err.message : err);
    }

    window.addEventListener("error", (event) => {
        if (document.getElementById("inicio")) {
            showBootError("Web UI failed to start", event.message || "Script error");
        }
    });
    window.addEventListener("unhandledrejection", (event) => {
        if (document.getElementById("inicio")) {
            const reason = event.reason;
            showBootError(
                "Web UI failed to start",
                reason && reason.message ? reason.message : String(reason || "Unhandled promise rejection")
            );
        }
    });

    // Show progressive status if WebAssembly compilation takes more than a few seconds (e.g. first load on iOS Safari).
    const startedAt = Date.now();
    let statusEl = null;
    const statusTimer = window.setInterval(() => {
        const root = document.getElementById("inicio");
        if (!root || root.querySelector(".bc250-boot-error")) {
            window.clearInterval(statusTimer);
            return;
        }
        const elapsed = Math.floor((Date.now() - startedAt) / 1000);
        if (elapsed < 3) return;
        if (!statusEl) {
            statusEl = document.createElement("div");
            statusEl.className = "bc250-boot-status";
            root.appendChild(statusEl);
        }
        statusEl.textContent =
            elapsed < 8
                ? "Loading WebAssembly… (" + elapsed + "s)"
                : "Compiling WebAssembly — first load on mobile browsers can take a moment (" + elapsed + "s)";
    }, 1000);
})();
