#!/usr/bin/env python3
"""Compose the two README mobile previews from the original screenshots.

Requires Pillow. Run from any directory; originals remain unchanged.
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

SCREENSHOTS = Path(__file__).resolve().parents[2] / "assets/screenshots/mobile"
SIZE = (1920, 999)
GROUPS = {
    "mobile-interface.png": (
        ("Dashboard", "mobile-dashboard.png"),
        ("CPU / SMU", "mobile-cpu-tuning.png"),
        ("Compute units", "mobile-compute-units.png"),
        ("GPU governor", "mobile-gpu-governor.png"),
    ),
    "mobile-settings.png": (
        ("Compatibility", "mobile-compatibility.png"),
        ("Memory & swap", "mobile-memory-swap.png"),
        ("Drivers", "mobile-drivers.png"),
        ("Performance", "mobile-performance-sensors.png"),
    ),
}


def compose(filename: str, screens: tuple[tuple[str, str], ...]) -> None:
    canvas = Image.new("RGB", SIZE, "#101113")
    draw = ImageDraw.Draw(canvas)
    font_path = SCREENSHOTS.parents[1] / "apps/web/app/shared/src/commonMain/composeResources/font/notosans_regular.ttf"
    font = ImageFont.truetype(str(font_path), 22)
    images = []
    for _title, source in screens:
        with Image.open(SCREENSHOTS / source) as image:
            images.append(ImageOps.contain(image.convert("RGB"), (440, 927), Image.Resampling.LANCZOS))
    gap = 28
    left = (SIZE[0] - sum(image.width for image in images) - gap * (len(images) - 1)) // 2
    for (title, _source), image in zip(screens, images):
        draw.text((left + image.width // 2, 16), title, font=font, fill="#ededed", anchor="mt")
        canvas.paste(image, (left, 52))
        left += image.width + gap
    canvas.save(SCREENSHOTS / filename, optimize=True)


if __name__ == "__main__":
    for filename, screens in GROUPS.items():
        compose(filename, screens)
