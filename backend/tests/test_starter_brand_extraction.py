"""Starter prompts must not invent a fake brand_name."""

from __future__ import annotations

import sys
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.services.gemma_service import (  # noqa: E402
    _missing_fields,
    _parse_brand_name,
    contextual_extract_from_turn,
)


STARTER_PROMPTS = [
    "Design a corner booth for a tech brand",
    "Design a booth for a car brand",
    "Design a small booth for a food stand",
    "Design a booth for a government brand",
]


def test_parse_brand_name_rejects_category_starters():
    for prompt in STARTER_PROMPTS:
        assert _parse_brand_name(prompt) is None, prompt


def test_parse_brand_name_keeps_real_brands():
    assert _parse_brand_name("Design a 6x6 fashion booth for Acme") == "Acme"
    assert _parse_brand_name("Design a booth for Nike") == "Nike"
    assert _parse_brand_name("Our brand name is Orbit Labs") == "Orbit Labs"
    assert _parse_brand_name("A booth called Helios") == "Helios"


def test_starter_prompts_leave_brand_name_missing():
    for prompt in STARTER_PROMPTS:
        requirements = contextual_extract_from_turn([], prompt, {})
        assert requirements.get("brand_name") in (None, ""), prompt
        assert "brand_name" in _missing_fields(requirements), prompt


def test_real_brand_starter_still_fills_brand_name():
    requirements = contextual_extract_from_turn(
        [],
        "Design a 6x6 fashion booth for Acme",
        {},
    )
    assert requirements.get("brand_name") == "Acme"
    assert "brand_name" not in _missing_fields(requirements)
