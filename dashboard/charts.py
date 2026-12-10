"""Plotly figure builders. Every figure is built from saved outputs or recomputed from saved predictions."""
from __future__ import annotations
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from .theme import *

CAT_LABEL = lambda s: str(s).replace("_", " ").title()


def monthly_chart(mv: pd.DataFrame, metric: str = "total_payments_brl", title=None):
    labels = {"orders": "Delivered orders", "total_payments_brl": "Recorded payments (BRL)", "avg_order_payment_brl": "Avg payment per order (BRL)"}
    colors = [YELLOW if f else GREEN for f in mv["sparse"] | mv["last_obs"]]
    fig = go.Figure(go.Bar(x=mv["month"], y=mv[metric], marker_color=colors, name=labels[metric],
        customdata=np.stack([mv["orders"], mv["total_payments_brl"], mv["avg_order_payment_brl"].fillna(0), mv["mom_pct"].fillna(np.nan), mv["flag"]], axis=-1),
        hovertemplate="<b>%{x}</b><br>Delivered orders: %{customdata[0]:,.0f}<br>Payments: BRL %{customdata[1]:,.0f}<br>Avg/order: BRL %{customdata[2]:,.2f}<br>MoM: %{customdata[3]:.1f}%<br>%{customdata[4]}<extra></extra>"))
    fig.update_layout(title=(title or f"{labels[metric]} by purchase month") + " (yellow = sparse / boundary month)")
    fmt = {"orders": ",.0f", "total_payments_brl": ".2~s", "avg_order_payment_brl": ",.0f"}[metric]
    fig.update_yaxes(title=labels[metric], tickformat=fmt, nticks=6, rangemode="tozero")
    n = len(mv)
    fig.update_xaxes(type="category", tickangle=-45 if n > 8 else 0,
                     tickmode="array", tickvals=list(mv["month"])[:: 2 if n > 14 else 1], title=None)
    return style_fig(fig, 400, legend=False)


def segment_bars(seg: pd.DataFrame):
    fig = go.Figure()
    fig.add_bar(x=seg.segment, y=seg.customer_share_pct, name="Share of customers", marker_color=GREEN)
    fig.add_bar(x=seg.segment, y=seg.value_share_pct, name="Share of recorded value", marker_color=YELLOW)
    fig.update_layout(barmode="group", title="Customer share vs recorded value share (%)")
    fig.update_traces(hovertemplate="%{x}<br>%{y:.2f}%<extra>%{fullData.name}</extra>")
    return style_fig(fig, 360)


def category_bars(cat: pd.DataFrame, metric: str, n: int = 12):
    labels = {"sales_brl": "Item-price sales (BRL)", "items_sold": "Items sold", "orders": "Unique orders",
              "avg_item_price_brl": "Average item price (BRL)", "sales_share_pct": "Share of item sales (%)"}
    d = cat.sort_values(metric, ascending=False).head(n).iloc[::-1]
    fig = go.Figure(go.Bar(y=d.category.map(CAT_LABEL), x=d[metric], orientation="h", marker_color=GREEN,
        customdata=np.stack([d.sales_brl, d.items_sold, d.orders, d.avg_item_price_brl, d.sales_share_pct], axis=-1),
        hovertemplate="<b>%{y}</b><br>Sales: BRL %{customdata[0]:,.0f}<br>Items: %{customdata[1]:,.0f}<br>Orders: %{customdata[2]:,.0f}<br>Avg price: BRL %{customdata[3]:,.2f}<br>Share: %{customdata[4]:.2f}%<extra></extra>"))
    fig.update_layout(title=f"Top {n} categories by {labels[metric].lower()}")
    fig.update_xaxes(tickformat=",", title=labels[metric]); fig.update_yaxes(showgrid=False)
    return style_fig(fig, 420, legend=False)


def ai_vs_rule(metrics: pd.DataFrame):
    fig = go.Figure()
    for lab, col in [("True positives (late orders captured)", GREEN), ("False positives (unneeded alerts)", YELLOW)]:
        key = "TP" if lab.startswith("True") else "FP"
        fig.add_bar(x=metrics.method, y=metrics[key], name=lab, marker_color=col, text=metrics[key], textposition="outside")
    fig.update_layout(barmode="group", title="Same budget (1,363 alerts), different outcomes")
    return style_fig(fig, 360)


def review_scores(rs: pd.DataFrame):
    cols = {1: RISK, 2: "#E8892B", 3: "#BBBBBB", 4: GREEN2, 5: GREEN}
    fig = go.Figure(go.Bar(x=rs.review_score.astype(str) + " ★", y=rs.share_pct, marker_color=[cols[int(s)] for s in rs.review_score],
        customdata=rs.reviews, text=rs.share_pct.map("{:.1f}%".format), textposition="outside",
        hovertemplate="%{x}<br>%{customdata:,} reviews (%{y:.2f}%)<extra></extra>"))
    fig.update_layout(title="Review score distribution (98,410 deduplicated reviews)")
    fig.update_yaxes(title="% of reviews")
    return style_fig(fig, 340, legend=False)


def state_bars(reg: pd.DataFrame, n=10):
    d = reg.sort_values("revenue_brl", ascending=False).head(n).iloc[::-1]
    fig = go.Figure(go.Bar(y=d.customer_state, x=d.revenue_brl, orientation="h", marker_color=GREEN,
        customdata=np.stack([d.late_rate_pct, d.orders], axis=-1),
        hovertemplate="<b>%{y}</b><br>Payments: BRL %{x:,.0f}<br>Orders: %{customdata[1]:,.0f}<br>Late rate: %{customdata[0]:.1f}%<extra></extra>"))
    fig.update_layout(title=f"Top {n} states by recorded order payments")
    fig.update_xaxes(tickformat=","); fig.update_yaxes(showgrid=False)
    return style_fig(fig, 360, legend=False)
