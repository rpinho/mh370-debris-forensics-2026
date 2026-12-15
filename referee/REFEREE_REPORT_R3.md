# Referee report, round 3: MH370 debris forensics v1.1 (correction only)

**Verdict: REVISE (minor revision). No FATAL finding.** The wind correction is real, and the Metop-A file and the lead 39 numbers reproduce. But the headline claim "changes no best latitude" is false as worded. The README, REPORT and A7 texts omit several A7 changes. One number in lead 38 A7 is wrong. The reason for keeping the NCEP fill is thin and partly misstated. The prior-work section is mostly accurate, but two statements are not supported by what was read. All of this is a text fix. No result needs rerunning.

## Findings

### MAJOR

**1. "Changes no best latitude in either lead" is false as written.** (`README.md:5`, `REPORT.md:21`, `lead39_effort/FREEZE_AMENDMENTS.md:92`, `lead39_effort/REPORT.md:121`)
The lead 39 +1% windage ablation, `results_a7_metopa/ablation.log` against `results/ablation.log`, shows these changes:
- "non-find media only, no trips": B best 39.5S → 37.5S and D 0 → +2. A7 reports the D change only. A move of the best bin by 2° is a best-latitude change.
- D04 onshore-date variant, +1% windage (`ablation.log` line 33): B best −37.5 → −36.5, D 2 → 3, bootstrap ci95 [0,7] → [0,8], B−C 6.79 → 6.84. This is not mentioned anywhere. It also makes `lead39_effort/REPORT.md:107` ("D +2 unchanged", "onshore date changes no latitude by more than 1°") stale under A7.
- LR95 B bounds: "trips only" 32.5S → 31.5S, with B−C −4.80 → −5.39; "awareness step moved to 2016-02-01" 38.5S → 37.5S. These are on top of the one bound A7 lists (windage grid B at 0.5%), so "one 1° shift in an LR95 bound" undercounts.
- Posthoc decomposition: effort B−C q95 3.05 → 4.0 and residence-share ≥ half 0.43 → 0.41 (`posthoc`/`ablation.log` lines 84–86). Not listed.

Fix: say "no best latitude changes in the primary models, the windage grid or the seed medians". Add a table of every changed row (ablation, D04, decomposition). Rewrite the sentences at `README.md:5` and `REPORT.md:21`. `FREEZE_AMENDMENTS.md` (A7) for lead 39 should list all of them.

**2. The seed-share change (65 → 75 %, and D ≥ 2 from 57 → 72 %) is not small, yet it is called a minor change.** (`REPORT.md:21` quotes only 65→75. `lead39_effort/REPORT.md:44` still prints 65 %/57 %.)
`results_a7_metopa/seeds/summary.json` confirms `frac_D_BN_positive` 0.65 → 0.75 and `frac_D_BN_ge2` 0.57 → 0.72. The seed distribution of best latitudes is unchanged, but the headline robustness statistic for the +1 % chain depends on how the April–June wind gap is filled. The top-level REPORT omits the 57 → 72 % change. The lead 39 body table (line 44) and the main REPORT/README summaries were not updated to say the statistic is fill-dependent.
Fix: add "(65 % with the NCEP fill, 75 % with Metop-A)" wherever the 65 % figure is quoted. Quote both D>0 and D≥2.

**3. The case for keeping the NCEP fill is thin, and one justification is untrue.** (`lead38_fads/FREEZE_AMENDMENTS.md` A7 line 1, `lead39_effort/FREEZE_AMENDMENTS.md` A7 line 1, `REPORT.md:21`)
- The stated reason is "switching would not change any reported latitude". Finding 1 shows it would (ablation, D04 rows), and it would change the reported seed shares (finding 2).
- The reported wind still contains All-Metop June 2014, a 15-day composite, because the NCEP fill covers only April and May (`data/PROVENANCE.md`, `README.md` line 17: "We filled April and May"). The release therefore ships a wind field that has a known defect in June, when a complete same-sensor observation exists.
- Metop-A is observed, uncalibrated and same-family. The NCEP fill is a regression fit to another product (r = 0.98/0.90 against Metop-A). On the data quality argument alone, Metop-A is the better primary. "No frozen rule" is true but does not favour NCEP either.
- The honest reason may simply be that the 1.0 results are the reported ones and 1.1 is a correction. That is acceptable if it is said, and if the paper states that the +1 % chain's seed shares and ablation rows differ under the better wind.
Fix, either:
(a) Promote Metop-A to the reported wind and rerun the 100 seeds (the Metop-A seeds already exist), or
(b) keep NCEP, delete "would not change any reported latitude", state that June is a 15-day composite in the reported run, and give the reason as continuity.
I prefer (a).

### MINOR

**4. Lead 38 A7 gives a wrong number.** (`lead38_fads/FREEZE_AMENDMENTS.md:68`)
It says "Réunion ≤508 d peak probability U+2% 0.111 → 0.106 (33S)". From `s1_timetable.json`, U+2% Réunion/Mauritius P_by_508d peaks at 0.1109 at 33S in both runs (shipped 0.1109, A7 0.1109). The 0.106 is the neighbouring 5°-bin entry of the log array, which also reads 0.106 in the shipped log. The U+1% figure (0.0903 → 0.0896, "0.090 → 0.089") is right. Fix: "0.111 → 0.111 (unchanged)".

**5. `lead38_fads/results_a7_metopa/run_all.log` is a byte-identical copy of `results/run_all.log`** (`cmp` identical). It holds the NCEP numbers (e.g. strict U+2% R 68.94), not the Metop-A ones. The real A7 log is `a7_run.log`. Remove the copy or replace it with the A7 log. It contradicts the folder name and the A7 text.

**6. Reproducibility of the Metop-A file.**
- `shared/ascat_metopa_report.json` reproduces on rebuild up to float noise (the differences are in the 7th digit, `rms` values from float32). `data/ascat_wind_2014_2016_metopa.nc` is not shipped (by design).
- The sha256 logged in `a7_run.log` (`9fe4806b…`) does not match my rebuild (`68585190…`; numpy 2.0.2, xarray 2024.7). Contents are the same; only April–June 2014 differ from the shipped file, flags 0/1/2/3 as stated. Netcdf encodings vary with library version. Note in PROVENANCE that the hash is not portable, or log a hash of the arrays.
- `PROVENANCE.md` claims "In every other month Metop-A and All-Metop agree at r ≥ 0.996 (u) and ≥ 0.974 (v)". The report JSON covers only 2014. Over all months 2014-03 to 2016-12, I find u minimum 0.9957 (2015-04), 0.9958 (2015-02, 2014-03). So "≥ 0.996" fails at the third decimal; write "≥ 0.995". v minimum is 0.9743, as stated.
- The report JSON should cover 2015–2016 if it is cited for "every other month".

**7. Gap dates.** I queried `erdQMwind1day`. Values are NaN on 3 Apr–14 Jun, present on 1–2 Apr, and 15 Jun is partial (7 of 25 sampled cells against 19 of 25 normal). So the gap is 3 Apr–14 Jun with 15 Jun partial. "3 Apr to 15 Jun" is defensible, but "June is a 15-day composite (16–30 Jun)" is then probably 15–30 Jun. A one-line wording fix. `REPORT.md:21` still says "(a partial-month composite would look the same)" for April, which is no longer a hypothesis. Rewrite it as fact in the same paragraph.

**8. Prior-work wording** (`REPORT.md` "Prior work" section)
- *Durgadoo et al. (2021):* verified against the OceanRep PDF. The 30-day leeway with 10 and 50 day tests, the speculation about "starting positions further back around the gyre", the 0–150 % Stokes drift range and the 30–35°S region near the arc are all as stated. DOI 10.1080/1755876X.2019.1602102 is the 2019 online record; the volume 14(1) is 2021. Say "online 2019, vol. 14 2021". Note that the paper's own 30–35°S is a most-probable region on the arc, so "published point answer" is loose.
- *Iannello (2017):* verified. The post is dated 23 Apr 2017. "Obviously, the arrival must always precede the discovery" is quoted accurately. The post's main argument is that CSIRO's model is inconsistent with a 35S crash. Its point that arrivals may precede discoveries is a supporting argument, and "argued the same point against CSIRO's use of arrival timing" is a reasonable but slightly strong reading. Say "made the same point".
- *Miron et al. (2019):* verified from the arXiv abstract. The abstract says the crash site is near 25°S on the arc. The report says "start", which is equivalent, but quote "crash site".
- *Godfrey (2021):* I could not read the page. mh370search.com page lookups failed. The 34.13°S ± 1.06° figure is confirmed only through an Airline Ratings news item, which also gives the study's title as "MH370 Floating Debris – Drift Analysis" (126 pages, 18 of 33 items, CSIRO's Griffin assisting with the drift modelling). The report cites the title as "MH370 Debris Drift Analysis". Check the title and add the URL. Also, since Godfrey's drift modelling used CSIRO's (Griffin) model, "each used one ocean or drifter model" is right, but it also means Godfrey is not independent of the CSIRO result; one sentence would help.
- *CSIRO (Griffin, Oke, Jones):* the report admits it did not read the ATSB-hosted copies (403 for me as well). It nevertheless states what CSIRO did: "used the timing of the debris arrivals, read as arrival information". I could not verify this. CSIRO's reports may say that discovery lags arrival; if so, "read as arrival information" is a mischaracterisation. Either quote the report page or soften to "interpreted the timing of finds against modelled arrival times".
- `README.md:17` ("Others argued this before in words ... this puts a size on it") and the "Prior work" paragraph are otherwise fair about credit. The size in the README is for one model with a hand-set 180 days of residence.

**9. ATSB relabel.** The ATSB lists AE-2014-054 as dated 2 Nov 2016 (consistent), and the amendment is plausible. But other debris updates carry "amended 17 August 2017", and I could not confirm "18 Aug 2017" (ATSB refuses scripted downloads; the PDF is not shipped). Check the PDF's page-change table. Also `SOURCES.md:23` says the URL was not recorded, yet the ATSB URL `https://www.atsb.gov.au/sites/default/files/media/5773389/ae-2014-054_mh370-search-and-debris-update_aug2017.pdf` is easily found; add it. The file name still says `aug2017`, which can be explained in one line.

**10. Private details.** None found. `grep` for `/Users`, `/Volumes`, usernames and email addresses over the bundle found only the author name and ORCID in `CITATION.cff` (intended, unchanged from 1.0) and generic `.venv` mentions. The logs have `<repo>` substituted. The new `erdQAwindmday_2014_2016.nc` has not been checked for embedded paths in its attributes beyond `history`. Check `ncdump -h` once.

## What I checked

- Rebuilt `data/ascat_wind_2014_2016_metopa.nc` with `shared/src/fill_ascat_metopa.py` (venv numpy 2.0.2, xarray 2024.7). `data/SHA256SUMS` verifies. `shared/ascat_metopa_report.json` matches up to float noise. Only months 2014-04, 05, 06 change; flags 0/1/2/3 as documented. I recomputed the Metop-A vs shipped correlation for all 34 months: Apr 0.984/0.896, May 0.981/0.908, Jun 0.984/0.934, others u ≥ 0.9957, v ≥ 0.9743.
- Lead 39: swapped the Metop-A file in for `ascat_wind_2014_2016_filled.nc` in a copy and ran `arc.py`, `grid.py`, `transitions.py`, `tests.py` (all PASS), `build_sens.py`, `analyse.py` and `posthoc.py`. My `main.log` and `posthoc.log` are byte-identical to `results_a7_metopa/main.log` and `posthoc.log`. I did not rerun the seeds or ablation. I compared the shipped and A7 outputs for seeds, ablation and posthoc by `diff`.
- Verified each A7 number in the lead 39 FREEZE_AMENDMENTS: windage grid maxll shifts ≤ 0.54 (max 0.54 at B 1%); one windage-grid LR95 bound; 65 → 75 %, 57 → 72 %; the ablation row 0 → +2; the others in finding 1 are omissions.
- Lead 38: compared `results/` against `results_a7_metopa/`. `s1_direct_summary.json` is the same. `s1_timetable.json` and `s2_latitude.json` differ only for U+1 % and U+2 %. Best latitudes are unchanged. R changes by ≤ 1.23 (all-finds U+2% 113.96 → 115.19). The support changes listed in A7 are correct. The peak probability claim is wrong (finding 4).
- Read the full text diff `CHANGES_v1.0_to_v1.1.diff`.
- Network: ERDDAP `erdQMwind1day` daily point queries on 1–3 Apr, 10 Apr, 10 May, 14–16 Jun 2014, and the monthly `erdQAwindmday` time axis; arXiv 1903.06165 abstract; Durgadoo et al. OceanRep PDF (text searched for leeway, gyre, 30–35°S, Stokes range); Iannello post (?p=297); Godfrey 34.13°S ± 1.06° via a secondary source only; ATSB listing via search. Not reachable: mh370search.com page, ATSB and CSIRO PDFs (403).
- Searched the bundle for private details (finding 10).
