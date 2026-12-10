"""Cached loaders for saved analytical outputs. Nothing here retrains or alters source files."""
from __future__ import annotations
import json
from pathlib import Path
import pandas as pd

try:
    import streamlit as st
    cache = st.cache_data(show_spinner=False)
    cache_res = st.cache_resource(show_spinner=False)
except Exception:  # allows tests without Streamlit
    def cache(f): return f
    cache_res = cache

from .calc import Ranking

ROOT = Path(__file__).resolve().parents[1]
ART, RAW, ASSETS = ROOT / "artifacts", ROOT / "data" / "raw", ROOT / "dashboard" / "assets"

STATE_NAMES = {"AC": "Acre", "AL": "Alagoas", "AP": "Amapá", "AM": "Amazonas", "BA": "Bahia", "CE": "Ceará",
    "DF": "Distrito Federal", "ES": "Espírito Santo", "GO": "Goiás", "MA": "Maranhão", "MT": "Mato Grosso",
    "MS": "Mato Grosso do Sul", "MG": "Minas Gerais", "PA": "Pará", "PB": "Paraíba", "PR": "Paraná",
    "PE": "Pernambuco", "PI": "Piauí", "RJ": "Rio de Janeiro", "RN": "Rio Grande do Norte",
    "RS": "Rio Grande do Sul", "RO": "Rondônia", "RR": "Roraima", "SC": "Santa Catarina",
    "SP": "São Paulo", "SE": "Sergipe", "TO": "Tocantins"}
IBGE_CODE = {"11": "RO", "12": "AC", "13": "AM", "14": "RR", "15": "PA", "16": "AP", "17": "TO", "21": "MA",
    "22": "PI", "23": "CE", "24": "RN", "25": "PB", "26": "PE", "27": "AL", "28": "SE", "29": "BA", "31": "MG",
    "32": "ES", "33": "RJ", "35": "SP", "41": "PR", "42": "SC", "43": "RS", "50": "MS", "51": "MT", "52": "GO",
    "53": "DF"}
GEOJSON_URLS = [
    "https://servicodados.ibge.gov.br/api/v3/malhas/paises/BR?intrarregiao=UF&qualidade=minima&formato=application/vnd.geo+json",
    "https://raw.githubusercontent.com/codeforamerica/click_that_hood/master/public/data/brazil-states.geojson",
]
REQUIRED = [
    "segments.csv", "m2_customer_value_analysis.csv", "m6_category_performance.csv", "m6_seller_performance.csv",
    "m6_monthly_sales_trends.csv", "m5_geolocation_clean.csv", "m5_regional_performance.csv", "m5_distance_groups.csv",
    "m5_same_vs_other_state.csv", "m3_final_metrics.csv", "model_vs_rule.csv", "validation_predictions.csv",
    "m3_feature_coefficients.csv", "m4_review_score_distribution.csv", "m4_positive_delivery_comparison.csv",
    "m4_three_method_comparison.csv", "m4_three_method_categories.csv", "m7_business_scenarios.csv",
    "m7_regional_fairness.csv"]
OPTIONAL = ["robustness_check.csv", "model_calibration.csv", "monthly_model_performance.csv",
            "nlp_extended_summary.csv", "nlp_manual_audit_sample.csv", "nlp_negative_bigrams.csv",
            "validation_order_customers.csv", "source_stats.json", "nlp_validation_metrics.csv"]


def missing_files() -> list[str]:
    return [f for f in REQUIRED if not (ART / f).exists()]


@cache
def read(name: str) -> pd.DataFrame:
    return pd.read_csv(ART / name, encoding="utf-8-sig")


def read_opt(name: str):
    return read(name) if (ART / name).exists() else None


@cache
def ranking(score_col: str) -> Ranking:
    return Ranking(read("validation_predictions.csv"), score_col)


@cache
def source_stats() -> dict:
    """Source-table counts straight from the raw files (documented fallback if raw files are absent)."""
    out = dict(source_orders=99441, delivered_orders=96478, unique_customers=None, first=None, last=None, from_raw=False)
    packed = ART / "source_stats.json"          # tiny precomputed copy used on deployment (no raw data shipped)
    if packed.exists():
        try:
            return json.loads(packed.read_text(encoding="utf-8"))
        except Exception:
            pass
    try:
        o = pd.read_csv(RAW / "olist_orders_dataset.csv", usecols=["order_id", "order_status", "customer_id", "order_purchase_timestamp"])
        c = pd.read_csv(RAW / "olist_customers_dataset.csv", usecols=["customer_id", "customer_unique_id"])
        out.update(source_orders=len(o), delivered_orders=int((o.order_status == "delivered").sum()),
                   unique_customers=int(c.customer_unique_id.nunique()),
                   first=str(o.order_purchase_timestamp.min())[:10], last=str(o.order_purchase_timestamp.max())[:10], from_raw=True)
    except Exception:
        pass
    return out


@cache
def alerted_unique_customers(score_col: str, k: int):
    """Unique customer_unique_id behind the top-k alerted orders (None if mapping file is missing)."""
    ids = read_opt("validation_order_customers.csv")      # compact mapping for the 13,624 validation orders
    if ids is None:
        ids = read_opt("orders_customers_dev.csv")
    if ids is None:
        return None
    preds = read("validation_predictions.csv")
    order = pd.Series(preds[score_col].to_numpy()).rank(method="first", ascending=False).to_numpy()
    top = preds.loc[order <= k, "order_id"]
    m = ids.drop_duplicates("order_id").set_index("order_id")["customer_unique_id"]
    return int(top.map(m).nunique())


def _douglas_peucker(pts, tol):
    """Iterative Ramer-Douglas-Peucker simplification of an (n,2) lon/lat ring (tolerance in degrees)."""
    import numpy as np
    pts = np.asarray(pts, float); n = len(pts)
    if n < 8: return pts
    keep = np.zeros(n, bool); keep[0] = keep[-1] = True; stack = [(0, n - 1)]
    while stack:
        i, j = stack.pop()
        if j <= i + 1: continue
        a, b = pts[i], pts[j]; seg = pts[i + 1:j]; d = b - a; L = (d ** 2).sum()
        if L == 0: dist = np.hypot(*(seg - a).T)
        else: dist = np.abs(d[0] * (seg[:, 1] - a[1]) - d[1] * (seg[:, 0] - a[0])) / L ** 0.5
        k = int(dist.argmax())
        if dist[k] > tol: m = i + 1 + k; keep[m] = True; stack += [(i, m), (m, j)]
    return pts[keep]


@cache
def state_polygons() -> dict:
    """{UF: [ring, ...]} with ring = [[lon, lat], ...]. Uses the compact packaged asset; if absent, builds it
    from the full state GeoJSON (local or downloaded) and saves it. Empty dict if neither is available."""
    packed = ASSETS / "brazil_state_polygons.json"
    if packed.exists():
        return json.loads(packed.read_text(encoding="utf-8"))
    gj, _ = brazil_geojson()
    if not gj: return {}
    out = {}
    for f in gj["features"]:
        geom = f["geometry"]; polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
        rings = []
        for poly in polys:
            r = _douglas_peucker(poly[0], 0.015)
            if len(r) >= 4: rings.append([[round(x, 3), round(y, 3)] for x, y in r])
        out[f["id"]] = rings
    try: packed.write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8")
    except Exception: pass
    return out


@cache
def state_centroids() -> pd.DataFrame:
    g = read("m5_geolocation_clean.csv")
    return g.groupby("state", as_index=False)[["latitude", "longitude"]].mean()


@cache_res
def brazil_geojson():
    """Return (geojson, source) with feature.id = UF code. Tries local asset, then free public downloads.
    Returns (None, reason) when neither is available so the map page can fall back gracefully."""
    local = ASSETS / "brazil_states.geojson"
    gj, src = None, ""
    if local.exists():
        gj, src = json.loads(local.read_text(encoding="utf-8")), "local asset"
    else:
        import urllib.request
        for url in GEOJSON_URLS:
            try:
                with urllib.request.urlopen(url, timeout=20) as r:
                    gj = json.loads(r.read().decode("utf-8"))
                src = url
                break
            except Exception:
                continue
    if gj is None:
        return None, "Boundary file unavailable (no local asset and download failed)."
    ok = 0
    for f in gj.get("features", []):
        p = f.get("properties", {})
        uf = p.get("sigla") or p.get("SIGLA") or p.get("abbrev") or IBGE_CODE.get(str(p.get("codarea", ""))[:2])
        if uf:
            f["id"] = uf; ok += 1
    if ok < 27:
        return None, f"Boundary file recognised only {ok}/27 states."
    if not local.exists():
        try:
            local.write_text(json.dumps(gj), encoding="utf-8")
        except Exception:
            pass
    return gj, src
