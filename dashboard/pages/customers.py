import pandas as pd, numpy as np, plotly.graph_objects as go
import streamlit as st
from .. import data_loader as dl
from ..components import *
from ..theme import *


def render():
    seg = dl.read("m2_customer_value_analysis.csv").copy()
    page_header("M2 · Customer segmentation and value", "Who are Olist’s <mark>customers</mark>?",
                "Who are Olist's customers, how do they behave, and which segments offer opportunities for better marketing decisions?",
                "Four behavioural segments built from recency, frequency and spend in the segmentation population.")
    tot = int(seg.customers.sum())
    kpi_row([dict(value=tot, label="Customers segmented", sub="Segmentation population (not the whole market)"),
             dict(value=int(seg[seg.segment == "Repeat Customers"].customers.iloc[0]), label="Repeat customers", sub="More than one purchase in the window"),
             dict(value=seg.total_value.sum() / 1e6, decimals=2, prefix="BRL ", suffix="M", label="Recorded purchase value", sub="Historical value, not lifetime value"),
             dict(value=seg.value_share_pct.max(), decimals=1, suffix="%", label="Largest value share", sub="Inactive / Older segment")])

    section("Explore a segment")
    order = seg.sort_values("customers", ascending=False).segment.tolist()
    pick = st.radio("Segment", ["All customers"] + order, horizontal=True, key="seg_pick", label_visibility="collapsed")
    row = (seg.iloc[0:0] if pick == "All customers" else seg[seg.segment == pick])
    if pick == "All customers":
        n = tot; avg = seg.total_value.sum() / tot; tv = seg.total_value.sum(); rec = np.average(seg.average_recency, weights=seg.customers)
        fr = np.average(seg.average_frequency, weights=seg.customers); cs = 100.0; vs = 100.0
    else:
        r = row.iloc[0]; n, avg, tv, rec, fr, cs, vs = r.customers, r.average_spend, r.total_value, r.average_recency, r.average_frequency, r.customer_share_pct, r.value_share_pct
    r1 = st.columns(4); r2 = st.columns(4)
    cells = [("Customers", f"{n:,.0f}"), ("Average spend", brl(avg)), ("Total recorded value", brl_compact(tv)), ("Customer share", pct(cs, 2)),
             ("Value share", pct(vs, 2)), ("Average recency (days)", f"{rec:.0f}"), ("Average frequency", f"{fr:.2f}")]
    for col, (l, v) in zip(r1 + r2, cells):
        col.metric(l, v)
    st.caption("Definitions (from the segmentation script): population = customers in the development sample (purchases before 1 March 2018); recency = days from last purchase to the 1 March 2018 snapshot; Repeat = 2+ orders; Recent = single purchase within 90 days; High-Value = recent and spend at or above the sample median; Inactive / Older = all others. All-customer recency and frequency are customer-weighted means.")

    c1, c2 = st.columns(2, gap="medium")
    sel = [YELLOW if s == pick else GREEN for s in seg.segment]
    f1 = go.Figure(go.Bar(x=seg.segment, y=seg.customers, marker_color=sel, text=seg.customers.map("{:,}".format), textposition="outside",
        hovertemplate="%{x}<br>%{y:,} customers<extra></extra>")); f1.update_layout(title="Customer segment distribution (customers)")
    with c1: plot(style_fig(f1, 360, False), "cu_dist")
    from ..charts import segment_bars
    with c2: plot(segment_bars(seg), "cu_share")
    c3, c4 = st.columns(2, gap="medium")
    f3 = go.Figure(go.Bar(x=seg.segment, y=seg.average_spend, marker_color=sel, text=seg.average_spend.map("{:,.0f}".format), textposition="outside",
        hovertemplate="%{x}<br>BRL %{y:,.2f}<extra></extra>")); f3.update_layout(title="Average spend per customer (BRL)")
    with c3: plot(style_fig(f3, 360, False), "cu_spend")
    f4 = go.Figure(go.Scatter(x=seg.average_recency, y=seg.average_spend, mode="markers+text", text=seg.segment, textposition="top center",
        marker=dict(size=np.sqrt(seg.customers) / 3, color=sel, line=dict(color=INK, width=1)),
        customdata=np.stack([seg.customers, seg.average_frequency], axis=-1),
        hovertemplate="<b>%{text}</b><br>Recency %{x:.0f} days<br>Avg spend BRL %{y:,.0f}<br>Customers %{customdata[0]:,.0f}<br>Avg frequency %{customdata[1]:.2f}<extra></extra>"))
    f4.update_layout(title="Recency vs spend (bubble size = customers)"); f4.update_xaxes(title="Average recency (days)", range=[-20, 280]); f4.update_yaxes(title="Average spend (BRL)")
    with c4: plot(style_fig(f4, 360, False), "cu_rec")

    rep = seg[seg.segment == "Repeat Customers"].iloc[0]
    f5 = go.Figure(go.Pie(labels=["Single-purchase", "Repeat"], values=[tot - rep.customers, rep.customers], hole=.62, marker_colors=[GREEN, YELLOW], sort=False,
        hovertemplate="%{label}: %{value:,} (%{percent})<extra></extra>"))
    f5.update_layout(title="Repeat vs single-purchase customers", annotations=[dict(text=f"{rep.customer_share_pct:.1f}%<br>repeat", showarrow=False, font=dict(size=15))])
    c5, c6 = st.columns([1, 1.4], gap="medium")
    with c5: plot(style_fig(f5, 340), "cu_rep")
    with c6:
        st.markdown("**Segment comparison table**")
        t = seg[["segment", "customers", "customer_share_pct", "value_share_pct", "value_to_customer_share", "average_spend", "total_value", "average_recency", "average_frequency"]]
        table(t, "m2_segment_comparison", {"customer_share_pct": st.column_config.NumberColumn("Customer %", format="%.2f"), "value_share_pct": st.column_config.NumberColumn("Value %", format="%.2f"),
              "value_to_customer_share": st.column_config.NumberColumn("Value ÷ customer share", format="%.2f"), "average_spend": st.column_config.NumberColumn("Avg spend", format="%.2f"),
              "total_value": st.column_config.NumberColumn("Total value", format="%.0f"), "average_recency": st.column_config.NumberColumn("Recency", format="%.0f"),
              "average_frequency": st.column_config.NumberColumn("Frequency", format="%.2f")})
    callout("Time and state filters are not offered on this page: the saved segment tables are aggregated and contain no date or state dimension, so any such filter would not change the numbers.", "hypothesis")
    insight_triplet(
        [f"Repeat customers are {rep.customer_share_pct:.1f}% of customers but {rep.value_share_pct:.1f}% of recorded value (ratio {rep.value_to_customer_share:.2f}).",
         "Recent High-Value customers over-index on value (ratio 1.50); Recent Standard customers under-index (0.38).",
         "Nearly all customers purchased once: observed repeat purchasing is low."],
        ["Loyalty and reactivation tests for Inactive / Older customers (64% of customers).", "Personalised offers and cross-selling for Recent High-Value customers.", "Retention experiments aimed at converting Recent Standard buyers to second purchases."],
        ["Historical value is not lifetime value or a forecast.", "A low repeat rate partly reflects a short observation window.", "This is one marketplace’s slice, not the Brazilian e-commerce market; no external benchmark is used."])
