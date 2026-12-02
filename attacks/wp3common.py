"""WP3 · What every attack script shares: the releases, the register, the attacker's matching.

The attacks never read `rid` from a release (there is none). They read the
release exactly as the researchers would get it. The ground truth (which
release row belongs to whom) comes from release/custodian/<name>_key.csv and
from attacks/data/register_truth.csv, and is used ONLY to score the attack
afterwards, never to make it.
"""

from __future__ import annotations

import csv
import glob
import json
import os
import re
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "release"))
import common as C  # noqa: E402
import hierarchies as H  # noqa: E402

DATA = os.path.join(HERE, "data")
SEED = 489

# What the attacker knows about the extract from the researchers' paper
# (methods section): the outcome is the most recent reading between 2024 and
# the end of follow-up, so the age in the file is the age at some day in
# 2024-2026. From a birth year alone that is one of these ages.
READING_YEARS = (2024, 2026)

# The day the external register is a snapshot of (an electoral roll is
# revised every year; this is the one in force in the middle of the window).
REGISTER_DAY = "2025-06-30"


# ----------------------------------------------------------------------
# small helpers
# ----------------------------------------------------------------------
def write_csv(path, rows, fields):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def read_rows(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def md_table(rows, fields, headers=None):
    headers = headers or fields
    out = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    for r in rows:
        out.append("| " + " | ".join("" if r.get(f) is None else str(r.get(f)) for f in fields) + " |")
    return "\n".join(out)


def write_text(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text if text.endswith("\n") else text + "\n")


def natural(name):
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", name)]


# ----------------------------------------------------------------------
# the versions under attack
# ----------------------------------------------------------------------
class Version:
    """One file the attacker could hold: the extract (baseline) or a release.

    rows      list of dicts with key (tuple age, sex, town at the release's
              levels) and controlled (int)
    truth     list of rid, aligned with rows (for scoring only)
    dropped   rids that were in the extract but suppressed from this version
    levels    generalisation levels {age, sex, town}
    """

    def __init__(self, name, rows, truth, dropped, levels, description):
        self.name, self.rows, self.truth = name, rows, truth
        self.dropped, self.levels, self.description = dropped, levels, description
        self.by_key = defaultdict(list)          # key -> row indices
        for i, r in enumerate(rows):
            self.by_key[r["key"]].append(i)
        self.rid_row = {rid: i for i, rid in enumerate(truth)}

    def __len__(self):
        return len(self.rows)


def extract_path():
    p = os.path.join(C.OUTPUTS, "extract_minimised.csv")
    if not os.path.exists(p):
        sys.exit("outputs/extract_minimised.csv not found. Run analysis/build_extract.py first.")
    return p


def load_extract():
    return read_rows(extract_path())


def baseline_version():
    """The minimised extract with rid dropped and nothing else done to it."""
    lv = {"age": 0, "sex": 0, "town": 0}
    rows, truth = [], []
    for r in load_extract():
        rows.append({"key": H.generalise_row({"age": r["age"], "sex": r["sex"], "town": r["town"]}, lv),
                     "controlled": int(r["controlled"])})
        truth.append(r["rid"])
    return Version("extract (no protection)", rows, truth, set(), lv, "exact age, sex, town")


def release_names():
    paths = glob.glob(os.path.join(ROOT, "release", "R-*.csv"))
    names = sorted((os.path.basename(p)[:-4] for p in paths), key=natural)
    if not names:
        sys.exit("No release/R-*.csv found. Run release/build_releases.py first.")
    return names


def load_release(name):
    log_path = os.path.join(ROOT, "release", "logs", name + ".json")
    with open(log_path, encoding="utf-8") as fh:
        log = json.load(fh)
    lv = log["level_numbers"]
    cols = log["columns"]                         # age column, sex, town column, controlled
    data = read_rows(os.path.join(ROOT, "release", name + ".csv"))
    key = read_rows(os.path.join(ROOT, "release", "custodian", name + "_key.csv"))
    released = [k for k in key if k["status"] == "released"]
    dropped = {k["rid"] for k in key if k["status"] != "released"}
    assert len(released) == len(data), "key and release out of step for %s" % name
    rows = [{"key": (d[cols[0]], d[cols[1]], d[cols[2]]), "controlled": int(d["controlled"])} for d in data]
    truth = [k["rid"] for k in sorted(released, key=lambda k: int(k["release_row"]))]
    desc = ", ".join("%s: %s" % (q, log["levels"][q]) for q in H.QIS)
    return Version(name, rows, truth, dropped, lv, desc)


def all_versions():
    return [baseline_version()] + [load_release(n) for n in release_names()]


# ----------------------------------------------------------------------
# the attacker's matching
# ----------------------------------------------------------------------
def ages_from_birth_year(birth_year: int):
    """Every age a person born in that year can have on a day in READING_YEARS."""
    lo, hi = READING_YEARS
    return sorted({y - birth_year - d for y in range(lo, hi + 1) for d in (0, 1)
                   if y - birth_year - d >= C.MIN_AGE})


def candidate_keys(person: dict, levels: dict):
    """All release keys compatible with what the attacker knows about the person.

    person: sex, birth_year, town ('' if the register has no town for them).
    """
    towns = [person["town"]] if person["town"] else list(C.TOWN_GROUP)
    keys = set()
    for a in ages_from_birth_year(int(person["birth_year"])):
        for t in towns:
            keys.add(H.generalise_row({"age": a, "sex": person["sex"], "town": t}, levels))
    return keys


def candidates(version: Version, person: dict):
    """Row indices of the version the person could be."""
    out = []
    for k in candidate_keys(person, version.levels):
        out.extend(version.by_key.get(k, []))
    return out


# ----------------------------------------------------------------------
# the crowd: every adult in the cohort, whether in the study or not
# ----------------------------------------------------------------------
_CROWD = None


def crowd():
    """Every adult alive on REGISTER_DAY: sex, birth year, town. The attacker
    does not know who in it is hypertensive; this is who they search among."""
    global _CROWD
    if _CROWD is None:
        out = []
        for p in C.read_csv("patients.csv"):
            if p["DEATHDATE"] and p["DEATHDATE"][:10] <= REGISTER_DAY:
                continue
            if C.age_on(p["BIRTHDATE"], REGISTER_DAY) < C.MIN_AGE or p["CITY"] not in C.TOWN_GROUP:
                continue
            out.append({"Id": p["Id"], "sex": p["GENDER"], "birth_year": int(p["BIRTHDATE"][:4]),
                        "town": p["CITY"], "first": p["FIRST"], "last": p["LAST"],
                        "birthdate": p["BIRTHDATE"][:10]})
        _CROWD = out
    return _CROWD


def crowd_size(version: Version, keys) -> int:
    """How many adults of the cohort could sit in these keys (by their own birth year)."""
    n = 0
    for c in crowd():
        if candidate_keys(c, version.levels) & keys:
            n += 1
    return n


def crowd_counter(version: Version):
    """key -> number of cohort adults compatible with it (cached per version)."""
    cnt = Counter()
    for c in crowd():
        for k in candidate_keys(c, version.levels):
            cnt[k] += 1
    return cnt
