"""S1 (Markov timetable from the 7th arc per drift class) and S1-direct (real GDP drifters crossing the arc band).
Writes results/s1_timetable.json and results/s1_direct.json."""
import os, sys, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model as M

RES = os.path.join(M.LEAD, 'results')
NSTEP = 180


def targets(coastal):
    cla, clo = M.centre(np.arange(M.N))
    rm = M.target_near(-21.1, 55.5, coastal) | M.target_near(-20.2, 57.5, coastal)
    mt = coastal & (clo < 41.5) & (cla > -27) & (cla < -4.5)
    wio = coastal & (clo < 60) & (cla < 0)
    return {'Reunion_Mauritius': rm, 'Mozambique_Tanzania': mt, 'any_WIO_coast': wio}


def summarize(f):
    F = np.cumsum(f, 1)
    days = M.DT_DAYS * (np.arange(NSTEP) + 1)
    med = []
    for row in F:
        if row[-1] <= 0:
            med.append(None); continue
        med.append(float(days[np.searchsorted(row, 0.5 * row[-1])]))
    return F, days, med


def s1():
    ocean, coastal, _ = M.masks()
    lats, lons, starts = M.arc_starts()
    T = targets(coastal)
    specs = {'D': ('D', None, 0.0, None), 'U': ('U', None, 0.0, None),
             'U+1%': ('U', None, 0.01, None), 'U+2%': ('U', None, 0.02, None)}
    Ps = M.get_matrices(list(specs.values()))
    out = {'lats': lats.tolist(), 'lons': lons.tolist(), 'classes': {}}
    mats = {k: Ps[v] for k, v in specs.items()}
    for w in (0.25, 0.5, 0.75):
        mats[f'mix_w{w}'] = ((1 - w) * Ps[specs['D']] + w * Ps[specs['U']]).tocsr()
    Pseas = M.get_matrices([(c, None, 0.0, s) for c in 'DU' for s in ('NDJFMA', 'MJJASO')])
    for name, P in list(mats.items()) + [('D_seasonal', None), ('U_seasonal', None)]:
        res = {}
        for tn, tg in T.items():
            if P is None:
                c = name[0]
                f = M.first_passage_seasonal({'NDJFMA': Pseas[(c, None, 0.0, 'NDJFMA')], 'MJJASO': Pseas[(c, None, 0.0, 'MJJASO')]}, starts, tg, NSTEP)
            else:
                f = M.first_passage(P, starts, tg, NSTEP)
            F, days, med = summarize(f)
            res[tn] = {'P_by_508d': F[:, np.searchsorted(days, 508) - 1].tolist(),
                       'P_by_730d': F[:, np.searchsorted(days, 730) - 1].tolist(),
                       'P_by_900d': F[:, -1].tolist(),
                       'median_first_arrival_days_given_900d': med,
                       'cdf_every_30d': F[:, 5::6].round(5).tolist()}
        out['classes'][name] = res
        print(name, 'R/M P<=508d', np.round(res['Reunion_Mauritius']['P_by_508d'], 3)[::4],
              'M/T P<=730d', np.round(res['Mozambique_Tanzania']['P_by_730d'], 3)[::4], flush=True)
    json.dump(out, open(os.path.join(RES, 's1_timetable.json'), 'w'), indent=1)
    return out


def s1_direct():
    ocean, coastal, _ = M.masks()
    T = targets(coastal)
    wio = T['any_WIO_coast']
    a = json.load(open(os.path.join(RES, 'arc7_points.json')))['points']
    al = np.array([p['lat'] for p in a]); ao = np.array([p['lon'] for p in a])
    g = M.load_gdp()
    order = np.lexsort((g['time_sec'], g['drifter_id']))
    ids, t, la, lo, und = (g[k][order] for k in ('drifter_id', 'time_sec', 'lat', 'lon', 'undrogued'))
    la = la.astype(float); lo = lo.astype(float)
    cells = M.cell_of(la, lo)
    inwio = np.append(wio, False)[cells]
    rm = np.append(T['Reunion_Mauritius'], False)[cells]
    mt = np.append(T['Mozambique_Tanzania'], False)[cells]
    band = (la <= -20) & (la >= -40)
    near = band & (np.abs(lo - np.interp(la, al[::-1], ao[::-1])) <= 1.0)
    rows = []
    bounds = np.r_[0, np.nonzero(np.diff(ids.astype(np.int64)))[0] + 1, len(ids)]
    for b0, b1 in zip(bounds[:-1], bounds[1:]):
        idx = np.nonzero(near[b0:b1])[0] + b0
        last = -10 ** 12
        for i in idx:
            if t[i] - last < 60 * 86400:
                continue
            last = t[i]
            fut = np.arange(i, b1)
            def first(mask):
                h = fut[mask[fut]]
                return (float((t[h[0]] - t[i]) / 86400), bool(und[h[0]])) if len(h) else (None, None)
            dW, uW = first(inwio); dR, _ = first(rm); dM, _ = first(mt)
            rows.append({'drifter': int(ids[i]), 'start_date': str(t[i].astype('datetime64[s]'))[:10],
                         'start_month': int(str(t[i].astype('datetime64[s]'))[5:7]),
                         'start_lat': float(la[i]), 'start_lon': float(lo[i]), 'undrogued_at_start': bool(und[i]),
                         'track_days_after': float((t[b1 - 1] - t[i]) / 86400),
                         'days_to_WIO_coast': dW, 'undrogued_at_WIO_arrival': uW,
                         'days_to_Reunion_Mauritius': dR, 'days_to_Mozambique_Tanzania': dM,
                         'end_lat': float(la[b1 - 1]), 'end_lon': float(lo[b1 - 1])})
    json.dump(rows, open(os.path.join(RES, 's1_direct.json'), 'w'), indent=0)
    # summary
    def summ(sel):
        r = [x for x in rows if sel(x)]
        hit = [x for x in r if x['days_to_WIO_coast'] is not None]
        long_ = [x for x in r if x['track_days_after'] >= 508]
        return {'n_starts': len(r), 'n_drifters': len({x['drifter'] for x in r}),
                'n_tracked_>=508d': len(long_),
                'n_reach_WIO_coast': len(hit),
                'days_to_WIO': sorted(round(x['days_to_WIO_coast']) for x in hit),
                'start_lats_of_hits': [round(x['start_lat'], 1) for x in sorted(hit, key=lambda x: x['days_to_WIO_coast'])],
                'n_reach_RM': sum(x['days_to_Reunion_Mauritius'] is not None for x in r),
                'n_reach_MT': sum(x['days_to_Mozambique_Tanzania'] is not None for x in r)}
    S = {'drogued_at_start': summ(lambda x: not x['undrogued_at_start']),
         'undrogued_at_start': summ(lambda x: x['undrogued_at_start']),
         'drogued_at_start_MarApr': summ(lambda x: not x['undrogued_at_start'] and x['start_month'] in (3, 4)),
         'undrogued_at_start_MarApr': summ(lambda x: x['undrogued_at_start'] and x['start_month'] in (3, 4))}
    for lo_, hi_ in ((-20, -25), (-25, -30), (-30, -35), (-35, -40.01)):
        S[f'all_lat_{lo_}_{int(hi_)}'] = summ(lambda x, a=lo_, b=hi_: b < x['start_lat'] <= a)
    json.dump(S, open(os.path.join(RES, 's1_direct_summary.json'), 'w'), indent=1)
    for k, v in S.items():
        print(k, {kk: vv for kk, vv in v.items() if kk not in ('days_to_WIO', 'start_lats_of_hits')}, v['days_to_WIO'][:15])
    return S


if __name__ == '__main__':
    s1()
    s1_direct()
