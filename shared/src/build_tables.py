"""Build shared/debris_finds.csv, gibson_trips.csv, media_events.csv, au_beach_surveys.csv.
All values are hand-curated from the sources cited per row (see shared/README.md).
Run: .venv/bin/python shared/src/build_tables.py   (pure stdlib, deterministic)."""
import csv, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.dirname(HERE)

# ---- source shorthands -------------------------------------------------------
SIR  = "https://web.archive.org/web/20210620063136/http://mh370.mot.gov.my/MH370SafetyInvestigationReport.pdf"  # Table 1.12A pp.140-153, s.1.12.3 pp.154-167 (data_raw/MH370SafetyInvestigationReport.pdf)
MOTS = "https://www.mot.gov.my/en/Laporan%20MH%20370/Summary%20of%20Debris%20Recovered%20-%20Updated%2030%20Dec%202018.pdf"
MOTE = "https://www.mot.gov.my/en/Laporan%20MH%20370/Debris%20Examination%20Reports%20-%20updated%2030%20April%202017.pdf"
DU1 = "https://www.atsb.gov.au/sites/default/files/media/5773385/debris-examination-update-1_amended.pdf"
DU2 = "https://www.atsb.gov.au/sites/default/files/media/5773386/debris-examination-update-2_amended.pdf"
DU3 = "https://www.atsb.gov.au/sites/default/files/media/5773387/debris-examination-update-3_amended.pdf"
DR4 = "https://www.atsb.gov.au/sites/default/files/media/5771521/debris-examination-report-4.pdf"
DU5 = "https://www.atsb.gov.au/sites/default/files/media/5773388/debris-examination-update-5_amended.pdf"
OPS = "https://www.atsb.gov.au/sites/default/files/media/5773565/operational-search-for-mh370_final_3oct2017.pdf"
WIKI = "https://en.wikipedia.org/wiki/Marine_debris_of_Malaysia_Airlines_Flight_370"

COLS = ["item_id","official_ref","description","part_name","classification","find_date","find_date_precision",
        "report_date","country","location_name","lat","lon","loc_precision_km","finder_type","finder_name_public",
        "barnacles_noted","approx_size_m","material","source_urls","notes",
        "earliest_known_onshore_date","verification"]

def R(item_id, official_ref, description, part_name, classification, find_date, prec, report_date, country,
      location_name, lat, lon, lpk, finder_type, finder_name, barn, size, material, sources, notes,
      earliest="", verification="multi_source"):
    return dict(zip(COLS,[item_id,official_ref,description,part_name,classification,find_date,prec,report_date,country,
        location_name,lat,lon,lpk,finder_type,finder_name,barn,size,material,";".join(sources),notes,earliest,verification]))

rows = [
R("D01","MY Item 1","Right flaperon (part 657BB); internal serials traced to 9M-MRO","Right flaperon","confirmed",
  "2015-07-29","day","2015-07-29","Reunion (France)","Saint-Andre shingle beach, NE coast",-20.940,55.665,3,
  "local resident","Johnny Begue","y",2.0,"composite (CFRP) with metal hinge fittings",
  [SIR,MOTS,OPS,"https://www.theguardian.com/world/2015/jul/30/mh370-aircraft-debris-found-on-reunion-island-is-from-boeing-777-malaysian-official",
   "https://globalnews.ca/news/2141232/man-describes-finding-debris-that-could-hold-clue-to-malaysia-mh370-plane-mystery/"],
  "SIR and MOT summary say 'Saint-Denis'; all press say Saint-Andre (finder was a member of a beach-cleaning association there); we use Saint-Andre and treat Saint-Denis as the receiving gendarmerie location. Exact beach not verified: coordinate = coast east of Saint-Andre commune centroid. Lepas anatifera barnacles (OPS App. F). Confirmed by French judiciary 2015-09-03."),
R("D02","MY Item 2; ATSB Part No.1","Right wing No.7 flap support (track) fairing, aft movable section, stencil 676EB","No. 7 flap support fairing (right)","almost_certain",
  "2015-12-27","day","2016-03-11","Mozambique","'Daghatane Beach' (official); press: between Guinjata and Paindane, Jangamo, Inhambane",-24.087,35.500,15,
  "tourist","","y",1.0,"composite (GFRP/CFRP honeycomb)",
  [SIR,MOTS,DU1,OPS,"https://www.nbcnews.com/storyline/missing-jet/mh370-south-african-teen-finds-possible-debris-mozambique-beach-n536631"],
  "Date conflict: ATSB+MOT 27 Dec 2015; AP quotes a family member '30 Dec'. Place conflict: 'Daghatane' not found in any gazetteer; AP said 'near Xai-Xai' (~-25.05,33.65); the finder's side told SA radio Guinjata-Paindane (Inhambane); ATSB says ~220 km from Item 3, which fits Inhambane not Xai-Xai. OPS App.G once writes 'Vilanculos' for Item 2 (apparent slip). Handed to SA CAA early Mar 2016 after Item 3 news. Encrusting bryozoans + barnacle peduncle scars (OPS App.G)."),
R("D03","MY Item 3; ATSB Part No.2","Right horizontal stabiliser panel piece, 'NO STEP' stencil","Horizontal stabiliser panel (right)","almost_certain",
  "2016-02-27","day","2016-03-02","Mozambique","Paluma sandbank, off Vilankulo (Bazaruto archipelago), Inhambane",-21.930,35.380,10,
  "Gibson","Blaine Gibson","y",0.9,"composite honeycomb (CFRP), one fastener",
  [SIR,MOTS,DU1,OPS,"https://www.bbc.co.uk/news/world-asia-35709867","https://www.menafn.com/1094622292/Mozambique-says-US-man-handed-in-suspected-MH370-piece"],
  "Sandbank not in OSM; coordinate between Vilankulo and Benguerra island. ~0.57x0.90 m. Lepas fragments in sediment and tropical molluscs incl. Petaloconchus renisectus ~8-12 months old (OPS App.G)."),
R("D04","MY Item 4; ATSB Part No.3","Engine nose cowl segment with partial Rolls-Royce stencil (MAS font)","Engine nose cowl","almost_certain",
  "2016-03-22","day","2016-03-22","South Africa","Klein Brak (Little Brak) River mouth beach, Mossel Bay, Western Cape",-34.090,22.145,1,
  "other","Neels Kruger","y","","composite honeycomb",
  [SIR,MOTS,DU2,"https://www.news24.com/southafrica/news/aviation-buff-may-have-found-mh370-debris-near-mossel-bay-20160323",
   "https://www.nbcnews.com/storyline/missing-jet/likely-mh370-piece-was-left-south-african-beach-due-smell-n579156"],
  "Photographed on the same beach on 2015-12-23 heavily colonised by barnacles by another beachgoer who did not report it (ATSB DU2, Fig.3); Kruger found it ~250 m away on 2016-03-21/22 (Wikipedia says 21 Mar; ATSB/MOT 22 Mar). Use earliest_known_onshore_date for arrival work.",
  earliest="2015-12-23"),
R("D05","MY Item 5; ATSB Part No.4","Door R1 stowage closet panel (MAS-only decorative laminate)","Interior closet panel, door R1","almost_certain",
  "2016-03-30","day","2016-04-02","Mauritius","Rodrigues, SE (windward) coast near Mourouk",-19.7407,63.467,2,
  "tourist","","y","","interior honeycomb panel with decorative laminate",
  [SIR,MOTS,DU2,OPS,"https://www.bbc.co.uk/news/world-asia-35953295",
   "https://www.nbcnews.com/storyline/missing-jet/missing-mh370-suspected-debris-found-mauritian-island-be-examined-n549846"],
  "Latitude 19deg44'26.49\"S taken from OPS App.F (barnacles 'recovered from Rodrigues Island'); longitude from Mourouk Ebony Hotel (OSM). OPS App.G places it 'close to Mourouk' on windward side. Finders were hotel guests (press named them; omitted here). Barnacles analysed (OPS App.F)."),
R("D06","MY Item 6","Right engine fan cowling piece ('HOIST POINT')","Engine fan cowl (right)","almost_certain",
  "2016-04-24","day","","Mozambique","South of Chidenguele, Gaza",-24.990,34.200,20,
  "unknown","","unknown",1.37,"composite honeycomb (non-metallic core), 8.4 kg",
  [SIR,MOTS,MOTE],
  "Official only; finder and exact beach not public. Coordinate = coast a few km SW of Chidenguele town (-24.909,34.190); distance south unstated. First public listing: MOT summary 2016.",
  verification="official_only"),
R("D07","MY Item 7","Wing-to-body fairing panel piece","Wing-to-body fairing","likely",
  "2016-04-30","day","","Mozambique","Anvil Bay, Ponta Chemucane, Maputo province",-26.351,32.932,2,
  "unknown","","unknown",0.56,"CFRP honeycomb, 0.31 kg",
  [SIR,MOTS,MOTE],"Official only; finder not public. Geocode = Anvil Bay lodge / Ponta Chemucane (OSM).",verification="official_only"),
R("D08","MY Item 8","No.1 flap support fairing tail cone, P/N 113W9154-401 S/N 407","No. 1 flap support fairing tail cone","highly_likely",
  "2016-05-24","day","2016-05-25","Mauritius","Gris Gris beach, Souillac, south coast",-20.5245,57.5319,1,
  "organised search","","unknown",0.6,"CFRP honeycomb, 1.21 kg",
  [SIR,MOTS,MOTE,"https://defimedia.info/mh370-debris-retrieved-gris-gris"],
  "Retrieved by National Coast Guard (defimedia: 'on Tuesday' = 24 May). ~60x40 cm. Announced by Australian minister 26 May 2016."),
R("D09","MY Item 9","Left wing trailing-edge upper fixed panel (outboard section, fwd of flaperon)","Wing trailing edge panel (left)","highly_likely",
  "2016-05-22","day","2016-05-26","Mozambique","Macaneta peninsula ('Macenta Peninsular' in SIR), near Marracuene, Maputo",-25.8635,32.7440,1,
  "tourist","","unknown",1.5,"GFRP honeycomb, 2.18 kg",
  [SIR,MOTS,MOTE,"https://www.jeffwise.net/2016/06/07/more-about-african-mh370-debris/"],
  "Coordinate from photo metadata of the 2016-05-28 re-find reported on a blog (single source for the coordinate). Size 1x1.5 m is finder's estimate (single source). Report date inferred from Australian minister's 26 May mention of 'one in Mozambique'. Finder type (visitors) uncertain.",
  verification="single_source_location"),
R("D10","MY Item 10; ATSB update 5","Left outboard flap trailing-edge section; work-order no. traced to shipset 404 (9M-MRO)","Outboard flap (left)","confirmed",
  "2016-05-10","approx","2016-05-26","Mauritius","Ilot Bernache, NE coast (Ile d'Ambre group)",-20.040,57.700,3,
  "tourist","","unknown","","composite",
  [SIR,MOTS,DU5,"https://defimedia.info/mh370-debris-retrieved-gris-gris"],
  "Date conflict: SIR table and MOT summary 10 May; SIR text 08 May; ATSB 'around 10 May'; defimedia 'fifteen days' before 24 May (~9 May). Precision 'approx' (+-2 d). Islet geocoded next to Ile d'Ambre (-20.034,57.702); islet name not in OSM."),
R("D11","MY Item 11","Seat-back trim panel encasing IFE monitor (MAS green seat fabric)","Seat back trim panel (IFE)","highly_likely",
  "2016-06-06","day","2016-06-09","Madagascar","Riake beach, NE coast of Nosy Boraha (Ile Sainte-Marie)",-16.873,49.941,5,
  "Gibson","Blaine Gibson","unknown","","interior plastic/composite with fabric",
  [SIR,MOTS,MOTE,"https://time.com/4363837/mh370-debris-madagascar-missing-flight",
   "https://www.thestar.com.my/news/nation/2016/07/19/man-hands-over-possible-mh370-debris-personal-items-to-dca"],
  "Riake geocoded to Sahasifotra village (OSM), the address of the Riake resort on the island's east coast; Riake itself is not in OSM. Handed to Malaysian DCA 2016-07-19."),
R("D12","MY Item 12","Panel piece marked 'FB' (bottom panel of wing or horizontal stabiliser)","Wing/stabiliser bottom panel","likely",
  "2016-06-06","day","2016-06-09","Madagascar","Riake beach, Nosy Boraha",-16.873,49.941,5,
  "Gibson","Blaine Gibson","unknown",0.58,"CFRP honeycomb",
  [SIR,MOTS,MOTE,"https://time.com/4363837/mh370-debris-madagascar-missing-flight"],
  "Apr-2017 MOT summary called it 'unidentified'; Dec-2018 summary and SIR: likely."),
R("D13","MY Item 13","Unidentified part","Unidentified","unknown",
  "2016-06-12","day","2016-07-19","Madagascar","Riake beach, Nosy Boraha",-16.873,49.941,5,
  "Gibson","Blaine Gibson","unknown",0.48,"CFRP honeycomb, 0.375 kg",
  [SIR,MOTS,MOTE],
  "Official 'not identifiable'. Date conflict: SIR table + MOT summary + MOT exam report 12 Jun; SIR text 06 Jun -> 12 Jun used. Finder inferred (Gibson on Riake 6-16 Jun 2016); report_date = handover to DCA.",
  verification="official_only"),
R("D14","MY Item 14","Unidentified part, decorative finish like cabin interior","Unidentified","unknown",
  "2016-06-12","day","2016-07-19","Madagascar","Riake beach, Nosy Boraha",-16.873,49.941,5,
  "Gibson","Blaine Gibson","unknown",0.5,"non-metallic honeycomb sandwich, 0.145 kg",
  [SIR,MOTS,MOTE],"Official 'not identifiable'. Same date conflict as D13 (12 Jun used). Finder inferred.",verification="official_only"),
R("D15","MY Item 15","Right wing trailing-edge upper fixed panel (outboard section)","Wing trailing edge panel (right)","highly_likely",
  "2016-06-06","day","2016-06-09","Madagascar","Riake beach, Nosy Boraha",-16.873,49.941,5,
  "Gibson","Blaine Gibson","unknown",0.46,"CFRP honeycomb, 3.34 kg",
  [SIR,MOTS,MOTE,"https://edition.cnn.com/2016/06/20/africa/mh370-debris-madagascar"],
  "One of Gibson's three 6-June pieces (CNN). Size is a lower bound (18 in core section). Weight 3.34 kg also printed for Item 18 in MOT reports (possible copy error)."),
R("D16","MY Item 16","Cabin interior panel with MAS rice-plant vinyl pattern","Cabin interior panel","almost_certain",
  "2016-06-12","day","","Madagascar","Antsiraka beach, Antsiraka peninsula / Pointe a Larree (mainland opposite N Nosy Boraha), Soanierana Ivongo",-16.820,49.762,10,
  "unknown","","unknown",0.2,"Nomex honeycomb, vinyl covered, 0.236 kg",
  [SIR,MOTS,MOTE],
  "Antsiraka = the Pointe a Larree peninsula (several inland places share the name; this one is the coastal peninsula). Coordinate = OSM Pointe a Larree reserve node; beach not mapped. Finder not public (Gibson's local network plausible). Size: 'small piece' (approx).",
  verification="official_only"),
R("D17","MY Item 17","Unidentified sandwich panel with Dzus-type hole","Unidentified","unknown",
  "2016-06-12","day","","Madagascar","Antsiraka beach / Pointe a Larree",-16.820,49.762,10,
  "unknown","","unknown",0.2,"Nomex honeycomb composite, 0.215 kg",
  [SIR,MOTS,MOTE],"Official 'not identifiable'; 2 small burn spots noted, no general fire pattern.",verification="official_only"),
R("D18","MY Item 18","Right forward nose landing gear door piece","Nose landing gear forward door (right)","highly_likely",
  "2016-06-12","day","","Madagascar","Antsiraka beach / Pointe a Larree",-16.820,49.762,10,
  "unknown","","unknown",0.91,"CFRP honeycomb",
  [SIR,MOTS,MOTE,"https://www.airlineratings.com/articles/mh370-debris-confirmed-in-new-report"],
  "~0.91x0.30 m. Not the later (2019-reported) Gibson nose-gear-door find."),
R("D19","MY Item 19; ATSB update 3","Inboard section of right outboard flap; part numbers traced to line 404","Outboard flap (right)","confirmed",
  "2016-06-20","day","2016-06-24","Tanzania","Pemba Island; reportedly Kojani islet, NE Pemba",-5.075,39.864,10,
  "fisher","","unknown","","composite flap structure",
  [SIR,MOTS,DU3,OPS,"https://www.washingtonpost.com/world/africa/potential-mh370-debris-found-on-island-off-african-coast/2016/06/24/21f62326-3a13-11e6-af02-1df55f0c77ff_story.html",
   "https://allafrica.com/stories/201609190073.html"],
  "Date: ATSB DU3, OPS and MOT summary 20 Jun; SIR text 21 Jun; NBC 'June 23'. Kojani/fishermen detail is single-source (The Citizen via AllAfrica); otherwise only 'Pemba Island' (+-40 km). Largest piece after flaperon. Photos released 2016-07-20; confirmed 2016-09-15.",
  verification="single_source_location"),
R("D20","MY Item 20","Right aft wing-to-body fairing panel 196MR, P/N 149W5232-1","Wing-to-body fairing, aft (right)","highly_likely",
  "2016-06-21","day","","South Africa","Kosi Bay mouth, KwaZulu-Natal",-26.895,32.881,2,
  "unknown","","unknown",0.51,"CFRP honeycomb, 0.315 kg",
  [SIR,MOTS,MOTE],"Official only; no press coverage found.",verification="official_only"),
R("D21","MY Item 21","Unidentified triangular panel piece","Unidentified","unknown",
  "2016-07-18","day","","South Africa","'Northern KwaZulu-Natal' (coast between Kosi Bay and St Lucia)",-27.300,32.770,60,
  "unknown","","unknown",0.53,"CFRP honeycomb, 0.87 kg",
  [SIR,MOTS,MOTE],"Location only 'Northern KZN' officially; coordinate = mid-point of the northern KZN coast, 60 km precision. An unofficial map puts it at Kosi Bay mouth (unverified).",verification="official_only"),
R("D22","MY Item 22","Right vertical stabiliser panel with red/white MAS kite livery, assy 177W3103-8","Vertical stabiliser panel (right)","almost_certain",
  "2016-08-26","day","2016-08-27","Mozambique","Linga Linga beach (peninsula), Inhambane",-23.719,35.404,3,
  "local resident","Jean Viljoen","unknown",1.22,"CFRP skin over aluminium honeycomb, 4.77 kg",
  [SIR,MOTS,MOTE,"https://www.abc.net.au/news/2016-08-27/mh370-tour-operator-claims-to-have-found-debris/7790688",
   "https://www.gulf-times.com/story/509921/New-suspected-MH370-debris-found-in-Mozambique"],
  "Date: MOT 26 Aug; finder told AFP (29 Aug) 'Thursday last week' = 25 Aug. Finder lives and works locally."),
R("D23","MY Item 23","Unidentified, galley-type vinyl and sealant","Unidentified","unknown",
  "2016-10-15","month","","Madagascar","Riake beach, Nosy Boraha",-16.873,49.941,5,
  "unknown","","unknown",0.5,"laminate with honeycomb core, 0.545 kg",
  [SIR,MOTS,MOTE],"Date official 'October 2016' only (day set to 15). Probably collected via Gibson's local network (inferred).",verification="official_only"),
R("D24","MY Item 24; ATSB report 4","Two fibreglass-honeycomb pieces, reported in media as 'burnt'","Unidentified (2 pieces)","unknown",
  "2016-02-15","month","2016-09-12","Madagascar","Sainte Luce, SE Madagascar",-24.779,47.196,10,
  "fisher","","unknown","","fibreglass honeycomb composite",
  [SIR,MOTS,DR4,"https://www.malaysiakini.com/news/355713",
   "https://www.malaymail.com/news/malaysia/2016/09/22/no-evidence-mh370-debris-exposed-to-fire-australia-says/1211273"],
  "'Reportedly washed ashore in February 2016' (ATSB/SIR; day set to 15). Found by local fisherman/residents, carried by Gibson to ATSB Canberra 2016-09-12. ATSB: small localised heat marks, no gross fire damage."),
R("D25","MY Item 25","Unidentified grey CFRP piece","Unidentified","unknown",
  "2016-07-15","month","","Madagascar","Riake beach, Nosy Boraha",-16.873,49.941,5,
  "unknown","","unknown","","CFRP honeycomb",
  [SIR,MOTS,MOTE],"Date 'July 2016' (day set to 15). SIR table leaves location blank in one place; MOT summary: Riake.",verification="official_only"),
R("D26","MY Item 26","Inboard section of right aileron (fastener head numbers matched)","Aileron (right)","highly_likely",
  "2016-12-23","day","","South Africa","Nautilus Bay, Mossel Bay, Western Cape",-34.214,21.973,3,
  "tourist","","unknown","","CFRP honeycomb",
  [SIR,MOTS,MOTE,"https://www.sowetan.co.za/news/2016-12-29-could-albie-morkel-have-found-a-clue-about-missing-flight-mh370-in-mossel-bay/"],
  "Press (29-30 Dec 2016) reported a holidaymaker's find of a wing-like honeycomb piece on 22 Dec 2016 in Mossel Bay; link to Item 26 is our inference (same town, 1-day difference), so finder not named here. Geocode = OSM hamlet 'Nautilus Bay'."),
R("D27","MY Item 27","Right wing No.7 flap support fairing, fixed forward portion, P/N 113W9211-402 S/N 406","No. 7 flap support fairing (right)","highly_likely",
  "2017-01-27","day","2017-01-30","South Africa","Mpame beach, near Hole-in-the-Wall / Coffee Bay, Wild Coast, Eastern Cape",-32.098,29.064,1,
  "tourist","","y",1.0,"CFRP honeycomb with metal frame",
  [SIR,MOTS,MOTE,"https://www.freemalaysiatoday.com/category/nation/2017/01/30/possible-mh370-part-found-on-south-african-beach",
   "https://www.pressreader.com/south-africa/daily-dispatch/20170201/281487866076466"],
  "Spotted Friday 27 Jan by visitors (Daily Dispatch, single source for finder and for mussels/crabs/barnacles). Same fairing as D02."),
R("D28","MY Item 28","Unidentified part","Unidentified","unknown",
  "2017-05-15","approx","2018-11-30","Madagascar","Antongil Bay, NE Madagascar",-15.745,49.815,50,
  "local resident","","unknown","","",
  [MOTS,"https://www.airlineratings.com/articles/new-images-mh370-debris-revealed-wreck-hunter"],
  "Found 'between late 2016 and late 2017' (MOT Dec-2018 summary); date set to mid-range, precision approx (+-6 months). Not in SIR. Report date assumes it was one of the 5 pieces handed to the Malaysian minister 2018-11-30 (press said 3 locations; MOT lists 4 for items 28-32: conflict). Gibson-side reporting says Antongil pieces were handed to Madagascar authorities Aug 2017 and reached Malaysia only in 2019 (conflict with MOT listing in Dec 2018).",
  verification="official_only"),
R("D29","MY Item 29","Unidentified part","Unidentified","unknown",
  "2017-05-15","approx","2018-11-30","Madagascar","Antongil Bay, NE Madagascar",-15.745,49.815,50,
  "local resident","","unknown","","",[MOTS],"As D28.",verification="official_only"),
R("D30","MY Item 30","Unidentified part","Unidentified","unknown",
  "2018-08-15","month","2018-11-30","Madagascar","Riake beach, Nosy Boraha",-16.873,49.941,5,
  "local resident","","unknown","","",
  [MOTS,"https://www.thestar.com.my/news/nation/2018/12/01/suspected-mh370-debris-given-to-loke-family-members-of-illfated-flight-victims-hand-over-five-pieces/"],
  "'August 2018' (MOT); matches press 'one segment found as recently as August'.",verification="official_only"),
R("D31","MY Item 31","Cabin floor panel piece with placard fragment","Cabin floor panel","likely",
  "2017-05-15","approx","2018-11-30","Madagascar","Sandravinany, Vangaindrano, SE Madagascar",-24.044,47.440,10,
  "local resident","","unknown",0.6,"composite floor panel",
  [MOTS,"https://www.airlineratings.com/articles/malaysia-confirms-new-debris-likely-mh370",
   "https://www.foxnews.com/world/debris-off-madagascar-most-likely-from-malaysia-airlines-flight-370-report-says.print"],
  "MOT: found between late 2016 and late 2017, 'likely'; press (Jan 2019): found 2017 at Sandravinany, 'most likely MH370'. Size 0.6 m = largest of the 5 handed over (approx).",verification="multi_source"),
R("D32","MY Item 32","Unidentified part","Unidentified","unknown",
  "2017-05-15","approx","2018-11-30","Madagascar","Sainte-Luce, SE Madagascar",-24.779,47.196,10,
  "local resident","","unknown","","",[MOTS],"As D28 (late 2016 - late 2017).",verification="official_only"),
# ---- items outside the official MY list ---------------------------------------------------
R("X01","","Possible landing-gear (left main gear trunnion) door piece, barnacled","Main landing gear door (claimed)","unknown",
  "2017-03-15","month","2022-12-11","Madagascar","Antsiraka peninsula south beach",-16.830,49.770,10,
  "fisher","","y","","composite",
  ["https://www.airlineratings.com/articles/mh370s-final-moments-new-piece-debris"],
  "Kept by a fisherman after cyclone Fernando (Mar 2017); independent (non-official) analysis called it 'almost certain'; no official classification found. Could overlap the MY items. Single source.",
  verification="single_source"),
R("X02","","Small white board and other small pieces found during families' (Voice370) beach search","Unidentified","unknown",
  "2016-12-07","approx","2016-12-09","Madagascar","Rocky cove, north end of Riake beach, Nosy Boraha",-16.870,49.941,5,
  "organised search","","unknown","","",
  ["https://spacemart.com/on-madagascar-beaches-families-search-for-mh370-clues-999/",
   "https://thenewdaily.com.au/news/world/2016/12/09/mh370-relatives-debris-madagascar/"],
  "Families' search trip ~3-11 Dec 2016; nothing identifiable; may overlap MY Item 23/25. Also on 5 Dec 2016 Madagascar's transport ministry handed the families 6 earlier-found pieces (not itemised)."),
R("X03","","Remains of a suitcase found near the flaperon site","Suitcase (non-aircraft)","unknown",
  "2015-07-30","day","2015-07-30","Reunion (France)","Saint-Andre coast",-20.940,55.665,5,
  "local resident","","unknown","","fabric/plastic",
  ["https://www.smh.com.au/world/mh370-suitcase-reportedly-found-on-reunion-island-close-to-where-plane-debris-recovered-20150730-gio73i.html",
   "https://www.foxbusiness.com/markets/suitcase-found-near-possible-mh370-debris-reports"],
  "Sent for testing; no published outcome; officials later doubted a link."),
R("X04","","Metal object first called an aircraft 'door'; identified as a domestic ladder","Domestic ladder (non-aircraft)","not_from_mh370",
  "2015-08-02","day","2015-08-02","Reunion (France)","Saint-Andre (AP) / Saint-Denis (AFP caption) beach",-20.940,55.665,15,
  "local resident","","unknown","","aluminium",
  ["https://abc7news.com/post/malaysian-official-says-object-found-not-a-plane-part/898794/",
   "https://www.newser.com/story/210710/malaysia-mh370-wreckage-was-really-domestic-ladder.html"],
  "Place conflict Saint-Andre vs Saint-Denis."),
R("X05","","Other items handed in on Reunion during the Aug 2015 search (Chinese water bottle, Indonesian cleaner can, plastic 'window', seat fragment, foil)","Various (non-aircraft)","not_from_mh370",
  "2015-08-01","approx","2015-07-31","Reunion (France)","Various east-coast beaches",-21.000,55.700,30,
  "local resident","","unknown","","various",
  ["https://www.scmp.com/news/asia/southeast-asia/article/1845475/chinese-water-bottle-indonesian-canister-wash-reunion",
   "https://www.ibtimes.com/mh370-debris-possible-plane-window-found-police-investigate-plastic-piece-beach-2038003"],
  "Grouped row (31 Jul - mid Aug 2015). None linked to MH370; documents the post-flaperon reporting surge."),
R("X06","","Aluminium fragments reported in the Maldives (resort staff discarded a ~1 m piece)","Unidentified metal","not_from_mh370",
  "2015-05-15","month","2015-08-10","Maldives","Vabbinfaru, Kaafu atoll",4.310,73.424,2,
  "local resident","","unknown",1.0,"aluminium",
  ["https://maldivesindependent.com/society/doubts-raised-over-mh370-debris-found-in-maldives-116331",
   "https://maldivesindependent.com/society/most-of-debris-from-maldives-not-from-mh370-says-malaysia-116416"],
  "Malaysia (Aug 2015): most Maldives debris not from MH370; unclear if every piece was examined."),
R("X07","","Panels with styrofoam core (likely building material from a barge lost Feb 2015)","Building panels (non-aircraft)","not_from_mh370",
  "2015-08-08","approx","2015-08-10","Maldives","Fehendhoo and Fulhadhoo (Baa atoll); also Uligan (Haa Alif)",4.883,72.950,10,
  "local resident","","unknown",2.4,"foam-core panels",
  ["https://maldivesindependent.com/society/most-of-debris-from-maldives-not-from-mh370-says-malaysia-116416",
   "https://www.foxnews.com/world/malaysia-says-most-of-the-debris-found-in-maldives-not-from-plane-unclear-if-all-examined"],
  "Grouped row; Uligan (7.084,72.927) is a second site."),
R("X08","","Large curved metal panel; maker suggested an H-IIA/B rocket part","Rocket fairing piece (non-aircraft)","not_from_mh370",
  "2016-01-23","day","2016-01-24","Thailand","Pak Phanang coast, Nakhon Si Thammarat (Gulf of Thailand)",8.350,100.200,20,
  "local resident","","unknown","","metal",
  ["https://www.scmp.com/news/asia/southeast-asia/article/1905412/malaysia-confirms-debris-found-thailand-not-missing-air",
   "https://www.csmonitor.com/World/Asia-Pacific/2016/0125/Metal-debris-on-Thai-beach-not-likely-to-be-MH370-says-Japan-rocketmaker"],
  "Ruled out 26 Jan 2016. District geocode approximate (not from a source)."),
R("X09","","~2 m object on beach","Unidentified (non-B777)","not_from_mh370",
  "2016-01-27","day","2016-01-28","Malaysia","Beting Lintang beach, Besut/Setiu, Terengganu",5.725,102.667,5,
  "local resident","","unknown",2.0,"",
  ["https://www.malaymail.com/news/malaysia/2016/01/29/putrajaya-debris-in-besut-not-from-mh370/1050685",
   "https://www.thestar.com.my/news/nation/2016/01/29/besut-aircraft-debris-not-from-mh370"],
  "Date 27 vs 28 Jan in sources."),
R("X10","","Square grey honeycomb piece with blue border","Unidentified (non-aircraft per ATSB)","not_from_mh370",
  "2016-03-03","approx","2016-03-06","Reunion (France)","Saint-Andre beach",-20.940,55.665,5,
  "local resident","Johnny Begue","unknown","","honeycomb composite",
  ["https://www.thejakartapost.com/news/2016/03/07/man-who-found-mh370-flight-part-finds-new-item-reunion",
   "https://www.ibtimes.com/flight-mh370-update-new-reunion-island-debris-unlikely-be-aircraft-atsb-says-2337305"],
  "Found by the flaperon finder ('Thursday' -> 3 Mar, inferred); ATSB 16 Mar 2016: unlikely from an aircraft."),
R("X11","","Composite panel with 'No Step' stencil in a non-MAS font, little marine growth","Aircraft panel (not MH370)","not_from_mh370",
  "2016-06-05","approx","2016-06-09","Australia","Remote beach, Kangaroo Island, South Australia",-35.818,137.157,40,
  "local resident","","n","","composite",
  [OPS,"https://www.nbcnews.com/storyline/missing-jet/missing-mh370-debris-found-kangaroo-island-not-jet-n596751"],
  "ATSB notified 'early June 2016'; ruled out 22 Jun 2016 (paint colour, font). Beach not named."),
R("X12","","Carbon composite skin over aluminium honeycomb with two square panels","Aircraft panel (not MH370)","not_from_mh370",
  "2016-11-03","approx","2016-11-05","Australia","Queenscliff, Bellarine Peninsula, Victoria",-38.267,144.661,3,
  "local resident","","unknown","","CFRP/aluminium honeycomb",
  [OPS],"OPS: ATSB notified 'early November 2016'; Malaysia Airlines and Boeing assessed photos: not MH370. Single source.",
  verification="single_source"),
R("X13","","Sheet metal with rivets","Unidentified metal","not_from_mh370",
  "2014-04-23","day","2014-04-23","Australia","Beach near Augusta, Western Australia",-34.316,115.161,10,
  "local resident","","unknown","","metal",
  ["https://www.thestar.com.my/news/nation/2014/04/24/debris-found-on-australian-beach-not-from-mh370",
   "https://flightglobal.com/australian-beach-debris-unrelated-to-mh370-atsb/113019.article"],
  "Pre-flaperon era; ruled out from photos 24 Apr 2014."),
R("X14","","Claimed aircraft wing caught in a trawl net and released (not recovered)","Wing (claimed)","unknown",
  "2014-09-15","approx","2023-12-01","Australia","At sea ~55 km W of Robe, South Australia (not a beach find)",-37.200,139.400,50,
  "fisher","","unknown","","",
  ["https://www.foxnews.com/world/retired-fisherman-claims-he-found-part-malaysia-airlines-mh370-south-australian-waters-report",
   "https://www.airlineratings.com/articles/aussie-fisherman-did-not-find-mh370-wing"],
  "Claim made Dec 2023 about Sep/Oct 2014; never recovered; widely judged implausible on drift grounds. Coordinate is our estimate. Exclude from beach-find analyses."),
R("X15","","Reported aircraft wreck with Malaysian flag (claim)","Claim (nothing found)","not_from_mh370",
  "2015-10-10","approx","2015-10-11","Philippines","Sugbay Island, South Ubian, Tawi-Tawi",5.187,120.496,10,
  "other","","unknown","","",
  ["https://www.thestar.com.my/news/nation/2015/10/11/philippines-malaysian-flag",
   "https://coconuts.co/manila/news/armed-forces-philippines-no-malaysian-plane-wreck-found-tawi-tawi/"],
  "Navy/police found nothing; not a physical find. Exclude from beach-find analyses."),
]

def write(name, cols, data):
    p = os.path.join(OUT, name)
    with open(p, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); [w.writerow(r) for r in data]
    print("wrote", p, len(data))

# ---- checks (every bug becomes a test) ----
ok_cls = {"confirmed","almost_certain","highly_likely","likely","not_from_mh370","unknown"}
ok_ft = {"tourist","local resident","Gibson","organised search","fisher","other","unknown"}
import datetime as dt
ids=set()
for r in rows:
    assert r["item_id"] not in ids, r["item_id"]; ids.add(r["item_id"])
    assert r["classification"] in ok_cls, r
    assert r["finder_type"] in ok_ft, r
    assert r["find_date_precision"] in {"day","month","approx"}, r
    dt.date.fromisoformat(r["find_date"])
    if r["report_date"]: dt.date.fromisoformat(r["report_date"])
    if r["earliest_known_onshore_date"]: assert r["earliest_known_onshore_date"] <= r["find_date"]
    assert -60 < float(r["lat"]) < 25 and 20 < float(r["lon"]) < 150, r["item_id"]
    assert r["source_urls"], r["item_id"]
    if r["finder_name_public"]: assert r["finder_name_public"] in {"Johnny Begue","Blaine Gibson","Neels Kruger","Jean Viljoen"}
# SIR Figure 1.12B counts must be reproduced for items 1-27
from collections import Counter
sir = Counter(r["classification"] for r in rows if r["item_id"] in {f"D{i:02d}" for i in range(1,28)})
assert sir == Counter({"confirmed":3,"almost_certain":7,"highly_likely":8,"likely":2,"unknown":7}), sir
write("debris_finds.csv", COLS, rows)

# ---- Gibson trips and other organised searches ----
GC = ["date_start","date_end","country","area","searcher","items_found","date_precision","source"]
trips = [
 ["2014-03-24","2014-04-28","Australia/Southern Indian Ocean","Aerial and surface search of the southern Indian Ocean (AMSA-led)","organised search (AMSA)","no MH370 debris",
  "day","https://www.atsb.gov.au/sites/default/files/media/5773565/operational-search-for-mh370_final_3oct2017.pdf"],
 ["2014-03-08","2015-04-08","Australia (WA)","387 volunteer beach clean-ups, SA/WA border to Kalbarri (Tangaroa Blue; asked to watch for MH370 debris)","organised search (Tangaroa Blue)","none confirmed (many assessed)",
  "day","https://www.atsb.gov.au/sites/default/files/media/5773565/operational-search-for-mh370_final_3oct2017.pdf"],
 ["2015-05-01","2015-12-31","Maldives;Myanmar;Cambodia;Mauritius;Reunion;Australia","Blaine Gibson early private search trips (dates imprecise)","Gibson","none",
  "approx","https://www.seattlemet.com/news-and-city-life/some-call-blaine-alan-gibson-s-search-for-malaysia-airlines-flight-370-an-obsession/"],
 ["2015-08-03","2015-08-31","Mauritius","Coast Guard / Maritime Air Squadron / ports search incl. St Brandon and Rodrigues","organised search (Mauritius govt)","none",
  "approx","https://www.business-standard.com/article/pti-stories/mauritius-scours-remote-islands-in-mh370-debris-hunt-115080701648_1.html"],
 ["2015-08-07","2015-08-17","Reunion (France)","French aerial (army plane, 2 helicopters) and boat search of 120x40 km off east coast; foot patrols planned","organised search (France)","no MH370 items (items handed in on land)",
  "day","https://www.theguardian.com/world/2015/aug/17/flight-mh370-france-search-reunion-missing;http://www.france24.com/en/20150807-france-steps-reunion-island-search-flight-mh370-wreckage"],
 ["2015-09-01","2015-09-30","Australia (SA/WA/VIC)","Bitumen-stranding beach survey (Univ. Adelaide/CSIRO) also looking for MH370 debris; 32 beaches (see au_beach_surveys.csv)","organised search (Univ. Adelaide/CSIRO)","none",
  "month","https://www.atsb.gov.au/sites/default/files/media/5773565/operational-search-for-mh370_final_3oct2017.pdf"],
 ["2016-02-20","2016-03-05","Mozambique","Vilankulo / Bazaruto area (Paluma sandbank); handed find to Mozambique civil aviation in Maputo","Gibson","D03 (2016-02-27)",
  "approx","https://csmonitor.com/World/2016/0305/US-man-says-would-be-lucky-if-part-he-found-is-from-MH370;https://www.atsb.gov.au/sites/default/files/media/5773385/debris-examination-update-1_amended.pdf"],
 ["2016-06-05","2016-06-30","Madagascar","Nosy Boraha (Riake beach) 6-16 Jun; Antsiraka peninsula later in June","Gibson","D11 D12 D15 (6 Jun); D13 D14 (12 Jun); personal effects 7-16 Jun; D16-D18 (Antsiraka, 12 Jun) finder unconfirmed",
  "approx","https://www.cbsnews.com/news/malaysia-airlines-flight-370-personal-items-madagascar-beach-blaine-gibson/;https://time.com/4363837/mh370-debris-madagascar-missing-flight;https://www.thestar.com.my/news/nation/2016/07/19/man-hands-over-possible-mh370-debris-personal-items-to-dca"],
 ["2016-08-20","2016-08-31","South Africa","KwaZulu-Natal beaches, Durban area to Port Shepstone, with two earlier finders","Gibson + two earlier finders","no new finds reported",
  "approx","https://www.pressreader.com/south-africa/the-independent-on-saturday/20160820/281513635563571;https://ibtimes.com/flight-mh370-update-debris-hunters-team-south-africa-search-evidence-2405376"],
 ["2016-08-25","2016-09-12","Madagascar;Australia","Collected Sainte Luce pieces from local finders; hand-delivered to ATSB Canberra 2016-09-12","Gibson","D24 (found Feb 2016 by locals)",
  "approx","https://www.malaysiakini.com/news/355713;https://www.atsb.gov.au/sites/default/files/media/5771521/debris-examination-report-4.pdf"],
 ["2016-10-01","2016-10-31","Australia (SA/WA/VIC)","Second bitumen beach survey (Univ. Adelaide/CSIRO), same beaches","organised search (Univ. Adelaide/CSIRO)","none",
  "month","https://www.atsb.gov.au/sites/default/files/media/5773565/operational-search-for-mh370_final_3oct2017.pdf"],
 ["2016-01-01","2016-12-31","Australia (WA)","2016 WA Beach Clean-up: ~1,800 volunteers, 138 beaches; Celestial Vision active search of 15 sites Myalup-Drummond Cove","organised search (Tangaroa Blue / Celestial Vision)","none confirmed",
  "approx","https://www.atsb.gov.au/sites/default/files/media/5773565/operational-search-for-mh370_final_3oct2017.pdf"],
 ["2016-12-03","2016-12-11","Madagascar;Mauritius","Voice370 next-of-kin trip with Gibson: Antananarivo handover of 6 pieces (5 Dec), Nosy Boraha beach search, leaflets/reward, awareness stop in Mauritius","organised search (Voice370 families)","X02 small pieces (none identifiable)",
  "approx","https://www.voanews.com/a/families-crash-malaysian-airlines-urge-resident-african-coast-search-debris/3624544.html;https://spacemart.com/on-madagascar-beaches-families-search-for-mh370-clues-999/;https://www.bbc.com/news/world-asia-38047793"],
 ["2017-01-01","2017-12-31","Madagascar","Gibson's paid local collector network (NE and SE coasts); 2 pieces handed to Madagascar authorities Aug 2017; trips curtailed after threats (Aug-Sep 2017)","Gibson network","D28 D29 D31 D32 (late 2016-late 2017), X01",
  "approx","https://www.malaymail.com/news/malaysia/2017/09/04/gibson-let-authorities-decide-if-consuls-killing-and-mh370-are-linked/1457135;https://www.airlineratings.com/articles/new-images-mh370-debris-revealed-wreck-hunter"],
 ["2018-01-01","2018-11-30","Madagascar","Voice370-funded awareness and collection; 5 pieces handed to Malaysian transport minister 2018-11-30","Voice370 / Gibson network","D28-D32",
  "approx","https://www.malaymail.com/news/malaysia/2018/11/30/mh370-kin-give-five-debris-pieces-to-putrajaya-want-search-resumed/1698752"],
]
write("gibson_trips.csv", GC, [dict(zip(GC,t)) for t in trips])

# ---- media events ----
MC = ["date","event","scope","source"]
ev = [
 ["2014-03-08","MH370 disappears","global","https://en.wikipedia.org/wiki/Malaysia_Airlines_Flight_370"],
 ["2014-03-24","Malaysian PM announces flight ended in southern Indian Ocean","global","https://en.wikipedia.org/wiki/Malaysia_Airlines_Flight_370"],
 ["2014-04-28","Aerial/surface search ends; underwater phase","global",OPS],
 ["2015-01-29","Malaysia declares MH370 an accident","global","https://www.bbc.co.uk/news/world-asia-31039460"],
 ["2015-03-08","1st anniversary; interim statement","global","https://www.theguardian.com/world/2015/mar/08/mh370-report-underwater-locator-beacon-battery-had-been-dead-for-a-year"],
 ["2015-07-29","Flaperon found on Reunion (Saint-Andre)","global, very large spike","https://www.theguardian.com/world/2015/jul/30/mh370-aircraft-debris-found-on-reunion-island-is-from-boeing-777-malaysian-official"],
 ["2015-08-02","Reunion 'door' (ladder) and other items reported; suitcase 30 Jul","global","https://www.newser.com/story/210710/malaysia-mh370-wreckage-was-really-domestic-ladder.html"],
 ["2015-08-05","Malaysian PM: flaperon 'conclusively confirmed' as MH370","global, very large spike","http://www.cbc.ca/news/world/mh370-debris-found-on-r%C3%A9union-island-belongs-to-missing-airliner-1.3180272"],
 ["2015-08-07","French air/sea/foot search off Reunion begins (ends 17 Aug)","regional (Mascarenes)","http://www.france24.com/en/20150807-france-steps-reunion-island-search-flight-mh370-wreckage"],
 ["2015-08-10","Maldives debris reports (ruled out 15 Aug)","regional","https://maldivesindependent.com/society/most-of-debris-from-maldives-not-from-mh370-says-malaysia-116416"],
 ["2015-09-03","French prosecutors confirm flaperon from MH370 with certainty","global","https://www.bbc.com/news/world-asia-34145127"],
 ["2016-01-23","Thai beach metal panel (ruled out 26 Jan)","regional","https://www.scmp.com/news/asia/southeast-asia/article/1905412/malaysia-confirms-debris-found-thailand-not-missing-air"],
 ["2016-03-02","Gibson's 'NO STEP' Mozambique find reported","global, large spike","https://www.bbc.co.uk/news/world-asia-35709867"],
 ["2016-03-06","2nd Reunion find by flaperon finder reported (ruled out 16 Mar)","regional","https://www.thejakartapost.com/news/2016/03/07/man-who-found-mh370-flight-part-finds-new-item-reunion"],
 ["2016-03-08","2nd anniversary","global","https://www.bbc.com/news/world-asia-35747869"],
 ["2016-03-11","Dec-2015 Mozambique find reported","global (esp. South Africa)","https://www.nbcnews.com/storyline/missing-jet/mh370-south-african-teen-finds-possible-debris-mozambique-beach-n536631"],
 ["2016-03-23","Rolls-Royce cowling found at Mossel Bay reported","global (esp. South Africa)","https://www.theguardian.com/world/2016/mar/23/possible-piece-of-mh370-engine-found-on-south-african-beach"],
 ["2016-03-24","Australia: Mozambique pieces 'almost certainly' MH370","global","https://www.bbc.com/news/world-asia-35888405"],
 ["2016-04-03","Rodrigues interior panel reported","global (esp. Mauritius)","https://www.bbc.co.uk/news/world-asia-35953295"],
 ["2016-04-19","ATSB debris update 1 (Mozambique items almost certain)","global",DU1],
 ["2016-05-12","ATSB update 2: cowling and R1 closet almost certain","global","http://www.channelnewsasia.com/news/asiapacific/debris-found-in-south/2777822.html"],
 ["2016-05-26","Australian minister: new Mauritius/Mozambique pieces","regional",SIR],
 ["2016-06-09","Gibson Madagascar finds reported","global","https://time.com/4363837/mh370-debris-madagascar-missing-flight"],
 ["2016-06-20","Personal items from Madagascar beaches reported (CNN)","global","https://edition.cnn.com/2016/06/20/africa/mh370-debris-madagascar"],
 ["2016-06-24","Pemba (Tanzania) flap find announced","global (esp. East Africa)","https://www.washingtonpost.com/world/africa/potential-mh370-debris-found-on-island-off-african-coast/2016/06/24/21f62326-3a13-11e6-af02-1df55f0c77ff_story.html"],
 ["2016-07-20","Photos of Pemba flap released","global","https://abcnews.com/International/photos-show-wing-flap-believed-missing-mh370/story?id=40725539"],
 ["2016-07-22","Tripartite: search to be suspended if not found in current area","global","https://www.npr.org/sections/thetwo-way/2016/07/22/487092574/mh370-search-to-be-suspended-if-plane-isnt-found-in-current-search-area"],
 ["2016-07-28","Pilot simulator route report","global","https://www.theguardian.com/world/2016/jul/28/mh370-pilot-flight-simulator-plot-course-southern-indian-ocean"],
 ["2016-08-27","Linga Linga (Mozambique) find reported","global","https://www.abc.net.au/news/2016-08-27/mh370-tour-operator-claims-to-have-found-debris/7790688"],
 ["2016-09-12","Gibson delivers 'burnt' Madagascar pieces to ATSB (ATSB: no fire 22 Sep)","global","https://www.malaysiakini.com/news/355713"],
 ["2016-09-15","Pemba flap confirmed from MH370 (ATSB update 3)","global",DU3],
 ["2016-10-06","ATSB update 5: Mauritius flap piece confirmed","global",DU5],
 ["2016-11-02","ATSB report: aircraft in high-rate descent, flap not extended","global","https://edition.cnn.com/2016/11/02/asia/mh370-crash-landing-report/index.html"],
 ["2016-11-21","Families announce Madagascar debris search","global","https://www.bbc.com/news/world-asia-38047793"],
 ["2016-12-03","Families' Madagascar search trip (to ~11 Dec)","regional (Madagascar)","https://spacemart.com/on-madagascar-beaches-families-search-for-mh370-clues-999/"],
 ["2016-12-20","ATSB First Principles Review released (new area north of search)","global","https://www.atsb.gov.au/media/5772107/ae2014054_final-first-principles-report.pdf"],
 ["2016-12-29","Mossel Bay holidaymaker find reported","South Africa","https://www.sowetan.co.za/news/2016-12-29-could-albie-morkel-have-found-a-clue-about-missing-flight-mh370-in-mossel-bay/"],
 ["2017-01-17","Underwater search suspended","global, large spike","https://www.bbc.com/news/world-asia-38647365"],
 ["2017-01-30","Mpame (Eastern Cape) find reported","regional","https://www.freemalaysiatoday.com/category/nation/2017/01/30/possible-mh370-part-found-on-south-african-beach"],
 ["2017-03-08","3rd anniversary","global","https://www.theatlantic.com/science/archive/2017/03/mh370-search-ocean/518946/"],
 ["2017-04-21","CSIRO drift report part II (flaperon replica drift)","global","https://blogs.csiro.au/ecos/mh370/"],
 ["2017-08-16","CSIRO drift part III + satellite-imagery report: most likely 35.6S 92.8E","global","http://www.aljazeera.com/news/2017/08/australia-csiro-believes-locate-missing-mh370-170816102755016.html"],
 ["2017-10-03","ATSB final report 'The Operational Search for MH370'","global",OPS],
 ["2017-10-17","Malaysia receives proposals to resume search","global","https://www.theguardian.com/world/2017/oct/17/mh370-companies-approach-malaysia-restarting-new-search-for-plane"],
 ["2018-01-10","Malaysia agrees no-find-no-fee search with Ocean Infinity","global","https://www.telegraph.co.uk/news/2018/01/07/us-company-resumes-search-missing-flight-mh370/"],
 ["2018-01-22","Ocean Infinity search starts (ends ~29 May 2018)","global","https://www.economist.com/news/science-and-technology/21733399-swarm-submarine-drones-will-scour-depths-plane-fantastical-ship"],
 ["2018-05-29","Ocean Infinity search ends","global","https://www.bbc.com/news/world-australia-44216778"],
 ["2018-07-30","Malaysian Safety Investigation Report released","global",SIR],
 ["2018-11-30","Families hand 5 Madagascar pieces to Malaysian minister","global","https://www.thestar.com.my/news/nation/2018/12/01/suspected-mh370-debris-given-to-loke-family-members-of-illfated-flight-victims-hand-over-five-pieces/"],
]
write("media_events.csv", MC, [dict(zip(MC,e)) for e in ev])

# ---- Australian beaches surveyed with no MH370 debris (OPS Table 27) ----
AC = ["area","beach","lat","lon","surveys","source"]
t27 = """Limestone Coast|28 Mile Crossing|-36.437|139.772
Eyre Peninsula|Avoid Bay|-34.669|135.345
Kangaroo Island|Bales Beach|-35.992|137.346
Limestone Coast|Beachport Conservation Park|-37.446|139.963
Eyre Peninsula|Cactus Beach|-32.077|132.979
Eyre Peninsula|Cape Bauer|-32.714|134.094
Great Australian Bight|Delisser Sandhills|-31.716|128.896
Great Australian Bight|Dogfence Beach|-31.769|131.842
Eyre Peninsula|Elliston|-33.646|134.888
Limestone Coast|Evans Cave (Eves Cove)|-37.182|139.744
Great Australian Bight|Eyre Bird Observatory|-32.254|126.301
Great Australian Bight|Eyre Well|-31.464|131.144
Eyre Peninsula|Fowlers Bay West|-32.005|132.440
Eyre Peninsula|Gascoigne Bay West|-32.529|133.893
Limestone Coast|Geltwood Beach|-37.659|140.223
Eyre Peninsula|Hanson Bay|-36.017|136.853
Eyre Peninsula|Mount Drummond Beach|-34.258|135.343
Limestone Coast|Nene Valley|-37.986|140.514
Limestone Coast|Number 1 and 2 Rocks (Channel Rocks)|-37.796|140.321
Kangaroo Island|Pennington Bay|-35.852|137.745
Eyre Peninsula|Point Peter|-32.177|133.440
Kangaroo Island|Sandy River|-35.951|136.634
Eyre Peninsula|Scott Bay|-32.004|132.389
Eyre Peninsula|Sheringah Beach|-33.873|135.174
Eyre Peninsula|Sleaford Bay|-34.882|135.846
Eyre Peninsula|St Mary Bay|-32.530|133.856
Eyre Peninsula|St Mary Bay South|-32.536|133.857
Limestone Coast|The Granites|-36.658|139.854
Eyre Peninsula|Tractor Beach|-32.869|134.113
Eyre Peninsula|Tyringa Beach|-33.147|134.418
Limestone Coast|Waitpinga Beach|-35.635|138.499
Kangaroo Island|West Bay|-35.888|136.553"""
au = [dict(zip(AC, l.split("|")+["2015-09;2016-10", OPS+" (Table 27, p.109-110)"])) for l in t27.splitlines()]
assert len(au)==32
write("au_beach_surveys.csv", AC, au)
