"""Regression tests for intake field extraction."""

from app.services.gemma_service import (
    _is_design_prompt,
    contextual_extract_from_turn,
)


def _empty_requirements():
    return {
        "brand_name": None,
        "industry": None,
        "slogan": None,
        "event_name": None,
        "location": None,
        "event_date": None,
        "booth_size": None,
        "open_sides": None,
        "theme": None,
        "brand_colors": None,
        "special_requirements": None,
        "budget": None,
    }


def test_is_design_prompt_matches_starters_only():
    assert _is_design_prompt("Design a fancy booth for my tech brand")
    assert _is_design_prompt("Make a modern corner stand")
    assert _is_design_prompt("Create a premium booth")
    assert _is_design_prompt("Build something bold")
    assert not _is_design_prompt("I want LED screens and a meeting room")
    assert not _is_design_prompt("I need blue and white brand colors")
    assert not _is_design_prompt("Acme Robotics")


def test_i_want_answer_saves_special_requirements():
    current = _empty_requirements()
    current.update(
        {
            "brand_name": "Acme",
            "industry": "Tech",
            "event_name": "GITEX",
            "location": "Dubai",
            "booth_size": "6x6",
            "open_sides": "2",
            "theme": "Modern & Tech",
            "brand_colors": "blue",
        }
    )
    messages = [
        {
            "role": "assistant",
            "content": (
                "What do you want inside your booth? You can pick several: "
                "Counter / Reception desk / Meeting room / Storage room / "
                "LED screens / Hanging sign / Seating area / Product shelves "
                "(or say none)"
            ),
        }
    ]
    updated = contextual_extract_from_turn(
        messages,
        "I want LED screens and a meeting room",
        current,
    )
    assert updated["special_requirements"] == [
        "I want LED screens and a meeting room"
    ]


def test_i_need_answer_saves_brand_colors():
    current = _empty_requirements()
    current.update(
        {
            "brand_name": "Acme",
            "industry": "Tech",
            "event_name": "GITEX",
            "location": "Dubai",
            "booth_size": "6x6",
            "open_sides": "2",
            "theme": "Modern & Tech",
        }
    )
    messages = [
        {"role": "assistant", "content": "What are your brand colors?"}
    ]
    updated = contextual_extract_from_turn(
        messages,
        "I need deep navy and soft gold accents",
        current,
    )
    assert updated["brand_colors"] == "I need deep navy and soft gold accents"


def test_long_brand_colors_answer_is_kept():
    current = _empty_requirements()
    current.update(
        {
            "brand_name": "Acme",
            "industry": "Tech",
            "event_name": "GITEX",
            "location": "Dubai",
            "booth_size": "6x6",
            "open_sides": "2",
            "theme": "Modern & Tech",
        }
    )
    messages = [
        {"role": "assistant", "content": "What are your brand colors?"}
    ]
    long_answer = (
        "Our primary palette is deep navy with soft gold accents and "
        "a light gray for backgrounds across the booth"
    )
    assert len(long_answer) > 48
    updated = contextual_extract_from_turn(messages, long_answer, current)
    assert updated["brand_colors"] == long_answer


def test_long_slogan_answer_is_kept():
    current = _empty_requirements()
    current.update(
        {
            "brand_name": "Acme",
            "industry": "Tech",
        }
    )
    messages = [
        {
            "role": "assistant",
            "content": "Do you have a slogan or tagline? (or say skip)",
        }
    ]
    long_answer = (
        "Engineering tomorrow's connected experiences for every visitor "
        "who walks our aisle"
    )
    assert len(long_answer) > 48
    updated = contextual_extract_from_turn(messages, long_answer, current)
    assert updated["slogan"] == long_answer


def test_design_starter_still_extracts_hints_only():
    current = _empty_requirements()
    updated = contextual_extract_from_turn(
        [],
        "Design a fancy booth for my tech brand in Dubai",
        current,
    )
    assert updated.get("theme") == "Premium & Luxury"
    assert updated.get("industry") == "Tech"
    assert updated.get("location") == "Dubai"
    # Whole starter sentence must not be dumped into brand_name/slogan.
    assert updated.get("slogan") in (None, "skip")
    assert updated.get("brand_name") != (
        "Design a fancy booth for my tech brand in Dubai"
    )
