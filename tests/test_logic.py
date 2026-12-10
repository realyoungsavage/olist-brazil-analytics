"""Run: python -m pytest tests -q   (needs only pandas/numpy; no Streamlit or Plotly)."""
from dashboard import validations, calc

def test_all_validations_pass():
    failed = [c for c in validations.run_all() if not c[2] and not c[1].startswith("Optional")]
    assert not failed, failed

def test_economics_edge_cases():
    assert calc.economics(0, 10, .2, 10, .5)["break_even"] is None
    assert calc.economics(343, 1363, .2, 10, .5)["net"] == 4.5

def test_budget_to_alerts():
    assert calc.budget_to_alerts(10, 13624) == 1363
