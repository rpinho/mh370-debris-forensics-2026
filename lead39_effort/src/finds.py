"""Load shared/debris_finds.csv and map to frozen coasts / steps (FREEZE rules)."""
import os
import numpy as np, pandas as pd
from pyproj import Geod
from common import *

TIERS = {"primary": ["confirmed", "almost_certain", "highly_likely", "likely"],
         "top_tier": ["confirmed"],
         "confirmed_almost_certain": ["confirmed", "almost_certain"],
         "with_unknown": ["confirmed", "almost_certain", "highly_likely", "likely", "unknown"]}
G = Geod(ellps="WGS84")


def coast_of(lat, lon):
    for name in ["REU", "MUS", "ROD", "MDG", "COM", "MOZ", "ZAF", "TZA"]:
        x0, x1, y0, y1 = COAST_BOX[name]
        if name == "MDG":  # amendment A1: COM box takes precedence over MDG
            cx0, cx1, cy0, cy1 = COAST_BOX["COM"]
            if cx0 <= lon <= cx1 and cy0 <= lat <= cy1:
                return "COM", 0.0
        if x0 <= lon <= x1 and y0 <= lat <= y1:
            return name, 0.0
    best, bd = None, 1e9
    for name, (x0, x1, y0, y1) in COAST_BOX.items():
        d = G.inv(lon, lat, np.clip(lon, x0, x1), np.clip(lat, y0, y1))[2] / 1e3
        if d < bd:
            best, bd = name, d
    return (best, bd) if bd <= 500 else (None, bd)


def load(tier="primary", onshore=False):
    """onshore=True (A5, referee R1 finding 10): use earliest_known_onshore_date where the table gives one (only D04)."""
    d = pd.read_csv(os.path.join(SHARED, "debris_finds.csv"))
    d = d[d["classification"].isin(TIERS[tier])].copy()
    rows, dropped = [], []
    for _, r in d.iterrows():
        c, dist = coast_of(r["lat"], r["lon"])
        col = "earliest_known_onshore_date" if onshore and pd.notna(r["earliest_known_onshore_date"]) else "find_date"
        t = np.datetime64(pd.Timestamp(r[col]).date())
        if c is None or t < T0 or t > T_END:
            dropped.append(dict(item=r["item_id"], country=r["country"], reason=f"no coast within 500 km ({dist:.0f} km)" if c is None else "outside window"))
            continue
        rows.append(dict(item=r["item_id"], coast=c, date=str(t), k=int((t - T0).astype(int) // STEP_DAYS),
                         cls=r["classification"], country=r["country"]))
    df = pd.DataFrame(rows)
    ci = np.array([COASTS.index(c) for c in df["coast"]]); ki = df["k"].values
    return df, ci, ki, dropped
