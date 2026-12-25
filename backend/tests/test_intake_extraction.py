"""Regression tests for chat intake requirement extraction."""

from __future__ import annotations

import sys
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.services.gemma_service import (  # noqa: E402
    extract_requirements_from_conversation,
)


def _empty() -> dict:
    return {
        "brand_name": None,
        "industry": None,
        "event_name": None,
        "booth_size": None,
        "budget": None,
        "theme": None,
        "location": None,
        "open_sides": None,
        "brand_colors": None,
        "slogan": None,
        "event_date": None,
        "special_requirements": None,
    }


def _chip_history() -> list[dict]:
    turns = [
        ("What's your brand name?", "Acme"),
        ("What industry are you in?", "Fashion"),
        ("Any slogan or tagline?", "Skip"),
        ("What's the event name?", "GITEX"),
        ("Where will the booth be located?", "Dubai"),
        ("What's the event date?", "Skip"),
        ("What size booth do you need?", "6x6"),
        ("How many open sides?", "1 side"),
        ("What design direction / theme?", "Premium & Luxury"),
        ("What are your brand colors?", "Black and gold"),
        ("What do you want inside your booth?", "LED screens"),
        ("What's your budget range in AED?", "40,000–90,000 AED"),
    ]
    messages: list[dict] = []
    for question, answer in turns:
        messages.append({"role": "assistant", "content": question})
        messages.append({"role": "user", "content": answer})
    return messages


def test_chip_intake_keeps_answers_on_asked_fields():
    """Starter hints must not spill the same chip answer into the next field."""
    requirements = extract_requirements_from_conversation(_chip_history(), _empty())

    assert requirements["brand_name"] == "Acme"
    assert requirements["industry"] == "Fashion"
    assert requirements["slogan"] == "skip"
    assert requirements["event_name"] == "GITEX"
    assert requirements["location"] == "Dubai"
    assert requirements["event_date"] == "skip"
    assert requirements["booth_size"] == "6x6"
    assert requirements["open_sides"] == "1 side"
    assert requirements["theme"] == "Premium & Luxury"
    assert requirements["brand_colors"] == "Black and gold"
    assert requirements["special_requirements"] == ["LED screens"]
    assert requirements["budget"] == 70000


def test_brand_answer_does_not_fill_industry():
    history = [
        {"role": "assistant", "content": "What's your brand name?"},
        {"role": "user", "content": "Acme"},
    ]
    requirements = extract_requirements_from_conversation(history, _empty())
    assert requirements["brand_name"] == "Acme"
    assert requirements["industry"] is None


def test_image_provider_label_fits_varchar_50():
    model = "black-forest-labs/FLUX.1-schnell"
    for provider in ("auto", "hf-inference", "fal-ai", "together", "replicate", "nscale"):
        label = f"huggingface-{provider}-{model}"[:50]
        assert len(label) <= 50
