import numpy as np, pandas as pd, plotly.graph_objects as go
import streamlit as st
from sklearn.metrics import roc_auc_score, average_precision_score
from .. import data_loader as dl
from ..components import *
from ..theme import *
from ..calc import budget_to_alerts, wilson


@st.cache_data(show_spinner=False)
def _auc():
    p = dl.read("validation_predictions.csv")
    return (roc_auc_score(p.late_target, p.model_score), average_precision_score(p.late_target, p.model_score),
            roc_auc_score(p.late_target, p.rule_score), average_precision_score(p.late_target, p.rule_score))


def render():
    page_header("M3 · Delivery-risk prediction", "Can AI beat a <mark>simple rule</mark>?",
                "Can AI identify late deliveries more effectively than a simple business rule when both operate under the same alert budget?",
                "Balanced Logistic Regression ranks orders by delivery risk; the business can only act on a limited number of alerts.")
    mt = dl.read("m3_final_metrics.csv").set_index("method"); ai, ru = mt.loc["Logistic Regression"], mt.loc["Simple Rule"]
    kpi_row([dict(value=int(ai.orders), label="Validation orders", sub="Purchases Jan–Feb 2018 (hold-out)"), dict(value=int(ai.TP), label="Late orders captured by AI", sub=f"Simple rule: {int(ru.TP)} at the same budget"),
             dict(value=100 * ai.precision, decimals=2, suffix="%", label="AI precision", sub=f"Rule: {100*ru.precision:.2f}% · 95% CI {100*ai.precision_ci_lower:.1f}–{100*ai.precision_ci_upper:.1f}%"),
             dict(value=100 * ai.recall, decimals=2, suffix="%", label="AI recall", sub=f"Rule: {100*ru.recall:.2f}%")])
    t1, t2, t3, t4, t5, t6 = st.tabs(["Model overview", "Model vs baseline", "Evaluation", "Explainability", "Budget explorer", "Responsible AI"])
    with t1:
        columns_text([
            ("Target and design", [
                "The model predicts whether an order will be delivered later than its estimated delivery date. It uses <b>eight inputs</b> — purchase month, weekday, promised delivery days, product value, freight value, item count, customer state and main category — expanded to <b>105</b> transformed features by one-hot encoding.",
                "It is trained on purchases before 2018-01-01 and validated on January–February 2018. Only information available at purchase time is used: no delivery outcomes or review data enter the model, and a separate temporal-leakage check was run.",
                "Because only 11.1% of validation orders are late, the model uses balanced class weights. The alert budget — 10% of orders, or 1,363 — is a capacity assumption, not an optimum."]),
            ("Why Logistic Regression", [
                "Its coefficients are transparent and easy to inspect, and it is fast to score and simple to monitor.",
                "A separate comparison found that an <b>unweighted</b> model had a better Brier score and slightly stronger ranking; the two versions are reported separately, and this page uses the Balanced model.",
                "Balanced scores overestimate absolute risk, so treat them as <b>rankings, not probabilities</b>."])])
    with t2:
        m = pd.DataFrame({"Measure": ["Alerts", "True positives", "False positives", "False negatives", "Precision", "Recall", "Lift"],
            "Logistic Regression": [int(ai.contacts), int(ai.TP), int(ai.FP), int(ai.FN), f"{100*ai.precision:.2f}%", f"{100*ai.recall:.2f}%", f"{ai.lift:.2f}×"],
            "Simple Rule": [int(ru.contacts), int(ru.TP), int(ru.FP), int(ru.FN), f"{100*ru.precision:.2f}%", f"{100*ru.recall:.2f}%", f"{ru.lift:.2f}×"]}).astype(str)
        a, b = st.columns([1.2, 1], gap="medium")
        f = go.Figure()
        for lab, k, col in [("True positives", "TP", GREEN), ("False positives", "FP", YELLOW), ("False negatives (missed)", "FN", RISK)]:
            f.add_bar(x=["Logistic Regression", "Simple Rule"], y=[ai[k], ru[k]], name=lab, marker_color=col, text=[int(ai[k]), int(ru[k])], textposition="outside")
        f.update_layout(barmode="group", title="Outcomes at an identical budget of 1,363 alerts")
        with a: plot(style_fig(f, 380), "ai_cmp")
        with b: table(m, "m3_model_vs_rule", download=False)
        callout(f"Each false alert costs a contact; each missed late order is a customer who gets no early follow-up. At this budget the model wastes {int(ai.FP):,} alerts and misses {int(ai.FN):,} late orders, versus {int(ru.FP):,} and {int(ru.FN):,} for the rule. "
                "Lift &lt; 1 for the rule means it does worse than random selection. A different rule baseline (long-window rule) captured 83 in earlier robustness tests — baselines must not be mixed.", "model")
    with t3:
        ra, pa, rr, pr = _auc()
        k = st.columns(4); k[0].metric("ROC-AUC (model)", f"{ra:.3f}"); k[1].metric("PR-AUC (model)", f"{pa:.3f}", help=f"Base rate {1512/13624:.3f}")
        k[2].metric("ROC-AUC (rule)", f"{rr:.3f}"); k[3].metric("PR-AUC (rule)", f"{pr:.3f}")
        st.caption("AUC values are recomputed here from the saved validation scores (not stored in the original metrics file).")
        rob = dl.read_opt("robustness_check.csv"); cal = dl.read_opt("model_calibration.csv"); mon = dl.read_opt("monthly_model_performance.csv")
        c1, c2 = st.columns(2, gap="medium")
        if rob is not None:
            f = go.Figure()
            for meth, col in [("model_score", GREEN), ("short_window_rule", YELLOW), ("long_window_rule", BLUE)]:
                d = rob[rob.method == meth]; f.add_bar(x=d.budget_pct.astype(int).astype(str) + "%", y=d.late_captured, name=meth.replace("_", " "), marker_color=col)
            f.update_layout(barmode="group", title="Robustness: late orders captured at 5 / 10 / 20% budgets"); f.update_xaxes(title="Alert budget")
            with c1: plot(style_fig(f, 340), "ai_rob")
        if cal is not None:
            f = go.Figure(); f.add_bar(x=cal.risk_group, y=cal.predicted_risk, name="Mean model score", marker_color=YELLOW); f.add_bar(x=cal.risk_group, y=cal.actual_late_rate, name="Actual late rate", marker_color=GREEN)
            f.update_layout(barmode="group", title="Calibration by risk decile (10 = highest risk)"); f.update_xaxes(title="Risk decile")
            with c2: plot(style_fig(f, 340), "ai_cal")
            st.caption("Ranking works (actual late rate rises from 2.8% to 25.2% across deciles) but scores overstate absolute risk — they are not calibrated probabilities.")
        if mon is not None:
            table(mon[["month", "orders", "late_orders", "late_rate_pct", "warnings", "late_captured", "precision_at_10pct", "recall_at_10pct"]], "monthly_model_performance", download=False)
            st.caption("Precision differs sharply between January and February 2018 — performance varies by period and must be monitored.")
    with t4:
        co = dl.read("m3_feature_coefficients.csv").copy()
        co["group"] = np.where(co.feature.str.startswith("numeric"), "Numeric inputs", np.where(co.feature.str.contains("customer_state"), "Customer state", "Product category"))
        co["label"] = co.feature.str.replace("categorical__customer_state_", "State: ").str.replace("categorical__main_category_", "Category: ").str.replace("numeric__", "").str.replace("_", " ")
        g = st.radio("Feature group", ["All", "Numeric inputs", "Customer state", "Product category"], horizontal=True, key="coef_g")
        n = st.slider("Features shown per direction", 5, 20, 10, key="coef_n")
        d = co if g == "All" else co[co.group == g]
        d = pd.concat([d.nlargest(n, "coefficient"), d.nsmallest(n, "coefficient")]).drop_duplicates("feature").sort_values("coefficient")
        f = go.Figure(go.Bar(y=d.label, x=d.coefficient, orientation="h", marker_color=[RISK if v > 0 else GREEN for v in d.coefficient],
            hovertemplate="%{y}<br>coefficient %{x:.3f}<extra></extra>")); f.update_layout(title="Logistic-regression coefficients (red = higher predicted late odds, green = lower)")
        f.update_yaxes(showgrid=False); plot(style_fig(f, 120 + 22 * len(d), False), "ai_coef")
        callout("Coefficients describe <b>associations inside the fitted model</b>, not causes. Numeric inputs are standardised, but one-hot state and category coefficients are relative to omitted baselines and depend on how many orders each level has, so sizes are <b>not</b> universally comparable across groups. "
                "Rare levels (e.g. RR with only 41 delivered orders in total) can have large, unstable coefficients. Promised delivery days has the largest numeric coefficient (negative: longer promises, fewer late flags).", "model", warn=True)
        table(co.sort_values("absolute_coefficient", ascending=False)[["feature", "group", "coefficient", "direction"]], "m3_feature_coefficients", height=280)
    with t5:
        st.markdown("Move the budget: every figure is **recomputed from the 13,624 saved validation scores and true labels** by ranking orders and counting — no extrapolation.")
        n = 13624; pct_b = st.slider("Alert budget (% of validation orders)", 1.0, 30.0, 10.0, 0.5, key="ai_budget")
        k = budget_to_alerts(pct_b, n); mR, rR = dl.ranking("model_score").at(k), dl.ranking("rule_score").at(k)
        c = st.columns(5)
        for col, (l, v, dlt) in zip(c, [("Alerts", f"{k:,}", None), ("Late captured", f"{mR['tp']:,}", f"{mR['tp']-rR['tp']:+,} vs rule"), ("Precision", f"{100*mR['precision']:.1f}%", f"{100*(mR['precision']-rR['precision']):+.1f} pts"),
                                       ("Recall", f"{100*mR['recall']:.1f}%", f"{100*(mR['recall']-rR['recall']):+.1f} pts"), ("False positives", f"{mR['fp']:,}", None)]):
            col.metric(l, v, dlt)
        ks = np.unique(np.linspace(100, int(0.3 * n), 60).astype(int)); cm = dl.ranking("model_score").curve(ks); cr = dl.ranking("rule_score").curve(ks)
        f = go.Figure(); f.add_scatter(x=cm.budget_pct, y=cm.tp, name="Logistic Regression", line=dict(color=GREEN, width=3)); f.add_scatter(x=cr.budget_pct, y=cr.tp, name="Simple rule", line=dict(color=YELLOW, width=3))
        f.add_vline(x=100 * k / n, line_dash="dot", line_color=INK); f.update_layout(title="Late orders captured as the alert budget grows"); f.update_xaxes(title="Alert budget (% of orders)", ticksuffix="%"); f.update_yaxes(title="True positives")
        plot(style_fig(f, 360), "ai_budget_chart")
        uq = dl.alerted_unique_customers("model_score", k)
        st.caption(f"Alerts are on <b>orders</b>, not people" + (f"; the top-{k:,} model alerts belong to {uq:,} unique customers." if uq else ".") , unsafe_allow_html=True)
        table(pd.DataFrame({"Measure": ["Alerts", "True positives", "False positives", "False negatives", "Precision", "Recall"],
            "Model": [mR["alerts"], mR["tp"], mR["fp"], mR["fn"], round(mR["precision"], 4), round(mR["recall"], 4)], "Rule": [rR["alerts"], rR["tp"], rR["fp"], rR["fn"], round(rR["precision"], 4), round(rR["recall"], 4)]}), "budget_explorer", download=True)
        st.caption("Ties in score are broken by file order (4 duplicate model scores, 73 duplicate rule scores); this reproduces the saved 343 and 66 at 1,363 alerts.")
    with t6:
        columns_text([
            ("What can go wrong", [
                "<b>False alerts.</b> Three of four alerts at the 10% budget are not late orders, so messages must never alarm customers. <b>Missed delays.</b> About 77% of late orders receive no alert.",
                "<b>Leakage.</b> Every input must exist at the moment the alert is generated. <b>Regional disparity.</b> Alert rates range from 0.2% (MG) to 48.6% (BA); see the Decision Lab.",
                "<b>Drift.</b> Precision moved from 13.6% in January to 33.4% in February 2018. <b>Capacity.</b> Alerts only help if operations can act on them."]),
            ("Safeguards", [
                "A human reviews the alert list and the message wording, and performance is monitored by state and by month.",
                "Scores are recalibrated before any probability is shown to staff, a randomised pilot precedes any claim of benefit, and rollback criteria are agreed in advance."])])
