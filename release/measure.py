"""WP2 · Risk numbers for one generalisation of the extract.

Everything here works on a list of rows that are already generalised, i.e.
each row is (qi_key, controlled). The same function is used for the extract
before protection and for every candidate, so the numbers line up.

What we measure:

  classes            number of equivalence classes (distinct QI combinations)
  min_k              size of the smallest class
  unique             rows that are alone in their class
  below_5, below_10  rows in a class smaller than 5 / 10
  max_risk           1 / min_k, the prosecutor risk of the worst row
  avg_risk           classes / rows, the expected share re-identified if the
                     attacker guesses inside the class at random
  min_l              smallest number of distinct `controlled` values in a class
                     (only 1 or 2 here, the attribute is binary)
  homog_classes/rows classes (and their rows) where everybody has the same
                     `controlled` value: knowing someone is in the class tells
                     you their outcome
  max_t              t-closeness: the largest distance between a class and the
                     whole file. For a binary attribute the EMD is just
                     |p_class - p_file|
  pop_below_5        rows whose QI combination is shared by fewer than 5 adults
                     in the whole Lab 1 cohort (the attacker does not always know
                     the person is in the extract, so the cohort is the crowd)
"""

from __future__ import annotations

import os
import sys
from collections import Counter, defaultdict
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import common as C  # noqa: E402
import hierarchies as H  # noqa: E402

# For the cohort counts we need everybody's age on one day. The extract has
# the age at the reading (2024-2026), so we take a day in the middle of it.
# For bands the difference is at most a year or two at the edges.
POPULATION_DAY = "2025-06-30"


def classes_of(rows):
    """rows: list of (key, controlled) -> {key: [controlled, ...]}"""
    out = defaultdict(list)
    for key, y in rows:
        out[key].append(int(y))
    return out


def risk(rows, population=None) -> dict:
    n = len(rows)
    if n == 0:
        return {"rows": 0}
    cls = classes_of(rows)
    size = {k: len(v) for k, v in cls.items()}
    p_all = sum(int(y) for _, y in rows) / n

    homog = [k for k, v in cls.items() if len(set(v)) == 1]
    res = {
        "rows": n,
        "classes": len(cls),
        "min_k": min(size.values()),
        "unique": sum(1 for k, _ in rows if size[k] == 1),
        "below_5": sum(1 for k, _ in rows if size[k] < 5),
        "below_10": sum(1 for k, _ in rows if size[k] < 10),
        "max_risk": round(1 / min(size.values()), 3),
        "avg_risk": round(len(cls) / n, 3),
        "min_l": min(len(set(v)) for v in cls.values()),
        "homog_classes": len(homog),
        "homog_rows": sum(size[k] for k in homog),
        "max_t": round(max(abs(sum(v) / len(v) - p_all) for v in cls.values()), 3),
    }
    if population is not None:
        res["pop_below_5"] = sum(1 for k, _ in rows if population.get(k, 0) < 5)
    return res


# ----------------------------------------------------------------------
# the cohort as the crowd the attacker searches in
# ----------------------------------------------------------------------
_COHORT = None


def cohort_adults():
    """Every adult alive on POPULATION_DAY, as dicts with age, sex, town."""
    global _COHORT
    if _COHORT is None:
        out = []
        for p in C.read_csv("patients.csv"):
            if p["DEATHDATE"] and p["DEATHDATE"][:10] <= POPULATION_DAY:
                continue
            a = C.age_on(p["BIRTHDATE"], POPULATION_DAY)
            if a < C.MIN_AGE or p["CITY"] not in C.TOWN_GROUP:
                continue
            out.append({"age": a, "sex": p["GENDER"], "town": p["CITY"]})
        _COHORT = out
    return _COHORT


def population_counts(levels: dict) -> Counter:
    return Counter(H.generalise_row(r, levels) for r in cohort_adults())
