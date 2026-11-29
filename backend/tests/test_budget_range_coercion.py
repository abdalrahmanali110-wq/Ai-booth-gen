"""Regression: summary budget ranges must not become concatenated mega-ints."""

from app.services.consultation_report_service import (
    _coerce_user_budget,
    analyze_budget,
)
from app.services.gemma_service import _sanitize_requirements


def test_coerce_rejects_concatenated_range_digits():
    assert _coerce_user_budget(4_000_090_000) == 0
    assert _coerce_user_budget(90_000_180_000) == 0


def test_coerce_parses_intake_range_strings():
    assert _coerce_user_budget("40,000–90,000 AED") == 70000
    assert _coerce_user_budget("90,000–180,000 AED") == 140000
    assert _coerce_user_budget("Under 40,000 AED") == 35000
    assert _coerce_user_budget("180,000+ AED") == 200000
    assert _coerce_user_budget("flexible") == 0


def test_coerce_keeps_plausible_amounts():
    assert _coerce_user_budget(70000) == 70000
    assert _coerce_user_budget("70000") == 70000
    assert _coerce_user_budget(None) == 0


def test_analyze_budget_survives_concatenated_and_text():
    for raw in (4_000_090_000, "40,000–90,000 AED", "flexible"):
        result = analyze_budget(
            {
                "budget": raw,
                "booth_size": "6x6",
                "theme": "Modern & Tech",
            }
        )
        assert result["sqm"] == 36
        assert isinstance(result["user_budget"], int)
        assert result["user_budget"] <= 5_000_000


def test_sanitize_clears_concatenated_budget():
    cleaned = _sanitize_requirements(
        {"budget": 4_000_090_000, "booth_size": "6x6"}
    )
    assert cleaned["budget"] is None
