import numpy as np, time
from common import *
import transitions, chain
p = transitions.build_pairs(); Ms = transitions.matrices(p)
V = chain.start_vectors()
t = time.time(); A = chain.run(Ms, V); print("run s", time.time() - t)
names = COASTS + ["OTHER"]
dates = step_dates()
for b in [0, 4, 9, 14, 19]:
    tot = A[b].sum(1)
    first = {n: str(dates[np.argmax(np.cumsum(A[b, i]) > 0.01 * max(tot[i], 1e-12))]) if tot[i] > 1e-6 else "-" for i, n in enumerate(names)}
    print(BIN_CENTRES[b], " ".join(f"{n}:{tot[i]:.4f}" for i, n in enumerate(names)), "| remaining", 1 - A[b].sum())
    print("   median arrival REU", dates[np.searchsorted(np.cumsum(A[b,0])/A[b,0].sum(), 0.5)], "MDG", dates[np.searchsorted(np.cumsum(A[b,3])/A[b,3].sum(), 0.5)])
