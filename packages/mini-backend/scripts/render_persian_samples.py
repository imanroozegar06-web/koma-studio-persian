"""Render sample Persian bubbles with HarfBuzz for review.

Usage (from the repo root, with the mini-backend on PYTHONPATH):

    python3 -m pip install uharfbuzz freetype-py Pillow
    python3 packages/mini-backend/scripts/render_persian_samples.py /opt/cursor/artifacts
"""

from __future__ import annotations

from pathlib import Path
import sys

MINI_BACKEND = Path(__file__).resolve().parents[1]
if str(MINI_BACKEND) not in sys.path:
    sys.path.insert(0, str(MINI_BACKEND))

from PIL import Image, ImageDraw

from utils.persian_shaping import (
    LALEZAR_PATH,
    VAZIRMATN_PATH,
    ZWNJ,
    draw_shaped_text,
    line_width,
    wrap_persian_lines,
)

SAMPLES = [
    f"می{ZWNJ}خواهم بروم",
    f"کتاب{ZWNJ}ها روی میز است",
    "من ۱۲۳ تا کتاب Hello دارم",
    f"نمی{ZWNJ}دانم John کجاست",
]


def _fit_lines(text: str, max_width: int, max_height: int) -> tuple[int, list[str]]:
    for size in range(72, 15, -2):
        lines = wrap_persian_lines(
            text,
            max_width,
            lambda value, size=size: line_width(value, VAZIRMATN_PATH, size),
        )
        if all(line_width(line, VAZIRMATN_PATH, size) <= max_width for line in lines):
            if len(lines) * int(size * 1.35) <= max_height:
                return size, lines
    return 16, wrap_persian_lines(text, max_width, lambda value: line_width(value, VAZIRMATN_PATH, 16))


def _bubble(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int]) -> None:
    draw.ellipse(box, fill=(255, 255, 255, 255), outline=(30, 30, 30, 255), width=4)


def _paint_centered(image: Image.Image, text: str, font_path: Path, size: int, center: int, baseline: int) -> None:
    width = line_width(text, font_path, size)
    draw_shaped_text(image, text, font_path, size, center - width // 2, baseline)


def render_bubbles(path: Path) -> None:
    image = Image.new("RGBA", (1100, 1560), (236, 232, 223, 255))
    draw = ImageDraw.Draw(image)
    caption = ImageFont_load()
    draw.text((40, 24), "Persian dialogue - HarfBuzz, RTL. Vazirmatn for speech, Lalezar for SFX.", fill=(20, 20, 20, 255), font=caption)
    top = 80
    for sample in SAMPLES:
        box = (70, top, 1030, top + 250)
        _bubble(draw, box)
        size, lines = _fit_lines(sample, 760, 170)
        line_gap = int(size * 1.35)
        block = line_gap * len(lines)
        baseline = top + 125 - block // 2 + int(size * 0.8)
        for line in lines:
            _paint_centered(image, line, VAZIRMATN_PATH, size, 550, baseline)
            baseline += line_gap
        top += 280
    box = (70, top, 1030, top + 220)
    _bubble(draw, box)
    sfx = "آخ!"
    _paint_centered(image, sfx, LALEZAR_PATH, 120, 550, top + 150)
    image.save(path)


def _isolated_width(text: str, size: int) -> int:
    scratch = Image.new("RGBA", (4, 4), (0, 0, 0, 0))
    return draw_shaped_text(scratch, text, VAZIRMATN_PATH, size, 0, 0, isolated=True)


def render_comparison(path: Path) -> None:
    text = f"می{ZWNJ}خواهم ۱۲۳ Hello"
    image = Image.new("RGBA", (1400, 760), (236, 232, 223, 255))
    draw = ImageDraw.Draw(image)
    caption = ImageFont_load()
    draw.text((40, 28), "Same string. Left: each letter alone, left to right.", fill=(20, 20, 20, 255), font=caption)
    draw.text((40, 68), "Right: HarfBuzz. Letters join, and the line reads from the right.", fill=(20, 20, 20, 255), font=caption)
    draw.rounded_rectangle((40, 140, 680, 700), radius=36, fill=(255, 255, 255, 255), outline=(160, 40, 40, 255), width=4)
    draw.rounded_rectangle((720, 140, 1360, 700), radius=36, fill=(255, 255, 255, 255), outline=(20, 110, 60, 255), width=4)
    draw.text((70, 168), "Isolated, left to right", fill=(160, 40, 40, 255), font=caption)
    draw.text((750, 168), "Joined, right to left", fill=(20, 110, 60, 255), font=caption)
    size = 78
    while size > 28 and (
        _isolated_width(text, size) > 560 or line_width(text, VAZIRMATN_PATH, size) > 560
    ):
        size -= 2
    draw_shaped_text(image, text, VAZIRMATN_PATH, size, 70, 460, isolated=True)
    joined = line_width(text, VAZIRMATN_PATH, size)
    draw_shaped_text(image, text, VAZIRMATN_PATH, size, 1040 - joined // 2, 460)
    image.save(path)


def ImageFont_load():
    from PIL import ImageFont

    return ImageFont.load_default(size=28)


def main() -> None:
    output = Path(sys.argv[1] if len(sys.argv) > 1 else "/opt/cursor/artifacts")
    output.mkdir(parents=True, exist_ok=True)
    bubbles = output / "persian-dialogue-bubbles.png"
    comparison = output / "persian-rtl-comparison.png"
    render_bubbles(bubbles)
    render_comparison(comparison)
    print(bubbles)
    print(comparison)


if __name__ == "__main__":
    main()
