2026-12-13T17:22:46Z start: read brief, data discovery
2026-12-13T17:39:00Z data discovery done: no public dFAD tracks; 7th arc derived; NE land downloaded
2026-12-13T17:40:21Z FREEZE.md written and hashed (before target data exists)
2026-12-13T17:43:34Z model built (D 389k / U 690k 5-day pairs); C4 unit tests pass (2 test bugs fixed: truncated geometric mean; cell centre of -21.1 is -21.5)
2026-12-13T17:51:07Z controls C1-C3 done N=10,20,30 (bug fixed: planted lat with zero half-B arrivals returned None). U->U median|err| 2.0 deg all N; coverage 0.85/0.72/0.63; D chain almost never reaches WIO (<=0.4%)
2026-12-13T17:52:00Z S1 + S1-direct done (D chain ~0 arrivals; real drogued starters reach WIO only after drogue loss: 36/37)
2026-12-13T18:08:12Z debris table arrived; amendment A1 (pre-outcome) column mapping; N strict=18, all=34; running C1/C2 at N=18,34
2026-12-13T18:10:21Z C1 at real N=18: U median|err| 2.0, coverage 0.74 (<0.80 frozen pass) -> C1 FAILS; null R p95=64.1 (U). Scoring S2 descriptively
2026-12-13T18:13:19Z S2 scored: U best 31S support 28-34S, R=20.1 < null p95 64.1 -> frozen verdict inconclusive; class/statistic dependent (U cum 23S; U+1% 37S; U+2% 37S; D pinned 20S)
2026-12-13T18:13:59Z bug 5: CDF horizon clipping (finds >900 d). Fixed (A2 post-outcome); full fresh rerun started
2026-12-14T12:03:55Z A3 wind fix (filled ASCAT) + bug 6 (score horizon 1650 d for D30 at 1621 d); tests pass (11); fresh rerun with seeds started (results/ trashed, pre-fix copy in results_pre_windfix_20261214/)
2026-12-14T12:14:11Z fresh rerun done (run_all.sh, exit 0, ~25 min): strict S2 unchanged for D/U; U+1% R 61.14, U+2% R 68.94 (wind fix); seeds 0-9 + base: frozen verdict inconclusive 11/11 all classes; C1 U coverage 0.43-0.79
2026-12-14T12:16:02Z fresh-copy rerun (scratch copy, SEEDS='base 0', empty results/) reproduces byte-identical arc7, s1_timetable, s1_direct(+summary), s2_latitude, controls_N10_20_30, controls_N18, seed_base, seed_0. REPORT.md text returned to orchestrator (worker tool refused writing report files)
