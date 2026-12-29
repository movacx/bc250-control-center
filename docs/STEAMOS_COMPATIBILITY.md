# SteamOS compatibility and recovery

BC250 kernel integrations depend on the running Valve kernel and matching
headers, not only on the SteamOS marketing version. SteamOS 3.9.8 systems
have been reported with `7.2.15-valve1-nofrl-1-neptune-72`; other hardware or
channels can use a different kernel. The compatibility workflow checks the
running kernel and refuses unknown families before staging privileged changes.
Its reviewed build step can look for the alternate Valve header package name
`7.2.15.valve1nofrl` when the conventional name is definitively unavailable;
network failures do not count as a missing package. Kernel installation still
requires matching source, headers, build verification and a restart.

The PWM preparation workflow also tries the alternate package spelling for
`nofrl`. It checks the package signature and the embedded kernel release
before installing the headers. If a matching signed archive is unavailable,
boot an image with matching headers before preparing PWM. A nearby Neptune
version cannot be substituted for the reported `nofrl` kernel.

The Real Toolkit integration has a separate upstream compatibility policy.
In particular, it blocks kernel 7.3 module builds because its maintainers
report game stalls on BC250 systems. Supporting a kernel in the independent
BC250 SteamOS backend does not establish that the Real Toolkit supports it.
Consult the current [Real Toolkit compatibility notes](https://github.com/rpf16rj/bc250-steamos-real-toolkit#compatible-system).

## Previous SteamOS image

SteamOS may retain another boot image after an update. Valve documents a
[rollback to the previous OS](https://help.steampowered.com/en/faqs/view/1B71-EDF2-EB6D-2BB3)
through recovery. The other slot is not guaranteed to be a particular version,
and can be unavailable or contain a newer image. The community toolkit also
documents `steamos-bootconf set-mode reboot-other` for selecting the other
image; that changes the next boot and requires a separate reboot. Control
Center does not execute these commands or reboot automatically.

A shared home partition can preserve games and home-directory settings across
a slot switch, but system settings, installed services, `/etc` and `/var`
may differ between images. Check the selected image and available backup before
switching; verify the version and kernel after booting. Do not assume that a
slot switch preserves every system setting or repairs an incompatible module.
