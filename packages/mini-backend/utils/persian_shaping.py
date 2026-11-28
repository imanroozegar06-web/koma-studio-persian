"""HarfBuzz shaping for Persian comic text.

The desktop typesetter uses the browser canvas (Skia/HarfBuzz) with
``direction: rtl``. This module is the offline check: it shapes with
uharfbuzz, keeps U+200C inside the word, breaks only on spaces, and draws
with FreeType. It does not use arabic_reshaper.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import unicodedata

FONT_DIR = (
    Path(__file__).resolve().parents[2]
    / "interface"
    / "src"
    / "assets"
    / "fonts"
    / "persian"
)
VAZIRMATN_PATH = FONT_DIR / "Vazirmatn-Regular.ttf"
LALEZAR_PATH = FONT_DIR / "Lalezar-Regular.ttf"
ZWNJ = "\u200c"

_ARABIC_BREAK = "\u200c"


@dataclass(frozen=True)
class ShapedGlyph:
    glyph_id: int
    cluster: int
    x_advance: int
    y_advance: int
    x_offset: int
    y_offset: int


def _require_harfbuzz():
    import uharfbuzz as hb

    return hb


def shape_logical(
    text: str,
    font_path: Path,
    pixel_size: int,
    *,
    direction: str,
) -> list[ShapedGlyph]:
    """Shape one directional run. ``rtl`` output is in visual left-to-right order."""

    hb = _require_harfbuzz()
    blob = hb.Blob.from_file_path(str(font_path))
    face = hb.Face(blob)
    font = hb.Font(face)
    font.scale = (pixel_size, pixel_size)
    buffer = hb.Buffer()
    buffer.add_str(text)
    buffer.direction = direction
    if direction == "rtl":
        buffer.script = "Arab"
        buffer.language = "fa"
    else:
        buffer.script = "Latn"
        buffer.language = "en"
    hb.shape(font, buffer)
    return [
        ShapedGlyph(
            glyph_id=info.codepoint,
            cluster=info.cluster,
            x_advance=pos.x_advance,
            y_advance=pos.y_advance,
            x_offset=pos.x_offset,
            y_offset=pos.y_offset,
        )
        for info, pos in zip(buffer.glyph_infos, buffer.glyph_positions)
    ]


def _strong_class(char: str) -> str:
    """Return rtl, ltr, num, or '' for neutrals. ZWNJ is not strong."""

    if char == ZWNJ:
        return "zwnj"
    kind = unicodedata.bidirectional(char)
    if kind in {"AL", "R"}:
        return "rtl"
    if kind == "L":
        return "ltr"
    if kind in {"EN", "AN"}:
        return "num"
    return ""


def iter_directional_runs(text: str) -> list[tuple[str, str]]:
    """Split a Persian paragraph into bidi runs without dropping ZWNJ.

    A ZWNJ stays inside the current word. A space between a number and a
    Latin word takes the RTL paragraph direction, so the number and the
    word stay separate runs and the line still reads from the right.
    """

    if not text:
        return []
    classes = [_strong_class(char) for char in text]
    resolved: list[str] = []
    previous = "rtl"
    for kind in classes:
        if kind == "zwnj":
            resolved.append(previous)
            continue
        if kind in {"rtl", "ltr", "num"}:
            previous = kind
            resolved.append(kind)
            continue
        resolved.append("")

    for index, kind in enumerate(resolved):
        if kind:
            continue
        before = next(
            (resolved[cursor] for cursor in range(index - 1, -1, -1) if resolved[cursor]),
            "rtl",
        )
        after = next(
            (resolved[cursor] for cursor in range(index + 1, len(resolved)) if resolved[cursor]),
            "rtl",
        )
        # Numbers and Latin letters are both drawn LTR, but a neutral between
        # them belongs to the RTL paragraph so the two runs do not fuse.
        if before == after:
            resolved[index] = before
        elif {before, after} <= {"ltr", "num"}:
            resolved[index] = "rtl"
        else:
            resolved[index] = "rtl"

    runs: list[tuple[str, str]] = []
    start = 0
    for index in range(1, len(resolved) + 1):
        if index == len(resolved) or resolved[index] != resolved[start]:
            direction = "ltr" if resolved[start] in {"ltr", "num"} else "rtl"
            runs.append((text[start:index], direction))
            start = index
    return runs


def shape_paragraph(
    text: str,
    font_path: Path,
    pixel_size: int,
) -> list[ShapedGlyph]:
    """Shape mixed Persian, digits, and Latin in visual left-to-right order."""

    glyphs: list[ShapedGlyph] = []
    # Place logical runs from the right by reversing the run list, then
    # concatenating each run's visual glyphs. RTL runs are already visual
    # after HarfBuzz; LTR runs stay left to right.
    for run_text, direction in reversed(iter_directional_runs(text)):
        glyphs.extend(
            shape_logical(run_text, font_path, pixel_size, direction=direction)
        )
    return glyphs


def glyph_advance(glyphs: list[ShapedGlyph]) -> int:
    return sum(glyph.x_advance for glyph in glyphs)


def wrap_persian_lines(text: str, max_width: int, measure) -> list[str]:
    """Greedy wrap on spaces only. ZWNJ never starts a new line."""

    lines: list[str] = []
    for paragraph in text.split("\n"):
        words = paragraph.split(" ")
        current = ""
        for word in words:
            if _ARABIC_BREAK in word and any(part == "" for part in word.split(_ARABIC_BREAK)):
                # A ZWNJ-only split would be empty pieces; the word itself stays intact.
                pass
            candidate = word if not current else f"{current} {word}"
            if measure(candidate) <= max_width or not current:
                current = candidate
                continue
            lines.append(current)
            current = word
        lines.append(current)
    return lines


def line_width(text: str, font_path: Path, pixel_size: int) -> int:
    return glyph_advance(shape_paragraph(text, font_path, pixel_size))


def draw_shaped_text(
    image,
    text: str,
    font_path: Path,
    pixel_size: int,
    origin_x: int,
    baseline: int,
    color: tuple[int, int, int, int] = (17, 17, 17, 255),
    *,
    isolated: bool = False,
) -> int:
    """Paint shaped glyphs. Returns the advance width.

    ``isolated`` shapes every letter alone and lays those forms out left to
    right, which is the broken joining the comparison image is there to show.
    """

    import freetype

    glyphs = (
        _shape_isolated(text, font_path, pixel_size)
        if isolated
        else shape_paragraph(text, font_path, pixel_size)
    )
    face = freetype.Face(str(font_path))
    face.set_char_size(pixel_size * 64)
    pen_x = origin_x
    pixels = image.load()
    width, height = image.size
    for glyph in glyphs:
        face.load_glyph(glyph.glyph_id, freetype.FT_LOAD_RENDER)
        bitmap = face.glyph.bitmap
        left = pen_x + glyph.x_offset + face.glyph.bitmap_left
        top = baseline - glyph.y_offset - face.glyph.bitmap_top
        _blit_bitmap(pixels, bitmap, left, top, width, height, color)
        pen_x += glyph.x_advance
    return pen_x - origin_x


def _shape_isolated(text: str, font_path: Path, pixel_size: int) -> list[ShapedGlyph]:
    glyphs: list[ShapedGlyph] = []
    for char in text:
        if char == ZWNJ or char == " ":
            glyphs.extend(shape_logical(" ", font_path, pixel_size, direction="ltr"))
            continue
        direction = "rtl" if _strong_class(char) == "rtl" else "ltr"
        glyphs.extend(shape_logical(char, font_path, pixel_size, direction=direction))
    return glyphs


def _blit_bitmap(pixels, bitmap, left: int, top: int, width: int, height: int, color) -> None:
    if bitmap.width == 0 or bitmap.rows == 0:
        return
    buffer = bitmap.buffer
    pitch = bitmap.pitch
    for row in range(bitmap.rows):
        y = top + row
        if y < 0 or y >= height:
            continue
        row_start = row * pitch
        for column in range(bitmap.width):
            x = left + column
            if x < 0 or x >= width:
                continue
            coverage = buffer[row_start + column]
            if coverage == 0:
                continue
            src_a = coverage / 255
            dst = pixels[x, y]
            out_a = src_a + (dst[3] / 255) * (1 - src_a)
            if out_a == 0:
                continue
            pixels[x, y] = tuple(
                int((color[channel] * src_a + dst[channel] * (dst[3] / 255) * (1 - src_a)) / out_a)
                for channel in range(3)
            ) + (int(out_a * 255),)
