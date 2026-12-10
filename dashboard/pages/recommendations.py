import pandas as pd
import streamlit as st
from .. import data_loader as dl, content, validations
from ..components import *


def render():
    page_header("Conclusion · Evidence · Transparency", "Recommendations, <mark>with proof</mark>",
                "What do we recommend, what evidence supports it, and what would make us change our mind?",
                "Every recommendation states its evidence, mechanism, KPI, limits and reversal conditions.")
    t1, t2, t3, t4 = st.tabs(["Recommendations", "The twelve key questions", "Data transparency", "Validation report"])
    with t1:
        for r in content.recommendations():
            with st.expander(r["t"], expanded=False):
                for lab, key in [("Supporting evidence", "evidence"), ("Business interpretation", "interp"), ("Proposed action", "action"), ("Expected mechanism", "mech"), ("KPI", "kpi"), ("Limitations", "lim"), ("We would change this if…", "change")]:
                    st.markdown(f"**{lab}.** {r[key]}")
                st.button(f"See evidence: {r['page']} →", on_click=goto, args=(r["page"],), key=f"rec_{r['t']}")
    with t2:
        st.markdown('<div class="small">Each answer links to the page that holds the evidence.</div>', unsafe_allow_html=True)
        for i, q in enumerate(content.questions(), 1):
            with st.expander(f"{i}. {q['q']}"):
                st.markdown(f"**Answer.** {q['a']}", unsafe_allow_html=True)
                st.markdown(f"**Evidence.** {q['ev']}"); st.markdown(f"**Limitation.** {q['lim']}")
                st.button(f"Open {q['page']} →", on_click=goto, args=(q["page"],), key=f"q_{i}")
    with t3:
        src = dl.source_stats()
        columns_text([
            ("The dataset", [
                f"The Brazilian E-Commerce Public Dataset by Olist (Kaggle v2; CC BY-NC-SA 4.0), anonymised: nine tables, {src['source_orders']:,} orders and {src['delivered_orders']:,} delivered orders.",
                "Development used purchases before 2018-03-01 (training before 2018-01-01, validation January–February 2018); later months were locked and excluded from model development. The geographic and sales summaries cover all delivered orders.",
                "Cleaning: <code>customer_unique_id</code> identifies people, the latest of multiple reviews is kept, and only delivered orders with delivery dates are scored."]),
            ("Methods and assumptions", [
                "<b>Model:</b> Balanced Logistic Regression with time-based validation and a 10% alert budget. <b>NLP:</b> 100 reviews, one annotator, weak labels. <b>Geography:</b> ZIP-prefix coordinates and Haversine straight-line distance, item-weighted.",
                "<b>Finance:</b> BRL 0.50 per contact, BRL 10 per success and 20% effectiveness are assumptions. <b>Reproducibility:</b> the site only reads saved outputs; budget metrics are recomputed from <code>validation_predictions.csv</code>; run <code>tests/test_logic.py</code>."])])
        table(pd.DataFrame([["Observed historical facts", "Counts, rates, sales, reviews"], ["Predictive model outputs", "Risk scores, alerts, precision/recall"], ["Hypothetical economic scenarios", "Net value, break-even"],
                            ["Proposed interventions", "Follow-up, message, A/B test"], ["Untested business hypotheses", "Retention, fulfilment, category growth"]], columns=["Label", "Examples"]), "evidence_labels", download=False)
        callout("Known documentation discrepancies: the two NLP theme files (nlp_complaint_summary, nlp_extended_summary) have different totals and the M4 summary cites 4,882 training reviews; this site uses nlp_extended_summary for themes and labels it as weak labels. "
                "The customer segmentation shows 55,523 customers while the earlier restricted sample has ≈57,317 orders — different populations. Nothing was retrained or altered.", "fact", warn=True)
    with t4:
        res = validations.run_all(); ok = sum(r[2] for r in res)
        st.metric("Checks passed", f"{ok} / {len(res)}")
        table(pd.DataFrame(res, columns=["Area", "Check", "Passed", "Detail"]), "validation_report", download=False)
        st.caption("A passing check suite shows internal consistency with saved outputs; it is not proof of complete analytical correctness.")
