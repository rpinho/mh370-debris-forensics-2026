# Prior art, lead #39 (effort-corrected arrival model)

Written 2026-12-13, before the FREEZE and before reading any target data.

## What exists (from a short web search; abstracts and summaries read, not every full text)

- **Miron, Beron-Vera, Olascoaga, Koltai et al. 2019, "Markov-chain-inspired search for MH370", Chaos 29, 041105
  (arXiv 1903.06165).** Closest to this lead. Transition matrices from undrogued GDP drifters (0.25 deg boxes, 5-day step,
  three seasonal matrices), absorbing target states at 8 beaching sites, Bayesian posterior over boxes on the arc.
  Likelihood uses each find's site and *find time treated as beaching time*. No search-effort or detection model.
  Result: max-likelihood box near 31S; posteriors split into a ~25S group and a ~36S group; 95% interval ~12-16 deg wide;
  authors favour ~25S on qualitative grounds. This is the "naive find date = arrival" reading this lead tests.
- **CSIRO / Griffin, Oke, Jones et al. (ATSB drift reports 2016-2017, "The search for MH370 and ocean surface drift" I-IV).**
  BRAN/OFAM-forced particle drift with leeway factors tested on replica flaperons; constraints: flaperon at Réunion by
  July 2015, the African finds, absence of finds in Western Australia; favour ~35S (35.6S 92.8E later). The arrival-time
  use is mostly "reached by date X" (deadline), not a timing likelihood; effort enters only qualitatively (e.g. WA beaches
  would have been searched).
- **Trinanes et al. 2016 (NOAA/AOML, J. Operational Oceanography):** backtracking with drifter-derived currents plus
  windage; confirms westward drift and ~1-1.5 yr transit; no effort model.
- **Nesterov 2018, Ocean Science 14, 387:** drift modelling with "debris reaches location by known date" and barnacle
  temperature constraints; I could not fetch the full text (site timed out), so I do not know whether it models effort.
- **Durgadoo et al. 2021 (GEOMAR, INALT20):** drift study of the flaperon; not checked in full text.
- **ATSB "The Operational Search for MH370" (Oct 2017):** debris summaries, arc definition; no effort model as far as
  the summaries show.
- Independent analysts (blogs, e.g. Duncan Steel 2016 posts, Godfrey) discuss debris destinations by start latitude.

## What this lead adds

1. An explicit, time-varying **detection-effort term** per coast (awareness onset at the flaperon find, media spikes,
   one person's targeted beach trips, residence time of debris on beaches) inside an inhomogeneous-Poisson likelihood,
   so a find date is (stock of beached debris) x (effort), not an arrival date.
2. A direct A/B on the same transition model: naive arrival-likelihood vs effort-corrected, with the shift in best
   latitude and a paired bootstrap on that shift.
3. Controls the cited papers do not report in this form: planted-start recovery with effort-thinned finds, held-out GDP
   drifters with known start and arrival (no effort bias), wrong-effort (6-month shifted) control.

## Search limits

Searched with a general web search engine (3-4 queries). Full texts of Nesterov 2018, Durgadoo 2021, CSIRO reports III-IV
and the ATSB 2017 report were not read. A detection-effort correction may exist in a paper or blog I did not find.
"I did not find" is not evidence of absence.

Sources: arxiv.org/abs/1903.06165; atsb.gov.au/sites/default/files/2024-02/mh370_ocean_driftv29.pdf;
ecos.csiro.au/mh370/; aoml.noaa.gov/phod/docs/MH370_Trinanes_etal.pdf; os.copernicus.org/articles/14/387/2018/.


**Note added 2026-12-14 (release 1.1):** after release 1.0 a prior-art check read Durgadoo et al. in full text (OceanRep PDF) and Iannello 2017. Both made the discovery-delay point before us, in words; see the top-level REPORT.md, "Prior work, and where we disagree with it". The entries above are as written before that check.
