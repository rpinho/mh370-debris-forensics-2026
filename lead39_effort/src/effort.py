"""Effort model E_c(t) (FREEZE). Events/trips are passed in as lists so this module never reads target data."""
import numpy as np
from common import *

DAYS = np.arange(T0, T_END + np.timedelta64(STEP_DAYS, "D"))


def awareness(days=DAYS, onset=FLAPERON):
    """Frozen awareness curve; onset (default the flaperon find date) is a parameter only for the A5 ablation/null runs."""
    d = (days - np.datetime64(onset, "D")).astype(int).astype(float)
    return np.where(d < 0, 0.02, 0.25 + 0.75 * np.exp(-np.maximum(d, 0) / 90.0))


def spike(days, t, amp, efold):
    d = (days - t).astype(int).astype(float)
    return np.where(d >= 0, amp * np.exp(-np.maximum(d, 0) / efold), 0.0)


def effort_daily(media=(), trips=(), use_media=True, days=DAYS, onset=FLAPERON):
    """media: list of (date, coast or None); trips: list of (coast, start, end or None).
    onset: awareness-step date (frozen: FLAPERON). Returns [NCF, ndays]."""
    E = np.tile(awareness(days, onset), (len(COASTS), 1))
    if use_media:
        for t, c in media:
            t1 = np.datetime64(t, "D") + np.timedelta64(1, "D")
            for k, name in enumerate(COASTS):
                amp = 0.5 if c is None else (1.0 if name == c else 0.25)
                E[k] += spike(days, t1, amp, 60.0)
    for c, s, e in trips:
        if c not in COASTS:
            continue
        k = COASTS.index(c)
        s = np.datetime64(s, "D"); e = np.datetime64(e, "D") if e is not None else s + np.timedelta64(13, "D")
        on = (days >= s) & (days <= e)
        E[k] += 5.0 * on
        E[k] += spike(days, e + np.timedelta64(1, "D"), 0.5, 180.0)
    return E


def to_steps(E_daily, shift_days=0, days=DAYS):
    """Average daily effort into 5-day steps; optional shift (effort series moved later by shift_days)."""
    if shift_days:
        # E_shift(t) = E(t - shift); outside the daily range use the edge value
        idx = np.clip(np.arange(E_daily.shape[1]) - shift_days, 0, E_daily.shape[1] - 1)
        E_daily = E_daily[:, idx]
    n = NSTEP * STEP_DAYS
    E = E_daily[:, :n]
    if E.shape[1] < n:
        E = np.concatenate([E, np.repeat(E[:, -1:], n - E.shape[1], 1)], 1)
    return E.reshape(E.shape[0], NSTEP, STEP_DAYS).mean(2)
