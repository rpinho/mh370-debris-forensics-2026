# Release preparation (2026-12-14)

How this folder was built from the analysis folder, and how it was checked. Not git-initialised, not pushed.

## Copied

- `REPORT.md` (lane report; one change: the file list at the end names `LANE_LOG.md`, `data/`, `SOURCES.md` and `METHODS_RULES.md`).
- `LANE_LOG.md` = the lane's `STATUS.md`, with internal bookkeeping shortened (lead-claim and publishing-plan notes, one name). No result or number changed.
- `shared/`: README.md, the four CSV tables, `ascat_fill_report.json`, `src/` (build_tables.py, fill_ascat.py).
- `lead38_fads/`, `lead39_effort/`, `lead41_absence/`: FREEZE.md, FREEZE.sha256, FREEZE_AMENDMENTS.md, PRIOR_ART.md, NOTES.md, REPORT.md, run_all.sh, src/, figures/, results/, and `results_pre_windfix_20261214/` (leads 38 and 39; lead 41 has none because it does not use wind), `tests/` (lead 41; leads 38 and 39 keep their tests in `src/test_model.py` and `src/tests.py`).
- The raw inputs the code reads: Natural Earth coastlines in each lead's `data_raw/`, and lead 41's own GDP download `lead41_absence/data_raw/gdp6h/` (20 MB, under the 30 MB limit, with its fetch scripts).
- `data/`: `gdp_tracks_io_2005_2024.npz` (8.3 MB, from the Antigravity analysis's data folder, sha256 unchanged) and `ascat_wind_2014_2016_filled.nc` (34 MB), with `SHA256SUMS` and `PROVENANCE.md`.

New files: `run_all.sh` (top level), `requirements.txt` (pinned with `uv pip freeze` from the analysis environment, Python 3.12.13), `LICENSE` (MIT), `LICENSE-docs` (CC BY 4.0), `CITATION.cff`, `METHODS_RULES.md` (the method rules from the internal brief), `SOURCES.md`, `data/PROVENANCE.md`, `.gitignore`, this file.

## Excluded

- Third-party PDFs and text extractions (58 MB of official reports in `shared/data_raw/`, 6 dFAD/arc papers in `lead38_fads/data_raw/papers/`, 2 drift papers in `lead41_absence/data_raw/prior_art/`). Their SHA256SUMS are kept in place; URLs in `SOURCES.md`. Their lines were moved out of the lead-level `data_raw/SHA256SUMS` into `papers/SHA256SUMS` and `prior_art/SHA256SUMS`, so each lead's `run_all.sh` checks only shipped files.
- NCEP/NCAR R1 wind files (104 MB) and the original ASCAT file (31 MB): download instructions in `data/PROVENANCE.md`. Without the original ASCAT file, lead 38's `test_wind_raw_was_broken` prints SKIP. `fill_ascat.py` stops with a clear message if its inputs are absent.
- Caches and intermediates, rebuilt by `run_all.sh`: `lead38_fads/results/cache/` (12 MB, includes a 10 MB pickle), the same under `results_pre_windfix_20261214/cache/`, `lead39_effort/cache/` (19 MB), `lead41_absence/results/tracks.npz` (40 MB) and `arrivals.npz` (22 MB), `__pycache__/`, `.venv/`.
- `LANE_BRIEF.md` (internal; summarised as `METHODS_RULES.md`). The per-lead STATUS.md files were left out of the first build; they ship since the referee round (see below), because REPORT.md now cites them as the record of when each FREEZE was written.
- `lead41_absence/data_raw/naturalearth/ne_50m_admin_0_countries.geojson`: no code reads it, and the file is truncated (invalid JSON at byte 2,917,645; its checksum matches, so it was saved truncated). Its line was removed from that SHA256SUMS. It was also the only egress-gate signal (see below).

## Path changes

Every absolute path was replaced. Data are read from `$MH370_DATA` (default `<repo>/data`); everything else is relative to the repo. Python is `$PY`, or `<repo>/.venv/bin/python`, or `python3`. A recursive grep (text and binary) for the analysis machine's volume and home-folder prefixes and for the other analysis's workspace name finds nothing. Files changed: `lead38_fads/src/model.py`, `src/test_model.py`, `lead39_effort/src/common.py`, `lead41_absence/src/data.py`, `src/analysis.py`, `shared/src/fill_ascat.py`, the three lead `run_all.sh` files, and the warning lines in lead 38's old logs (path prefix removed).

`FREEZE.md` in leads 38 and 41 had one line each that named a folder on the analysis machine. That line now gives the release location, `data/gdp_tracks_io_2005_2024.npz`. As a result, their `FREEZE.sha256` (the hash at freeze time) no longer matches the shipped FREEZE.md. Each lead's FREEZE_AMENDMENTS.md has a release note saying so. I checked that the shipped file differs from the frozen original in that single line only, and that the original still matches its recorded sha256. Lead 39's FREEZE.md and lead 41's `results/detection_evidence.md` are unchanged and still verify.

## Sizes

83 MB in total, 324 files: data/ 42 MB, lead41_absence 23 MB (20 MB of it the GDP download), lead39_effort 13 MB (11 MB Natural Earth 10 m), lead38_fads 4.6 MB, shared 140 KB.

## Fresh-clone test

The folder was copied to a scratch location outside the analysis tree. A new venv was built there with `uv venv --python 3.12` and `uv pip install -r requirements.txt`. Then `bash run_all.sh` ran with seeds, one process, on an Apple M5 Pro with 2 threads. It exited 0 in 24.8 min. Every test passed: lead 38 has 11 tests, with `test_wind_raw_was_broken` skipped because the original ASCAT file is not shipped; lead 39 has 8; lead 41 has 7.

Lead 38's `seeds.py` skips seed files that already exist, so the first run reused the 11 shipped seed files. I moved those away and reran `lead38_fads/run_all.sh` alone (7.6 min), which recomputed all 11. A full run with seeds from scratch therefore takes about 30 min.

Comparison of every JSON under the three `results/` folders (`results_pre_windfix_20261214/` excluded; it is an archive):
- **139 of 139 JSON files identical to the lane, value for value, outside timing fields.** 132 of them were regenerated by the run; the other 7 are the archived `lead38_fads/results/pre_A2/` files, which the scripts don't write. The only timing field that differed is `seconds` in `lead41_absence/results/arrivals_meta.json`. This includes lead 39's 100 drifter-resample seeds and lead 38's 11 recomputed seed files.
- One caveat found by the second lead 38 run. `lead38_fads/src/controls.py` draws its random numbers differently depending on whether its pickle cache exists, because building the banks uses the same generator. A rerun in a tree that already has `results/cache/` gives a slightly different `controls_N10_20_30.json`: coverage changes by up to 0.047, bias by up to 0.2°, and the null R p95 by up to 3.4. The shipped results come from the clean-tree sequence, and the fresh clone reproduces them exactly. `controls_N18.json`, the file behind the reported C1 verdict, was identical in both runs. The code was not changed, since a change would change the numbers. The top-level `run_all.sh` header documents this.

The wind repair was also checked. With the original ASCAT file and the two NCEP files put back, `shared/src/fill_ascat.py` run with the fresh venv reproduces `data/ascat_wind_2014_2016_filled.nc` byte for byte (sha256 `7fba13e6...`) and an identical `ascat_fill_report.json`.

## egress-gate

`egress-gate scan` on this folder:
- First run: BLOCKED, 14 `family-name` signals, all in `ne_50m_admin_0_countries.geojson` (public Natural Earth country records: place names that match the name pattern). False positive. The file was unused and truncated, so it was removed to the Trash rather than allow-listed.
- Final run: **PASS (324 files scanned)**. `data/ascat_wind_2014_2016_filled.nc` is over the gate's 30 MB limit and was skipped by the scan. Its embedded text (`strings`) passed `egress-gate check-text`, and it contains no local paths.

## Referee round 1 update (2026-12-14, second build)

After the first build a blind referee read this bundle (verdict REVISE, one FATAL finding). The analysis folder answered it, and this folder was brought up to date by a three-way merge: the analysis folder's content changes, with this folder's path, interpreter and skip-flag changes kept. No number or claim was edited here; every result file was copied from the analysis folder and then reproduced (below).

Taken from the analysis folder as is (this folder had no release edits in them):
- Lead 39: `src/covariates.py`, `effort.py`, `finds.py`, `fit.py`, `tests.py`, `run_all.sh` (it already carried this folder's `$PY` fallback and `SKIP_SEEDS` switch, and adds the A5 steps), `REPORT.md`; new `src/ablation.py`, `null_world.py`, `drifter_world.py`; new results `ablation.json/.log`, `covariate_classification.csv`, `null_world.json/.log`, `drifter_world.json/.log`.
- Lead 41: `src/likelihood.py` (optional `prior` argument), `tests/test_lead41.py` (3 new tests), `REPORT.md`, `NOTES.md`; new `src/amend_a6.py`, `results/amend_a6.json`, `results/detection_dates_A6.md`.
- Lead 38: `REPORT.md` (wording only).
- Shared: `src/build_tables.py` and the four rebuilt tables. Only `debris_finds.csv` changed in content (two notes trimmed); the other three are byte-identical to the first build.
- New: `README.md`, `referee/REFEREE_REPORT_R1.md` (byte-identical to the referee's original output), `referee/RESPONSE_R1.md`, and each lead's `STATUS.md` (verbatim).

Merged (analysis-folder content plus this folder's release edits):
- `REPORT.md`: the analysis folder's revised report, with the file list naming `LANE_LOG.md`, `data/`, `SOURCES.md` and `METHODS_RULES.md` (one line replaced by two).
- `lead39_effort/FREEZE_AMENDMENTS.md`: new A5 section; the A4 line keeps "the original download" in place of the analysis machine's folder name.
- `lead39_effort/NOTES.md`: new A5 notes; the ASCAT bug line keeps "the original" in place of the folder nickname.
- `lead41_absence/FREEZE_AMENDMENTS.md`: new A6 section, then the release note.
- `lead41_absence/run_all.sh`: this folder's version plus the `amend_a6.py all 2000` step, in the same place as in the analysis folder.

Kept as in the first build (the analysis folder did not change them): `lead38_fads/src/model.py`, `src/test_model.py`, `run_all.sh`, `FREEZE_AMENDMENTS.md` and its old logs; `lead39_effort/src/common.py`; `lead41_absence/src/data.py`, `src/analysis.py` (the analysis folder's copy still has an absolute fallback path; this folder's does not); `shared/src/fill_ascat.py`; `LANE_LOG.md` (the analysis folder's STATUS.md has not changed since the first build).

Not copied: the analysis folder's `shared/shared`, a symlink to itself with an absolute target.

FREEZE.md in all three leads is byte-identical to the analysis folder, and every FREEZE.sha256 verifies (lead 41 also checks `results/detection_evidence.md`).

Path check: a recursive grep (text and binary) finds no analysis-machine volume or home-folder prefix. The other analysis's workspace name appears in lead 38's and lead 41's FREEZE.md, their release notes, and once in `referee/REFEREE_REPORT_R1.md` (line 184, where the referee comments on that FREEZE.md line). The referee report is kept verbatim.

Fresh-clone test, second build. Same method as before: a copy in a scratch folder, a new venv (`uv venv --python 3.12`, `uv pip install -r requirements.txt`, Python 3.12.13), lead 38's 11 shipped seed files moved away first so they are recomputed, then `bash run_all.sh` with seeds, one process, 2 threads. It exited 0 in 37.5 min (lead 39 25 min including the A5 steps, lead 41 5 min including A6, lead 38 8 min). Tests: lead 39 10 of 10, lead 41 10 of 10, lead 38 10 passed plus `test_wind_raw_was_broken` skipped (its runner still prints PASS after the SKIP line).

Comparison with the analysis folder, every file under the three `results/` folders (caches and the archived `results_pre_windfix_20261214/` excluded):
- 143 of 143 JSON files identical value for value. The only timing field that differed is `seconds` in `lead41_absence/results/arrivals_meta.json`. This includes lead 39's 100 seed files, lead 38's 11 recomputed seed files, and the new A5 and A6 results.
- 12 other result files (CSV, logs, markdown) byte-identical. `lead39_effort/results/seeds.log` is identical except per-seed wall times. Lead 38's `run_all.log` and two `pre_A2/` logs differ from the analysis folder only by the path prefix removed in the first build; the run does not rewrite them.
- 11 of 11 figures byte-identical.

egress-gate, second build: **PASS (343 files scanned)**. `data/ascat_wind_2014_2016_filled.nc` is again skipped as over 30 MB; it is unchanged from the first build and its sha256 was verified by the run.

Size now 83 MB, 343 files.
