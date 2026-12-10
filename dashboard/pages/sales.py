import numpy as np, pandas as pd, plotly.graph_objects as go
import streamlit as st
from .. import data_loader as dl, charts as ch
from ..components import *
from ..theme import *
from ..calc import monthly_view


def render():
    page_header("M6 · Products, sellers and sales trends", "What Olist does <mark>well</mark>",
                "What does Olist do well, and which areas of the business have strong performance or potential for growth?",
                "Item-price sales and order payments are different measures; neither is Olist revenue or profit.")
    m = monthly_view(dl.read("m6_monthly_sales_trends.csv")); cat = dl.read("m6_category_performance.csv"); sel = dl.read("m6_seller_performance.csv")
    peak = m.loc[m.total_payments_brl.idxmax()]
    kpi_row([dict(value=cat.sales_brl.sum() / 1e6, decimals=2, prefix="BRL ", suffix="M", label="Delivered-item sales", sub="Item prices, excl. freight (74 categories)"),
             dict(value=m.total_payments_brl.sum() / 1e6, decimals=2, prefix="BRL ", suffix="M", label="Recorded order payments", sub="Payments incl. freight, delivered orders"),
             dict(value=len(sel), label="Active sellers", sub="Sellers with delivered items"),
             dict(value=peak.total_payments_brl / 1e6, decimals=2, prefix="BRL ", suffix="M", label=f"Peak month: {peak.month}", sub="Highest monthly recorded payments")])

    t1, t2, t3, t4 = st.tabs(["Monthly sales", "Product categories", "Sellers", "Strengths & opportunities"])
    with t1:
        months = m.month.tolist()
        lo, hi = st.select_slider("Purchase-month range", options=months, value=(months[0], months[-1]), key="sales_range")
        mv = m[(m.month >= lo) & (m.month <= hi)]
        metric = st.radio("Metric", ["total_payments_brl", "orders", "avg_order_payment_brl"], horizontal=True, key="sales_metric",
                          format_func=lambda x: {"total_payments_brl": "Recorded payments", "orders": "Delivered orders", "avg_order_payment_brl": "Avg payment per order"}[x])
        plot(ch.monthly_chart(mv, metric), "sa_month")
        st.caption(f"{len(mv)} months selected · {int(mv.orders.sum()):,} delivered orders · BRL {mv.total_payments_brl.sum():,.0f} recorded payments in range.")
        view = mv[["month", "orders", "total_payments_brl", "avg_order_payment_brl", "mom_pct", "flag"]].rename(columns={"mom_pct": "mom_change_pct"})
        table(view, "m6_monthly_view", {"mom_change_pct": st.column_config.NumberColumn("MoM change %", format="%.1f")})
        callout("Month-over-month change is recomputed here and left blank when either month has fewer than 500 delivered orders (Sep–Dec 2016, Jan 2017) because percentages from a handful of orders are meaningless "
                "(the saved file shows values such as ‘inf’). The final observed month, 2018-08, is a boundary month in a dataset that ends around that date — a lower figure there must not be read as a business collapse.", "fact", warn=True)
    with t2:
        c1, c2, c3 = st.columns([1, 1, 1])
        metric = c1.selectbox("Rank by", ["sales_brl", "items_sold", "orders", "avg_item_price_brl", "sales_share_pct"], key="cat_metric",
                              format_func=lambda x: {"sales_brl": "Item-price sales", "items_sold": "Items sold", "orders": "Unique orders", "avg_item_price_brl": "Average item price", "sales_share_pct": "Share of sales"}[x])
        n = c2.slider("Categories shown", 5, 30, 12, key="cat_n")
        min_items = c3.slider("Min. items sold (filter)", 0, 5000, 0, step=100, key="cat_min", help="Useful for average price, where tiny categories can dominate.")
        d = cat[cat.items_sold >= min_items]
        chosen = st.multiselect("Restrict to categories (optional)", sorted(d.category), format_func=ch.CAT_LABEL, key="cat_pick")
        if chosen: d = d[d.category.isin(chosen)]
        if d.empty: st.warning("No category matches these filters.")
        else:
            plot(ch.category_bars(d, metric, min(n, len(d))), "sa_cat")
            top5 = cat.sort_values("sales_brl", ascending=False).head(5)
            st.caption(f"Top five categories by sales hold {top5.sales_share_pct.sum():.1f}% of item-price sales. Shown categories: {len(d)} of 74.")
            table(d.sort_values(metric, ascending=False).assign(category=lambda x: x.category.map(ch.CAT_LABEL)), "m6_categories", height=300)
        callout("Category data are aggregated over the whole period, so they cannot be combined with the month filter; the two controls are independent.", "hypothesis")
    with t3:
        states = ["All"] + sorted(sel.seller_state.unique())
        c1, c2 = st.columns(2)
        stt = c1.selectbox("Seller state", states, key="sel_state")
        minv = c2.slider("Min. valid delivery orders for late-rate views", 10, 200, 50, key="sel_min")
        s = sel if stt == "All" else sel[sel.seller_state == stt]
        k = st.columns(4)
        k[0].metric("Sellers", f"{len(s):,}"); k[1].metric("Item-price sales", f"BRL {s.sales_brl.sum()/1e6:.2f}M")
        top10 = s.sort_values("sales_brl", ascending=False).head(10).sales_brl.sum()
        k[2].metric("Top-10 sellers’ share", f"{100*top10/s.sales_brl.sum():.1f}%" if len(s) else "–")
        elig = s[s.valid_delivery_orders >= minv]
        k[3].metric("Pooled late rate", f"{100*elig.late_orders.sum()/elig.valid_delivery_orders.sum():.1f}%" if len(elig) else "–")
        a, b = st.columns(2, gap="medium")
        h = go.Figure(go.Histogram(x=np.log10(s.sales_brl.clip(lower=1)), nbinsx=30, marker_color=GREEN, hovertemplate="log10 sales %{x:.1f}<br>%{y} sellers<extra></extra>"))
        h.update_layout(title="Seller sales distribution (log10 BRL)", bargap=.05); h.update_xaxes(title="log10(item-price sales, BRL): 3 = 1k, 4 = 10k, 5 = 100k")
        with a: plot(style_fig(h, 340, False), "sa_hist")
        g = sel.groupby("seller_state").agg(sellers=("seller_id", "count"), sales=("sales_brl", "sum")).sort_values("sales", ascending=False).head(10).iloc[::-1]
        gb = go.Figure(go.Bar(y=g.index, x=g.sales, orientation="h", marker_color=GREEN, customdata=g.sellers, hovertemplate="%{y}: BRL %{x:,.0f}<br>%{customdata:,} sellers<extra></extra>"))
        gb.update_layout(title="Seller geography: item-price sales by seller state (top 10)"); gb.update_yaxes(showgrid=False)
        with b: plot(style_fig(gb, 340, False), "sa_sgeo")
        top = s.sort_values("sales_brl", ascending=False).head(15)
        top = top.assign(seller=top.seller_id.str[:8] + "…")
        table(top[["seller", "seller_state", "sales_brl", "orders", "valid_delivery_orders", "late_orders", "late_rate_pct"]], "m6_top_sellers",
              {"late_rate_pct": st.column_config.NumberColumn("Late rate %", format="%.1f"), "sales_brl": st.column_config.NumberColumn("Sales BRL", format="%.0f")})
        callout("Seller-associated late rates are descriptive. Delays can come from carriers, distance, customer region or marketplace processes, so they must not be attributed to sellers alone. Small sellers have noisy rates, hence the minimum-orders filter.", "fact", warn=True)
    with t4:
        top3 = cat.sort_values("sales_brl", ascending=False).head(3)
        feb = m[m.month == "2017-02"].total_payments_brl.iloc[0]
        leaders = "; ".join(f"<b>{ch.CAT_LABEL(r.category)}</b> BRL {r.sales_brl/1e6:.2f}M ({r.sales_share_pct:.1f}% share, average item BRL {r.avg_item_price_brl:.0f})" for r in top3.itertuples())
        columns_text([
            ("What works well", [
                f"<b>Breadth.</b> 74 categories and {len(sel):,} sellers sold delivered items. The leaders are {leaders}.",
                f"<b>Momentum.</b> Monthly recorded payments rose from BRL {feb/1e3:,.0f}k in February 2017 to BRL {peak.total_payments_brl/1e6:.2f}M in {peak.month}."]),
            ("Growth opportunities — hypotheses to test", [
                "Cross-sell around high-volume, lower-price categories (for example Bed, Bath &amp; Table, about BRL 93 on average) to lift basket size, and test premium positioning in high-ticket categories such as Watches &amp; Gifts.",
                "Plan seasonal campaigns around the November peak with delivery-capacity checks, and develop sellers in the long tail of small sellers.",
                '<span class="small">No cost or margin data exist here, so the profitability of any category is unknown.</span>'])])
    insight_triplet(
        [f"Sales concentrate in a few categories: the top five hold {cat.sort_values('sales_brl', ascending=False).head(5).sales_share_pct.sum():.0f}% of item-price sales.", f"November 2017 was the peak month by recorded payments (BRL {peak.total_payments_brl/1e6:.2f}M).", "Average payment per delivered order is stable at BRL 146–170 in months with 500+ orders."],
        ["Prioritise merchandising and marketing tests on proven categories.", "Plan peak-season operations early.", "Develop sellers beyond the top performers."],
        ["Payments and item-price sales are not profit.", "Aggregated category data cannot be filtered by time or state.", "Marketplace data is a historical slice, not the whole Brazilian market."])
