"""Memory controls shared by the three interfaces. The root helper validates again."""

import re

PARAMETERS = {
    "zswap.shrinker_enabled": (("Y", "N"), "N keeps cold pages in compressed RAM."),
    "zswap.compressor": (("lz4", "zstd", "lzo-rle"), "Compression algorithm for new pages."),
    "zswap.max_pool_percent": ((10, 50), "Maximum share of RAM used by zswap."),
    "zswap.accept_threshold_percent": ((50, 100), "Pool usage at which zswap accepts pages again."),
    "vm.swappiness": ((10, 200), "Higher values favor swap over dropping file cache."),
    "vm.page-cluster": ((0, 3), "Swap read-ahead pages as a power of two."),
    "vm.watermark_boost_factor": ((0, 15000), "Extra reclaim when memory is fragmented."),
    "vm.watermark_scale_factor": ((1, 3000), "Distance between memory reclaim thresholds."),
}


def validate_parameter(key: str, value: str) -> None:
    if key == "restore" and value == "":
        return
    if type(key) is not str or key not in PARAMETERS or type(value) is not str:
        raise ValueError("Invalid memory parameter")
    limits = PARAMETERS[key][0]
    if isinstance(limits[0], str):
        if value in limits:
            return
    elif re.fullmatch(r"0|[1-9][0-9]{0,4}", value) and limits[0] <= int(value) <= limits[1]:
        return
    raise ValueError("Invalid memory parameter value")
