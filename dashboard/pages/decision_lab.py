import numpy as np, pandas as pd, plotly.graph_objects as go
import streamlit as st
from .. import data_loader as dl
from ..components import *
from ..theme import *
from ..calc import budget_to_alerts, economics, net_curve


def render():
    page_header("M7 · Economics, targeting, fairness and experimentation", "Business <mark>Decision Lab</mark>",
                "Is AI-assisted delivery-risk follow-up worth piloting — what would it cost, whom would it affect, and how would we prove it works?",
                "An interactive decision-support environment. Every financial figure here is a scenario, not a result.")
    kpi_row([dict(value=1363, label="Contacts at 10% budget", sub="Alerts to orders, not unique people"), dict(value=343, label="Late orders targeted", sub="Model, validation set"),
             dict(value=19.87, decimals=2, suffix="%", label="Break-even effectiveness", sub="At BRL 0.50 cost, BRL 10 value"), dict(value=4.50, decimals=2, prefix="+BRL ", label="Hypothetical net value", sub="At an assumed 20% effectiveness")])
    tabs = st.tabs(["A · Decision", "B · Economic simulator", "C · Regional fairness", "D · Customer message", "E · A/B test"])
    with tabs[0]:
        callout("Use the model to prioritise eligible orders for operational follow-up and carefully worded customer communication, up to a 10% contact budget.", "proposal")
        columns_text([
            ("What the model does — and does not — show", [
                "It identifies <b>higher-risk</b> orders; it does not prove that an order will be late, nor that communication alone prevents a delay.",
                "The historical data contain no outcomes of any AI-driven intervention."]),
            ("If we do nothing", [
                "Existing processes continue and late orders keep their strong association with low reviews (34.6% versus 82.8% positive).",
                "The size of any avoidable loss is unknown until it is tested."])])
    with tabs[1]:
        callout("Scenario inputs below are <b>assumptions</b>. Captured late orders come from real validation scores; effectiveness and value are hypothetical.", "scenario")
        c = st.columns(4)
        bud = c[0].slider("Alert budget (% of orders)", 1.0, 30.0, 10.0, 0.5, key="lab_budget")
        cost = c[1].number_input("Cost per contact (BRL)", 0.0, 20.0, 0.50, 0.05, key="lab_cost")
        val = c[2].number_input("Value per successful intervention (BRL)", 0.0, 500.0, 10.0, 1.0, key="lab_val")
        eff = c[3].slider("Assumed effectiveness (%)", 0, 100, 20, key="lab_eff")
        k = budget_to_alerts(bud, 13624); mR, rR = dl.ranking("model_score").at(k), dl.ranking("rule_score").at(k)
        em = economics(mR["tp"], k, eff / 100, val, cost); er = economics(rR["tp"], k, eff / 100, val, cost)
        st.latex(r"\text{Net} = \underbrace{\text{Captured}\times\text{Effectiveness}\times\text{Value}}_{\text{Gross benefit}} - \underbrace{\text{Contacts}\times\text{Cost}}_{\text{Total cost}},\quad \text{Break-even} = \frac{\text{Total cost}}{\text{Captured}\times\text{Value}}")
        r1 = st.columns(5)
        r1[0].metric("Contacts", f"{k:,}"); r1[1].metric("Captured (model)", f"{mR['tp']:,}"); r1[2].metric("Gross benefit", brl(em["gross"])); r1[3].metric("Total cost", brl(em["cost"]))
        r1[4].metric("Net value (model)", brl(em["net"]), delta="positive" if em["net"] > 0 else "negative", delta_color="normal" if em["net"] > 0 else "inverse")
        be = lambda e: f"{100*e['break_even']:.2f}%" if e["break_even"] is not None else "undefined (no captured orders or zero value)"
        st.markdown(f"**Break-even effectiveness:** model {be(em)} · simple rule {be(er)}  &nbsp;|&nbsp; Assumed effectiveness {eff}% is {'above' if em['break_even'] is not None and eff/100 > em['break_even'] else 'below'} the model’s break-even.")
        x = np.linspace(0, 1, 101); nm = net_curve(mR["tp"], k, val, cost, x); nr = net_curve(rR["tp"], k, val, cost, x)
        f = go.Figure(); f.add_scatter(x=100 * x, y=nm.net, name="AI model", line=dict(color=GREEN, width=3)); f.add_scatter(x=100 * x, y=nr.net, name="Simple rule", line=dict(color=YELLOW, width=3))
        f.add_hline(y=0, line_color=INK, line_width=1)
        if em["break_even"] is not None and em["break_even"] <= 1: f.add_vline(x=100 * em["break_even"], line_dash="dot", line_color=GREEN, annotation_text=f"model break-even {100*em['break_even']:.1f}%")
        f.add_vline(x=eff, line_dash="dash", line_color=BLUE, annotation_text="assumed", annotation_position="bottom right")
        f.update_layout(title="Hypothetical net value vs intervention effectiveness"); f.update_xaxes(title="Effectiveness (%)", ticksuffix="%"); f.update_yaxes(title="Net value (BRL)", tickformat=",")
        a, b = st.columns([1.4, 1], gap="medium")
        with a: plot(style_fig(f, 380), "lab_curve")
        g = go.Figure(go.Bar(x=["AI model", "Simple rule"], y=[em["net"], er["net"]], marker_color=[GREEN if v >= 0 else RISK for v in (em["net"], er["net"])], text=[brl(em["net"]), brl(er["net"])], textposition="outside"))
        g.update_layout(title=f"Net value at {eff}% effectiveness (green = gain, red = loss)"); g.update_yaxes(tickformat=",")
        with b: plot(style_fig(g, 380, False), "lab_bar")
        if "scenarios" not in st.session_state: st.session_state["scenarios"] = []
        if st.button("Save this scenario for comparison", key="lab_save"):
            st.session_state["scenarios"].append({"Budget %": bud, "Contacts": k, "Cost/contact": cost, "Value": val, "Effectiveness %": eff, "Captured (AI)": mR["tp"], "Net AI (BRL)": round(em["net"], 2),
                "Break-even AI %": round(100 * em["break_even"], 2) if em["break_even"] is not None else None, "Net rule (BRL)": round(er["net"], 2)})
        if st.session_state["scenarios"]:
            st.markdown("**Scenario comparison**"); table(pd.DataFrame(st.session_state["scenarios"]), "scenario_comparison")
            if st.button("Clear saved scenarios", key="lab_clear"): st.session_state["scenarios"] = []; st.rerun()
        with st.expander("Saved base-case grid from the project (BRL 0.50, BRL 10, 1,363 contacts)"):
            table(dl.read("m7_business_scenarios.csv"), "m7_business_scenarios", download=True)
        callout("Gains here are not profit forecasts. At the base case the model is only barely above break-even (+BRL 4.50 on 1,363 contacts); the simple rule never breaks even below 103% effectiveness, i.e. it cannot pay at these inputs. Value per success and effectiveness are unmeasured.", "scenario")
    with tabs[2]:
        fr = dl.read("m7_regional_fairness.csv").copy(); fr["state_name"] = fr.customer_state.map(dl.STATE_NAMES); fr["small_sample"] = fr.orders < 100
        c1, c2 = st.columns([1, 2.2], gap="medium")
        with c1:
            s = st.selectbox("State", sorted(fr.customer_state), index=sorted(fr.customer_state).index("BA"), format_func=lambda x: f"{x} — {dl.STATE_NAMES[x]}", key="fair_state")
            r = fr[fr.customer_state == s].iloc[0]
            st.metric("Validation orders", f"{r.orders:,}"); st.metric("Actual late rate", f"{r.late_rate_pct:.1f}%"); st.metric("Alert rate", f"{r.alert_rate_pct:.1f}%")
            st.metric("Precision / Recall", f"{r.precision_pct:.1f}% / {r.recall_pct:.1f}%"); st.caption(f"TP {r.true_positives} · FP {r.false_positives} · alerts {r.alerts} · late {r.actual_late}")
            if r.orders < 100: st.warning(f"Small sample ({r.orders} orders): rates are unstable; do not draw conclusions.")
            elif r.alerts < 10: st.warning("Fewer than 10 alerts: precision and recall are unreliable.")
        d = fr.sort_values("orders", ascending=False).head(12)
        f = go.Figure(); f.add_bar(x=d.customer_state, y=d.late_rate_pct, name="Actual late rate (%)", marker_color=RISK); f.add_bar(x=d.customer_state, y=d.alert_rate_pct, name="Alert rate (%)", marker_color=BLUE)
        f.update_layout(barmode="group", title="Late rate vs alert rate, 12 largest validation states"); 
        with c2: plot(style_fig(f, 400), "fair_chart")
        table(fr[["customer_state", "orders", "actual_late", "alerts", "true_positives", "false_positives", "late_rate_pct", "alert_rate_pct", "precision_pct", "recall_pct", "small_sample"]].sort_values("orders", ascending=False), "m7_regional_fairness",
              {c: st.column_config.NumberColumn(format="%.1f") for c in ["late_rate_pct", "alert_rate_pct", "precision_pct", "recall_pct"]}, height=300)
        callout("Fairness table is fixed at the 10% budget (the saved validation predictions contain no state field, so it cannot be recomputed for other budgets). Totals reconcile: 13,624 orders, 1,512 late, 1,363 alerts, 343 true positives. "
                "Different alert rates do <b>not</b> automatically prove unfairness — states have different late rates and sample sizes — but 0.2% (MG) vs 48.6% (BA) vs 1.7% (SP) shows the single national ranking treats regions very differently. "
                "Before deployment: review state-level false positives/negatives, consider state-specific thresholds or monitoring, and test whether the state feature should stay in the model.", "model", warn=True)
    with tabs[3]:
        st.markdown('<div class="stamp">Proposed message for a future pilot — not sent</div>', unsafe_allow_html=True)
        st.markdown('<div class="msg"><div class="subj">Subject: Update on Your Order</div>Dear Customer,<br><br>We are monitoring the delivery of your order and would like to keep you informed.<br><br>'
                    'You can check the latest available tracking information through your order page.<br><br>If your delivery status changes, we will provide an update through our official communication channels.<br><br>Thank you for your patience.<br><br><b>Olist Customer Support</b></div>', unsafe_allow_html=True)
        callout("Claim check: every sentence is verifiable. It says we are monitoring (true for any alerted order), points to tracking that exists, and promises an update only if status changes. It does <b>not</b> say the order will be late, promise a date, or mention the model score.", "proposal")
    with tabs[4]:
        rows = [("Hypothesis", "For high-risk orders, follow-up plus approved communication lowers late-delivery rate and negative reviews versus the standard process, at a cost below the value created."),
                ("Eligible population", "Orders in the top 10% of model risk at purchase/approval time, in states with enough volume; exclude orders with missing tracking."),
                ("Randomisation", "Randomise eligible alerted orders 1:1, stratified by state; choose the unit (order, seller or region) to limit spillovers; fix sample size from a power calculation beforehand."),
                ("Treatment", "AI-supported operational follow-up (a) and approved customer message (b) — ideally tested as separate arms."),
                ("Control", "Existing standard process; mandatory tracking information still provided."),
                ("Primary metrics", "Actual late-delivery rate; review score / negative-review rate."),
                ("Secondary metrics", "Support contacts, complaints, cancellations, repeat purchase."),
                ("Cost measurement", "Contact cost, staff time, any logistics expedite cost; net value vs break-even."),
                ("Guardrails", "No increase in complaints or support load; no message wording errors; stop if harm is detected."),
                ("Regional monitoring", "Report effects and alert shares by state; flag small-sample states."),
                ("Decision criteria", "Scale only if the measured effect exceeds break-even with a confidence interval above it and no regional harm; otherwise redesign or stop.")]
        table(pd.DataFrame(rows, columns=["Element", "Design"]), "ab_test_design", download=False)
        callout("An <b>operational</b> intervention can change delivery performance; a <b>communication</b> intervention may change only the customer’s experience. Separate arms are needed to tell them apart. No causal effect is claimed without this experiment.", "proposal")
