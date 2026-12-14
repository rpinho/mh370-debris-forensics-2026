"""Regression tests; every bug found became one. Run: python tests/test_lead41.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import numpy as np, pandas as pd
import data, arc, coasts as C, likelihood as LK, markov as M, model


def test_days_resolution():   # bug 1: pandas inferred second resolution, int64//1e9 gave ~12 days
    assert data.days(pd.Series(["1970-01-02T00:00:00Z"]))[0] == 1
    assert data.days(pd.Series(["2014-03-08T00:00:00Z"]))[0] == model.START_DAY


def test_arc_anchors():
    for la, lo in arc.ANCHORS:
        assert abs(arc.arc_lon(la) - lo) < 0.02
    assert abs(arc.arc_lon(-35.6) - 92.8) < 0.6     # CSIRO point


def test_island_cells():      # bug 2: NE-50m lacked Maldives/Rodrigues; gazetteer added (A3)
    r = C.build()["region"]
    assert (r == "MDV").sum() >= 10 and (r == "MUS").sum() >= 3 and (r == "CCX").sum() == 2


def test_hazard_is_probability():   # bug 3: shrinkage rate exceeded 1 for Somalia (A1)
    g, pr = model.setup(1)
    _, b, info = M.matrices(pr)
    assert (b >= 0).all() and (b < 1).all()


def test_absence_lik_closed_form():
    codes = LK.coast_list()
    E = np.random.default_rng(0).random((3, len(codes))) + 0.01
    P = np.ones((1, len(codes)))
    cnt = np.array([3, 2, 4, 1, 0, 2] + [0] * 6)
    W = E[:, :6].sum(1); A = E[:, 6:].sum(1)
    assert np.allclose(LK.loglik(E, P, cnt, codes)[0], 12 * np.log(W / (W + A)))


def test_rows_stochastic():
    g, pr = model.setup(1)
    Ps, b, _ = M.matrices(pr)
    for P in Ps:
        s = np.asarray(P.sum(1)).ravel()
        assert np.allclose(s[s > 0], 1.0)


def test_grounding_validation():
    fx, dr = data.build()
    tab, n = data.validate_grounding(dr)
    recall = tab.loc[True, 1] / tab[1].sum()
    fp = tab.loc[True].drop(1).sum() / tab.drop(columns=1).values.sum()
    assert recall > 0.6 and fp < 0.15, (recall, fp)


def test_prior_arg_default_unchanged():   # A6: optional prior argument must not change frozen draws
    codes = LK.coast_list(False)
    a = LK.draw_p(codes, 50, np.random.default_rng(1))
    b = LK.draw_p(codes, 50, np.random.default_rng(1), prior=dict(LK.PRIOR))
    assert np.array_equal(a, b) and np.array_equal(LK.median_p(codes), LK.median_p(codes, prior=LK.PRIOR))


def test_zero_absent_outcome_depends_only_on_n():   # A6: with no absent-coast finds the result is a function of n
    codes = LK.coast_list(False)
    rng = np.random.default_rng(0)
    E = rng.random((10, len(codes))); P = LK.draw_p(codes, 20, rng)
    isabs = np.array([c not in C.FIND for c in codes])
    c1 = np.zeros(len(codes)); c2 = np.zeros(len(codes))
    c1[np.where(~isabs)[0][0]] = 21; c2[np.where(~isabs)[0]] = [5, 4, 3, 3, 3, 3]
    assert np.allclose(LK.loglik(E, P, c1, codes), LK.loglik(E, P, c2, codes))


def test_pooled_holdout_cells():   # A6: pooled transport holdout has every expected count >= 5
    import json
    fn = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "amend_a6.json")
    if os.path.exists(fn):
        h = json.load(open(fn))["holdout_pooled"]["pooled_4cells"]
        assert h["min_expected"] >= 5


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"):
            f(); print("PASS", k)
