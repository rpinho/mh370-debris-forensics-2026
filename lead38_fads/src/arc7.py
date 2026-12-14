"""7th-arc points derived from public Inmarsat values (see NOTES.md / PRIOR_ART.md).

Inputs (all public):
- Satellite 3F1 ECEF position at 00:20:00 UTC, 8 Mar 2014 (Ashton et al. 2015, J. Navigation 68:1-22, Table 3;
  transcribed in github.com/kr-pr/mh370_sat_tools src/tle/data/ecef.txt): (18178.4, 38050.8, 390.5) km;
  at 00:10:00: (18177.5, 38051.7, 440.0) km. Linear interpolation to 00:19:29.
- BTO at 00:19:29: raw log value 23000 us (Inmarsat SU log released May 2014; github.com/cfinch/MH370_data p41),
  log-on-request correction -4600 us (ATSB 2014/Holland 2017) -> 18400 us.
- BTO bias -495679 us (ATSB June 2014 / Ashton et al. 2015).
- Perth GES: 31.8023 S, 115.8892 E, ~0 m.
Round-trip model: BTO - bias = 2(|S-G| + |S-A|)/c.
"""
import numpy as np
from pyproj import Transformer

C = 299792.458  # km/s
T = Transformer.from_crs("EPSG:4979", "EPSG:4978", always_xy=True)   # lon,lat,h(m) -> ECEF m
TI = Transformer.from_crs("EPSG:4978", "EPSG:4979", always_xy=True)

def sat_pos(frac=(19 * 60 + 29 - 10 * 60) / 600.0):
    a = np.array([18177.5, 38051.7, 440.0]); b = np.array([18178.4, 38050.8, 390.5])
    return a + frac * (b - a)

def ecef(lon, lat, h_km=0.0):
    x, y, z = T.transform(lon, lat, h_km * 1000.0)
    return np.array([x, y, z]) / 1000.0

def arc_range(bto=18400.0, bias=-495679.0):
    S = sat_pos(); G = ecef(115.8892, -31.8023, 0.0)
    return C * (bto - bias) * 1e-6 / 2.0 - np.linalg.norm(S - G)

def arc_lon(lat, h_km=0.0, bto=18400.0, lo=80.0, hi=115.0):
    """Longitude on the 7th arc at given latitude (southern, east of sub-satellite point) by bisection."""
    S = sat_pos(); r = arc_range(bto)
    f = lambda lon: np.linalg.norm(ecef(lon, lat, h_km) - S) - r
    a, b = lo, hi
    fa = f(a)
    for _ in range(60):
        m = 0.5 * (a + b); fm = f(m)
        if np.sign(fm) == np.sign(fa): a, fa = m, fm
        else: b = m
    return 0.5 * (a + b)

def arc_points(lats=np.arange(-20.0, -40.01, -0.5), h_km=0.0):
    return np.array([[la, arc_lon(la, h_km)] for la in lats])

def subsat():
    S = sat_pos(); lon, lat, _ = TI.transform(*(S * 1000.0)); return lat, lon

if __name__ == "__main__":
    import json, sys
    lat0, lon0 = subsat()
    pts = arc_points()
    Re = 6378.0
    def gc(la1, lo1, la2, lo2):
        p1, p2, dl = np.radians(la1), np.radians(la2), np.radians(lo2 - lo1)
        return Re * np.arccos(np.sin(p1) * np.sin(p2) + np.cos(p1) * np.cos(p2) * np.cos(dl))
    d_nmi = [gc(lat0, lon0, a, b) / 1.852 for a, b in pts]
    out = {"subsat_lat": lat0, "subsat_lon": lon0, "range_km": arc_range(),
           "points": [{"lat": float(a), "lon": float(b), "gc_from_subsat_nmi_sphere": float(d)} for (a, b), d in zip(pts, d_nmi)],
           "sensitivity_lon_shift_deg_at_h10km_lat35": arc_lon(-35, 10.0) - arc_lon(-35, 0.0)}
    json.dump(out, open(sys.argv[1], "w"), indent=1)
    print(f"subsat {lat0:.3f} {lon0:.3f} range {arc_range():.1f} km")
    for (a, b), d in zip(pts[::4], d_nmi[::4]): print(f"{a:6.1f} {b:7.2f}  {d:7.1f} nmi")
