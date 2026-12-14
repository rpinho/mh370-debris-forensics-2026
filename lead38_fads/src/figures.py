"""Figures from results/*.json."""
import os, sys, json, glob
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model as M

R = os.path.join(M.LEAD, 'results'); FG = os.path.join(M.LEAD, 'figures')
os.makedirs(FG, exist_ok=True)
COL = {'D': '#1f77b4', 'U': '#d62728', 'U+1%': '#ff7f0e', 'U+2%': '#8c564b', 'mix_w0.5': '#7f7f7f'}

s1 = json.load(open(os.path.join(R, 's1_timetable.json')))
lats = np.array(s1['lats'])
fig, ax = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
for k, c in COL.items():
    ax[0].plot(lats, s1['classes'][k]['Reunion_Mauritius']['P_by_508d'], color=c, label=k)
    ax[1].plot(lats, s1['classes'][k]['Mozambique_Tanzania']['P_by_730d'], color=c, label=k)
ax[0].set_title('P(first reach Réunion/Mauritius ≤ 508 d)'); ax[1].set_title('P(first reach Mozambique/Tanzania ≤ 730 d)')
for a in ax:
    a.set_xlabel('start latitude on 7th arc'); a.axhline(0.05, ls=':', c='k'); a.axhline(0.005, ls=':', c='0.6')
ax[0].set_ylabel('probability (GDP Markov chain)'); ax[0].legend(frameon=False)
fig.tight_layout(); fig.savefig(os.path.join(FG, 's1_timetable.png'), dpi=130)

f = os.path.join(R, 's2_latitude.json')
if os.path.exists(f):
    s2 = json.load(open(f))
    fig, ax = plt.subplots(1, 2, figsize=(10, 4))
    for i, key in enumerate(('strict', 'all')):
        for k, c in COL.items():
            ll = np.array(s2[key]['classes'][k]['logL'])
            ax[i].plot(lats, ll - ll.max(), color=c, label=k)
        ax[i].axhline(-2, ls=':', c='k'); ax[i].set_ylim(-30, 1)
        ax[i].set_title(f"{key} finds (n={s2[key]['n_finds']}): ΔlogL"); ax[i].set_xlabel('start latitude')
    ax[0].legend(frameon=False); fig.tight_layout(); fig.savefig(os.path.join(FG, 's2_latitude.png'), dpi=130)

cf = sorted(glob.glob(os.path.join(R, 'controls_N*.json')))
if cf:
    c = json.load(open(cf[0]))
    fig, ax = plt.subplots(figsize=(6, 4))
    for n, r in c['results'].items():
        ax.plot(lats, r['genU_infU']['median_abs_err_by_lat'], label=f'U->U N={n}')
        ax.plot(lats, r['genD_infD']['median_abs_err_by_lat'], ls='--', label=f'D->D N={n}')
    ax.axhline(3, c='k', ls=':'); ax.set_xlabel('planted start latitude'); ax.set_ylabel('median |error| (deg)')
    ax.legend(frameon=False, fontsize=7); fig.tight_layout(); fig.savefig(os.path.join(FG, 'c1_recovery.png'), dpi=130)
print('figures written')

f = os.path.join(R, 'seed_spread.json')
if os.path.exists(f):
    sd = json.load(open(f))
    fig, ax = plt.subplots(1, 2, figsize=(10, 4))
    names = list(sd['spread'].keys())
    for i, k in enumerate(names):
        rows = sd['spread'][k]['per_seed']
        x = np.full(len(rows), i) + np.linspace(-0.15, 0.15, len(rows))
        ax[0].errorbar(x, [r['best'] for r in rows], yerr=[[r['best'] - r['sup_S'] for r in rows], [r['sup_N'] - r['best'] for r in rows]],
                       fmt='o', ms=3, color=COL.get(k, 'k'), lw=0.8)
        ax[0].plot(x + 0.3, [r['best_cum'] for r in rows], 'x', color=COL.get(k, 'k'), ms=4)
        ax[1].plot(x, [r['R'] for r in rows], 'o', ms=3, color=COL.get(k, 'k'))
        ax[1].plot(x, [r['p95'] for r in rows], '_', ms=8, color='k')
    for a in ax:
        a.set_xticks(range(len(names))); a.set_xticklabels(names)
    ax[0].set_ylabel('best start latitude (o: window, support bar; x: cumulative)')
    ax[1].set_ylabel('R = max-min logL (o) vs own null p95 (-)')
    ax[0].set_title(f"drifter-resample spread, {sd['n_seeds']} seeds")
    fig.tight_layout(); fig.savefig(os.path.join(FG, 'seed_spread.png'), dpi=130)
print('figures written (seeds)')
