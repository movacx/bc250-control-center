// Deja instalar la web en el teléfono. Sin conexión solo explica qué pasa: nunca guarda datos del equipo.
if ("serviceWorker" in navigator && window.isSecureContext) {
    navigator.serviceWorker.register("/sw.js").catch(() => {
        // Self-signed LAN certificates can reject SW registration after click-through; never block boot.
    });
}

(function () {
    function maybeReloadStaleBundle(detail) {
        const text = String(detail || "");
        if (!/HTTP status code is not ok|404|WebAssembly/i.test(text)) return false;
        try {
            const key = "bc250_wasm_reload_ts";
            const prev = Number(window.sessionStorage.getItem(key) || "0");
            if (Date.now() - prev > 15000) {
                window.sessionStorage.setItem(key, String(Date.now()));
                const url = new URL(window.location.href);
                url.searchParams.set("_r", String(Date.now()));
                window.location.replace(url.toString());
                return true;
            }
        } catch (_err) {
            // sessionStorage disabled; fall through to manual reload button.
        }
        return false;
    }

    function showBootError(title, detail) {
        if (maybeReloadStaleBundle(detail)) return;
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
        const retry = document.createElement("button");
        retry.type = "button";
        retry.textContent = "Reload / Recargar";
        retry.style.cssText =
            "margin-top:10px;padding:7px 16px;border-radius:6px;border:1px solid #555;background:#242424;color:#f2f2f2;cursor:pointer;font-weight:600";
        retry.onclick = () => {
            const url = new URL(window.location.href);
            url.searchParams.set("_r", String(Date.now()));
            window.location.replace(url.toString());
        };
        box.appendChild(retry);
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
