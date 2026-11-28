"""Persian is a first-class target: fa-IR, NLLB, and the comic prompt."""

from __future__ import annotations

from pathlib import Path
import sys
import unittest

MINI_BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(MINI_BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(MINI_BACKEND_DIR))

from core.languages import (
    get_language_label,
    get_target_language_options,
    is_no_space_lang,
    normalize_language_code,
)
from models.translation.lang_codes import (
    _google_lang,
    _libretranslate_target_lang,
    _microsoft_target_lang,
    _yandex_target_lang,
)
from models.translation.local_transformers import _NLLB_LANGUAGE_CODES
from models.translation.prompts import persian_typesetting_guidance


class PersianLanguageTests(unittest.TestCase):
    def test_fa_ir_normalizes_and_is_a_spaced_target(self) -> None:
        for alias in ("fa", "fa-IR", "fa_AF", "Farsi", "Persian"):
            self.assertEqual(normalize_language_code(alias), "fa")
        self.assertEqual(get_language_label("fa"), "Persian")
        self.assertFalse(is_no_space_lang("fa"))
        self.assertIn("fa", [item["value"] for item in get_target_language_options()])

    def test_offline_and_cloud_codes_accept_persian(self) -> None:
        self.assertEqual(_NLLB_LANGUAGE_CODES["fa"], "pes_Arab")
        self.assertEqual(_google_lang("fa-IR"), "fa")
        self.assertEqual(_microsoft_target_lang("fa"), "fa")
        self.assertEqual(_yandex_target_lang("persian"), "fa")
        self.assertEqual(_libretranslate_target_lang("fa"), "fa")

    def test_llm_prompt_requires_colloquial_persian_and_zwnj(self) -> None:
        prompt = persian_typesetting_guidance("fa-IR")
        self.assertIn("\u200c", prompt)
        self.assertIn("می\u200cخواهم", prompt)
        self.assertIn("کتاب\u200cها", prompt)
        self.assertIn("exactly one translation for each input id", prompt)
        self.assertIn("glossary", prompt)
        self.assertIn("horizontal Persian", prompt)
        self.assertEqual(persian_typesetting_guidance("en"), "")
        self.assertIn(prompt, __import__(
            "models.translation.prompts", fromlist=["_llm_system_prompt"]
        )._llm_system_prompt("ja", "fa", False))


if __name__ == "__main__":
    unittest.main()
