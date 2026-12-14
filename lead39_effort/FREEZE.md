# FREEZE, lead #39: effort-corrected arrival model for MH370 debris finds

Frozen 2026-12-13 (UTC), before reading shared/debris_finds.csv, shared/gibson_trips.csv or shared/media_events.csv
(none of them existed at freeze time). Only non-target data looked at so far: GDP drifter npz structure (keys, time steps),
ASCAT/GDP climatology headers, Natural Earth 10 m land.

## Hypothesis / question

H: find dates are (stock of beached debris on a coast) x (detection effort on that coast). Once effort is modelled,
which 1-degree start-latitude bin on the 7th arc (20-40S) best explains the finds' coasts and dates, and does that
differ from the naive reading in which each find date is the arrival date?

## 7th arc

Small circle on WGS84 around the Inmarsat-3F1 sub-satellite point at ~00:19 UTC 8 Mar 2014 (1.57N, 64.47E), with radius
chosen so the circle passes through 35.6S 92.8E (the CSIRO 2017 point described as on the 7th arc). Radius = 5059.6 km.
Check points: 25S -> ~102.7E, 30S -> ~98.9E, 38S -> ~89.1E. Altitude and BTO-calibration details are ignored; the expected
error (<~0.3 deg along a fixed latitude) is far below the drift resolution (1 deg cells). Source of sub-satellite point:
public Inmarsat ephemeris values quoted in Ashton et al. 2015 / DSTG 2016 book (approximate). Documented in src/arc.py.

## Arrival model (frozen)

- Grid: 1 x 1 deg cells over the GDP domain (50S-5N, 15E-120E).
- Transition matrices from GDP daily fixes 2005-2024: pairs of fixes of the same drifter exactly 5 days apart
  (overlapping pairs). **Primary: undrogued fixes only** (drogue status at the pair's start). Four seasonal matrices by
  calendar month of the pair start (DJF, MAM, JJA, SON). Row fallback: < 5 pairs in season -> all-season undrogued row;
  still < 5 -> all-drogue-status row; still < 5 -> mass goes to a lost state. Leaving the domain -> lost.
- Coastal cells: 1 deg cells intersecting Natural Earth 10 m land or minor islands. In every coastal cell a fraction
  **beta = 0.2 per 5-day step** of the mass present beaches (absorbed) and is tallied to that cell's coast; the rest moves on.
- Frozen coasts (bounding boxes for coastal cells): REU Réunion 54.5-56.5E 22-20.5S; MUS Mauritius 57-58.5E 20.8-19.8S;
  ROD Rodrigues 63-64E 20-19.4S; MDG Madagascar 43-51E 26-11.5S; COM Comoros/Mayotte 43-45.5E 13.2-11.2S (cells not in MDG);
  MOZ Mozambique 32-41E 27-10.5S; ZAF South Africa 20-33E 35-26.8S (cells not in MOZ); TZA Tanzania/Kenya 38.5-42E 10.5-1S
  (cells not in MOZ). Coastal cells elsewhere (Australia, Indonesia, etc.) are sinks tallied as OTHER.
  Overlap rule: first match in the order listed.
- Start: points every 0.05 deg of latitude along the arc inside each 1 deg start bin (20.5S ... 39.5S centres, 20 bins),
  equal mass, placed in the cell containing each point; start date 2014-03-08; run in 5-day steps to 2019-12-31.
- Output a_{s,c}[k] = mass beached on coast c in step k from start bin s.

## Effort model (frozen form; covariates read only after this freeze)

E_c(t) = M(t) + G_c(t), daily, then averaged to 5-day steps.
- M(t) awareness: 0.02 before 2015-07-29 (flaperon find). From 2015-07-29: 0.25 + 0.75 exp(-(t - 2015-07-29)/90 d).
  Plus each media event in shared/media_events.csv: spike starting the day AFTER the event date, amplitude 0.5,
  e-folding 60 d. If the event row names a country/coast mappable to a frozen coast: amplitude 1.0 on that coast, 0.25 on
  others.
- G_c(t) targeted beach trips (shared/gibson_trips.csv): +5.0 on coast c on each day of a trip on that coast
  (trip with no end date: 14 days), then +0.5 exp(-(t - trip_end)/180 d) on that coast afterwards (local collectors).
- Stock with beach residence: S_{s,c}[k] = sum_{j<=k} a_{s,c}[j] exp(-(k-j) 5 d / tau), **tau = 180 d**.
- Sensitivities (not primary): tau in {60, 365}; beta in {0.05, 0.5}; media spikes removed; tourism seasonality
  multiplier (monthly public arrival statistics per coast, if fetchable without sign-in); Google Trends "MH370" in place of
  M(t) (only if fetchable without sign-in); drogued-only matrices (lower windage); undrogued + 1% extra ASCAT windage
  (monthly ASCAT 2014-03..2016-12, calendar-month means of those years after 2016) as a shift operator per step;
  annual (non-seasonal) matrix.

## Models compared

- N (naive): lambda_c(t|s) proportional to a_{s,c}(t) (find date = arrival date).
- C (constant effort): lambda proportional to S_{s,c}(t).
- B (effort, PRIMARY): lambda proportional to S_{s,c}(t) E_c(t).
- B+6mo, B-6mo: effort series shifted by +/-182 days (wrong-effort control).
Coast multipliers w_c = 1 (joint "time+place" likelihood, PRIMARY). Secondary "time-only" likelihood: w_c profiled out,
i.e. each find's date likelihood normalised within its own coast (equivalent to free per-coast effort scales).

## Likelihood / statistic

Conditional Poisson: logL(s) = sum_i log lambda_{c_i}(t_i|s) - n log sum_c sum_k lambda_c(k|s) dt, with lambda mixed with
epsilon = 0.001 of the total mass spread uniformly over (frozen coasts x window) to avoid log 0.
Window: 2014-03-08 to 2019-12-31 (or the table's documented coverage end, if earlier).
Finds: PRIMARY = every row of shared/debris_finds.csv attributed to MH370 at any confidence level above the lowest
("possible"/"unverified"/"not MH370") tier; SENSITIVITY = top tier only. Date = discovery date (month-only -> 15th).
Location -> frozen coast by containment in the bounding boxes, else nearest frozen coast within 500 km, else dropped (listed).
Estimate = argmax over the 20 bins (uniform prior). CI: (a) LR set logL >= max - 1.92; (b) cluster bootstrap, 1000
resamples, seed 39, clusters = finds on the same coast within 14 days, 95% percentile range of argmax.
Shift D = s_B - s_N in signed latitude (south negative), so D > 0 means the effort model puts the start further north; paired bootstrap.

## Decision thresholds

- "Effort correction moves the latitude": |D| >= 2 deg AND paired-bootstrap 90% interval of D excludes 0. Else "no
  detectable shift".
- "Effort term improves the fit": logL_B(max) - logL_C(max) >= 3 AND above the 95th percentile of a parametric null
  (500 datasets simulated from C at its best bin, n = real n, refit both).
- "Effort timing informative": logL_B(max) exceeds both B+6mo and B-6mo by >= 2.
- The real latitude result counts only if controls pass:
  (i) planted recovery with B (finds simulated from B at each of the 20 bins, 200 seeds each, n = 30 before the table is
  read and n = real n after): median |error| <= 3 deg AND mean coverage of the 95% LR set >= 80%;
  (ii) GDP held-out drifters (below): mean percentile rank of the true bin < 0.4 with permutation p < 0.05.
  If (ii) fails, only the relative statement (D, effort vs naive) is reported; the absolute latitude is "not validated".

## Controls

1. Constant-effort null: model C vs B; parametric null above; also dates shuffled ACROSS coasts (500 perms) to test
   whether coast-specific effort matters (shuffling within a coast leaves this likelihood unchanged, so it is not used).
2. GDP drifter test set (no effort bias): drifters (any drogue status, reported separately for undrogued) whose track
   comes within 100 km of the arc between 20S and 40S and later enters a coastal cell of a frozen western coast. Start =
   date and latitude bin of closest arc approach; arrival = first entry into that coast. Leave-one-drifter-out matrices.
   Chain started from the drifter's own start date for every bin; likelihood = model N density (arrival) at its coast and
   travel time (joint and time-only). Statistic: percentile rank of the true bin; permutation of bin labels (1000).
3. Planted-start recovery (above), also fitting N to B-generated data to measure the naive bias in a world where effort
   is real.
4. Wrong effort: B shifted by +/-6 months, on real data and on planted data (should degrade).

Seeds fixed (numpy default_rng, seed 39 + offsets documented in code). Everything regenerates from run_all.sh.
