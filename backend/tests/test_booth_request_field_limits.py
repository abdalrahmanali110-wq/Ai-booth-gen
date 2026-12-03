"""Guard booth_requests VARCHAR limits before paid image generation."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.services.gemma_service import (  # noqa: E402
    coerce_booth_request_fields,
    contextual_extract_from_turn,
)


class CoerceBoothRequestFieldsTests(unittest.TestCase):
    def test_parses_embedded_footprint_from_long_free_text(self):
        long_size = (
            "We need approximately a 6x6 island with an L-shaped meeting "
            "extension and enclosed storage for samples"
        )
        self.assertGreater(len(long_size), 50)

        coerced = coerce_booth_request_fields({"booth_size": long_size})
        self.assertEqual(coerced["booth_size"], "6x6")

    def test_rejects_overlong_unparseable_booth_size(self):
        long_size = (
            "custom L-shaped island approximately twenty square meters "
            "with a closed meeting room and demo theater"
        )
        self.assertGreater(len(long_size), 50)
        self.assertIsNone(
            __import__(
                "app.services.gemma_service", fromlist=["_parse_booth_size"]
            )._parse_booth_size(long_size)
        )

        with self.assertRaises(ValueError) as ctx:
            coerce_booth_request_fields({"booth_size": long_size})
        self.assertIn("Booth size", str(ctx.exception))

    def test_rejects_overlong_industry_and_theme(self):
        with self.assertRaises(ValueError):
            coerce_booth_request_fields({"industry": "I" * 101})
        with self.assertRaises(ValueError):
            coerce_booth_request_fields({"theme": "T" * 101})

    def test_keeps_short_unparsed_size_that_fits_column(self):
        coerced = coerce_booth_request_fields({"booth_size": "island"})
        self.assertEqual(coerced["booth_size"], "island")


class ContextualBoothSizeExtractTests(unittest.TestCase):
    def test_does_not_store_unparsed_free_text_booth_size(self):
        current = {
            "brand_name": "Acme",
            "industry": "Tech",
            "event_name": "GITEX",
            "location": "Dubai",
            "booth_size": None,
            "open_sides": None,
            "theme": None,
            "brand_colors": None,
            "special_requirements": None,
            "budget": None,
            "slogan": "skip",
            "event_date": "skip",
        }
        messages = [
            {
                "role": "assistant",
                "content": "What booth size do you need?",
            }
        ]
        free_text = (
            "custom L-shaped island approximately twenty square meters "
            "with a closed meeting room and demo theater"
        )

        updated = contextual_extract_from_turn(messages, free_text, current)
        self.assertIsNone(updated.get("booth_size"))

    def test_stores_parseable_booth_size_answer(self):
        current = {
            "brand_name": "Acme",
            "industry": "Tech",
            "event_name": "GITEX",
            "location": "Dubai",
            "booth_size": None,
            "open_sides": None,
            "theme": None,
            "brand_colors": None,
            "special_requirements": None,
            "budget": None,
            "slogan": "skip",
            "event_date": "skip",
        }
        messages = [
            {
                "role": "assistant",
                "content": "What booth size do you need?",
            }
        ]

        updated = contextual_extract_from_turn(messages, "6x6 please", current)
        self.assertEqual(updated.get("booth_size"), "6x6")


if __name__ == "__main__":
    unittest.main()
