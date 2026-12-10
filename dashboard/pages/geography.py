import numpy as np, pandas as pd, plotly.graph_objects as go
from plotly.colors import sample_colorscale
from plotly.subplots import make_subplots
import streamlit as st
from .. import data_loader as dl
from ..components import *
from ..theme import *

METRICS = {"orders": ("Order count", GREEN_SCALE, "{:,.0f}"), "customers": ("Unique customers", GREEN_SCALE, "{:,.0f}"),
           "revenue_brl": ("Recorded order payments (BRL)", GREEN_SCALE, "{:,.0f}"), "avg_order_value_brl": ("Avg payment per order (BRL)", GREEN_SCALE, "{:,.2f}"),
           "late_rate_pct": ("Late-delivery rate (%)", RISK_SCALE, "{:.2f}")}


def scale(colors):
    n = len(colors); return [[i / (n - 1), c] for i, c in enumerate(colors)]


def render():
    page_header("M5 · Geographic and logistics intelligence", "Brazil is not <mark>one</mark> market",
                "Where are Olist's markets, and how do delivery outcomes and freight costs change across states and distances?",
                "Delivered orders by customer state, with straight-line distance analysis between sellers and customers.")
    reg = dl.read("m5_regional_performance.csv").copy(); geo = dl.read("m5_geolocation_clean.csv")
    reg["state_name"] = reg.customer_state.map(dl.STATE_NAMES)
    sp = reg.sort_values("revenue_brl", ascending=False).iloc[0]
    kpi_row([dict(value=reg.customer_state.nunique(), label="States analysed", sub="Customer states with delivered orders"),
             dict(value=sp.revenue_brl / 1e6, decimals=2, prefix="BRL ", suffix="M", label=f"Largest market: {sp.customer_state}", sub=f"{100*sp.revenue_brl/reg.revenue_brl.sum():.1f}% of recorded order payments"),
             dict(value=100 * reg.late_orders.sum() / reg.valid_delivery_orders.sum(), decimals=2, suffix="%", label="Overall late rate", sub="Late ÷ delivered orders with valid dates (unique orders)"),
             dict(value=len(geo), label="Clean ZIP prefixes", sub="One coordinate per ZIP prefix (cleaned geolocation)")])

    section("Interactive state map")
    c1, c2 = st.columns([1, 2.4], gap="medium")
    with c1:
        metric = st.radio("Metric", list(METRICS), format_func=lambda k: METRICS[k][0], key="geo_metric")
        minv = st.slider("Warn if fewer valid orders than", 50, 1000, 300, step=50, key="geo_min")
        sel_state = st.selectbox("Selected state", sorted(reg.customer_state), index=sorted(reg.customer_state).index("SP"),
                                 format_func=lambda s: f"{s} — {dl.STATE_NAMES[s]}", key="geo_state")
        r = reg[reg.customer_state == sel_state].iloc[0]
        st.markdown(f"**{r.state_name} ({r.customer_state})**")
        st.metric("Orders", f"{r.orders:,.0f}"); st.metric("Recorded payments", brl_compact(r.revenue_brl), help=f"BRL {r.revenue_brl:,.2f}")
        st.metric("Late-delivery rate", f"{r.late_rate_pct:.2f}%", help=f"{r.late_orders:,.0f} late of {r.valid_delivery_orders:,.0f} valid orders")
        rk = reg[metric].rank(ascending=False).loc[r.name]
        st.caption(f"Rank {int(rk)} of 27 on '{METRICS[metric][0]}'.")
        if r.valid_delivery_orders < minv:
            st.warning(f"Only {r.valid_delivery_orders:,.0f} valid orders: the late rate is statistically noisy.")
    label, colors, fmt = METRICS[metric]
    polys = dl.state_polygons()
    z = reg.set_index("customer_state")[metric]
    fig = go.Figure()
    if polys:
        cs = scale(colors); lo, hi = float(z.min()), float(z.max())
        norm = lambda v: 0.5 if hi == lo else (v - lo) / (hi - lo)
        rows = reg.set_index("customer_state")
        for uf in [u for u in polys if u != sel_state and u in rows.index] + ([sel_state] if sel_state in polys else []):
            r_ = rows.loc[uf]; xs, ys = [], []
            for ring in polys[uf]:
                xs += [pt[0] for pt in ring] + [None]; ys += [pt[1] for pt in ring] + [None]
            tip = (f"<b>{r_.state_name} ({uf})</b><br>Orders: {r_.orders:,.0f}<br>Customers: {r_.customers:,.0f}<br>Payments: BRL {r_.revenue_brl:,.0f}"
                   f"<br>Avg/order: BRL {r_.avg_order_value_brl:,.2f}<br>Late rate: {r_.late_rate_pct:.2f}%<br>{label}: {fmt.format(r_[metric])}")
            sel = uf == sel_state
            fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", fill="toself", fillcolor=sample_colorscale(cs, [norm(float(r_[metric]))])[0],
                line=dict(color=BLUE if sel else "#FFFFFF", width=2.6 if sel else .7), hoveron="fills", hoverinfo="text", text=tip, name=uf, showlegend=False))
        fig.add_trace(go.Scatter(x=[-60], y=[-80], mode="markers", hoverinfo="skip", showlegend=False,
            marker=dict(size=0.1, color=[lo, hi], colorscale=cs, cmin=lo, cmax=hi, showscale=True, colorbar=dict(title=dict(text=label, side="right"), thickness=12, len=.7, tickformat=",.0f" if metric != "late_rate_pct" else ".1f"))))
        fig.update_xaxes(visible=False, range=[-74.5, -33.5]); fig.update_yaxes(visible=False, range=[-34.5, 5.8], scaleanchor="x", scaleratio=1.03)
        fig.update_layout(title=f"{label} by customer state", hovermode="closest")
        with c2: plot(style_fig(fig, 580, False), "geo_map")
        st.caption("Boundaries: IBGE state outlines (public Brazilian government data), simplified for display. Blue outline = selected state; hover any state for its figures.")
    else:
        cen = dl.state_centroids().rename(columns={"state": "customer_state"}).merge(reg, on="customer_state")
        sz = 14 + 40 * (cen[metric] - cen[metric].min()) / (np.ptp(cen[metric]) or 1)
        fig.add_trace(go.Scatter(x=cen.longitude, y=cen.latitude, mode="markers+text", text=cen.customer_state, textposition="middle center",
            marker=dict(size=sz, color=cen[metric], colorscale=scale(colors), showscale=True, colorbar=dict(title=label, thickness=12), line=dict(color=INK, width=.5)),
            customdata=np.stack([cen.state_name, cen.orders, cen.late_rate_pct], axis=-1), hovertemplate="<b>%{customdata[0]}</b><br>Orders: %{customdata[1]:,.0f}<br>Late rate: %{customdata[2]:.2f}%<extra></extra>"))
        fig.update_xaxes(visible=False); fig.update_yaxes(visible=False, scaleanchor="x", scaleratio=1.03)
        with c2: plot(style_fig(fig, 580, False), "geo_map_fb")
        st.warning("The state boundary file is not available, so a point map (mean ZIP-prefix coordinates) is shown instead. Run `python download_geojson.py` once with internet access to enable the full state map.")

    section("Regional ranking")
    d = reg.sort_values(metric, ascending=False)
    b = go.Figure(go.Bar(x=d.customer_state, y=d[metric], marker_color=[YELLOW if s == sel_state else (RISK if metric == "late_rate_pct" else GREEN) for s in d.customer_state],
        customdata=d.valid_delivery_orders, hovertemplate="%{x}: %{y:,.2f}<br>Valid orders: %{customdata:,.0f}<extra></extra>"))
    b.update_layout(title=f"{label}: all 27 states"); plot(style_fig(b, 320, False), "geo_rank")
    table(d[["customer_state", "state_name", "orders", "customers", "revenue_brl", "avg_order_value_brl", "valid_delivery_orders", "late_orders", "late_rate_pct"]], "m5_regional_table",
          {"late_rate_pct": st.column_config.NumberColumn("Late %", format="%.2f"), "revenue_brl": st.column_config.NumberColumn("Payments BRL", format="%.0f"), "avg_order_value_brl": st.column_config.NumberColumn("Avg BRL", format="%.2f")}, height=320)

    section("Distance and freight", "Straight-line (Haversine) distance between seller and customer ZIP-prefix coordinates. Item-level rows: an order with several items counts several times.")
    dg = dl.read("m5_distance_groups.csv"); so = dl.read("m5_same_vs_other_state.csv")
    cc1, cc2 = st.columns([1.6, 1], gap="medium")
    f = make_subplots(specs=[[{"secondary_y": True}]])
    f.add_bar(x=dg.distance_group, y=dg.late_rate_pct, name="Late-delivery share of items (%)", marker_color=RISK, secondary_y=False,
              customdata=dg["items"], hovertemplate="%{x}<br>%{y:.2f}% of items late<br>%{customdata:,} items<extra></extra>")
    f.add_scatter(x=dg.distance_group, y=dg.avg_freight_brl, name="Mean item freight (BRL)", mode="lines+markers", line=dict(color=GREEN, width=3), secondary_y=True,
                  hovertemplate="%{x}<br>BRL %{y:.2f}<extra></extra>")
    f.update_layout(title="Longer routes: higher late share and higher freight (item-weighted)")
    f.update_yaxes(title_text="Late share (%)", secondary_y=False); f.update_yaxes(title_text="Freight (BRL)", secondary_y=True, showgrid=False)
    with cc1: plot(style_fig(f, 380), "geo_dist")
    with cc2:
        st.markdown("**Within-state vs interstate (item-weighted)**")
        so2 = so.assign(route=np.where(so.same_state, "Same state", "Different state"))
        table(so2[["route", "items", "avg_distance_km", "avg_freight_brl", "late_rate_pct"]], "m5_same_vs_other",
              {"avg_distance_km": st.column_config.NumberColumn("Avg km", format="%.0f"), "avg_freight_brl": st.column_config.NumberColumn("Freight BRL", format="%.2f"), "late_rate_pct": st.column_config.NumberColumn("Late % (items)", format="%.2f")}, download=False)
    table(dg, "m5_distance_groups", {"avg_distance_km": st.column_config.NumberColumn("Avg km", format="%.0f"), "avg_freight_brl": st.column_config.NumberColumn("Freight BRL", format="%.2f"), "late_rate_pct": st.column_config.NumberColumn("Late % (items)", format="%.2f")})
    callout("Distance percentages are <b>item-row-weighted</b> and must not be read as unique-order percentages; distances are straight-line approximations, not shipping routes. The state map above uses unique orders. Associations only — distance is confounded with carrier, product and region.", "fact", warn=True)
    insight_triplet(
        [f"{sp.customer_state} accounts for {100*sp.revenue_brl/reg.revenue_brl.sum():.0f}% of recorded payments.", f"Late share rises from {dg.late_rate_pct.iloc[0]:.1f}% (0–100 km) to {dg.late_rate_pct.iloc[-1]:.1f}% (2,000+ km); freight triples.",
         f"Interstate items are late {so[~so.same_state].late_rate_pct.iloc[0]:.1f}% of the time vs {so[so.same_state].late_rate_pct.iloc[0]:.1f}% within state."],
        ["Evaluate regional distribution or local fulfilment for long routes.", "Explore carrier partnerships in high-delay states.", "Tailor delivery promises by region."],
        ["Observational: no causal claim about distance.", "Straight-line distance ≠ road route.", "Small states give unstable rates; these are opportunities to evaluate, not proven cost-effective actions."])
