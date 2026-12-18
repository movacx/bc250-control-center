# Experimental 512 MiB dynamic UMA patch

[Issue #42](https://github.com/movacx/bc250-control-center/issues/42) reports
Gamescope failures on Bazzite with the 512 MiB UMA setting. That setting
reserves a small static framebuffer. The GPU can also use shared memory
through GTT, but the display still needs contiguous scanout buffers in the
static allocation.

The original patch is stored under `platform/kernel-patches/dynamic-uma/`.
It comes from [upstream revision d087f06](https://github.com/alexcid123/bc250-512mb-dynamic-vram-patch/tree/d087f068baf80fddea9e7a7041b41f1556966b0a).
The patch is GPL-2.0-only. The upstream scripts and documentation are MIT.

The patch redirects some userspace allocations to GTT, keeps local scanout
buffers in VRAM, and reserves display headroom. The GEM redirect covers UMA
sizes up to 1 GiB. The headroom change can apply to larger UMA configurations
too. The DCN 2.0.1 display GPUVM change remains active even if the optional
dynamic UMA behavior is disabled with the module parameter. A stock module
or deployment is the rollback for the complete patch.

## Source verification

The patch applies cleanly against Linux stable `v7.3.6` and
OpenGamingCollective `v7.3.6-ogc4`. To check a local checkout of either exact
revision without changing it:

```bash
bash tools/dev/check-dynamic-uma-patch.sh /path/to/linux
```

## Qualification before offering installation

- **Bazzite:** compile against the exact deployment source, configuration
  and symbol versions. Confirm the resolved module and initramfs belong to
  that deployment. Test Game Mode and Desktop Mode at 512 MiB under
  sustained load, a fixed UMA profile, an OS update, and recovery to stock.
- **SteamOS 3.9.8:** verify the exact Valve source and headers first. The
  reported Neptune `nofrl` kernel is outside the checked kernel baselines.
  Confirm compatibility with the existing graphics provider and test both
  boot slots on actual hardware before offering this patch on SteamOS.

The current Control Center includes the source patch and verification tool.
No installation path invokes the upstream DKMS or package scripts.
