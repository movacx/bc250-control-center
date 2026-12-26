"""Tool rows shared by the graphical and terminal settings pages."""
from __future__ import annotations


VULKAN_TOOLS = {
    "llama": ("launch", "bench", "serve", "model"),
    "whisper": ("launch", "model"),
    "diffusion": ("launch",),
}
AI_TOOL_KEYS = ("q36", *VULKAN_TOOLS, "pytorch", "rocm_check")

AI_CATEGORY = "AI - Experimental integration"
AI_PROJECTS = {
    "q36": "https://github.com/Ninnix/q36",
    "llama": "https://github.com/ggml-org/llama.cpp",
    "whisper": "https://github.com/ggml-org/whisper.cpp",
    "diffusion": "https://github.com/leejet/stable-diffusion.cpp",
    "pytorch": "https://github.com/MastaG/linux-cachyos-bc250/blob/main/docs/ROCM.md",
    "rocm_check": "https://github.com/akandr/bc250-rocm",
    "hdr_dynamic": "https://github.com/MastaG/linux-cachyos-bc250/pull/25",
}
AI_GUIDES = {
    "q36": (
        "Install QuarkStar and choose a GGUF supported by QuarkStar. Check the upstream model list first.",
        "Choose Run with a model, paste the full path to the GGUF, and press Enter. Then type your message in the terminal.",
    ),
    "llama": (
        "Install llama.cpp first. Choose Download starter model (491 MB) to get Qwen, or use a compatible GGUF you already have.",
        "Choose Run with a model. Press Enter to use downloaded Qwen, or paste the full path to your own GGUF. Type your message when the chat prompt appears.",
        "Benchmark prints GPU throughput. Start local chat server opens a session at http://127.0.0.1:8080 on the BC-250. Use Ctrl+C to stop it.",
    ),
    "whisper": (
        "Install whisper.cpp, then choose Download starter model (78 MB). You can also use your own compatible Whisper .bin model.",
        "Choose Run with a model. Press Enter for the downloaded model or paste your model path. Enter the full path to a WAV file, then press Enter to detect its language or type a language code such as es.",
        "The terminal prints the folder where the TXT and SRT files were saved.",
    ),
    "diffusion": (
        "Install the engine and obtain a complete Stable Diffusion checkpoint with its text encoder and VAE. Check upstream for compatible models.",
        "Choose Run with a model, paste the full checkpoint path, and enter an image prompt. The terminal prints the path to the resulting PNG.",
    ),
    "pytorch": (
        "Install the isolated PyTorch package, then choose Check status to run its ROCm self-test. Follow the upstream guide to use its Python environment.",
    ),
    "rocm_check": (
        "Prepare a native gfx1013 ROCm build of PyTorch using the upstream instructions for your distribution.",
        "Use Prepare local environment with a folder containing trusted gfx1013 PyTorch wheels and all their dependencies. Control Center tests the result before keeping the environment.",
        "Run Check status to test the local environment or the system Python against a CPU reference.",
    ),
    "hdr_dynamic": (
        "This needs the BC-250 HDR10+ kernel patch, the matching experimental Gamescope build, a compatible DisplayPort-to-HDMI adapter and an HDR10+ TV.",
        "Run Check status to get the Steam launch option for a desktop session. For Game Mode, the outer Gamescope compositor must start with GAMESCOPE_HDR10PLUS_DYNAMIC=1.",
    ),
}
AI_HELP_ACTIONS = ("guide", "upstream")

TITLES = {
    "q36": ("QuarkStar · Vulkan", "Local AI engine for the BC-250. Requires a separate GGUF model."),
    "llama": ("llama.cpp · Vulkan", "Chat locally with GGUF models, benchmark the GPU, or start a local chat server."),
    "whisper": ("whisper.cpp · Vulkan", "Transcribe WAV audio locally. Saves text and SRT subtitles."),
    "diffusion": ("stable-diffusion.cpp · Vulkan", "Generate images locally from a complete Stable Diffusion checkpoint."),
    "pytorch": ("PyTorch · ROCm", "Isolated Python for gfx1013. The self-test checks ROCm and GPU access."),
    "rocm_check": ("PyTorch · ROCm (local environment)", "Check a locally prepared gfx1013 ROCm and PyTorch environment."),
    "hdr_dynamic": ("Dynamic HDR10+ · Gamescope", "Check the experimental kernel and compositor support for per-frame HDR10+ metadata."),
    "images": ("SteamOS image recovery", "Check both SteamOS images and schedule the alternate image for the next restart."),
    "governor": ("Batocera · Cyan GPU governor", "Prepare the Batocera GPU governor service under /userdata."),
    "cu": ("Batocera · Compute Unit manager", "Prepare the Batocera live CU manager and boot service."),
    "smu": ("Batocera · CPU tuning", "Prepare the upstream Batocera CPU tuning tools and service."),
    "cores": ("Batocera · Eight CPU cores", "Prepare the Batocera core unlock service. The change takes effect after restarting."),
}
LABELS = {
    "install": "Install", "remove": "Uninstall", "check": "Check status",
    "launch": "Run with a model", "bench": "Benchmark", "serve": "Start local chat server",
    "model": "Download starter model", "update": "Update / repair",
    "guide": "How to use", "upstream": "Open upstream project",
    "status": "Check status", "stage": "Schedule alternate SteamOS image",
    "prepare": "Prepare local environment",
    "reboot": "Restart into alternate SteamOS image",
}


def tool_rows(tools):
    for key, status, detail, actions in _tool_rows(tools):
        if key in AI_GUIDES:
            actions = (*actions, *AI_HELP_ACTIONS)
        yield key, status, detail, actions


def _tool_rows(tools):
    stack = tools.get("masta_bc250_stack") or {}
    quarkstar = tools.get("quarkstar") or {}
    native_q36 = quarkstar.get("supported") or quarkstar.get("managed")
    if native_q36:
        installed = quarkstar.get("installed")
        if installed:
            update = quarkstar.get("outdated") and quarkstar.get("supported")
            actions = ("launch", "check", "update", "remove") if update else ("launch", "check", "remove")
        elif quarkstar.get("managed"):
            actions = ("install", "remove") if quarkstar.get("supported") else ("remove",)
        else:
            actions = ("install",)
        status = ("Update available" if quarkstar.get("outdated") and quarkstar.get("supported") else "Installed") \
            if installed else "Incomplete" if quarkstar.get("managed") else "Not installed"
        yield "q36", status, "", actions
    if stack.get("supported"):
        for key in (("pytorch",) if native_q36 else ("q36", "pytorch")):
            installed = (stack.get("extras_installed") or {}).get(key, False)
            yield key, "Installed" if installed else "Not installed", "", (
                (("launch", "check", "remove") if key == "q36" else ("check", "remove"))
                if installed else ("install",)
            )
    elif tools.get("rocm_external_check"):
        prepared = tools.get("rocm_external_prepared")
        yield "rocm_check", "Installed" if prepared else "Optional", "", ("check",) if prepared else ("check", "prepare")
    hdr = tools.get("hdr10_dynamic")
    if isinstance(hdr, dict):
        yield "hdr_dynamic", "Experimental" if hdr.get("kernel") else "Unavailable", "", ("check",)
    runtimes = tools.get("ai_runtimes") or {}
    for key, actions in VULKAN_TOOLS.items():
        runtime = runtimes.get(key) or {}
        if runtime.get("installed"):
            if "model" in actions and not runtime.get("starter_ready"):
                actions = ("model", *(action for action in actions if action != "model"))
            update = runtime.get("outdated") and runtime.get("supported")
            available = (*actions, "check", "update", "remove") if update else (*actions, "check", "remove")
            yield key, "Update available" if update else "Installed", "", available
        elif runtime.get("managed"):
            yield key, "Incomplete", "", ("install", "remove") if runtime.get("supported") else ("remove",)
        elif runtime.get("supported"):
            yield key, "Not installed", "", ("install",)
    images = tools.get("steamos_images") or {}
    if images.get("available"):
        active = " ".join(filter(None, (images.get("active"), images.get("active_build"))))
        alternate = " ".join(filter(None, (images.get("alternate"), images.get("alternate_build"))))
        detail = f"{active or '—'} → {alternate or '—'}"
        yield "images", "Available", detail, ("status", "stage", "reboot") if images.get("can_stage") else ("status",)
    batocera = tools.get("batocera_tools") or {}
    if batocera.get("available"):
        for key, status in batocera["tools"].items():
            if status.get("interrupted"):
                yield key, "Incomplete", "", ("remove",)
            elif status.get("managed"):
                yield key, "Installed", "", ("remove",)
            elif status.get("installed"):
                yield key, "Managed externally", "", ()
            else:
                yield key, "Not installed", "", ("install",)


def run_tool(service, key, action):
    if key == "rocm_check" and action in {"check", "prepare"}:
        return service.gestionar_computo_bc250("pytorch", action)
    if key == "hdr_dynamic" and action == "check":
        return service.verificar_hdr10_dynamic()
    if key in AI_TOOL_KEYS:
        return service.gestionar_computo_bc250(key, "install" if action == "update" else action)
    if key == "images":
        return service.gestionar_imagen_steamos(action)
    return service.gestionar_batocera_bc250(key, action)
