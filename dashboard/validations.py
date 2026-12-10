"""Internal data-validation suite. Each check returns (area, check, passed, detail)."""
from __future__ import annotations
import numpy as np
import pandas as pd
from . import data_loader as dl
from .calc import budget_to_alerts, economics

Check = tuple


def run_all() -> list[Check]:
    res: list[Check] = []
    add = lambda area, name, ok, detail="": res.append((area, name, bool(ok), str(detail)))

    miss = dl.missing_files()
    add("Files", f"All {len(dl.REQUIRED)} required artifacts exist", not miss, "missing: " + ", ".join(miss) if miss else "ok")
    if miss:
        return res
    for f in dl.OPTIONAL:
        if not (dl.ART / f).exists():
            add("Files", f"Optional file {f}", False, "absent - related panel is hidden")

    seg = dl.read("m2_customer_value_analysis.csv"); sg = dl.read("segments.csv")
    add("Customers", "Segments total 55,523 customers", seg.customers.sum() == 55523, seg.customers.sum())
    add("Customers", "Customer shares sum to 100%", abs(seg.customer_share_pct.sum() - 100) < 1e-6)
    add("Customers", "Value shares sum to 100%", abs(seg.value_share_pct.sum() - 100) < 1e-6)
    add("Customers", "segments.csv agrees with m2 file", np.allclose(sg.set_index("segment").total_value.sort_index(), seg.set_index("segment").total_value.sort_index()))

    m = dl.read("m6_monthly_sales_trends.csv"); cat = dl.read("m6_category_performance.csv"); sel = dl.read("m6_seller_performance.csv")
    src = dl.source_stats()
    add("Sales", "Monthly delivered orders = delivered orders in source (96,478)", m.orders.sum() == src["delivered_orders"], f"{m.orders.sum()} vs {src['delivered_orders']}")
    add("Sales", "74 categories", len(cat) == 74, len(cat))
    add("Sales", "2,970 sellers", len(sel) == 2970, len(sel))
    add("Sales", "Category sales total = seller sales total (item prices)", abs(cat.sales_brl.sum() - sel.sales_brl.sum()) < 1, f"{cat.sales_brl.sum():,.2f}")
    add("Sales", "Peak month by payments = 2017-11", m.loc[m.total_payments_brl.idxmax(), "month"] == "2017-11")

    reg = dl.read("m5_regional_performance.csv"); geo = dl.read("m5_geolocation_clean.csv")
    d = dl.read("m5_distance_groups.csv"); so = dl.read("m5_same_vs_other_state.csv")
    add("Geography", "27 states in regional table", reg.customer_state.nunique() == 27)
    add("Geography", "Regional orders sum to delivered orders", reg.orders.sum() == src["delivered_orders"], reg.orders.sum())
    add("Geography", "Geolocation ZIP prefixes unique", geo.geolocation_zip_code_prefix.is_unique)
    add("Geography", "Distance groups items = same/other-state items", d["items"].sum() == so["items"].sum(), f"{d['items'].sum()} / {so['items'].sum()}")

    p = dl.read("validation_predictions.csv"); mt = dl.read("m3_final_metrics.csv")
    add("AI", "13,624 unique validation orders", len(p) == 13624 and p.order_id.is_unique)
    add("AI", "1,512 late orders in validation", int(p.late_target.sum()) == 1512)
    add("AI", "10% budget = 1,363 alerts", budget_to_alerts(10, len(p)) == 1363)
    for name, col, label in [("Logistic Regression", "model_score", "model"), ("Simple Rule", "rule_score", "rule")]:
        r = dl.ranking(col).at(1363); row = mt[mt.method == name].iloc[0]
        add("AI", f"{label}: recomputed TP/FP/FN/TN match saved metrics",
            (r["tp"], r["fp"], r["fn"], r["tn"]) == (row.TP, row.FP, row.FN, row.TN), f"{r['tp']} TP vs {row.TP}")
        add("AI", f"{label}: confusion matrix sums to 13,624", r["tp"] + r["fp"] + r["fn"] + r["tn"] == 13624)
    add("AI", "Coefficients: 105 transformed features", len(dl.read("m3_feature_coefficients.csv")) == 105, len(dl.read("m3_feature_coefficients.csv")))

    fair = dl.read("m7_regional_fairness.csv")
    add("Fairness", "State orders sum to 13,624", fair.orders.sum() == 13624)
    add("Fairness", "State late orders sum to 1,512", fair.actual_late.sum() == 1512)
    add("Fairness", "State alerts sum to 1,363; TP to 343", (fair.alerts.sum(), fair.true_positives.sum()) == (1363, 343))

    sc = dl.read("m7_business_scenarios.csv"); bad = 0
    for _, r in sc.iterrows():
        e = economics(int(r.targeted_late_orders), int(r.contacts), r.effectiveness_pct / 100, 10.0, 0.5)
        bad += abs(e["net"] - r.net_value_brl) > 0.01
    add("Economics", "Calculator reproduces every row of m7_business_scenarios.csv", bad == 0, f"{len(sc)} rows, {bad} mismatches")
    e = economics(343, 1363, 0.20, 10, 0.5)
    add("Economics", "Baseline: net +4.50 and break-even 19.87%", abs(e["net"] - 4.5) < 1e-9 and round(100 * e["break_even"], 2) == 19.87)
    add("Economics", "Break-even handles zero denominator", economics(0, 100, .2, 10, .5)["break_even"] is None)

    rs = dl.read("m4_review_score_distribution.csv")
    add("Reviews", "98,410 reviews; 75,917 positive (77.14%)", rs.reviews.sum() == 98410 and rs[rs.review_score >= 4].reviews.sum() == 75917)
    return res
