"""Interaction tests using Streamlit's AppTest (no browser). Run: python tests/test_app.py   or   python -m pytest tests -q
Each test drives real widgets and compares the displayed numbers with values recomputed from the CSV files."""
import sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
import pandas as pd
from streamlit.testing.v1 import AppTest
from dashboard.components import PAGES
from dashboard import data_loader as dl
from dashboard.calc import economics

A = ROOT / "artifacts"

def app(page):
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=120)
    at.session_state["nav"] = page
    return at.run()

def metrics(at): return {m.label: m.value for m in at.metric}
def no_exc(at, where=""): assert not at.exception, f"{where}: {[e.value for e in at.exception]}"

def test_all_pages_render():
    for p in PAGES:
        at = app(p); no_exc(at, p)

def test_nav_buttons_switch_pages():
    at = app(PAGES[0])
    at.sidebar.button(key="nav_3").click().run(); no_exc(at)
    assert at.session_state["nav"] == PAGES[3]

def test_customers_segment_selection():
    seg = pd.read_csv(A / "m2_customer_value_analysis.csv").set_index("segment")
    at = app("Customer Analytics")
    assert metrics(at)["Customers"] == "55,523"
    for s in seg.index:
        at.radio(key="seg_pick").set_value(s).run(); no_exc(at, s); m = metrics(at)
        assert m["Customers"] == f"{seg.loc[s,'customers']:,.0f}", s
        assert m["Average spend"] == f"BRL {seg.loc[s,'average_spend']:,.2f}"
        assert m["Customer share"] == f"{seg.loc[s,'customer_share_pct']:.2f}%"
        assert m["Value share"] == f"{seg.loc[s,'value_share_pct']:.2f}%"

def test_sales_filters():
    mo = pd.read_csv(A / "m6_monthly_sales_trends.csv"); cat = pd.read_csv(A / "m6_category_performance.csv")
    at = app("Sales & Business Performance")
    at.select_slider(key="sales_range").set_value(("2017-01", "2017-12")).run(); no_exc(at)
    sub = mo[(mo.month >= "2017-01") & (mo.month <= "2017-12")]
    assert any(f"{len(sub)} months selected · {int(sub.orders.sum()):,} delivered orders" in c.value for c in at.caption)
    for k in ("orders", "avg_order_payment_brl", "total_payments_brl"):
        at.radio(key="sales_metric").set_value(k).run(); no_exc(at, k)
    at.slider(key="cat_min").set_value(1000).run(); no_exc(at)
    kept = (cat.items_sold >= 1000).sum()
    assert any(f"Shown categories: {kept} of 74" in c.value for c in at.caption)
    at.selectbox(key="sel_state").set_value("SP").run(); no_exc(at)
    sel = pd.read_csv(A / "m6_seller_performance.csv"); s = sel[sel.seller_state == "SP"]
    assert metrics(at)["Sellers"] == f"{len(s):,}"

def test_geography_metric_and_state():
    reg = pd.read_csv(A / "m5_regional_performance.csv").set_index("customer_state")
    at = app("Geographical Analysis"); no_exc(at)
    for k in ("orders", "customers", "revenue_brl", "avg_order_value_brl", "late_rate_pct"):
        at.radio(key="geo_metric").set_value(k).run(); no_exc(at, k)
    at.selectbox(key="geo_state").set_value("RJ").run(); no_exc(at)
    assert metrics(at)["Orders"] == f"{reg.loc['RJ','orders']:,.0f}"
    assert metrics(at)["Late-delivery rate"] == f"{reg.loc['RJ','late_rate_pct']:.2f}%"

def test_budget_explorer_recomputes():
    p = pd.read_csv(A / "validation_predictions.csv")
    at = app("Predictive AI")
    for pct in (5.0, 10.0, 20.0):
        at.slider(key="ai_budget").set_value(pct).run(); no_exc(at, str(pct))
        import math; k = math.ceil(round(pct / 100 * len(p), 6))
        tp = int(dl.ranking("model_score").at(k)["tp"])
        assert metrics(at)["Late captured"] == f"{tp:,}", pct
    at.slider(key="ai_budget").set_value(10.0).run()
    assert metrics(at)["Late captured"] == "343" and metrics(at)["Alerts"] == "1,363"
    for g in ("Numeric inputs", "Customer state", "Product category", "All"):
        at.radio(key="coef_g").set_value(g).run(); no_exc(at, g)

def test_simulator_economics():
    at = app("Business Decision Lab"); no_exc(at); m = metrics(at)
    assert m["Net value (model)"] == "BRL 4.50"
    for bud, cost, val, eff in [(10.0, .5, 10.0, 20), (5.0, .25, 20.0, 10), (15.0, 1.0, 5.0, 50), (10.0, 0.0, 0.0, 20)]:
        at.slider(key="lab_budget").set_value(bud); at.number_input(key="lab_cost").set_value(cost)
        at.number_input(key="lab_val").set_value(val); at.slider(key="lab_eff").set_value(eff); at.run(); no_exc(at)
        import math; k = math.ceil(round(bud / 100 * 13624, 6)); cap = dl.ranking("model_score").at(k)["tp"]
        e = economics(cap, k, eff / 100, val, cost); m = metrics(at)
        assert m["Net value (model)"] == f"BRL {e['net']:,.2f}", (bud, cost, val, eff)
        assert m["Contacts"] == f"{k:,}"
    # save + clear scenario
    at.button(key="lab_save").click().run(); assert len(at.session_state["scenarios"]) == 1
    at.selectbox(key="fair_state").set_value("SP").run(); no_exc(at)

def test_reviews_and_recommendations():
    at = app("Customer Reviews & NLP"); no_exc(at)
    at.radio(key="quote_theme").set_value(at.radio(key="quote_theme").options[1]).run(); no_exc(at)
    at.selectbox(key="nlp_method").set_value("rule_based" if "rule_based" in at.selectbox(key="nlp_method").options else at.selectbox(key="nlp_method").options[1]).run(); no_exc(at)
    at = app("Recommendations & Evidence"); no_exc(at)
    import re
    qs = [e for e in at.expander if re.match(r"^\d+\. ", e.label)]
    assert len(qs) == 12, len(qs)
    assert "29 / 29" in metrics(at).get("Checks passed", "")

if __name__ == "__main__":
    fails = 0
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            try: f(); print("PASS", n)
            except Exception as e: fails += 1; import traceback; print("FAIL", n); traceback.print_exc()
    sys.exit(1 if fails else 0)
