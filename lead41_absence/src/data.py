"""Load and link GDP daily drifter fixes: shared cache (S of 5N) + own ERDDAP download (4.5-30N, 38-100E).

Output (cached to results/tracks.npz): per-fix arrays sorted by (drifter, time):
  did (int, combined id), t (days since 1970), lat, lon, undrogued (int8: 1 yes, 0 no, -1 unknown)
and per-drifter table: gdp_id (or -1), grounded (bool), end_reason.
"""
import os, glob
import numpy as np
import pandas as pd


def days(x):
    """Days since 1970-01-01 from datetime-like strings/Series; resolution-agnostic (pandas may infer s/us/ns)."""
    ts = pd.to_datetime(x, utc=True, errors="coerce")
    out = (ts - pd.Timestamp("1970-01-01", tz="UTC")) / pd.Timedelta("1D")
    return np.floor(out.to_numpy(dtype=float))
from coasts import ROOT, load_land, LandDistance

DATA = os.environ.get("MH370_DATA", os.path.join(os.path.dirname(ROOT), "data"))  # release: data dir, default <repo>/data
CACHE = os.path.join(DATA, "gdp_tracks_io_2005_2024.npz")
RAW = os.path.join(ROOT, "data_raw/gdp6h")
OUT = os.path.join(ROOT, "results/tracks.npz")
GROUND_KM = 25.0
END_CUTOFF = pd.Timestamp("2024-12-01")


def in_union(lat, lon, margin=0.0):
    a = (lat >= -50 + margin) & (lat <= 5 - margin) & (lon >= 15 + margin) & (lon <= 120 - margin)
    b = (lat >= 4.5 + margin) & (lat <= 30 - margin) & (lon >= 38 + margin) & (lon <= 100 - margin)
    return a | b


def load_cache():
    d = np.load(CACHE)
    c = pd.DataFrame(dict(cid=d["drifter_id"], t=d["time_sec"] // 86400, lat=d["lat"].astype(float),
                          lon=d["lon"].astype(float), und=d["undrogued"].astype(np.int8)))
    return c


def load_north():
    fs = sorted(glob.glob(os.path.join(RAW, "gdp_north_*.csv")))
    n = pd.concat([pd.read_csv(f, skiprows=[1]) for f in fs], ignore_index=True)
    n["t"] = days(n.time).astype(np.int64)
    dlt = days(n.drogue_lost_date)
    und = np.where(np.isnan(dlt), 0, np.where(dlt <= 0, -1, (n.t.values >= dlt).astype(int)))
    n = pd.DataFrame(dict(gid=n.ID.astype(np.int64), t=n.t, lat=n.latitude, lon=n.longitude, und=und.astype(np.int8)))
    return n.drop_duplicates(["gid", "t"])


def gdp2014():
    g = pd.read_csv(os.path.join(RAW, "gdp6h_2014.csv"), skiprows=[1])
    tt = pd.to_datetime(g.time)
    g = g[(tt.dt.hour == 0)]
    g = pd.DataFrame(dict(gid=g.ID.astype(np.int64), t=days(g.time).astype(np.int64),
                          lat=g.latitude, lon=g.longitude))
    return g


def link(c, other):
    """Map cache ids -> gdp ids by exact (t, lat, lon) matches (3 decimals)."""
    k = lambda df: (df.t.astype(np.int64).astype(str) + "_" + (df.lat * 1000).round().astype(np.int64).astype(str)
                    + "_" + (df.lon * 1000).round().astype(np.int64).astype(str))
    a = pd.DataFrame(dict(cid=c.cid.values, key=k(c).values))
    b = pd.DataFrame(dict(gid=other.gid.values, key=k(other).values))
    m = a.merge(b, on="key")
    m = m.groupby(["cid", "gid"]).size().reset_index(name="n").sort_values("n", ascending=False)
    m = m.drop_duplicates("cid").drop_duplicates("gid")
    return dict(zip(m.cid, m.gid))


def build(force=False):
    if os.path.exists(OUT) and not force:
        z = np.load(OUT)
        fixes = pd.DataFrame({k: z[k] for k in ["did", "t", "lat", "lon", "und"]})
        dr = pd.DataFrame({k: z["dr_" + k] for k in ["did", "gid", "grounded", "edge", "alive", "end_lat", "end_lon"]})
        return fixes, dr
    c = load_cache()
    n = load_north()
    g14 = gdp2014()
    m_north = link(c[c.lat >= 4.4], n[n.lat <= 5.1])
    m_14 = link(c[(c.t >= g14.t.min()) & (c.t <= g14.t.max())], g14)
    cid2gid = dict(m_14); cid2gid.update(m_north)
    # combined id space: gdp id if known else cache id (cache ids are huge, gdp ids < 1e15 mostly; keep separate via offset map)
    c["gid"] = c.cid.map(cid2gid).fillna(-1).astype(np.int64)
    ids = {}
    def did_of(cid, gid):
        key = ("g", gid) if gid >= 0 else ("c", cid)
        if key not in ids:
            ids[key] = len(ids)
        return ids[key]
    c["did"] = [did_of(a, b) for a, b in zip(c.cid.values, c.gid.values)]
    n["did"] = [did_of(-1, b) for b in n.gid.values]
    fx = pd.concat([c[["did", "gid", "t", "lat", "lon", "und"]], n[["did", "gid", "t", "lat", "lon", "und"]]])
    # prefer cache rows on duplicates (first), drop dupes
    fx = fx.drop_duplicates(["did", "t"]).sort_values(["did", "t"]).reset_index(drop=True)
    # per-drifter end
    last = fx.groupby("did").tail(1).set_index("did")
    land = load_land(); LD = LandDistance(land)
    dkm = LD.km(last.lat.values, last.lon.values)
    edge = ~in_union(last.lat.values, last.lon.values, margin=0.75)
    alive = pd.to_datetime(last.t.values, unit="D") >= END_CUTOFF
    grounded = (dkm <= GROUND_KM) & ~alive & ~edge
    gidd = fx.groupby("did").gid.max()
    dr = pd.DataFrame(dict(did=last.index.values, gid=gidd.loc[last.index].values, grounded=grounded, edge=edge,
                           alive=alive, end_lat=last.lat.values, end_lon=last.lon.values, end_km=dkm))
    np.savez(OUT, did=fx.did.values, t=fx.t.values, lat=fx.lat.values, lon=fx.lon.values, und=fx.und.values,
             **{"dr_" + k: dr[k].values for k in ["did", "gid", "grounded", "edge", "alive", "end_lat", "end_lon"]})
    return fx[["did", "t", "lat", "lon", "und"]], dr


def validate_grounding(dr):
    td = pd.read_csv(os.path.join(RAW, "gdp_typedeath.csv"), skiprows=[1])
    td = td.drop_duplicates("ID").set_index("ID").typedeath
    k = dr[dr.gid >= 0].copy()
    k["typedeath"] = k.gid.map(td)
    k = k.dropna(subset=["typedeath"])
    k = k[~k.alive & ~k.edge]
    tab = pd.crosstab(k.grounded, k.typedeath)
    return tab, len(k)


if __name__ == "__main__":
    fx, dr = build(force=True)
    print("fixes", len(fx), "drifters", len(dr), "with gdp id", int((dr.gid >= 0).sum()))
    print("grounded", int(dr.grounded.sum()), "edge", int(dr.edge.sum()), "alive", int(dr.alive.sum()))
    print("undrogued frac", (fx.und == 1).mean(), "unknown", (fx.und == -1).mean())
    tab, nk = validate_grounding(dr)
    print("validation n", nk); print(tab)
