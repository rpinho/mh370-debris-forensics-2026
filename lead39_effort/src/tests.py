"""Unit tests (run: python src/tests.py)."""
import numpy as np
from common import *
import arc, likelihood as L, effort


def test_arc():
    assert abs(arc.lon_at_lat(-35.6) - 92.8) < 0.02
    assert abs(arc.dist_to_arc_km(np.array([-35.6]), np.array([92.8]))[0]) < 1


def test_stock():
    rng = np.random.default_rng(0); a = rng.random((2, 3, 50))
    S = L.stock(a, 180.0); r = np.exp(-5 / 180)
    k = 37; brute = sum(a[..., j] * r ** (k - j) for j in range(k + 1))
    assert np.allclose(S[..., k], brute)


def test_normalise():
    rng = np.random.default_rng(1); lam = rng.random((4, 8, 30))
    assert np.allclose(L.normalise(lam, True).reshape(4, -1).sum(1), 1)
    assert np.allclose(L.normalise(lam, False).sum(2), 1)


def test_clusters():
    ci = np.array([0, 0, 0, 1, 1]); ki = np.array([0, 2, 10, 0, 1])
    c = L.clusters(ci, ki, 14)
    assert c[0] == c[1] and c[2] != c[1] and c[3] == c[4] and c[3] != c[0]


def test_effort_shift():
    E = effort.effort_daily()
    s0 = effort.to_steps(E); s1 = effort.to_steps(E, 182)
    k_flap = int((FLAPERON - T0).astype(int) // 5)
    assert s0[0, k_flap + 2] > 0.5 and s1[0, k_flap + 2] < 0.05


def test_chain_mass():
    import transitions, chain
    Ms = transitions.matrices(transitions.build_pairs())
    V = chain.start_vectors()[:, :2]
    A = chain.run(Ms, V, nstep=100)
    assert np.all(A >= 0) and np.all(A.sum((1, 2)) <= 1 + 1e-9)


def test_windage_mass():
    import windage
    f = windage.shift_operator_factory(0.01)
    M = f(np.datetime64("2015-01-10"))
    assert np.allclose(np.asarray(M.sum(0)).ravel(), 1)


def test_wind_coverage_every_month():
    """A4: every month in the wind operator must have non-zero wind on (almost) every ocean cell.
    The pre-2026-12-14 ASCAT file had 0 valid cells in May 2014 and nan_to_num turned that into zero windage."""
    import windage
    months, U, V = windage.monthly_wind_1deg()
    cov = windage.ocean_coverage(U, V)
    assert len(months) == 34 and str(months[0]) == "2014-03", (len(months), months[0])
    bad = {str(m): round(float(c), 3) for m, c in zip(months, cov) if c < 0.95}
    assert not bad, f"months with low ocean wind coverage: {bad}"
    assert cov.min() > 0.95
    # the step factory must also accept every month 2014-03..2019-12 (falls back to calendar-month climatology)
    f = windage.shift_operator_factory(0.01)
    for d in np.arange(np.datetime64("2014-03"), np.datetime64("2020-01")):
        M = f(np.datetime64(d, "D") + np.timedelta64(9, "D"))
        assert M.nnz > 0


def test_bootstrap_matches_brute_force():
    """A5: bootstrap log-likelihoods (einsum) equal the explicit weighted sum and are finite."""
    import fit
    rng = np.random.default_rng(3)
    p = L.normalise(rng.random((5, 8, 40)))
    ci = rng.integers(0, 8, 12); ki = rng.integers(0, 40, 12)
    r = fit.bootstrap({"N": p, "C": p, "B": p}, ci, ki, nboot=50, seed=1)
    W = L.bootstrap_weights(L.clusters(ci, ki), 50, np.random.default_rng(1))
    v = np.log(p[:, ci, ki]); brute = (W[:, None, :] * v[None]).sum(2)
    assert np.allclose(np.einsum("bn,mn->bm", W, v), brute)
    est = BIN_CENTRES[brute.argmax(1)]
    assert r["B"]["median"] == float(np.median(est)) and r["B"]["ci95"] == [float(np.percentile(est, 2.5)), float(np.percentile(est, 97.5))]


def test_covariate_classification_complete():
    """A5: every covariate row is labelled, and the label subsets rebuild the frozen covariates exactly."""
    import covariates as CV
    d = CV.classification()
    assert len(d) == 49 + 15 and d.find_derived.dtype == bool
    m = d[d.table == "media_events.csv"]; t = d[d.table == "gibson_trips.csv"]
    assert sorted(CV.media_subset(set(m.row))) == sorted(CV.media())
    assert sorted(CV.trips_subset(set(t.row))) == sorted(CV.trips())
    assert sorted(CV.media_subset(set(m.row[m.find_derived])) + CV.media_subset(set(m.row[~m.find_derived]))) == sorted(CV.media())


if __name__ == "__main__":
    for k, v in list(globals().items()):
        if k.startswith("test_"):
            v(); print("PASS", k)
