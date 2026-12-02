"""Event dates/names must not be misread as AED budgets."""

from app.services.gemma_service import (
    _parse_budget_amount,
    contextual_extract_from_turn,
)


def test_parse_budget_ignores_quarter_year_chip():
    # Built-in event_date quick reply in frontend/src/utils/intake.js
    assert _parse_budget_amount("Q4 2026") is None


def test_parse_budget_ignores_event_names_with_years():
    assert _parse_budget_amount("GITEX 2026") is None
    assert _parse_budget_amount("Arab Health 2025") is None
    assert _parse_budget_amount("December 2026") is None
    assert _parse_budget_amount("2026") is None


def test_parse_budget_still_reads_real_budgets():
    assert _parse_budget_amount("Under 40,000 AED") == 35000
    assert _parse_budget_amount("40,000–90,000") == 70000
    assert _parse_budget_amount("90k") == 90000
    assert _parse_budget_amount("40 000") == 40000
    assert _parse_budget_amount("50000") == 50000
    assert _parse_budget_amount("180,000+") == 200000


def test_event_date_chip_does_not_poison_budget():
    current = {
        "brand_name": "Acme",
        "industry": "Tech",
        "slogan": "skip",
        "event_name": "GITEX",
        "location": "Dubai",
        "event_date": None,
        "booth_size": None,
        "open_sides": None,
        "theme": None,
        "brand_colors": None,
        "special_requirements": None,
        "budget": None,
    }
    history = [
        {
            "role": "assistant",
            "content": (
                "What's the event date? (optional — say skip if you don't know yet)"
            ),
        }
    ]

    updated = contextual_extract_from_turn(history, "Q4 2026", current)

    assert updated.get("event_date") == "Q4 2026"
    assert updated.get("budget") is None


def test_event_name_with_year_does_not_poison_budget():
    current = {
        "brand_name": "Acme",
        "industry": "Tech",
        "slogan": "skip",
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
    history = [
        {"role": "assistant", "content": "What's the event name?"},
    ]

    updated = contextual_extract_from_turn(history, "GITEX 2026", current)

    assert updated.get("event_name") == "GITEX"
    assert updated.get("budget") is None
