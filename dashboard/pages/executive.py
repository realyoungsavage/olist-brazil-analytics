import pandas as pd
import streamlit as st
from .. import data_loader as dl, charts as ch
from ..components import *
from ..calc import monthly_view


def render():
    D = dl.read; src = dl.source_stats()
    seg = D("m2_customer_value_analysis.csv"); cat = D("m6_category_performance.csv"); rs = D("m4_review_score_distribution.csv")
    mt = D("m3_final_metrics.csv"); reg = D("m5_regional_performance.csv"); m = monthly_view(D("m6_monthly_sales_trends.csv"))
    pos = rs[rs.review_score >= 4]; pos_share = 100 * pos.reviews.sum() / rs.reviews.sum()
    ai = mt[mt.method == "Logistic Regression"].iloc[0]
    hero("Turning <mark>data</mark> into business impact",
         "Customer, operational, geographical and AI insights to support better decisions across Brazil.",
         "Illustration: Rio de Janeiro with Christ the Redeemer. Decorative artwork, not a data source.")
    st.markdown('<div class="ask"><span>The guiding question</span><p>How can data analytics and AI help Olist identify its strengths, weaknesses, geographical opportunities and routes to sustainable growth?</p></div>', unsafe_allow_html=True)

    kpi_row([
        dict(value=src["source_orders"], label="Source orders", sub="All orders in the raw orders table, 2016–2018"),
        dict(value=src["delivered_orders"], label="Delivered orders", sub="Basis for sales, regional and monthly analysis"),
        dict(value=cat.sales_brl.sum() / 1e6, decimals=2, prefix="BRL", suffix="M", label="Delivered-item sales", sub="Item prices only, excluding freight; not profit"),
        dict(value=pos_share, decimals=2, suffix="%", label="Positive reviews", sub=f"{pos.reviews.sum():,} of {rs.reviews.sum():,} deduplicated reviews (4–5★)"),
    ], size="lg")
    kpi_row([
        dict(value=reg.customer_state.nunique(), label="Brazilian states", sub="Customer states in the regional analysis"),
        dict(value=int(seg.customers.sum()), label="Segmented customers", sub="Customer segmentation population"),
        dict(value=int(ai.orders), label="AI validation orders", sub="Jan–Feb 2018 hold-out set"),
        dict(value=int(ai.TP), label="Late orders captured by AI", sub=f"Among {int(ai.contacts):,} alerts (simple rule: 66)"),
    ], size="sm")
    with st.expander("Which population does each number describe?"):
        table(pd.DataFrame([
            ["99,441", "All source orders", "Raw orders table"],
            ["96,478", "Delivered orders (monthly, regional and product analysis)", "Geography, sales"],
            ["≈57,317", "Earlier restricted development sample (purchases before March 2018, delivered)", "Early modelling"],
            ["55,523", "Customers in the segmentation population", "Customer analytics"],
            ["98,410", "Deduplicated reviews", "Reviews & NLP"],
            ["13,624", "AI validation orders (Jan–Feb 2018)", "Predictive AI, Decision Lab"],
        ], columns=["Count", "Population", "Used in"]), "population_definitions", download=False)

    section("The business at a glance", "Six views drawn from six different populations. Each topic has its own page.")
    c1, c2 = st.columns([1.7, 1], gap="large")
    with c1: plot(ch.monthly_chart(m), "ex_m")
    with c2: plot(ch.segment_bars(seg), "ex_s")
    c3, c4 = st.columns([1.15, 1], gap="large")
    with c3: plot(ch.category_bars(cat, "sales_brl", 8), "ex_c")
    with c4: plot(ch.review_scores(rs), "ex_rev")
    c5, c6 = st.columns([1, 1.15], gap="large")
    with c5: plot(ch.state_bars(reg, 8), "ex_r")
    with c6: plot(ch.ai_vs_rule(mt), "ex_ai")

    section("The story in three parts")
    top = cat.sort_values("sales_brl", ascending=False).head(3)
    late_pop = D("m4_positive_delivery_comparison.csv").set_index("delivery_status")
    rep = seg[seg.segment == "Repeat Customers"].iloc[0]; rhv = seg[seg.segment == "Recent High-Value"].iloc[0]
    worst = reg[reg.valid_delivery_orders >= 500].sort_values("late_rate_pct", ascending=False).iloc[0]
    story_row("i", "What Olist does well", [
        f"Customers are largely satisfied: <strong>{pos_share:.1f}%</strong> of reviews give four or five stars. Sales are anchored by strong categories — {', '.join(ch.CAT_LABEL(x) for x in top.category)} — and by a valuable group of recent buyers: Recent High-Value customers are {rhv.customer_share_pct:.1f}% of customers but {rhv.value_share_pct:.1f}% of recorded value.",
        f"The market is also concentrated where it counts: São Paulo alone carries {100*reg.revenue_brl.max()/reg.revenue_brl.sum():.0f}% of recorded order payments."])
    story_row("ii", "What needs improvement", [
        f"Late deliveries are the clearest pain point. The positive-review rate is {late_pop.loc['Late','positive_rate_pct']:.1f}% for late orders against {late_pop.loc['On Time','positive_rate_pct']:.1f}% for on-time ones — an association, not proof of cause. Regional gaps are wide: {worst.customer_state} has a {worst.late_rate_pct:.1f}% late rate among states with 500+ delivered orders.",
        f"Repeat purchasing is rare — only {rep.customers:,} customers ({rep.customer_share_pct:.1f}%) bought more than once in the window — and AI alert rates differ widely by state, with deployment effects still unproven."])
    story_row("iii", "Where the business can grow", [
        "The evidence points to retention experiments for repeat and high-value customers, research into regional fulfilment for long routes, and category development around proven performers.",
        "Clearer delivery communication and responsible-AI monitoring complete the picture — each to be piloted and measured by A/B test before any rollout."])
    conclusion("Olist shows real strengths — satisfied customers, strong categories, valuable segments — alongside delivery, regional and retention weaknesses. "
               "AI can help prioritise delivery-risk follow-up (343 versus 66 late orders captured at an equal budget), but the financial benefit rests on assumptions that only a controlled pilot can verify.", "Executive conclusion")
    st.button("Read the twelve key questions →", on_click=goto, args=("Recommendations & Evidence",), key="ex_goto")
