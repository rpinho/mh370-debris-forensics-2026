# Method rules every lead followed

The three leads (38, 39, 41) were run as separate blind analyses under the same written rules, fixed before any work began.

1. **Freeze first.** Each lead wrote `FREEZE.md` (hypothesis, data, statistic, decision thresholds and controls) before looking at the debris finds, and recorded its sha256 in `FREEZE.sha256` at freeze time. A null or inconclusive result counts as a result.
2. **Amendments are labelled.** Every later change to a frozen choice is in that lead's `FREEZE_AMENDMENTS.md`, labelled pre-outcome (made before the real finds were scored) or post-outcome (made after). Results from before the 2026-12-14 wind repair are kept in `results_pre_windfix_20261214/`.
3. **Controls first.** Planted signals had to be recovered and nulls rejected, over hundreds to thousands of simulations with fixed seeds, before the real finds were scored. Where a frozen control failed, the lead reports the failure and makes no claim that depends on it.
4. **Blind to the other analyses.** Each lead read only the shared debris table and raw public data. It did not read the other leads' work or the independent Antigravity analysis (`mh370_drift_bayesian`). That analysis was read only after these results were frozen; the comparison is in `REPORT.md`.
5. **Debris table as target data.** `shared/debris_finds.csv` was built by a separate curation step that did no latitude analysis. Leads 39 and 41 froze before using it. Errors found in it go to the lead's `NOTES.md`; the table is not edited by the leads.
6. **Check assumptions and attack the result.** Each lead lists its implicit assumptions and how each was tested (`NOTES.md`). Every bug found became a test. No claim is stated without its number, and the words "confirmed" or "debunked" are not used unless earned.
7. **Prior art before the freeze.** Each lead searched the literature for its exact angle and wrote `PRIOR_ART.md`: what exists, what the lead adds, and the limits of the search. Not finding something is not evidence that it does not exist.
8. **Reproducible.** Each lead has a `run_all.sh` that rebuilds its results from the raw data; a rerun from a fresh copy must reproduce them.
9. **Public data only.** Only public data, downloaded politely. No sign-ins, paid services or contact with anyone. No person's private details are recorded.
