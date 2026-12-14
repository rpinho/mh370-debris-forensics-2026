# Referee report R2: "MH370 debris forensics: search effort, absence and drift class"

## Verdict: ACCEPT_WITH_EDITS

The authors took round 1 seriously. The one FATAL finding is fixed. The ablation and the null-world control are real and reproduce. The headline text now says what the data support, with one exception, the beach-residence term (new finding 1). I found no FATAL problem. Every number I checked matches the shipped results. The remaining problems are:

- a headline term that depends on an unreported hand-set parameter;
- a null-world p-value that is stronger than its design allows;
- stale, unqualified sentences left in lead 39's own REPORT;
- a few smaller wording and privacy items.

**What I did.**
- Read README.md, REPORT.md, the R1 report and response, and each lead's REPORT, FREEZE_AMENDMENTS and results.
- Skimmed lead 39's `src/` (`null_world.py`, `ablation.py`, `covariates.py`) and spot-read lead 38 and lead 41's A6 code paths. I did not read every source file.
- Used Python 3.9.6, the only interpreter available. Python 3.12 and uv were not installed. I used unpinned current numpy, pandas, scipy, pyproj, shapely, pyshp and scikit-learn in a scratch venv on a copy of the bundle. The pinned `requirements.txt` was **not** tested.
- Checks that passed:
  - `data/SHA256SUMS` and `lead39_effort/FREEZE.sha256` verify.
  - `lead39_effort/src/tests.py` passes (all 4 listed tests: windage mass, wind coverage, bootstrap vs brute force, covariate classification complete).
  - `analyse.py` output matches `results/main.log` exactly.
  - `ablation.py` output matches `results/ablation.log` exactly.
  - `null_world.py 0` (all six worlds, no drifter-resample chains) matches `results/null_world.log` line for line.
- **Not run:** the full `run_all.sh` (the README says about 30 min; I have no reason to doubt it); the 100-seed run; the 5 drifter-resample null chains; leads 38 and 41 pipelines. For those I checked shipped JSON only.
- Checked numbers: lead 39 `seeds/summary.json`, `main.log`, `ablation.log`, `null_world.log`, `covariate_classification.csv`; lead 38 `controls_N18.json`, `controls_N10_20_30.json`, `seed_spread.json`, `s1_direct_summary.json`; lead 41 `analysis.json`, `amend_a6.json`; `shared/ascat_fill_report.json`.

## Task 1. Round-1 findings

| R1 # | Sev. | Status | Evidence |
|---|---|---|---|
| 1 | FATAL | **FIXED** | `covariate_classification.csv` counts are 29/49 media and 9/15 trips find-derived, as claimed. `ablation.log` reproduces my R1 table. Independent-only B−C = −4.84, fails the frozen +3. "Effort term is real" and "p < 0.002" are gone from README and REPORT (controls table, REPORT.md:44-ish, now says "effort term not supported"). The circularity caveat now covers trips and media. Residual: stale text in lead 39's REPORT (new finding 3). |
| 2 | MAJOR | **FIXED** (one gap) | Headline 1 decomposes D = +7 (residence) + 9 (effort), gives seeds (+5 to +11, +1 to +12), the find-derived caveat and the windage result (about 2°, censored). "The one robust result" is now "the only effect that keeps its sign across drifter resamples in the primary chain". Gap: the residence +7 itself depends on tau (new finding 1). |
| 3 | MAJOR | **PARTLY** | `null_world.py` exists and reproduces. Planted control is relabelled self-consistency. But the null draws find dates independently per coast, so it has no clustering of the kind the real set has (new finding 2). The "≤ 1.4%" figure leaves out the 5.4% from the drifter-resample chains. The null also generates and fits in the same chain, so it cannot speak to chain misspecification. |
| 4 | MAJOR | **FIXED** | The Antigravity section is labelled "not in this bundle… cannot check". "Agree to the bin" is replaced by a "consistency check, not independent confirmation" wording. "Ours is the one that models the mechanism" is removed. The shared GDP file is stated. The ASCAT effect on their Model A is a hedged hypothesis. |
| 5 | MAJOR | **FIXED** | README and REPORT item 4 say the D chain never loses its drogue, give 37 of 59 and 36 of 37 (match `s1_direct_summary.json`: 59 tracked ≥ 508 d, 37 reached a WIO coast), and say it speaks to tail retention, not latitude. |
| 6 | MAJOR | **FIXED** | The power matrix (`amend_a6.json`) matches the report: P(exclude 38–40 \| truth 24–26/22–24/20–22) = 0.04/0.07/0.09; P(exclude 22–24/20–22 \| truth 38–40) = 0.53/0.55; true-bin kept 0.976–0.998 at n = 21; "all-western pattern excludes nothing" at n = 21 (conditional exclusion probability 0 for all bins). The pooled holdout is χ² = 1.17, p = 0.76, and "passes" became "not rejected". Sumatra+Java 1 vs 0.097 is disclosed. Residual: prior-sensitivity wording (new finding 6). |
| 7 | MAJOR | **PARTLY** | `drifter_world.py` was run and the logic is sound (the bias largely cancels in D). The paragraph is clear. But the check is done in a chain-world where the "truth" is again the same model family, and the large cancellation claim rests on one band structure. The 36–40°S band has D = +8 on drifters against 0 in the chain world (N censored), which is acknowledged. It answers my question; I accept it as PARTLY because the +1.4° mean excludes the censored band's real effect. |
| 8 | MINOR | **FIXED** | "When" column added. n = 21 planted, 2b, A2 and A6 rows are marked "after". |
| 9 | MINOR | **FIXED** | Both REPORT.md and lead 41 REPORT now say the hash shows unchanged, not when. "Hash values will appear in the Zenodo record": not checkable here. |
| 10 | MINOR | **FIXED** | D04 onshore rerun is in `ablation.log` (D +16 unchanged, C 29.5 → 28.5, B−C 7.97 → 6.86), and the choice of find date is explained. |
| 11 | MINOR | **FIXED** | "Anomalous (r = 0.66/0.28)" is used in README and REPORT. Both agree with `ascat_fill_report.json` (0.6628, 0.2807). Note lead 39 REPORT.md:21 still says "corrupt wind in April 2014" (new finding 3). |
| 12 | MINOR | **PARTLY** | The D27/D22 notes are trimmed. The bootstrap warning is explained and a test added; I ran with a newer numpy and all results match. GDP provenance is now in the top-level Data section. Python 3.12 is stated in the README. Still open: privacy edge cases (new finding 8). |

## New findings

### 1. MAJOR: the "+7° from beach residence" term rests on a hand-set residence time that is not reported next to the headline

**Where.** README.md:14; REPORT.md:11; lead39_effort/REPORT.md ("Claim" paragraph, ablation table); lead39_effort/results/main.log:15-16.

**Evidence.**
- The residence time tau = 180 d is fixed in the FREEZE and never fitted.
- The shipped sensitivity runs give C−N = −34.5 − (−36.5) = **+2°** for tau = 60 d and −27.5 − (−36.5) = **+9°** for tau = 365 d (`main.log` lines 15–16), against +7° at 180 d.
- Lead 39's own NOTES row 7 calls tau "NOT robust: tau and latitude trade off, about +3 / −3 deg bias".
- N is the tau → 0 limit, so "reading find dates as arrival dates biases the latitude south" is nearly guaranteed by construction. The size depends entirely on tau.
- The bootstrap intervals (+5 to +11) cover drifter resampling only, not tau.
- Neither README nor REPORT.md give the tau range. Both headline "about 180 days" as if it were a measured value.

**Fix.** In headline item 1 of both files, say "residence +2 to +9° for tau = 60–365 d (+7° at the assumed 180 d); tau is not estimated from the finds". Either profile tau in the likelihood or state that it is not identifiable with 21 finds.

### 2. MAJOR: the null-world p-value (≤ 1.4%) is stronger than the null's design allows

**Where.** REPORT.md:11 ("at most 1.4% of simulations", "find dates are more bunched than independent effort would make them"); lead39_effort/src/null_world.py:35-43; lead39_effort/results/null_world.log.

**Evidence.**
- `sample_coast_conditioned` draws each find's step independently from the truth intensity. The real set has 16 clusters in 21 finds. Six Madagascar finds fall on 2 beaches and share dates (D11/D12/D15, D13/D14, as the R1 report noted). Simulated sets have none of this same-trip, same-day clumping.
- "More bunched than independent draws" is therefore true by construction for any real find set from organised trips. The statistic cannot separate bursty effort from this clumping, and the report says so in the lead 39 text. But the headline quotes a P-value (1.4%) as though it counted against "arrivals/effort that don't depend on the finds".
- The ≤ 1.4% omits the drifter-resample chains. In `null_world.log`, drifter seed 4 gives P(D ≥ observed) = 0.054 with the shipped fit and 0.016 with the circular fit. REPORT.md says "at most 1.4%" but the lead 39 REPORT gives 0.054.
- The one world where the circular covariates have a close-to-real awareness date (aw2016 / circular) gives P(B−C ≥ 7.97) = **0.032** and a 95th percentile of **+7.4**. The lead 39 REPORT.md "Claim" cites "95th percentile +4.7 at 29.5S", which is the C-truth row, not the closest competitor. The observed +7.97 is within the 95th-percentile range of that world.
- Every null world is generated and fitted with the same chain, so none of them tests drift-model misspecification. The alternative that the +1% windage chain fits better (REPORT.md:12) is not in the null.
- True bin 29.5°S was taken from C's best bin on the real finds (data-dependent). The pooled-bin figures are similar, so this is minor.

**Fix.**
- Report the 5.4% (drifter-resample) and the 3.2% (aw2016 / circular, B−C) beside the 1.4%.
- Cluster the simulated finds: resample trips and beaches, not individual finds.
- Reword "more bunched than independent effort would make them" to "than independently drawn find dates".

### 3. MAJOR: stale unqualified sentences remain in lead 39's REPORT, contradicting its own A5 section

**Where.** lead39_effort/REPORT.md:14, 21, 53-57, 59 (the "Result" paragraph, wind paragraph, and A4 "What survives" block).

**Evidence.**
- Line 14: "Shift B−N = +12° (90% CI +9 to +18)… **The shift is +7° to +18° in every variant not stuck at a grid edge.**" The +1% windage chain gives D = +2 with B at 37.5°S, not the edge; the line is only true if "N stuck at the edge" counts as a variant stuck at an edge. The report's own headline is +16, not +12; the +12 is a cluster-bootstrap median explained further down.
- Line 21: "corrupt wind in April 2014". Round 1 asked for "anomalous".
- Line 53 (A4 "What survives"): "The effort term (B over C, ≥ 3 log-likelihood) also passes in 100/100 seeds." This stands unqualified. The A5 ablation shows it passes only with find-derived covariates. A reader who stops at the A4 block sees a robust effort term.
- The "Bottom line" is flagged "qualified by A5 below", but these two bullets are not.

**Fix.** Rewrite the "Result" paragraph to the A5 numbers. Qualify or strike the 100/100 effort-term bullet. Replace "corrupt" at line 21.

### 4. MINOR: "the whole shift is about 2°" under +1% windage depends on the covariate choice

**Where.** README.md:14; REPORT.md:11.

**Evidence.** `ablation.log` (wind1pct chain): D = +2 for the shipped covariates, +7 if only the awareness step is moved to 2016-02-01, +3 with full covariates and that step, and 0 for find-independent covariates. The chain "fits better" by −139.3 against −142.6, but that comparison is made with the find-derived covariates. The data do not say under windage what the shift is; they say it is 0 to +7 and N is censored.

**Fix.** "About 2° (0 to +7 depending on the awareness date; N censored at the grid edge)", and note that the fit comparison between windage values uses the find-derived covariates.

### 5. MINOR: the headline latitude range understates the table it summarises

**Where.** README.md:13; REPORT.md:69; REPORT.md:12 (results table).

**Evidence.** "Anywhere from about 21°S to 37°S" is the summary. The table's own rows run 20.5–39.5°S: N under +1% windage is at the 39.5°S grid edge in 100% of seeds, and lead 39 B/windage 0.5% is 33.5°S. The lead 38 D class (best −20°S, R = 71) is excluded without comment from the range.

**Fix.** "About 21°S to the 39.5°S grid edge" or "21–37°S, with some models pinned at the 39.5°S edge".

### 6. MINOR: lead 41 headline "at most 1:4" vs. prior-variant table

**Where.** README.md:16; REPORT.md:13; lead41_absence/REPORT.md (prior-variants table).

**Evidence.**
- The ratio at 38–40°S is 0.27 (1:3.6) marginal, but **0.20** (1:5) for the detection prior medians. Several variants give stronger ratios: WA high 0.086 (1:12); WA = 1 0.041 (1:24, excluded); western find coasts low 0.14; most informative variant 0.006 (1:160).
- "At most 1:4" is therefore "at most 1:4 under the frozen marginal", which the sentence does say ("under the hand-set detection prior"). The README mentions only the WA = Réunion case.
- The headline also calls the arrival share "only absent coast that depends on latitude". The Sumatra + Java cell has 1 observed vs 0.097 predicted in the holdout, so the transport model may under-predict the northern absent coasts by about 10×. This is disclosed in lead 41 but absent from the README.

**Fix.** One clause: "other detection priors in the shipped table give 1:5 to 1:24, and one extreme variant 1:160; the frozen prior is the least extreme". Add the Sumatra+Java under-prediction to the README bullet.

### 7. MINOR: reproduction instructions and run time

**Where.** README.md:33; run_all.sh:1-6; requirements.txt.

**Evidence.** The README says about 30 minutes on one core. `run_all.sh` header says "with 2 threads" on Apple silicon. The pinned versions need Python 3.12; I could not install them. Lead 39 results reproduce with unpinned current versions (see above), so the pin is not required for a match, but not tested either. `null_world.py 0` alone took 2 min 41 s here; adding the 5 drifter-resample chains and 100 seeds is plausible within 30–40 min. I did not time a full run.

**Fix.** Say "about 30–40 minutes on a 2-thread laptop" and note the results also reproduce with unpinned recent numpy/pandas on Python 3.9 (for the parts tested).

### 8. MINOR: privacy and personal-detail edge cases

**Where.** shared/debris_finds.csv (D02, D04, D09 notes; `finder_name_public` for D02's finder); shared/media_events.csv:17; CITATION.cff and LICENSE; lead38_fads/FREEZE.md:25 and lead41_absence/FREEZE.md:16.

**Evidence.**
- No emails, home paths, usernames or contact details in the shipped text. I grepped for emails, `/Users`, `/Volumes` and the git user name.
- The finder-name column holds only Bègue, [name removed], Gibson, Kruger and Viljoen, all named in official reports or widely in the press. D02's finder was a teenager when found (media row 17: "Teenager's… find reported"). Naming a then-minor is defensible because the press named him, but it is not necessary for the analysis.
- D04 notes add a named finder's profession and that he was "walking with family". D02 refers to "father" and "finder's family". D09 says "visitor family". None identifies a private person beyond what is public, but the family details add nothing.
- CITATION.cff and LICENSE carry the author's full name and an ORCID. That is normal for a release, but it must be intended; this is the one place a personal identifier appears.
- The FREEZE files name an internal folder (`agy_swarm_1213/…`). Harmless, and explained in the amendments.

**Fix.** Drop the family/profession wording from D02/D04/D09 notes, consider leaving the minor's name out of `finder_name_public` (the item ID suffices), and confirm the CITATION.cff author and ORCID are meant to be public.

### 9. MINOR: top-level REPORT table and lead 38 wording

**Where.** REPORT.md:11 controls table (lead 38 row "Drogued class recovers its own start / coverage 0.05"); lead 38 numbers.

**Evidence.** The 0.05 matches `controls_N10_20_30.json` (0.0476) and N = 18. "Cannot" means the class D chain has a degenerate profile (the likelihood is effectively monotone). That is a feature of the survivor-conditioned chain (R1 finding 5), not a finding about debris. The control's "verdict" column (cannot) reads as a result about drogued debris. The table is otherwise correct: N = 10/20/30 coverage 0.848/0.721/0.634 (reported 0.85/0.72/0.63), N = 18 0.746, seeds 0.43–0.79 (min 0.434, max 0.791).

**Fix.** Add "(chain construction; see item 4)" in the verdict cell.

## What I checked and found correct

- All lead 39 headline numbers: N 36.5, C 29.5, B 20.5S, B−C +7.97, D +16, 42% edge, 87/100 and 0/100, D +8 to +18, +5 to +11, +1 to +12, windage rows.
- Ablation table and null-world table (reproduced by running the shipped code).
- Lead 38: 0.746, 0.43–0.79, 0.85/0.72/0.63, 31°S / 28–34°S, 23°S, 37°S in 10 of 10, direct 37 of 59.
- Lead 41: 0.27, 0.13, 0.056, 0.096, 0.34, 0.17, 50 of 50 bootstraps (none excluded with detection; 12% at 38–40 with p = 1, which the REPORT.md table doesn't state but the lead 41 REPORT does), 0.76 pooled χ².
- ASCAT figures, 29/49 and 9/15 covariate counts, 21 finds and per-coast totals.
- Not an issue: the Antigravity section is now labelled unverifiable.

## Summary of required edits

1. Report tau sensitivity (+2 to +9) beside the +7 residence term, in README and REPORT (finding 1).
2. Soften or redo the null-world p-value; report 5.4% and 3.2% next to 1.4%; cluster the null (finding 2).
3. Clean the stale statements in lead 39's REPORT (finding 3).
4. Windage "about 2°" and the latitude-range wording (findings 4, 5).
5. Prior-variant range and Sumatra+Java caveat in the lead 41 headline (finding 6).
6. Minor reproduction and privacy edits (findings 7–9).
