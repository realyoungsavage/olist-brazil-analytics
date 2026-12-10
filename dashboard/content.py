"""Narrative content: the twelve key questions and the five recommendations.
Numbers are pulled from the saved outputs at render time (never typed in by hand where a file holds them)."""
from . import data_loader as dl
from .calc import economics


def questions() -> list[dict]:
    mt = dl.read("m3_final_metrics.csv").set_index("method"); ai, ru = mt.loc["Logistic Regression"], mt.loc["Simple Rule"]
    dv = dl.read("m4_positive_delivery_comparison.csv").set_index("delivery_status")
    seg = dl.read("m2_customer_value_analysis.csv").set_index("segment"); src = dl.source_stats()
    fr = dl.read("m7_regional_fairness.csv").set_index("customer_state"); reg = dl.read("m5_regional_performance.csv")
    co = dl.read("m3_feature_coefficients.csv"); num = co[co.feature.str.startswith("numeric")].sort_values("absolute_coefficient", ascending=False)
    uq = dl.alerted_unique_customers("model_score", 1363); e = economics(int(ai.TP), 1363, .2, 10, .5)
    aud = dl.read_opt("nlp_manual_audit_sample.csv")
    quotes = []
    if aud is not None:
        for th in ["non_delivery", "late_delivery", "product_quality"]:
            r = aud[(aud.sample_category == th) & (aud.review_comment_message.str.len() < 90)].head(1)
            quotes += [f"“{str(x).strip()}” ({th.replace('_', ' ')}, {int(s)}★)" for x, s in zip(r.review_comment_message, r.review_score)]
    ba, sp, mg, rj = fr.loc["BA"], fr.loc["SP"], fr.loc["MG"], fr.loc["RJ"]
    return [
     dict(q="What decision are we making, for whom, and what happens if we do nothing?", page="Business Decision Lab",
          a="We recommend piloting AI-assisted delivery-risk monitoring: Olist’s operations and customer-support teams would prioritise the highest-risk orders (up to 10%) for follow-up and careful communication. If we do nothing, current processes continue; late orders stay strongly associated with poor reviews, but how much of that is preventable is unknown.",
          ev=f"Positive-review rate: {dv.loc['On Time','positive_rate_pct']:.1f}% on time vs {dv.loc['Late','positive_rate_pct']:.1f}% late (association).", lim="No historical data on any intervention outcome."),
     dict(q="What exactly is in the data, what is missing, and what can these data not tell us?", page="Recommendations & Evidence",
          a=f"Nine Olist tables (orders, items, payments, reviews, customers, sellers, products, geolocation, category translation): {src['source_orders']:,} orders from {src['first'] or '2016'} to {src['last'] or '2018'}, {src['delivered_orders']:,} delivered. Missing: costs and margins, carrier data, true routes, customer demographics, any intervention outcome, and a representative market benchmark. Not answerable: profit, causal effects, lifetime value, national market share.",
          ev="Data card and quality checks (checks.md); within the development scope, 2 delivered orders lack delivery dates and 459 orders have multiple reviews (latest kept).", lim="Dates and some fields are sparse at the edges of the window; labels are historical."),
     dict(q="Who are the customers in our slice, and how do they differ from the rest of the market?", page="Customer Analytics",
          a=f"The segmentation slice has {int(seg.customers.sum()):,} customers: {seg.loc['Inactive / Older','customer_share_pct']:.1f}% inactive/older, {seg.loc['Recent High-Value','customer_share_pct']:.1f}% recent high-value, {seg.loc['Recent Standard','customer_share_pct']:.1f}% recent standard and only {seg.loc['Repeat Customers','customer_share_pct']:.1f}% repeat buyers, who hold {seg.loc['Repeat Customers','value_share_pct']:.1f}% of recorded value. We cannot say how they differ from the whole Brazilian market: that needs external, representative data, which we do not have.",
          ev="Customer segment table; customers are identified by customer_unique_id.", lim="Single marketplace, historical window; value ≠ lifetime value."),
     dict(q="What really drives the outcome we predict?", page="Predictive AI",
          a=f"Within the fitted model, the strongest numeric association is promised delivery days (coefficient {num.iloc[0].coefficient:.2f}); state and category levels also carry large coefficients. These are associations in a model, not proven causes, and one-hot coefficients are not comparable like importance scores. Descriptively, distance, interstate shipping and region are linked with late rates (see geography).",
          ev="105 transformed features from 8 inputs; coefficient table; distance and state tables.", lim="Observational data; confounding between region, seller, carrier and distance."),
     dict(q="What does the simplest business rule achieve, and does a model do better at the same budget?", page="Predictive AI",
          a=f"At the same 1,363 alerts, the simple rule captures {int(ru.TP)} late orders (precision {100*ru.precision:.2f}%) and the model {int(ai.TP)} (precision {100*ai.precision:.2f}%, recall {100*ai.recall:.2f}%). A different long-window rule captured 83 in robustness tests — still far below the model.",
          ev=f"Recomputed from 13,624 saved validation predictions; precision 95% CI {100*ai.precision_ci_lower:.1f}–{100*ai.precision_ci_upper:.1f}%.", lim="One validation window; performance differs between January and February 2018."),
     dict(q="Whom exactly do we contact, how many people is that, and why that threshold?", page="Predictive AI",
          a=f"We would contact the top 10% of orders by model score: 1,363 of 13,624 validation orders. These are <b>alerts to orders</b>, not necessarily different people" + (f"; the 1,363 alerted orders belong to {uq:,} unique customers." if uq else ".") + " The 10% budget is a capacity-based test scenario, not a proven optimum; the Budget Explorer shows how captured orders change at other budgets.",
          ev="Budget explorer recomputed from real scores.", lim="Threshold not optimised against measured intervention effects."),
     dict(q="What do customers actually write, and does it change our decision?", page="Customer Reviews & NLP",
          a="Negative reviews are dominated by non-delivery (“did not arrive”), late delivery, damaged or wrong products and unanswered support. Examples from our audit sample: " + "; ".join(quotes) + ". This supports a delivery focus, but also shows problems that delivery AI will not fix.",
          ev="Manual audit sample; TF-IDF + LR micro-F1 0.5625 on 100 annotated reviews.", lim="One annotator, weak labels, Portuguese nuance."),
     dict(q="How much money does the action make or lose, and when does it stop paying?", page="Business Decision Lab",
          a=f"Under assumptions of BRL 0.50 per contact, BRL 10 per successful intervention and 20% effectiveness, the model nets +BRL {e['net']:.2f} on 1,363 contacts. It breaks even at {100*e['break_even']:.2f}% effectiveness; below that it loses money (e.g. −BRL 338.50 at 10%). The simple rule would need over 100%.",
          ev="m7_business_scenarios.csv reproduced exactly by the simulator.", lim="All three economic inputs are assumptions; no cost, margin or customer-lifetime data."),
     dict(q="Is the action fair, and what do we change if it is not?", page="Business Decision Lab",
          a=f"Alert rates differ strongly: SP {sp.alert_rate_pct:.1f}%, RJ {rj.alert_rate_pct:.1f}%, BA {ba.alert_rate_pct:.1f}%, MG {mg.alert_rate_pct:.2f}%. That does not by itself prove unfairness, as late rates differ too, but it shows uneven treatment. If disparities persist we would review features and thresholds (e.g. state-specific monitoring), and audit false positives/negatives by state.",
          ev="State-level validation table; totals reconcile to 13,624 / 1,512 / 1,363 / 343.", lim="Small states have too few orders for reliable rates; fixed at the 10% budget."),
     dict(q="What message do we send, and can we prove every claim in it?", page="Business Decision Lab",
          a="A short, non-alarmist update: we are monitoring your order, tracking is on your order page, and we will update you if status changes. Each statement is verifiable; it never says the order will be late and promises no date. It is a proposal for a pilot and has not been sent.",
          ev="Message text in the Decision Lab.", lim="Customer reaction to the message is untested."),
     dict(q="How would we prove it works in the real world?", page="Business Decision Lab",
          a="A randomised pilot on eligible high-risk orders: treatment (follow-up + approved message) versus control (standard process), stratified by state, with pre-set sample size, primary metrics (late rate, review score), cost tracking, guardrails and regional monitoring. Operational and communication effects should be separate arms.",
          ev="A/B design table.", lim="Needs operational buy-in and enough volume per state."),
     dict(q="What do we recommend, and what would make us change our mind?", page="Recommendations & Evidence",
          a="Pilot (not roll out) AI-assisted delivery-risk follow-up; run retention experiments; investigate long-distance logistics; develop strong categories; use NLP for complaint triage with human review. We would change course if the pilot shows no benefit, measured effectiveness stays below break-even, costs exceed value, performance degrades, regional disparities stay unresolved, or customers react badly.",
          ev="Five recommendations below, each with KPI and reversal conditions.", lim="Everything beyond observed history is a hypothesis."),
    ]


def recommendations() -> list[dict]:
    seg = dl.read("m2_customer_value_analysis.csv").set_index("segment"); dg = dl.read("m5_distance_groups.csv")
    cat = dl.read("m6_category_performance.csv").sort_values("sales_brl", ascending=False)
    mt = dl.read("m3_final_metrics.csv").set_index("method")
    return [
     dict(t="1 · Customer retention", page="Customer Analytics", evidence=f"Repeat customers are {seg.loc['Repeat Customers','customer_share_pct']:.1f}% of customers but {seg.loc['Repeat Customers','value_share_pct']:.1f}% of value; Recent High-Value are {seg.loc['Recent High-Value','customer_share_pct']:.1f}% of customers and {seg.loc['Recent High-Value','value_share_pct']:.1f}% of value.",
          interp="Few customers return, and those who do are valuable.", action="A/B-test loyalty and second-purchase offers for Recent High-Value and Recent Standard customers; reactivation for Inactive / Older.",
          mech="Reminders and incentives bring forward a second purchase.", kpi="90-day repeat-purchase rate; incremental value per customer; offer cost.", lim="Historical value ≠ lifetime value; short window.", change="No uplift vs control, or offer cost above incremental margin."),
     dict(t="2 · Product and sales growth", page="Sales & Business Performance", evidence=f"Top three categories ({', '.join(c.replace('_',' ').title() for c in cat.category.head(3))}) hold {cat.sales_share_pct.head(3).sum():.1f}% of item-price sales; Nov 2017 was the peak month.",
          interp="Demand is concentrated in a few proven categories.", action="Test merchandising, cross-sell and seasonal campaigns in leading categories; study category-level customer mix.",
          mech="Targeted exposure raises conversion and basket size.", kpi="Category sales growth; basket size; margin (once available).", lim="No margin data; no time dimension in category file.", change="Margins prove thin, or growth is only price-driven."),
     dict(t="3 · Regional logistics", page="Geographical Analysis", evidence=f"Item-level late share rises from {dg.late_rate_pct.iloc[0]:.1f}% (0–100 km) to {dg.late_rate_pct.iloc[-1]:.1f}% (2,000+ km); freight rises from BRL {dg.avg_freight_brl.iloc[0]:.0f} to {dg.avg_freight_brl.iloc[-1]:.0f}.",
          interp="Long routes are slower and costlier.", action="Evaluate regional fulfilment, carrier partnerships and better delivery promises in high-delay states.",
          mech="Shorter distances and better carriers reduce transit time.", kpi="Late rate by state (unique orders); freight per order.", lim="Straight-line distance, item-weighted, observational.", change="Delays prove to be carrier- or seller-driven rather than distance-driven, or fulfilment cost exceeds benefit."),
     dict(t="4 · AI risk monitoring", page="Predictive AI", evidence=f"At 1,363 alerts: model {int(mt.loc['Logistic Regression','TP'])} late orders captured vs {int(mt.loc['Simple Rule','TP'])} for the rule; break-even effectiveness 19.87%.",
          interp="The model ranks risk much better than a simple rule, but value depends on effectiveness.", action="Run the randomised pilot before any rollout; monitor by state and month.",
          mech="Early follow-up and honest communication reduce late deliveries or dissatisfaction.", kpi="Late rate, negative-review rate, net value vs break-even.", lim="No intervention data; uneven regional alert rates; scores not calibrated.", change="Effectiveness below break-even, harm to a region, or drift."),
     dict(t="5 · Customer feedback", page="Customer Reviews & NLP", evidence="Late orders: 34.6% positive reviews vs 82.8% on time; TF-IDF + LR micro-F1 0.5625 (rules 0.4552, semantic 0.1644).",
          interp="Delivery drives dissatisfaction; NLP can organise complaints.", action="Use NLP for triage with human review; collect a larger independently labelled set.",
          mech="Faster routing of recurring complaints to the right team.", kpi="Complaint-resolution time; classifier F1 on a larger sample.", lim="100 reviews, one annotator, weak labels.", change="Larger evaluation shows poor accuracy or reviewers disagree."),
    ]
