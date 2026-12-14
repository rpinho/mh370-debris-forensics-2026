# Per-coast detection evidence (non-MH370 flotsam) and the frozen detection prior

Collected 2026-12-13 by a web-research helper (public pages only; English plus some Indonesian/French search
terms), before the FREEZE and before reading shared/debris_finds.csv. MH370 finds were NOT used as evidence of
detection (circular). "I did not find" means only that.

Definition used for p_detect(c): probability that an MH370-like item (a few-kg painted aluminium/composite
panel) that beaches on coast c between 2014-03 and 2017-12 is found, recognised as possibly aircraft, reported
to authorities, examined, and appears in the public list of MH370 finds/candidates. Relative scale: Réunion = 1.

## Evidence summary

| Coast | Non-MH370 foreign flotsam publicly reported (examples) | Quantitative | 2014-17 suspected-MH370 items reported and ruled out | Access / reporting |
|---|---|---|---|---|
| Western Australia (22-35°S) | 2023 PSLV stage at Green Head (residents → police → space agency); 1886 drift bottle Wedge Island 2018; 2020 SA-launched mini-boat at Dalyellup; Abrolhos clean-ups ("foreign water bottles") | Tangaroa Blue WA clean-ups ~160 km/yr; AMDI database (foreign-label counts not extracted) | Yes: Apr 2014 Augusta sheet metal → WA Police → ATSB, ruled out in days | Strong institutions, high MH370 awareness from Mar 2014 (Perth was the search hub); sparse population N of ~30°S |
| West Sumatra (Aceh, Nias, Mentawai) | none found | Imzilen 2021: "western Indonesia" a high-risk dFAD beaching area | none found (2014 Aceh items were sightings in Malacca Strait, wrong coast) | populous fishing coast; little international media; search in Indonesian limited |
| South Java + Lesser Sunda | 2018 Trenggalek metal float reached national media; 2026 suspected rocket objects | South Java highest beach-litter density in national baseline (5.11 items/m²) | none found | very dense population; large odd metal objects reach media; small panels would drown in local litter |
| Sri Lanka | 2025 suspected LVM3 fairing at Sampur (residents → security forces); X-Press Pearl debris 2021 | 2022-23 brand audit 154 trans-boundary items of 8,057; Imzilen: high-risk dFAD beaching | none found | dense coast, navy, trilingual media |
| Maldives | Aug 2015 debris reported from ~5 islands (styrofoam etc.); 2026 ISRO rocket parts collected by MNDF; dFAD finds logged 2020-21 | Imzilen: summer dFAD beaching hotspot with high putative human recovery | Yes: Aug 2015, Malaysian team examined; "not related to MH370" | ~190 inhabited of 1,192 islands, but fishers/resorts; strong reporting reflex in 2015 |
| Somalia | 2024 suspected toxic barrel (Puntland); 2015 vessel near Eyl | Imzilen: winter dFAD hotspot; buoys recovered by villagers, not reported | none found | conflict zone, ~3,300 km coast, little reporting infrastructure |
| Kenya | Ryan 2020: foreign (mostly Indonesian) bottles on remote beaches | 70% of bottles on remote beaches non-local | none found | tourism coast, English media, KMFRI; far north insecure |
| Seychelles | beached dFAD clean-ups (>110 FADs in one), ICS/FADWatch | MacMillan 2022: 3,842 beachings 2008-2020 | none found | staffed outer islands; organised reporting |
| Chagos | 2024 brand audit, 5,181 bottles (Indonesia, China, Maldives) | expedition counts | none found | uninhabited except Diego Garcia |
| Cocos / Christmas | Lavers 2019: ~414 M items on Cocos; Christmas audits | Tangaroa Blue monitoring | none found | small populations; organised audits |
| India (W, SE) | 2023 Nagapattinam cylinder with Chinese script reported by fishers; rocket-part reports | Imzilen: W India high-risk | none found | dense fishing communities, police/Coast Guard reporting |
| Oman / Yemen | 2024 Royal Oman Police clarification on beach object | Imzilen: Gulf of Aden/Oman high-risk | none found | Oman functioning state, sparse coast; Yemen at war |
| Réunion (reference) | Aug 2015 domestic ladder handed to police; 10-day beach search | — | Yes (2015) | dense, French state, media |
| Mauritius/Rodrigues | police reporting chain (2016) | in Imzilen high-risk zone | — | populated, tourism |
| Madagascar | high beached-macroplastic on east coast (2024 SWIO survey); Indonesian/Indian/Sri Lankan sources | Imzilen: E and N Madagascar high-risk | none found | long remote coast, low media; 2016-17 targeted private searches (effort, not used as find evidence) |
| Mozambique | none found | Imzilen: high-risk all year | none found | long coast, low media density; 2016-17 targeted private searches |
| Tanzania | none found | Imzilen hotspot | none found | Zanzibar/Pemba tourism |
| South Africa | Ryan et al. 2021: foreign (often Indonesian) bottles at 32 sites | 32-site survey | none found | strong science, many beach users |

Sources (URLs) are listed in the helper report preserved in NOTES.md.

## Frozen detection prior (lognormal, median m and 90% interval, clipped to [0.001, 1]; Réunion fixed at 1)

Design principle (pre-set): absence is MORE constraining when western detection is low relative to absent-coast
detection is high, so to avoid overstating exclusions I set western-coast detection generously (counting the
2016-17 targeted private beach searches as effort) and absent-coast detection at or below the helper's category.

| Code | Coast | set | median | 90% interval | basis |
|---|---|---|---|---|---|
| REU | Réunion | find | 1.0 | fixed | reference |
| MUS | Mauritius + Rodrigues | find | 0.7 | 0.4-1.0 | infrastructure, police chain |
| MDG | Madagascar | find | 0.4 | 0.15-1.0 | low baseline + targeted searches |
| MOZ | Mozambique | find | 0.4 | 0.15-1.0 | low baseline + targeted searches |
| TZA | Tanzania (incl. Pemba, Zanzibar) | find | 0.3 | 0.1-0.8 | tourism islands |
| ZAF | South Africa | find | 0.6 | 0.3-1.0 | strong science/beach use |
| WA | Western Australia | absent (primary) | 0.4 | 0.15-0.8 | high awareness, thin coverage N of 30°S |
| SUM | West Sumatra | absent (primary) | 0.1 | 0.02-0.4 | no reporting evidence found (wide) |
| JAV | South Java + Lesser Sunda | absent (primary) | 0.15 | 0.03-0.4 | large objects reported; litter-dense |
| SRL | Sri Lanka | absent (primary) | 0.3 | 0.1-0.6 | rapid reporting of large objects |
| MDV | Maldives | absent (primary) | 0.4 | 0.15-0.8 | direct 2015 report-and-examine evidence |
| SOM | Somalia | absent (primary) | 0.02 | 0.003-0.1 | found but not reported |
| KEN | Kenya | absent (secondary) | 0.25 | 0.08-0.6 | |
| SYC | Seychelles | absent (secondary) | 0.4 | 0.1-0.8 | organised FAD reporting |
| CHG | Chagos | absent (secondary) | 0.08 | 0.02-0.3 | rarely visited |
| CCX | Cocos (Keeling) + Christmas | absent (secondary) | 0.25 | 0.05-0.6 | |
| IND | India W + SE | absent (secondary) | 0.25 | 0.08-0.6 | |
| OMY | Oman + Yemen + Socotra | absent (secondary) | 0.08 | 0.01-0.3 | |

Time dependence (frozen): for every coast except WA, detection before 2015-07-29 (flaperon find, start of
global awareness) is multiplied by kappa = 0.5 (sensitivity 0.1 and 1.0). WA: kappa = 1 (awareness from
March 2014). Items that beach earlier can still be found later, which is why kappa is not 0.
