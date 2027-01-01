"""Installation and recovery content shared by Desktop, Web and TUI."""

CIPHAY_URL = "https://github.com/Ciphay/bc250-bios-ftpm-secureboot"

WEB_RECOVERY_NOTICE = (
    "Web flashing notice",
    "We recommend flashing from the Desktop application. Have a 3.3 V SPI programmer ready and keep a verified backup on another device. Flashing can prevent the board from booting. BC250 Control Center accepts no responsibility for failures or damage. The firmware has been tested on a personal BC-250. This integration follows the upstream project's documented firmware workflow.",
)

MANUAL_STEPS: tuple[tuple[str, str], ...] = (
    (
        "Step 0 · Prepare tools",
        "Under System requirements, if flashrom or other tools are missing, press Install missing tools and wait for the embedded terminal to finish, then press Check again.",
    ),
    (
        "Step 1 · Check chip and save backup",
        "Boot the regular kernel with Secure Boot off. Press Check chip and back up and choose a folder. Control Center reads the SPI chip twice and saves a verified bios-backup-*.rom file without writing. Copy that backup to a USB drive or another device.",
    ),
    (
        "Step 2 · Install firmware",
        "Continue only if the check reports Compatible. Press Install firmware, type FLASH and keep the board powered on while the four BIOS regions (trustlet, directory, modules and startup) are written and verified.",
    ),
    (
        "Step 3 · Power off completely",
        "When installation finishes, shut down the board completely (do not use a simple reboot), wait a few seconds and power it back on without entering the BIOS yet. Current boot should now report TPM 2.0.",
    ),
    (
        "Step 4 · IOMMU",
        "Linux 7.4 and newer include the fix. Keep it if you also boot Linux 7.3 or older.\n\nLinux ≤ 7.3\nBefore enabling IOMMU in the BIOS, press Install IOMMU fix and wait for OK. On Fedora and Bazzite, restart once with IOMMU still disabled and verify it shows Active before enabling it in the BIOS.",
    ),
    (
        "Step 5 · Prepare Secure Boot for your distribution",
        "Use the distribution’s signed boot chain for EAC. On Bazzite, follow the key enrollment guide for ujust enroll-secure-boot-key. On Fedora, use the signed Fedora bootloader and kernel. Only use sbctl for a personal Secure Boot setup on a supported system.",
    ),
    (
        "Step 6 · Enable IOMMU and Secure Boot in BIOS",
        "Restart into the BIOS, enable AMD CBS › NB Configuration › IOMMU, enable Security › Secure Boot, and press F10 to save and exit. You can also verify TPM 2.0 Device Found under Advanced › AMD fTPM Settings.",
    ),
    (
        "Step 7 · If a red Secure Boot Violation alert appears",
        "If the firmware reports an invalid signature, check the selected boot entry and the distribution’s key enrollment. For a personal sbctl setup, verify the boot files, including BOOTX64.EFI, before enabling Secure Boot again.",
    ),
    (
        "Step 8 · Verify status and Anti-Cheat (EAC)",
        "Check TPM 2.0, Secure Boot and IOMMU under Security on the Dashboard. EAC Linux v2 requires Secure Boot keys managed by your distribution. Personal keys created with sbctl do not meet this requirement. Follow the official EAC instructions for your distribution and launcher.",
    ),
)

BIOS_PHOTOS: tuple[tuple[str, str], ...] = (
    ("bios-ftpm.jpg", "Advanced › AMD fTPM Settings: TPM 2.0 Device Found"),
    ("bios-iommu.jpg", "Chipset › NB Configuration: IOMMU [Enabled]"),
    ("bios-secure-boot.jpg", "Security › Secure Boot: Enabled (User Mode)"),
    ("bios-violation.jpg", "Red Secure Boot Violation alert if BOOTX64.EFI is not signed yet"),
)

RECOVERY_NOTES: tuple[tuple[str, str], ...] = (
    (
        "Firmware flashing notice",
        "Have a 3.3 V SPI programmer ready and keep a verified backup on another device. Flashing can prevent the board from booting. BC250 Control Center accepts no responsibility for failures or damage. The firmware has been tested on a personal BC-250. This integration follows the upstream project's documented firmware workflow.",
    ),
    (
        "Before flashing",
        "Have a 3.3 V SPI programmer and stable power available. Suspend BitLocker before flashing if you dual-boot Windows. Never force an unsupported flash chip model.",
    ),
    (
        "If writing is interrupted",
        "Do not power off or restart the board. Press Restore backup in Control Center and type RESTORE. Control Center saves a separate snapshot and restores the four regions from the original verified backup.",
    ),
    (
        "Removing the IOMMU fix",
        "Always disable IOMMU in the BIOS before pressing Remove IOMMU fix, or Linux may boot to a black screen. On Bazzite, if the GPU governor fails after enabling IOMMU, check systemctl status bc250-iommu-gpu-passthrough.service.",
    ),
)
