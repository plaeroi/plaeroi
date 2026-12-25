#!/usr/bin/env python3
"""Create matching grayscale hero assets from the preserved color source."""

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageOps


ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
WIDTH, HEIGHT = 600, 300
FRAME_COUNT = 24
DURATION_MS = 333


def blend_pixel(draw, point, color, alpha):
    x, y = point
    draw.point((x, y), fill=(*color, max(0, min(255, round(alpha)))))


def make_frame(base, frame_index):
    phase = frame_index / FRAME_COUNT
    angle = 2 * math.pi * phase
    frame = base.convert("RGBA")

    # Soft horizon illumination rises and recedes over the loop.
    strength = 0.5 + 0.5 * math.sin(angle - math.pi / 2)
    glow = Image.new("RGBA", frame.size)
    glow_pixels = glow.load()
    base_pixels = base.load()
    for y in range(60, 103):
        for x in range(426, 571):
            red, green, blue = base_pixels[x, y]
            if red < 25 and green < 40 and blue < 65:
                horizontal = (x - 426) / (571 - 426)
                vertical = max(0, 1 - abs(y - 82) / 21)
                alpha = round(18 * strength * horizontal * vertical)
                if alpha:
                    glow_pixels[x, y] = (226, 226, 226, alpha)
    frame = Image.alpha_composite(frame, glow)
    draw = ImageDraw.Draw(frame, "RGBA")

    # Moving highlights suggest airflow on the wind-tunnel instrumentation.
    flow = frame_index * 56 // FRAME_COUNT
    for row, y in enumerate((196, 207, 218, 229, 240)):
        for offset in (0, 18, 36):
            start = 32 + ((flow + offset) % 58)
            draw.line((start, y, min(start + 3, 93), y), fill=(198, 198, 198, 105), width=1)
        draw.point((35 + (frame_index + row * 2) % 56, y - 2), fill=(232, 232, 232, 145))

    # A few brighter traces travel along the existing CFD streamlines.
    for row in range(6):
        y0 = 180 + row * 4
        for mark in range(4):
            start = (frame_index * 136 // FRAME_COUNT + row * 19 + mark * 34) % 136
            for step in range(5):
                x = 420 + (start + step) % 136
                y = y0 + round(3.5 * math.sin((x - 420) / 16 + row / 2))
                draw.point((x, y), fill=(226, 226, 226, 115))

    # Navigation lamps breathe slowly rather than flashing.
    for x, y, offset in (
        (133, 237, 0),
        (503, 237, math.pi),
    ):
        lamp = 0.25 + 0.55 * (0.5 + 0.5 * math.sin(angle + offset))
        alpha = round(50 + lamp * 125)
        draw.rectangle((x - 1, y - 1, x + 1, y + 1), fill=(205, 205, 205, alpha // 3))
        draw.point((x, y), fill=(245, 245, 245, alpha))

    # Engine cores catch a restrained, slowly breathing highlight.
    for index, x in enumerate((240, 360)):
        level = 0.5 + 0.5 * math.sin(angle + index * math.pi)
        draw.rectangle((x - 1, 218, x + 1, 220), fill=(250, 250, 250, round(28 + 42 * level)))

    # Instrument lamps change slowly and independently.
    for index, x in enumerate((416, 452, 488, 524, 560)):
        level = 0.35 + 0.55 * (0.5 + 0.5 * math.sin(angle + index * 1.1))
        draw.rectangle((x, 216, x + 2, 219), fill=(190, 190, 190, round(55 + 125 * level)))
    gauge = 0.45 + 0.45 * (0.5 + 0.5 * math.sin(angle + 1.8))
    draw.point((570, 200), fill=(225, 225, 225, round(70 + 150 * gauge)))

    cloud_shift = round(2 * (1 - math.cos(angle)))
    cloud_alpha = round(20 + 12 * (0.5 + 0.5 * math.sin(angle + 0.7)))
    draw.line((356 + cloud_shift, 64, 363 + cloud_shift, 64), fill=(150, 150, 150, cloud_alpha))
    draw.point((359 + cloud_shift, 63), fill=(150, 150, 150, cloud_alpha))

    # Sparse dust motes drift a few pixels; their positions wrap seamlessly.
    particles = ((66, 88), (166, 74), (354, 92), (570, 77), (384, 142))
    for index, (x, y) in enumerate(particles):
        drift = round(4 * (1 - math.cos(angle + index * 1.7)))
        fade = 0.4 + 0.6 * (0.5 + 0.5 * math.sin(angle + index * 1.7))
        blend_pixel(draw, ((x + drift) % WIDTH, y + index % 3), (205, 205, 205), 95 * fade)

    return frame.convert("RGB").resize((WIDTH * 2, HEIGHT * 2), Image.Resampling.NEAREST)


def generate_animation():
    source = ASSETS / "hero-color-source.png"
    fallback = ASSETS / "hero.png"
    output = ASSETS / "hero.gif"
    with Image.open(source) as image:
        if image.size != (WIDTH * 2, HEIGHT * 2):
            raise ValueError(f"Expected a 1200x600 hero PNG, got {image.size}")
        base = ImageEnhance.Contrast(ImageOps.grayscale(image)).enhance(1.18)
        base.save(fallback, optimize=True)
        base = base.resize((WIDTH, HEIGHT), Image.Resampling.NEAREST).convert("RGB")

    frames = [make_frame(base, index) for index in range(FRAME_COUNT)]
    palette_source = Image.new("RGB", (FRAME_COUNT * WIDTH, HEIGHT))
    for index, frame in enumerate(frames):
        palette_source.paste(
            frame.resize((WIDTH, HEIGHT), Image.Resampling.NEAREST),
            (index * WIDTH, 0),
        )
    palette = palette_source.quantize(
        colors=256,
        method=Image.Quantize.MEDIANCUT,
        dither=Image.Dither.NONE,
    )
    frames = [
        frame.quantize(palette=palette, dither=Image.Dither.NONE)
        for frame in frames
    ]
    frames[0].save(
        output,
        save_all=True,
        append_images=frames[1:],
        duration=DURATION_MS,
        loop=0,
        optimize=True,
        disposal=1,
    )
    print(f"Generated {fallback.relative_to(ROOT)} and {output.relative_to(ROOT)} "
          f"({output.stat().st_size:,} GIF bytes)")


if __name__ == "__main__":
    generate_animation()
