# Experimental 512 MiB dynamic UMA patch

[Issue #42](https://github.com/movacx/bc250-control-center/issues/42) reports
Gamescope failures on Bazzite with the 512 MiB UMA setting. That setting
reserves a small static framebuffer. The GPU can also use shared memory
through GTT, but the display still needs contiguous scanout buffers in the
static allocation.

The original patch is stored under `platform/kernel-patches/dynamic-uma/`.
It comes from [upstream revision c742d26](https://github.com/alexcid123/bc250-512mb-dynamic-vram-patch/tree/c742d260f0f916ed3be31879f93371f78a52c13a).
The patch is GPL-2.0-only. The upstream scripts and documentation are MIT.

The patch redirects some userspace allocations to GTT, keeps local scanout
buffers in VRAM, and reserves display headroom. The GEM redirect covers UMA
sizes up to 1 GiB. The headroom change can apply to larger UMA configurations
too. The patch keeps local framebuffers in VRAM after pinning. The kernel
controls display GPUVM separately.

## Source verification

The patch (upstream v3) applies cleanly against Linux stable `v7.3.6` and
OpenGamingCollective `v7.3.6-ogc4`. To check a local checkout of either exact
revision without changing it:

```bash
bash tools/dev/check-dynamic-uma-patch.sh /path/to/linux
```

## Kernel compatibility

- **Bazzite / Fedora Atomic:** the builder uses the running kernel's build
  tree. Control Center checks the resulting kmod's package dependency and
  module version against that kernel before staging it.
- **Writable distributions:** the original DKMS script builds against the
  target kernel's headers. This route includes Arch and CachyOS, Fedora
  Workstation and Nobara, Debian and Ubuntu, and distributions with the
  same DKMS requirements.
- **SteamOS:** a read-only deployment can check status. A writable setup
  needs DKMS and headers. The Neptune kernel still needs compatible source
  for this patch to apply.

## Using Control Center

Open **Additional settings → Kernel and graphics → Dynamic UMA (512 MiB)**.
Start with **Check status** to see the detected distribution, installation
route, required tools and kernel headers.

- **rpm-ostree:** **Build UMA module** runs the original builder with
  `--package-rpm` and stores the result under the app's data directory.
  **Install UMA module** stages the package and configures initramfs
  regeneration for the same deployment. Restart once to load it.
  **Install local kmod** accepts an existing package for the running kernel.
  To recover from a boot or display failure, select the previous deployment
  from the boot menu.
- **DKMS:** **Install UMA module** runs the original DKMS installer.
  **Build UMA module** builds a module for inspection without installing it.
  After installing or removing through DKMS, follow the terminal's initramfs
  instructions for your distribution and reboot.

Both build paths require matching headers and compatible kernel source.
Ubuntu and Ubuntu derivatives with a generic kernel use the source package
and version recorded in the installed headers. For Ubuntu 26.04.1
`7.0.0-56-generic`, the builder verifies both archives against the
[Ubuntu source manifest](https://archive.ubuntu.com/ubuntu/pool/main/l/linux/linux_7.0.0-56.56.dsc)
using SHA-256. This path requires curl. Other Ubuntu generic builds require
APT source indexes for the exact version and dpkg-source.

The Ubuntu builder checks the original patch first. For Linux 7.0 it can
adjust the context around the framebuffer error message and check the full
patch again. The changes to the driver are identical. The Ubuntu build
keeps DWARF for symbol versioning and skips BTF. Explicit source overrides use the Git
workflow. Set the 512 MiB UMA mode separately through firmware or memory
configuration tools and use **Check status** after reboot.
