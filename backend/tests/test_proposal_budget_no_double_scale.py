"""Regression: proposal estimated_budget must not re-apply size multipliers."""

from app.services.budget_service import calculate_budget


def test_calculate_budget_scales_raw_supplier_quotes_by_size():
    result = calculate_budget(
        [{"estimated_cost": 100_000}],
        booth_size="9x9",
    )
    # 100000 * 1.7 = 170000; +10% contingency + 5000 graphics + 3000 logistics
    assert result["supplier_costs"] == 170_000
    assert result["contingency_cost"] == 17_000
    assert result["grand_total"] == 170_000 + 5_000 + 3_000 + 17_000


def test_calculate_budget_skips_multiplier_for_size_aware_totals():
    """Pipeline passes analyze_budget totals that are already size-aware."""
    user_budget = 90_000
    result = calculate_budget(
        [{"estimated_cost": user_budget}],
        booth_size=None,
    )
    assert result["supplier_costs"] == 90_000
    assert result["contingency_cost"] == 9_000
    assert result["graphics_cost"] == 5_000
    assert result["logistics_cost"] == 3_000
    assert result["grand_total"] == 90_000 + 5_000 + 3_000 + 9_000
    # Guard against the old bug: 90000 * 1.7 + overhead == 176300
    assert result["grand_total"] != 176_300


def test_pipeline_style_9x9_budget_is_not_inflated_to_176300():
    """Mirrors run_generation_pipeline: size-aware build_cost, no booth_size."""
    build_cost = 90_000  # user_budget for a 9x9 booth
    budget = calculate_budget(
        [{"estimated_cost": build_cost}],
        booth_size=None,
    )
    assert budget["grand_total"] == 107_000
