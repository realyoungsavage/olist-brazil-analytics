"""Pure calculation helpers (no Streamlit/Plotly) so they can be unit-tested."""
from __future__ import annotations
import math
import numpy as np
import pandas as pd


class Ranking:
    """Orders ranked by a score (descending, stable tie-break by file order).
    Every budget metric is recomputed from the real labels via cumulative sums."""

    def __init__(self, preds: pd.DataFrame, score_col: str):
        order = preds[score_col].to_numpy().argsort(kind="stable")[::-1]
        # stable descending: argsort ascending then reverse flips tie order, so use lexsort on -score
        order = np.lexsort((np.arange(len(preds)), -preds[score_col].to_numpy()))
        self.y = preds["late_target"].to_numpy()[order].astype(int)
        self.n = len(self.y)
        self.positives = int(self.y.sum())
        self.cum = np.concatenate([[0], np.cumsum(self.y)])

    def at(self, k: int) -> dict:
        k = int(max(0, min(k, self.n)))
        tp = int(self.cum[k]); fp = k - tp; fn = self.positives - tp; tn = self.n - k - fn
        prec = tp / k if k else 0.0
        rec = tp / self.positives if self.positives else 0.0
        base = self.positives / self.n if self.n else 0.0
        return dict(alerts=k, tp=tp, fp=fp, fn=fn, tn=tn, precision=prec, recall=rec,
                    lift=(prec / base if base else float("nan")))

    def curve(self, ks) -> pd.DataFrame:
        return pd.DataFrame([self.at(k) | {"budget_pct": 100 * k / self.n} for k in ks])


def budget_to_alerts(pct: float, n: int) -> int:
    """Budget share -> number of alerts. Ceiling reproduces the saved 10% = 1,363 of 13,624."""
    return int(math.ceil(round(pct / 100 * n, 6)))


def economics(captured: int, contacts: int, effectiveness: float, value: float, cost: float) -> dict:
    """effectiveness as a fraction 0-1. Break-even is None when the denominator is zero."""
    gross = captured * effectiveness * value
    total = contacts * cost
    denom = captured * value
    return dict(gross=gross, cost=total, net=gross - total,
                break_even=(total / denom) if denom > 0 else None)


def net_curve(captured: int, contacts: int, value: float, cost: float, effs=None) -> pd.DataFrame:
    effs = np.linspace(0, 1, 101) if effs is None else effs
    return pd.DataFrame({"effectiveness": effs,
                         "net": [economics(captured, contacts, e, value, cost)["net"] for e in effs]})


def wilson(successes: int, n: int, z: float = 1.96):
    if n == 0:
        return (float("nan"), float("nan"))
    p = successes / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - h) / d, (c + h) / d)


def monthly_view(m: pd.DataFrame, sparse_below: int = 500) -> pd.DataFrame:
    """Add own MoM change (masked when either month is sparse) and boundary flags."""
    m = m.copy()
    m["avg_order_payment_brl"] = np.where(m["orders"] > 0, m["total_payments_brl"] / m["orders"], np.nan)
    m["sparse"] = m["orders"] < sparse_below
    m["last_obs"] = False
    m.loc[m.index[-1], "last_obs"] = True
    prev_orders = m["orders"].shift(1)
    mom = m["total_payments_brl"].pct_change() * 100
    mom[(m["orders"] < sparse_below) | (prev_orders < sparse_below)] = np.nan
    m["mom_pct"] = mom
    m["flag"] = np.where(m["sparse"], "Sparse month", np.where(m["last_obs"], "Final observed month", ""))
    return m


def small_sample(n: int, threshold: int = 100) -> bool:
    return n < threshold
