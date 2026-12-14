# Response to referee round 1 (verdict REVISE)

Every finding was accepted. Changes are post-outcome and labelled: lead 39 amendment A5, lead 41 amendment A6, lead 38 a wording change only. No FREEZE.md changed; all three hashes verify.

**1 (FATAL): the effort term's fit gain rests on find-derived covariates.** Agreed. Every media and trip row is now labelled find-derived or independent (`lead39_effort/results/covariate_classification.csv`: 29 of 49 media rows and 9 trips are find-derived; the frozen awareness step is itself dated by the first find). `src/ablation.py` reproduces the referee's table with the shipped code. With find-independent covariates only, B−C is −4.84 (the referee had −5.38; same B, LR95 and D; the referee's trip list was not given). "Effort term is real" is gone from the report. The controls table now says "fit gain depends on find-derived covariates" and "effort term not supported" for the independent-only fit. The circularity caveat covers trips and media.

**2 (MAJOR): the headline overstated robustness.** Headline item 1 is rewritten. The shift is decomposed into beach residence (C−N, +7°; seeds +5 to +11) and effort (B−C, +9°; seeds +1 to +12). The +16° is reported with its dependence on find-derived covariates, and the 1% windage result (about +2°, censored at the grid edge) sits in the same paragraph. "The one robust result" is removed.

**3 (MAJOR): the planted control only shows self-consistency.** Labelled as such. A null-world control was added (`src/null_world.py`): 500 find sets per true bin, drawn from worlds where effort doesn't depend on the finds (constant; awareness-only on 2016-02-01 or 2015-01-29). B is fitted with both the shipped covariates and covariates rebuilt from each simulated set by the same recipe. Null D medians are +5 to +9, 95th percentiles +9 to +13, and P(D ≥ 16) ≤ 0.014 in all six worlds. With 5 drifter-resample chains, P ≤ 0.054. The real find dates are more bunched around their own reports than independent effort produces. That fits bursty effort or clumped arrivals, and the data can't tell which.

**4 (MAJOR): the Antigravity comparison can't be checked from the bundle.** The section is now labelled "as reported in that analysis's own files, not in this bundle". "Agree to the bin" is now "both place the best bin at 36.5°S; both profiles are several degrees wide; built from the same drifter file, so a consistency check, not independent confirmation". "Ours is the one that models the mechanism" is removed, and the static-vs-time-varying explanation is labelled a hypothesis. The ASCAT effect on their Model A is described as a possible bias to check.

**5 (MAJOR): the dFAD statement depends on how class D is built.** Agreed. The lead 38 verdict and headline item 4 say the D chain never loses its drogue, give the direct-trajectory counts (37 of 59 drogued starters reached the WIO, 36 of them after losing the drogue), and say the result is about tail retention, not latitude. "No public tracks" is framed as the result of our search, with no access requests sent.

**6 (MAJOR): lead 41's controls can't show power.** A power matrix was added (`lead41_absence/src/amend_a6.py`). At n = 21, a find set lying entirely on western coasts can't exclude any bin whatever the true start. Power comes from finds turning up on absent coasts. The headline now says the absence is nearly uninformative, and that its 1:4 rests on Western Australia's detection prior (at Réunion's level, 38–40°S would be excluded at 1:24). The pooled transport holdout gives χ² p = 0.76, with Sumatra+Java 1 vs 0.097 reported. Its verdict is "not rejected" instead of "passes". A pre-2018-evidence-only prior gives the same 0.27, and a shape sensitivity was added.

**7 (MAJOR): the northward bias in control (ii) vs the northward shift.** Tested (`src/drifter_world.py`): the 89 held-out drifters were turned into pseudo-finds with residence and effort. The chain's bias adds about +1.4° to D on average and cancels in 20–36°S; no band gives D near +16 (largest 95th percentile +12).

**8 (MINOR): before/after scoring.** The controls table has a "When" column.

**9 (MINOR): freeze dating.** The report says the hashes show the files are unchanged but don't date them; the freeze times rest on our logs. The hash values will also appear in the Zenodo record.

**10 (MINOR): D04 onshore date.** Rerun with 2015-12-23: N and B don't move, C moves 29.5 → 28.5°S, D stays +16, and B−C goes 7.97 → 6.86.

**11 (MINOR): "corrupt" April 2014.** Now "anomalous (r = 0.66/0.28 against reanalysis)"; the repair stays.

**12 (MINOR).**
- The D27 and D22 finder notes are trimmed.
- The fit.py RuntimeWarning comes from numpy's Accelerate matmul on finite inputs. Results match an explicit sum to 1e-13; it's replaced by einsum with a finiteness check and a test, and no number changed.
- The GDP file's provenance (built by the other analysis; query not recorded) is now in the top-level report's Data section.
- requirements.txt pins Python 3.12, which the README now states.
