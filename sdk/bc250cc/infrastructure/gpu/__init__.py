"""GPU infrastructure adapters."""

import importlib as _importlib

_GPU_SUBMODULES = {
    'bc250_fsr4': 'bc250cc.infrastructure.gpu.stack.bc250_fsr4',
    'bc250_opticlient': 'bc250cc.infrastructure.gpu.stack.bc250_opticlient',
    'cyan_governor_runtime': 'bc250cc.infrastructure.gpu.governors.cyan_governor_runtime',
    'cyan_gpu_engine': 'bc250cc.infrastructure.gpu.governors.cyan_gpu_engine',
    'directmesh': 'bc250cc.infrastructure.gpu.stack.directmesh',
    'fedora_gfx1013': 'bc250cc.infrastructure.gpu.stack.fedora_gfx1013',
    'gfx1013_compute_policy': 'bc250cc.infrastructure.gpu.stack.gfx1013_compute_policy',
    'gfx1013_source': 'bc250cc.infrastructure.gpu.stack.gfx1013_source',
    'governor_config_request': 'bc250cc.infrastructure.gpu.governors.governor_config_request',
    'governor_conflicts': 'bc250cc.infrastructure.gpu.governors.governor_conflicts',
    'governor_health_policy': 'bc250cc.infrastructure.gpu.governors.governor_health_policy',
    'governor_install_shell': 'bc250cc.infrastructure.gpu.governors.governor_install_shell',
    'governor_toml': 'bc250cc.infrastructure.gpu.governors.governor_toml',
    'helixsr': 'bc250cc.infrastructure.gpu.stack.helixsr',
    'mesa_desktop': 'bc250cc.infrastructure.gpu.stack.mesa_desktop',
    'opticlient_undo': 'bc250cc.infrastructure.gpu.stack.opticlient_undo',
    'radv_async_compute': 'bc250cc.infrastructure.gpu.stack.radv_async_compute',
    'upscaler_releases': 'bc250cc.infrastructure.gpu.stack.upscaler_releases',
    'vaapi_video': 'bc250cc.infrastructure.gpu.stack.vaapi_video',
}
def __getattr__(name: str):
    if name in _GPU_SUBMODULES:
        return _importlib.import_module(_GPU_SUBMODULES[name])
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
