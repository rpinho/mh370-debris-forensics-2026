import base
for kw in [dict(), dict(mode="drog"), dict(seasonal=False), dict(beta=0.05), dict(beta=0.5), dict(windage=0.01)]:
    A = base.arrivals(**kw); print(kw, A.sum())
