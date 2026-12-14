"""S2: composite log-likelihood of start latitude from the debris find table, per drift class (FREEZE.md).
Usage: python src/score.py  -> results/s2_latitude.json
Column mapping (see FREEZE_AMENDMENTS.md) is in COLS below."""
import os, sys, json
import numpy as np
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model as M
import controls as C

RES = os.path.join(M.LEAD, 'results')
FINDS = os.path.join(os.path.dirname(M.LEAD), 'shared/debris_finds.csv')
COLS = json.load(open(os.path.join(M.LEAD, 'src/columns.json')))
NCDF_SCORE = 330   # 1650 d: covers the latest sensitivity-set find (D30, 1621 d); bug 6 / amendment A4. Strict finds <= 1056 d.


def load_finds(strict=True):
    df = pd.read_csv(FINDS)
    c = COLS
    df = df.rename(columns={c['lat']: '_lat', c['lon']: '_lon'})
    d1 = pd.to_datetime(df[c['date']], errors='coerce')
    d0 = pd.to_datetime(df[c['onshore_override']], errors='coerce')
    df['_date'] = d0.where(d0.notna(), d1)
    ok = df['_lat'].notna() & df['_lon'].notna() & df['_date'].notna() & (df['_lon'] < 70)
    ok &= ~df[c['id']].isin(c['exclude_ids'])
    vals = c['strict_values'] if strict else c['all_values']
    ok &= df[c['status']].astype(str).str.strip().str.lower().isin(vals)
    d = df[ok].copy()
    d['_t'] = (d['_date'] - pd.Timestamp('2014-03-08')).dt.days.astype(float)
    return d, df


def score(P, starts, coastal, finds):
    bank = []
    for _, r in finds.iterrows():
        tg = M.target_near(r['_lat'], r['_lon'], coastal)
        F = np.cumsum(M.first_passage(P, starts, tg, NCDF_SCORE), 1)
        bank.append((F, r['_t']))
    ll = sum(np.log(np.maximum(C.EPS, C.window_prob(F, t))) for F, t in bank)
    llc = sum(np.log(np.maximum(C.EPS, C.cum_prob(F, t))) for F, t in bank)
    per = [np.log(np.maximum(C.EPS, C.window_prob(F, t))).tolist() for F, t in bank]
    return ll, llc, per


def main():
    ocean, coastal, _ = M.masks()
    lats, lons, starts = M.arc_starts()
    specs = {'D': ('D', None, 0.0, None), 'U': ('U', None, 0.0, None),
             'U+1%': ('U', None, 0.01, None), 'U+2%': ('U', None, 0.02, None)}
    Ps = M.get_matrices(list(specs.values()))
    mats = {k: Ps[v] for k, v in specs.items()}
    for w in (0.25, 0.5, 0.75):
        mats[f'mix_w{w}'] = ((1 - w) * Ps[specs['D']] + w * Ps[specs['U']]).tocsr()
    out = {'lats': lats.tolist()}
    for strict in (True, False):
        d, df = load_finds(strict)
        key = 'strict' if strict else 'all'
        out[key] = {'n_finds': int(len(d)), 'find_ids': d[COLS['id']].tolist(), 'classes': {}}
        for name, P in mats.items():
            ll, llc, per = score(P, starts, coastal, d)
            nn, ss = C.support(ll, lats)
            nc, sc = C.support(llc, lats)
            out[key]['classes'][name] = {
                'logL': ll.tolist(), 'best_lat': float(lats[np.argmax(ll)]), 'support_N_S': [nn, ss],
                'R': float(ll.max() - ll.min()),
                'logL_cum': llc.tolist(), 'best_lat_cum': float(lats[np.argmax(llc)]), 'support_cum_N_S': [nc, sc],
                'R_cum': float(llc.max() - llc.min()),
                'n_finds_at_eps_floor_by_lat': (np.array(per) <= np.log(C.EPS) + 1e-9).sum(0).tolist()}
            print(key, name, 'best', lats[np.argmax(ll)], 'support', (nn, ss), 'R', round(float(ll.max() - ll.min()), 2),
                  '| cum best', lats[np.argmax(llc)], (nc, sc), flush=True)
    json.dump(out, open(os.path.join(RES, 's2_latitude.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
