import numpy as np, pandas as pd, plotly.graph_objects as go
import streamlit as st
from .. import data_loader as dl, charts as ch
from ..components import *
from ..theme import *

THEME_LABEL = lambda s: str(s).replace("_", " ").title()


def render():
    page_header("M4 · Customer feedback intelligence", "What customers <mark>say</mark>",
                "What do Olist customers say, what does the business do well, and how can NLP help identify important problems?",
                "Positive experiences first, then complaints, then how well three NLP methods find complaint themes.")
    rs = dl.read("m4_review_score_distribution.csv"); dv = dl.read("m4_positive_delivery_comparison.csv").set_index("delivery_status")
    cmp_ = dl.read("m4_three_method_comparison.csv"); cats = dl.read("m4_three_method_categories.csv")
    tot = int(rs.reviews.sum()); posn = int(rs[rs.review_score >= 4].reviews.sum()); neg = rs[rs.review_score <= 2].reviews.sum()
    kpi_row([dict(value=tot, label="Deduplicated reviews", sub="One review per order"), dict(value=100 * posn / tot, decimals=2, suffix="%", label="Positive (4–5★)", sub=f"{posn:,} reviews"),
             dict(value=100 * neg / tot, decimals=2, suffix="%", label="Negative (1–2★)", sub=f"{int(neg):,} reviews"), dict(value=cmp_.micro_f1.max(), decimals=4, label="Best NLP micro-F1", sub="TF-IDF + LR, 100-review sample")])
    t1, t2, t3, t4, t5 = st.tabs(["Satisfaction", "NLP performance", "Complaint themes", "Review evidence", "Annotation & limits"])
    with t1:
        a, b = st.columns(2, gap="medium")
        with a: plot(ch.review_scores(rs), "rv_scores")
        f = go.Figure(go.Bar(x=["On time", "Late"], y=[dv.loc["On Time", "positive_rate_pct"], dv.loc["Late", "positive_rate_pct"]], marker_color=[GREEN, RISK],
            text=[f"{dv.loc['On Time','positive_rate_pct']:.2f}%", f"{dv.loc['Late','positive_rate_pct']:.2f}%"], textposition="outside",
            customdata=[dv.loc["On Time", "reviewed_orders"], dv.loc["Late", "reviewed_orders"]], hovertemplate="%{x}<br>%{y:.2f}% positive<br>%{customdata:,} reviewed orders<extra></extra>"))
        f.update_layout(title="Positive-review rate by delivery status"); f.update_yaxes(range=[0, 100], title="% positive (4–5★)")
        with b: plot(style_fig(f, 340, False), "rv_del")
        callout(f"Positive reviews: {100*posn/tot:.2f}% · neutral (3★): {100*rs[rs.review_score==3].reviews.iloc[0]/tot:.2f}% · negative: {100*neg/tot:.2f}%. Late orders average {dv.loc['Late','avg_score']:.2f}★ vs {dv.loc['On Time','avg_score']:.2f}★ on time. "
                "This is an <b>observational association</b>: late orders may also differ in product, region or seller. Delivery is not proven to cause the rating gap.", "fact")
    with t2:
        f = go.Figure()
        for col, lab, c in [("micro_precision", "Micro precision", BLUE), ("micro_recall", "Micro recall", YELLOW), ("micro_f1", "Micro F1", GREEN), ("macro_f1", "Macro F1", GREEN2)]:
            f.add_bar(x=cmp_.method, y=cmp_[col], name=lab, marker_color=c, text=cmp_[col].map("{:.3f}".format), textposition="outside")
        f.update_layout(barmode="group", title="Three NLP methods on 100 human-labelled validation reviews"); f.update_yaxes(range=[0, 0.8])
        plot(style_fig(f, 380), "rv_cmp")
        table(cmp_, "m4_three_method_comparison", {c: st.column_config.NumberColumn(format="%.4f") for c in ["micro_precision", "micro_recall", "micro_f1", "macro_f1", "exact_match"]})
        columns_text([
            ("Rule-based", ["Keyword patterns such as “não recebi”. Transparent, but it misses paraphrases. Micro-F1 0.4552."]),
            ("TF-IDF + Logistic Regression", ["Character n-gram features, trained on weak rule-generated labels from 4,882 negative training reviews. The best result: 0.5625."]),
            ("Semantic similarity", ["Multilingual MiniLM sentence embeddings with a fixed 0.55 cosine threshold, not tuned. The weakest: 0.1644."])])
        m = st.selectbox("Per-theme detail", ["All methods"] + sorted(cats.method.unique()), key="nlp_method")
        d = cats if m == "All methods" else cats[cats.method == m]
        d = d[d.human_support > 0]
        pv = d.pivot_table(index="theme", columns="method", values="f1")
        h = go.Figure(go.Heatmap(z=pv.values, x=pv.columns, y=[THEME_LABEL(i) for i in pv.index], colorscale=[[0, "#FFF"], [1, GREEN]], zmin=0, zmax=1, text=np.round(pv.values, 2), texttemplate="%{text}",
            hovertemplate="%{y} · %{x}<br>F1 %{z:.2f}<extra></extra>")); h.update_layout(title="F1 by complaint theme (themes with ≥1 human-labelled example)")
        plot(style_fig(h, 340, False), "rv_heat")
        st.caption("Themes with 1–2 human examples (shipping cost, misleading listing) are shown but cannot be assessed reliably.")
    with t3:
        ext = dl.read_opt("nlp_extended_summary.csv")
        if ext is None: st.info("nlp_extended_summary.csv not found.")
        else:
            hide = st.checkbox("Hide 'unclassified'", True, key="nlp_hide")
            d = ext[ext.theme != "unclassified"] if hide else ext
            d = d.sort_values("reviews")
            f = go.Figure(go.Bar(y=d.theme.map(THEME_LABEL), x=d.reviews, orientation="h", marker_color=GREEN, customdata=d.share_pct, hovertemplate="%{y}: %{x:,} reviews (%{customdata:.1f}% of labelled negative reviews)<extra></extra>"))
            f.update_layout(title="Complaint themes in labelled negative reviews (rule/weak labels)"); f.update_yaxes(showgrid=False); plot(style_fig(f, 400, False), "rv_themes")
            st.caption(f"Total labelled negative reviews in this file: {int(ext.reviews.sum()):,}; unclassified share {ext[ext.theme=='unclassified'].share_pct.iloc[0]:.1f}%. Themes are weak labels, not verified counts. Non-delivery (“did not receive”) is the dominant recognised theme.")
        bg = dl.read_opt("nlp_negative_bigrams.csv")
        if bg is not None:
            with st.expander("Most frequent negative-review word pairs (Portuguese, accents removed)"):
                table(bg.head(15), "nlp_negative_bigrams", download=False)
    with t4:
        aud = dl.read_opt("nlp_manual_audit_sample.csv")
        if aud is None: st.info("Audit sample not found.")
        else:
            st.markdown("Real review excerpts from the project’s manual audit sample (Portuguese, unedited; no quotations are invented). Pick a theme.")
            th = st.radio("Theme", [c for c in aud.sample_category.unique()], horizontal=True, format_func=THEME_LABEL, key="quote_theme")
            d = aud[(aud.sample_category == th) & (aud.review_comment_message.str.len() < 160)].head(5)
            for r in d.itertuples():
                st.markdown(f'<div class="callout">“{esc(str(r.review_comment_message).replace(chr(13)," ").replace(chr(10)," "))}” <span class="small">— {r.review_score}★, auto-labelled <b>{THEME_LABEL(r.sample_category)}</b></span></div>', unsafe_allow_html=True)
            st.caption("Themes shown are the automatic labels, not human-verified; ‘unclassified’ reviews often describe real problems (e.g. tracking failures) the rules miss.")
        callout("Does it change the decision? Yes, in emphasis: delivery-related complaints (not received, late, tracking) dominate, supporting a delivery-focused pilot — but customers also report wrong or damaged items and unanswered support requests that delivery AI will not fix.", "fact")
    with t5:
        columns_text([
            ("Human annotation", [
                "One human annotator labelled 100 validation reviews with multi-label complaint themes. No human–human agreement (Cohen’s kappa) is available, and an earlier AI-assisted pass is not an independent second rater.",
                "The result is therefore not a fully adjudicated gold standard."]),
            ("NLP limitations", [
                "Brazilian Portuguese slang, abbreviations and sarcasm are hard for all three methods. Training labels came from rules (weak supervision), and only 100 reviews were used for evaluation; rare themes have zero to two examples.",
                "False classifications are likely, human review is needed, and none of the methods is production-ready."])])
    insight_triplet(["Three in four reviews are positive.", "Late orders have a far lower positive rate (34.6% vs 82.8%).", "TF-IDF + LR is the best of three methods on this small sample."],
        ["Prioritise delivery complaints for operational review.", "Use NLP to triage, with humans confirming uncertain cases.", "Invest in a larger independently labelled set."],
        ["Observational association only.", "100 reviews, one annotator.", "Weak labels and unclassified majority limit theme counts."])
