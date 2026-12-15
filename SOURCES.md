# Third-party documents used but not redistributed

These PDFs and text files were downloaded and read during the analysis. They belong to their publishers, so this bundle does not include them. Their SHA256 checksums are kept next to where they sat, so a copy you download can be checked against the one we used. Download dates: 2026-12-13.

Checksum files:
- `shared/data_raw/SHA256SUMS`: official MH370 reports (debris table sources).
- `lead38_fads/data_raw/papers/SHA256SUMS`: dFAD papers and arc reference values (lead 38).
- `lead41_absence/data_raw/prior_art/SHA256SUMS`: drift papers (leads 39 and 41).
- `shared/data_raw/ncep/SHA256SUMS`: NCEP/NCAR Reanalysis 1 wind files (data, not documents; see `data/PROVENANCE.md`).

## Official MH370 reports (`shared/data_raw/`)

| file | source |
|---|---|
| `MH370SafetyInvestigationReport.pdf` | Malaysian ICAO Annex 13 Safety Investigation Team, Safety Investigation Report, 30 Jul 2018. https://web.archive.org/web/20210620063136/http://mh370.mot.gov.my/MH370SafetyInvestigationReport.pdf |
| `MOT_Summary_of_Debris_Recovered_-_Updated_30_Dec_2018.pdf` | Malaysian Ministry of Transport. https://www.mot.gov.my/en/Laporan%20MH%20370/Summary%20of%20Debris%20Recovered%20-%20Updated%2030%20Dec%202018.pdf |
| `MOT_Debris_Examination_Reports_-_updated_30_April_2017.pdf` | Malaysian Ministry of Transport. https://www.mot.gov.my/en/Laporan%20MH%20370/Debris%20Examination%20Reports%20-%20updated%2030%20April%202017.pdf |
| `debris-examination-update-1_amended.pdf` | ATSB. https://www.atsb.gov.au/sites/default/files/media/5773385/debris-examination-update-1_amended.pdf (fetched via a Wayback Machine copy) |
| `debris-examination-update-2_amended.pdf` | ATSB. https://www.atsb.gov.au/sites/default/files/media/5773386/debris-examination-update-2_amended.pdf (Wayback copy) |
| `debris-examination-update-3_amended.pdf` | ATSB. https://www.atsb.gov.au/sites/default/files/media/5773387/debris-examination-update-3_amended.pdf (Wayback copy) |
| `debris-examination-report-4.pdf` | ATSB. https://www.atsb.gov.au/sites/default/files/media/5771521/debris-examination-report-4.pdf (Wayback copy) |
| `debris-examination-update-5_amended.pdf` | ATSB. https://www.atsb.gov.au/sites/default/files/media/5773388/debris-examination-update-5_amended.pdf (Wayback copy) |
| `ae-2014-054_mh370-search-and-debris-update_aug2017.pdf` | ATSB, AE-2014-054 "MH370 – Search and debris examination update", 2 Nov 2016, amended 18 Aug 2017 (we used the amended edition; its page-change table reads "Corrected erroneous page numbers. 18 Aug 2017", hence the `aug2017` in the file name). URL not recorded at download; a copy with this file name is listed at https://www.atsb.gov.au/sites/default/files/media/5773389/ae-2014-054_mh370-search-and-debris-update_aug2017.pdf (atsb.gov.au refuses scripted clients; a Wayback Machine copy exists). The page-change table also lists a 2 Dec 2016 correction to the Figure 11 caption |
| `operational-search-for-mh370_final_3oct2017.pdf` | ATSB, The Operational Search for MH370, 3 Oct 2017. https://www.atsb.gov.au/sites/default/files/media/5773565/operational-search-for-mh370_final_3oct2017.pdf |

Press and other sources for each debris row are in the `source_urls` column of `shared/debris_finds.csv`.

## Papers and reference values for lead 38 (`lead38_fads/data_raw/papers/`)

The `.txt` files are our plain-text extractions of the PDFs next to them, used for reading only.

| file | source |
|---|---|
| `imzilen2019_drifters.pdf`, `.txt` | Imzilen et al. 2019, Progress in Oceanography 171:108-127 (open author copy) |
| `imzilen2021_beach.pdf`, `.txt` | Imzilen et al. 2021, Biological Conservation 254:108939 (bioRxiv author copy) |
| `imzilen2023_sim.pdf`, `.txt` | Imzilen et al. 2023, simulation paper, Archimer 00832/94395 (https://archimer.ifremer.fr/doc/00832/94395/) |
| `maufroy2015.xml` | Maufroy et al. 2015, PLoS ONE 10:e0128023 (full-text XML) |
| `arxiv1811.09315.pdf`, `.txt` | arXiv:1811.09315, https://arxiv.org/abs/1811.09315 (independent 7th-arc fit used as a cross-check) |
| `ashton2015_table3_ecef_krpr.txt` | Ashton et al. 2015, Table 3 satellite positions, as transcribed in https://github.com/kr-pr/mh370_sat_tools |
| `inmarsat_log_p41_cfinch.txt` | Inmarsat SU log released May 2014, page 41, as transcribed in https://github.com/cfinch/MH370_data |

## Drift papers for leads 39 and 41 (`lead41_absence/data_raw/prior_art/`)

| file | source |
|---|---|
| `mh370_ocean_driftv29.pdf` | Griffin, Oke and Jones (CSIRO EP167888, 8 Dec 2016), The search for MH370 and ocean surface drift. https://www.atsb.gov.au/sites/default/files/2024-02/mh370_ocean_driftv29.pdf (fetched via a web.archive.org copy) |
| `1903.06165.pdf` | Miron et al. 2019, arXiv:1903.06165, https://arxiv.org/abs/1903.06165 |

Other papers cited in the `PRIOR_ART.md` files were read online and not saved.
