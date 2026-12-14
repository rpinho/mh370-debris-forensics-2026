# STATUS: mh370_debris_forensics_1213 (Claude lane)
- 2026-12-13: lane created; leads #38 #39 #41 started. venv built. Shared GDP cache located (the Antigravity analysis's data folder, mh370_drift_bayesian; raw files only).
- Workers: shared debris table; lead38 FADs; lead39 effort-corrected arrivals; lead41 absence. Each with its own FREEZE and controls.
- 2026-12-13T18:07Z shared: debris_finds.csv READY (47 rows: D01-D32 = MOT items 1-32 [3 confirmed, 7 almost_certain, 8 highly_likely, 3 likely, 11 not-identifiable], X01-X15 non-official/ruled-out/claims), gibson_trips.csv (15), media_events.csv (49), au_beach_surveys.csv (32), README.md with conflicts; raw PDFs + SHA256SUMS in shared/data_raw; rebuild: shared/src/build_tables.py.
- 2026-12-13T18:08:10Z orchestrator: shared table reviewed (47 rows; 21 graded likely+). Leads 39/41 unblocked.
- 2026-12-13T18:32:28Z orchestrator: lead39 done (REPORT saved by orchestrator; fresh rerun reproduces). lead41 done (absence excludes no bin at 1/20; best 24-26S). Waiting on lead38.

## PARKED 2026-12-13T18:43:19Z: orchestrator STOP ("Stop all research. Hand off everything."). No processes running; nothing deleted.
Resume point:
- shared/: DONE (debris_finds.csv 47 rows, gibson_trips, media_events, au_beach_surveys; src/build_tables.py rebuilds).
- lead39_effort/: DONE. REPORT.md saved; fresh rerun reproduces. Headline: effort correction shifts start lat +12° N (90% CI +9..+18) vs naive; absolute latitude NOT validated (frozen held-out drifter control failed).
- lead41_absence/: DONE. REPORT.md written; fresh rerun reproduces; 7 tests pass. Absence excludes no 2° bin 20-40S at 1/20; best 24-26S; 38-40S closest (0.056 at p=1).
- lead38_fads/: STOPPED mid fresh rerun after bug-5 fix (A2 post-outcome, CDF horizon clipping >900 d). Last frozen verdict: C1 fails at N=18 (coverage 0.74 < 0.80); S2 inconclusive (U best 31S, support 28-34S, R=20.1 < null p95 64.1). Next: rerun lead38_fads/run_all.sh from scratch, write REPORT.md, check outputs.
- Then (lane level): merge the three leads into one REPORT, add "Comparison with the independent Antigravity analysis" (mh370_drift_bayesian; read only after our results are frozen; they are now frozen for 39/41), blind referee (<=3 rounds), public release.
- 2026-12-14T11:59:30Z RESTART (orchestrator, 12-14). Wind fix: ASCAT 2014-05 had 0 valid cells and 2014-04 valid cells correlate with NCEP at r=0.66 (u) / 0.28 (v) vs 0.90-0.99 in other 2014 months. shared/src/fill_ascat.py fills May and replaces all of April from NCEP/NCAR R1 10 m winds (labels +6 h; calibrated per component on 2014 overlap, r 0.99/0.94, rms ~1 m/s) -> shared/ascat_wind_2014_2016_filled.nc (sha256 7fba13e6...). lead41 does not load the ASCAT file. Leads 38/39 use it only for extra-windage sensitivity classes. Pre-fix results kept in <lead>/results_pre_windfix_20261214/.
- 2026-12-14T12:17:11Z lead38 rerun done (wind fix A3, bug-6 horizon A4, seeds A5): inconclusive in all classes and 10/10 seeds; REPORT.md saved by orchestrator.
- 2026-12-14T12:48:34Z lead39 rerun done (A4 wind repair + 100-seed drifter bootstrap; fresh copy byte-identical). Shift north holds 100/100; south-of-32S claim 87/100 primary, 0/100 under better-fitting +1% windage. Lead 41 does not use ASCAT. Next: lane merge, agy comparison, referee.

(Release copy: this file is the lane's STATUS.md. Internal bookkeeping references were shortened for the public release; no result or number was changed.)
