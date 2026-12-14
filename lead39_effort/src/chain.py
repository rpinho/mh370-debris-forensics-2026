"""Run the Markov chain with partial beaching in coastal cells; output arrivals per coast per step."""
import numpy as np
import scipy.sparse as sp
from common import *
import arc, grid
from transitions import season_of_month

BETA = 0.2
_, COASTAL, COAST_ID = grid.build()
NC = len(COASTS) + 1  # + OTHER
# aggregation matrix cell -> coast
_rows = np.where(COASTAL)[0]
AGG = sp.coo_matrix((np.ones(len(_rows)), (COAST_ID[_rows], _rows)), shape=(NC, NCELL)).tocsr()


def start_vectors():
    """NCELL x 20 matrix of start masses (each column sums to 1)."""
    V = np.zeros((NCELL, len(BIN_CENTRES)))
    for b, bc in enumerate(BIN_CENTRES):
        la, lo = arc.bin_start_points(bc)
        c = cell_of(la, lo)
        np.add.at(V[:, b], c, 1.0 / len(c))
    return V


def run(Ms, V, start_date=T0, nstep=NSTEP, beta=BETA, shift_ops=None):
    """Ms: list of 4 seasonal (or 1) transposed transition matrices. V: NCELL x B start masses.
    Returns arrivals A[B, NC, nstep]: mass beached in step k on each coast (beaching applied before moving)."""
    V = np.array(V, float)
    B = V.shape[1]
    A = np.zeros((B, NC, nstep))
    bvec = (beta * COASTAL)[:, None]
    dates = start_date + np.arange(nstep) * STEP_DAYS
    months = dates.astype("datetime64[M]").astype(int) % 12 + 1
    seas = season_of_month(months)
    m = V
    for k in range(nstep):
        beached = bvec * m
        A[:, :, k] = (AGG @ beached).T
        m = m - beached
        M = Ms[seas[k]] if len(Ms) == 4 else Ms[0]
        m = M @ m
        if shift_ops is not None:
            m = shift_ops(dates[k]) @ m
    return A
