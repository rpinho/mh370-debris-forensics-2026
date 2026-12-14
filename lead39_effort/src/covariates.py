"""Parse shared/gibson_trips.csv and shared/media_events.csv into the frozen effort inputs."""
import os
import pandas as pd
from common import *

NAME_MAP = [("reunion", "REU"), ("rodrigues", "ROD"), ("mauritius", "MUS"), ("mascarenes", "REU|MUS|ROD"),
            ("madagascar", "MDG"), ("comoros", "COM"), ("mayotte", "COM"), ("mozambique", "MOZ"),
            ("south africa", "ZAF"), ("tanzania", "TZA"), ("east africa", "TZA"), ("kenya", "TZA")]


def coasts_in(text):
    t = str(text).lower(); out = []
    for k, v in NAME_MAP:
        if k in t:
            out += v.split("|")
    return sorted(set(out))


def trips(rule="frozen"):
    """frozen: every row of gibson_trips.csv whose country names a frozen coast (Rodrigues also if named in area).
    gibson_short (post-hoc): only rows whose searcher mentions Gibson and that last <= 60 days."""
    d = pd.read_csv(os.path.join(SHARED, "gibson_trips.csv"))
    out = []
    for _, r in d.iterrows():
        cs = coasts_in(r["country"])
        if "MUS" in cs and "rodrigues" in str(r["area"]).lower():
            cs = sorted(set(cs + ["ROD"]))
        s = pd.Timestamp(r["date_start"]); e = pd.Timestamp(r["date_end"]) if pd.notna(r["date_end"]) else None
        if rule == "gibson_short":
            if "gibson" not in str(r["searcher"]).lower() or (e is not None and (e - s).days > 60):
                continue
        for c in cs:
            out.append((c, str(s.date()), None if e is None else str(e.date())))
    return out


def media():
    d = pd.read_csv(os.path.join(SHARED, "media_events.csv"))
    out = []
    for _, r in d.iterrows():
        cs = coasts_in(r["scope"])
        if not cs:
            out.append((str(pd.Timestamp(r["date"]).date()), None))
        else:
            for c in cs:
                out.append((str(pd.Timestamp(r["date"]).date()), c))
    return out


if __name__ == "__main__":
    for t in trips(): print("trip", t)
    for m in media(): print("media", m)


# ---------------------------------------------------------------------------------------------------------------
# Amendment A5 (post-outcome, 2026-12-14, referee R1 finding 1): classify every covariate row as find-derived or
# independent. Rule (written before computing any ablation number):
#   FIND-DERIVED = the row's date is set by a debris find: the find itself, its report, examination, confirmation or
#   ruling-out, a hand-over of found items, or a search/trip launched in response to finds or bracketing them.
#   This includes finds later ruled not MH370 (Maldives, Thailand, 2nd Reunion), because the date is still set by a find.
#   INDEPENDENT = the row's date is set by something other than a find (disappearance, search phases and their
#   suspension/resumption, anniversaries, official reports on the flight path or search, drift-study releases).
# "borderline" marks rows where the rule is arguable; ablation.py reports a variant that also drops them.
# Labels are by row index of the shared CSVs (files are read-only and checked by sha256 in ablation.py).
MEDIA_FD = {5: "D01 find", 6: "Reunion items reported (finds, not MH370)", 7: "D01 confirmation",
            8: "French search launched by the D01 find", 9: "Maldives finds reported (ruled out)", 10: "D01 confirmation",
            11: "Thai find reported (ruled out)", 12: "D03 report", 13: "2nd Reunion find reported (ruled out)",
            15: "D02 report", 16: "D04 report", 17: "D02/D03 assessment", 18: "D05 report", 19: "ATSB examination of finds",
            20: "ATSB examination of finds", 21: "new finds announced", 22: "Madagascar finds report", 23: "Madagascar finds report",
            24: "Pemba flap find", 25: "Pemba flap photos", 28: "Linga Linga find", 29: "hand-over of found items",
            30: "Pemba flap confirmation", 31: "Mauritius flap confirmation", 33: "families' search announced in response to finds",
            34: "families' search trip in response to finds", 36: "Mossel Bay find", 38: "Mpame find",
            48: "hand-over of found items"}
MEDIA_BORDERLINE = {32: "ATSB report dated by its own schedule but its content rests on the examined flap",
                    35: "First Principles review dated by its own schedule; uses debris drift",
                    40: "CSIRO drift study of the flaperon (date set by the study)",
                    41: "CSIRO drift study (date set by the study)"}
TRIPS_FD = {3: "Mauritius govt search launched by the D01 find", 4: "French search launched by the D01 find",
            6: "Gibson Mozambique trip bracketing D03", 7: "Gibson Madagascar trip bracketing D11-D18",
            8: "search at the finders' beaches after D02/D04", 9: "collection and hand-over of D24",
            12: "families' trip in response to finds", 13: "collector network dated by D28-D32",
            14: "collection network dated by D28-D32 hand-over"}
TRIPS_BORDERLINE = {2: "Gibson early trips: start before any find, dates imprecise; the Reunion/Mauritius legs may follow D01"}


def classification():
    """Return one DataFrame with a row per covariate row: table, row, date(s), text, frozen coasts, find_derived, borderline, reason."""
    rows = []
    m = pd.read_csv(os.path.join(SHARED, "media_events.csv"))
    for i, r in m.iterrows():
        fd = i in MEDIA_FD
        rows.append(dict(table="media_events.csv", row=i, date_start=r["date"], date_end="", text=r["event"],
                         frozen_coasts="|".join(coasts_in(r["scope"])) or "global", find_derived=fd,
                         borderline=i in MEDIA_BORDERLINE,
                         reason=MEDIA_FD.get(i) or MEDIA_BORDERLINE.get(i) or "date not set by a find"))
    t = pd.read_csv(os.path.join(SHARED, "gibson_trips.csv"))
    for i, r in t.iterrows():
        fd = i in TRIPS_FD
        cs = coasts_in(r["country"])
        if "MUS" in cs and "rodrigues" in str(r["area"]).lower():
            cs = sorted(set(cs + ["ROD"]))
        rows.append(dict(table="gibson_trips.csv", row=i, date_start=r["date_start"], date_end=r["date_end"] if pd.notna(r["date_end"]) else "",
                         text=f'{r["searcher"]}: {r["area"]}', frozen_coasts="|".join(cs) or "none (no effect)", find_derived=fd,
                         borderline=i in TRIPS_BORDERLINE,
                         reason=TRIPS_FD.get(i) or TRIPS_BORDERLINE.get(i) or "date not set by a find"))
    return pd.DataFrame(rows)


def media_subset(keep_rows):
    """media() restricted to the given media_events.csv row indices."""
    d = pd.read_csv(os.path.join(SHARED, "media_events.csv"))
    out = []
    for i, r in d.iterrows():
        if i not in keep_rows:
            continue
        cs = coasts_in(r["scope"])
        out += [(str(pd.Timestamp(r["date"]).date()), c) for c in (cs or [None])]
    return out


def trips_subset(keep_rows):
    """trips() (frozen rule) restricted to the given gibson_trips.csv row indices."""
    d = pd.read_csv(os.path.join(SHARED, "gibson_trips.csv"))
    out = []
    for i, r in d.iterrows():
        if i not in keep_rows:
            continue
        cs = coasts_in(r["country"])
        if "MUS" in cs and "rodrigues" in str(r["area"]).lower():
            cs = sorted(set(cs + ["ROD"]))
        s = pd.Timestamp(r["date_start"]); e = pd.Timestamp(r["date_end"]) if pd.notna(r["date_end"]) else None
        out += [(c, str(s.date()), None if e is None else str(e.date())) for c in cs]
    return out
