"""Builds two tiny derived files so the deployed app does not need the 164 MB raw data or the 13 MB dev mapping.
Run from the project root of the ORIGINAL project (needs data/raw and artifacts/orders_customers_dev.csv):
    python prepare_deploy_data.py
Outputs: artifacts/source_stats.json, artifacts/validation_order_customers.csv  (paths are relative; no secrets)."""
import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent
ART, RAW = ROOT / "artifacts", ROOT / "data" / "raw"

o = pd.read_csv(RAW / "olist_orders_dataset.csv", usecols=["order_id", "order_status", "customer_id", "order_purchase_timestamp"])
c = pd.read_csv(RAW / "olist_customers_dataset.csv", usecols=["customer_id", "customer_unique_id"])
stats = dict(source_orders=int(len(o)), delivered_orders=int((o.order_status == "delivered").sum()), unique_customers=int(c.customer_unique_id.nunique()),
             first=str(o.order_purchase_timestamp.min())[:10], last=str(o.order_purchase_timestamp.max())[:10], from_raw=True)
(ART / "source_stats.json").write_text(json.dumps(stats), encoding="utf-8")

preds = pd.read_csv(ART / "validation_predictions.csv", usecols=["order_id"])
m = pd.read_csv(ART / "orders_customers_dev.csv").drop_duplicates("order_id")[["order_id", "customer_unique_id"]]
out = preds.merge(m, on="order_id", how="left")
assert len(out) == len(preds) and out.customer_unique_id.notna().all(), "mapping incomplete"
out.to_csv(ART / "validation_order_customers.csv", index=False)
print(stats, len(out))
