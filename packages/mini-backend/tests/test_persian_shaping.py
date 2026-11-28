"""HarfBuzz checks for Persian joining, ZWNJ, and word wrapping."""

from __future__ import annotations

from pathlib import Path
import sys
import unittest

MINI_BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(MINI_BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(MINI_BACKEND_DIR))

try:
    import uharfbuzz  # noqa: F401
except ImportError:  # pragma: no cover - exercised when the optional renderer deps are absent
    uharfbuzz = None

from utils.persian_shaping import (
    VAZIRMATN_PATH,
    ZWNJ,
    iter_directional_runs,
    line_width,
    shape_logical,
    shape_paragraph,
    wrap_persian_lines,
)


@unittest.skipUnless(uharfbuzz is not None and VAZIRMATN_PATH.is_file(), "uharfbuzz or Vazirmatn is unavailable")
class PersianShapingTests(unittest.TestCase):
    def test_zwnj_stays_inside_one_run_and_changes_the_glyphs(self) -> None:
        word = f"می{ZWNJ}خواهم"
        runs = iter_directional_runs(f"سلام {word} ۱۲۳ Hello")
        self.assertTrue(any(ZWNJ in run and direction == "rtl" for run, direction in runs))
        self.assertIn(("Hello", "ltr"), runs)
        joined = [glyph.glyph_id for glyph in shape_logical(word, VAZIRMATN_PATH, 64, direction="rtl")]
        glued = [glyph.glyph_id for glyph in shape_logical(word.replace(ZWNJ, ""), VAZIRMATN_PATH, 64, direction="rtl")]
        isolated = []
        for char in word:
            if char == ZWNJ:
                continue
            isolated.extend(
                glyph.glyph_id
                for glyph in shape_logical(char, VAZIRMATN_PATH, 64, direction="rtl")
            )
        self.assertNotEqual(joined, glued)
        self.assertNotEqual(joined, isolated)
        self.assertGreater(len(joined), 1)

    def test_wrap_breaks_on_spaces_and_not_on_zwnj(self) -> None:
        word = f"کتاب{ZWNJ}ها"
        lines = wrap_persian_lines(
            f"{word} روی میز",
            line_width(word, VAZIRMATN_PATH, 48),
            lambda text: line_width(text, VAZIRMATN_PATH, 48),
        )
        self.assertEqual(lines[0], word)
        self.assertIn(ZWNJ, "".join(lines))
        self.assertGreater(len(shape_paragraph(f"{word} Hello", VAZIRMATN_PATH, 32)), 1)

    def test_mixed_line_puts_the_persian_run_on_the_right(self) -> None:
        glyphs = shape_paragraph(f"می{ZWNJ}خواهم Hello", VAZIRMATN_PATH, 48)
        # Visual order is left to right, so the last glyph cluster belongs to
        # the first logical character (the right-hand side of the line).
        self.assertEqual(glyphs[-1].cluster, 0)


if __name__ == "__main__":
    unittest.main()
