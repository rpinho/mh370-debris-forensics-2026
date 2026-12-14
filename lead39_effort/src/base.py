"""Compute and cache arrival arrays A[bin, coast, step] for the primary config and sensitivities."""
import os
import numpy as np
from common import *
import transitions, chain


def arrivals(mode="und", seasonal=True, beta=chain.BETA, windage=0.0):
    wtag = f"_{WIND_TAG}" if windage else ""
    f = os.path.join(CACHE, f"A_{mode}_{'seas' if seasonal else 'annual'}_b{beta}_w{windage}{wtag}.npy")
    if os.path.exists(f):
        return np.load(f)
    pairs = transitions.build_pairs()
    Ms = transitions.matrices(pairs, mode=mode, seasonal=seasonal)
    shift = None
    if windage:
        import windage as W
        shift = W.shift_operator_factory(windage)
    A = chain.run(Ms, chain.start_vectors(), beta=beta, shift_ops=shift)
    np.save(f, A)
    return A
