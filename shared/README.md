# shared/: MH370 debris-find tables (data curation only)

Built 2026-12-13 by the shared-data worker. No analysis of start latitude here.
Rebuild: `.venv/bin/python -I shared/src/build_tables.py`. The script is plain stdlib: every value is typed in by hand with its sources, and the script runs its own checks. Those checks include reproducing the official count of 3 confirmed, 7 almost certain, 8 highly likely, 2 likely and 7 not identifiable for items 1-27.

## Files

| file | rows | what |
|---|---|---|
| `debris_finds.csv` | 47 | D01-D32 = the 32 items on the Malaysian official list. X01-X15 = items outside that list: unofficial finds, items that were ruled out, and claims. |
| `gibson_trips.csv` | 15 | Blaine Gibson's trips and other organised beach searches, 2014-2018. |
| `media_events.csv` | 49 | Dated MH370 news events, 2014-2018, that plausibly drove beachcomber effort. |
| `au_beach_surveys.csv` | 32 | Australian beaches searched with no MH370 debris found (ATSB 2017, Table 27; surveyed Sep 2015 and Oct 2016). Bonus file for the absence lead. |
| `data_raw/` + `SHA256SUMS` | 10 PDFs, 58 MB | The official sources (see below). |
| `src/build_tables.py` | | Builds every CSV above and checks it. |

## debris_finds.csv columns

- `item_id`: our own stable id. D01-D32 = Malaysian MOT items 1-32 (Dnn = MOT item nn). X01-X15 are not on the official list.
- `official_ref`: the item number in the Malaysian Safety Investigation Report (SIR) or MOT list ("MY Item n"), and the ATSB part or update number where there is one.
- `description`, `part_name`: as identified officially. For X rows, as reported in the press.
- `classification`: one of confirmed, almost_certain, highly_likely, likely, not_from_mh370 or unknown.
  - D rows follow the MOT/SIR grade. Official "Not identifiable" becomes `unknown`.
  - X rows: `not_from_mh370` where an authority ruled the item out. `unknown` where nobody published an outcome, or where only a non-official analysis exists (X01).
- `find_date`: ISO date the item was found, not the date it was reported.
  - Month-only official dates are set to the 15th, with `find_date_precision=month`.
  - "Between late 2016 and late 2017" is set to 2017-05-15 with precision `approx` (about ±6 months).
- `find_date_precision`: day, month or approx.
- `report_date`: first public report or handover, where known. Blank means unknown. Most of the blanks are Madagascar and KwaZulu-Natal items that surfaced only in the MOT lists.
- `country`: Rodrigues is filed under Mauritius. Réunion is written "Reunion (France)".
- `location_name`: the official name, plus clarifications.
- `lat`, `lon`: our best geocode of the find beach, in decimal degrees.
- `loc_precision_km`: our estimated radius of error.
- `finder_type`: tourist, local resident, Gibson, organised search, fisher, other or unknown.
- `finder_name_public`: filled only for people already publicly named in official reports or widely in the press, in connection with an MH370 find: Johnny Bègue, Blaine Gibson, Neels Kruger and Jean Viljoen. Other people named in the press (hotel guests, villagers, a cricketer whose link to an item is only our inference) are left blank on purpose.
- `barnacles_noted`: y, n or unknown. `y` only where an official source or the press notes barnacles or marine growth.
- `approx_size_m`: longest dimension, from the MOT examination reports or the press.
- `material`: as above.
- `source_urls`: semicolon-separated list. The SIR, MOT and ATSB PDFs are in `data_raw/`.
- `notes`: conflicts, inferences and caveats for that row.
- Two extra columns, beyond the requested set:
  - `earliest_known_onshore_date`: set only where the item is documented on the beach before its official find date. That is D04, photographed 2015-12-23 three months before it was "found". For arrival-time work, use this column in place of `find_date` when it is set.
  - `verification`:
    - `multi_source`: date and place agree across at least two independent sources, or an official plus a press source.
    - `official_only`: only the SIR and MOT lists, which are one source in effect, since the SIR copies the MOT summary.
    - `single_source_location`: the date is multi-source but the precise place is single-source.
    - `single_source`: a single source for everything.

## Counts

Official list D01-D32:

| | confirmed | almost certain | highly likely | likely | not identifiable (unknown) |
|---|---|---|---|---|---|
| SIR items 1-27 | 3 | 7 | 8 | 2 | 7 |
| MOT items 28-32 (Dec 2018) | 0 | 0 | 0 | 1 (D31, floor panel) | 4 |

The ATSB's October 2017 figure of "18 very likely or almost certain + 2 probably" is the same set: 3 + 7 + 8 = 18, plus 2 likely.

All 47 rows by country and classification:

| country | conf | alm.cert | high.lik | likely | not_from | unknown | all |
|---|---|---|---|---|---|---|---|
| Madagascar | 0 | 1 | 3 | 2 | 0 | 12 | 18 |
| Mozambique | 0 | 4 | 1 | 1 | 0 | 0 | 6 |
| South Africa | 0 | 1 | 3 | 0 | 0 | 1 | 5 |
| Mauritius (incl. Rodrigues) | 1 | 1 | 1 | 0 | 0 | 0 | 3 |
| Réunion | 1 | 0 | 0 | 0 | 3 | 1 | 5 |
| Tanzania | 1 | 0 | 0 | 0 | 0 | 0 | 1 |
| Australia | 0 | 0 | 0 | 0 | 3 | 1 | 4 |
| Maldives | 0 | 0 | 0 | 0 | 2 | 0 | 2 |
| Thailand, Malaysia, Philippines | 0 | 0 | 0 | 0 | 3 | 0 | 3 |
| **total** | 3 | 7 | 8 | 3 | 11 | 15 | 47 |

Of the 21 items graded likely or better, by country: Mozambique 6, Madagascar 6, South Africa 4, Mauritius 3, Réunion 1, Tanzania 1. Their find dates run from 2015-07-29 to 2017-01-27, except D31 (late 2016 to late 2017).

**Analysis guidance.**
- Rows X03, X05, X14 and X15 are not aircraft beach finds: a suitcase, household items, an at-sea claim, and a claim where nothing was found. Exclude them from any arrival model.
- X02 and X01 may duplicate official items.
- Several X rows are grouped events (X05 and X07).

## Sources

Official sources, saved in `data_raw/`:
- **SIR:** Malaysian ICAO Annex 13 Safety Investigation Report, 30 Jul 2018. Section 1.12, Figure 1.12B, Table 1.12A (pp. 139-153), §1.12.3 (pp. 154-167). Copy taken from the Wayback Machine: the mot.gov.my host no longer resolves.
- **MOT summary:** MOT "Summary of Possible MH370 Debris Recovered", updated 30 Dec 2018. Items 1-32; the only official source for items 28-32.
- **MOT examination reports:** "Debris Examination Reports", updated 30 Apr 2017. Sizes, weights, materials and part numbers for items 6-27.
- **ATSB debris examination updates 1, 2, 3 and 5, and report 4:** Wayback copies, because atsb.gov.au refuses scripted clients.
- **ATSB "MH370 – Search and debris examination update", 2 Nov 2016 (amended edition, 18 Aug 2017, per its page-change table).**
- **ATSB "The Operational Search for MH370", 3 Oct 2017:**
  - debris chapter, pp. 103-112;
  - Australian beach searches;
  - Appendix F on barnacles (it gives the Rodrigues latitude);
  - Appendix G, Geoscience Australia analyses of items 2-5.

I did not separately get the ATSB "Definition of Underwater Search Areas" reports. Their debris content is contained in the 2017 report.

Press and other sources are cited per row: Guardian, BBC, NBC/AP, Reuters, CNN, ABC Australia, News24, Sowetan, Daily Dispatch (via PressReader), defimedia.info, The Star, Malay Mail, Malaysiakini, Free Malaysia Today, Maldives Independent, SCMP, CSM, AirlineRatings, Time, and Wikipedia for orientation only. Three subagents did the press searches. Their individual claims were cross-checked against the official PDFs where these overlap.

**Geocoding.** OpenStreetMap Nominatim, one request per second, generic user agent. Where a beach is not in OSM, I used the nearest named feature and widened `loc_precision_km`.

## Judgment calls and conflicts (all also in row notes)

1. **D01 flaperon place.** The SIR and MOT say "Saint-Denis"; all press says Saint-André. I used Saint-André, at the coast east of the commune centroid, ±3 km. The exact beach is not verified.
2. **D02 place and date.**
   - "Daghatane Beach" is in no gazetteer.
   - AP said "near Xai-Xai"; the finder's family said between Guinjata and Paindane (Inhambane). The ATSB says about 220 km from D03, which fits Inhambane and not Xai-Xai (about 400 km). I used Inhambane, ±15 km.
   - Date: 27 Dec 2015 (ATSB/MOT), though AP quotes the father saying 30 Dec.
   - **This is the biggest single location uncertainty among the high-grade items.** The alternative is about 200 km further SW.
3. **D04 cowling.** Officially found 22 Mar 2016 (21 Mar per Wikipedia), but it was photographed on the same beach on 23 Dec 2015, barnacle-covered (ATSB update 2). Recorded in `earliest_known_onshore_date`.
4. **D10 date.** SIR table and MOT: 10 May. SIR text: 8 May. ATSB: "around 10 May". Precision set to approx.
5. **D13/D14 date.** SIR table, MOT summary and MOT report: 12 Jun. SIR text: 06 Jun. Used 12 Jun.
6. **D19 Pemba.**
   - Date: 20 Jun (ATSB, MOT) vs 21 Jun (SIR text) vs 23 Jun (NBC). Used 20 Jun.
   - Place: Kojani islet and "fishermen" rest on a single source (The Citizen via AllAfrica). Otherwise only "Pemba Island".
7. **D22.** MOT: 26 Aug. The finder's "Thursday last week" gives 25 Aug. Used 26 Aug.
8. **Riake beach (D11-D15, D23, D25, D30).** Not in OSM. Geocoded to Sahasifotra village on Nosy Boraha's NE coast, the address of the Riake resort, ±5 km. The place is consistent with reports ("isolated east/north-east of the island").
9. **Antsiraka (D16-D18, X01).** Taken as the coastal Antsiraka peninsula / Pointe à Larrée on the mainland opposite northern Nosy Boraha, not the inland places of the same name. Coordinate is the OSM reserve node, ±10 km.
10. **Finders inferred, not stated.**
    - D13/D14 as Gibson: he was on Riake 6-16 Jun 2016.
    - D26 as tourist: a press-reported holidaymaker find in Mossel Bay on 22 Dec 2016, one day off the official date. No name given.
11. **D21.** Only "Northern KwaZulu-Natal". Placed mid-coast, ±60 km.
12. **D28-D32.**
    - Assumed to be the five pieces handed to the Malaysian minister on 30 Nov 2018, so report_date = 2018-11-30.
    - Conflict: the press said three locations; the MOT lists four (Antongil, Riake, Sandravinany, Sainte-Luce).
    - Conflict: Gibson-side reporting says the Antongil pieces reached Malaysia only in 2019.
13. **D24.** "Reportedly washed ashore February 2016" (ATSB, SIR). Treated as a month-precision find date. The handover to ATSB on 12 Sep 2016 is the report date.
14. **D09.** The coordinate comes from photo metadata of the 28 May re-find, which is single-source (a blog). The SIR's "Macenta Peninsular" is read as Macaneta.
15. **Appendix G slip.** The ATSB 2017 Appendix G once writes "Vilanculos" for item 2. Treated as a slip, since everywhere else item 2 is at Daghatane and item 3 is the Vilankulo sandbank.

## Known gaps

- **Missing finders and first-report dates.**
  - No finder found for D06, D07, D16-D18, D20, D21, D23 or D25.
  - No public first-report date for D06, D07, D16-D18, D20, D21, D23 or D25 (they first appear in MOT lists).
- **Barnacles.** Mostly `unknown`. The MOT examination reports do not record marine growth. Only the flaperon and ATSB items 2-5 have formal marine-biology notes; D27 has a press note.
- **Unpublished Gibson-side items.** By Dec 2022, Gibson-side reporting says 36 pieces had gone to Malaysia, but the MOT public list stops at 32 (Dec 2018). Later pieces (e.g. a 2019-reported nose-gear door from Riake, an Antongil vortex-generator baseplate) have no official item numbers or classifications. Only X01 is included.
- **Ruled-out items are incomplete.** Many WA/SA reports (Tangaroa Blue and the public) were assessed by the ATSB and never itemised publicly. Absence of a row means "not found by us", not "nothing found".
- **Gibson trip dates are approximate.** His 2015 and 2017 trips are poorly dated in public sources.
- **Media events.** The list is hand-curated, not a Google Trends series. No Trends data was fetched.

## Reproducing amendment A7 (Metop-A wind check)

1. `python shared/src/fill_ascat_metopa.py` builds `data/ascat_wind_2014_2016_metopa.nc` from the shipped filled file and `data/erdQAwindmday_2014_2016.nc`, and writes `shared/ascat_metopa_report.json` (Metop-A vs shipped wind for every month).
2. Make a second data folder holding `gdp_tracks_io_2005_2024.npz` and the Metop-A file renamed to `ascat_wind_2014_2016_filled.nc` (the name the code reads: `ASCAT_NC` in `lead39_effort/src/common.py`, `ASCAT` in `lead38_fads/src/model.py`).
3. In a fresh copy of the repository (lead 39 caches windage arrays, and both leads write into `results/`), run `MH370_DATA=<that folder> bash lead39_effort/run_all.sh` and `MH370_DATA=<that folder> SKIP_SEEDS=1 bash lead38_fads/run_all.sh`. For A7 we skipped lead 39's `null_world.py` and `drifter_world.py` (they were not rerun).
4. Compare that copy's `results/` with the shipped `results_a7_metopa/` (lead 39: `main.log`, `posthoc.json`, `ablation.log`, `seeds/`; lead 38: `s1_timetable.json`, `s2_latitude.json`).
