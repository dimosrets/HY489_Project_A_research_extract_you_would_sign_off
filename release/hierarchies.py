"""WP2 · Generalisation hierarchies for the quasi-identifiers.

Level 0 is the value as it is in the minimised extract. Every next level is
coarser, and every value of a level sits inside exactly one value of the next
level (the 10-year bands fit inside the analysis bands, the regional units fit
inside the town groups). That way moving up a level only merges groups, it
never splits them.

The quasi-identifiers are age, sex and town (see release/README.md for why).
The sensitive attribute is `controlled`.
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import common as C  # noqa: E402

QIS = ["age", "sex", "town"]
SENSITIVE = "controlled"
SUPPRESSED = "*"

# ----------------------------------------------------------------------
# age
# ----------------------------------------------------------------------
AGE_LEVELS = ["exact age", "5-year bands", "10-year bands",
              "analysis bands", "18-59 / 60+", "suppressed"]


def gen_age(age, level: int) -> str:
    a = int(age)
    if level == 0:
        return str(a)
    if level == 1:                      # 18-24, 25-29, ..., 85-89, 90+
        if a >= 90:
            return "90+"
        if a < 25:
            return "18-24"
        lo = a // 5 * 5
        return "%d-%d" % (lo, lo + 4)
    if level == 2:                      # 18-29, 30-39, ..., 80-89, 90+
        if a >= 90:
            return "90+"
        if a < 30:
            return "18-29"
        lo = a // 10 * 10
        return "%d-%d" % (lo, lo + 9)
    if level == 3:                      # the bands the researchers asked for
        return C.age_band(a)
    if level == 4:
        return "18-59" if a < 60 else "60+"
    return SUPPRESSED


# ----------------------------------------------------------------------
# town
# ----------------------------------------------------------------------
# Regional units of Crete. Lasithi holds the three eastern towns, the other
# three units hold one town each in this cohort.
REGIONAL_UNIT = {
    "Heraklion": "Heraklion RU",
    "Chania": "Chania RU",
    "Rethymno": "Rethymno RU",
    "Agios Nikolaos": "Lasithi RU",
    "Sitia": "Lasithi RU",
    "Ierapetra": "Lasithi RU",
}
# every regional unit falls in one town group, so the hierarchy nests
RU_GROUP = {"Heraklion RU": "large", "Chania RU": "large",
            "Rethymno RU": "small", "Lasithi RU": "small"}

TOWN_LEVELS = ["town", "regional unit", "town group", "suppressed"]


def gen_town(town: str, level: int) -> str:
    if level == 0:
        return town
    if level == 1:
        return REGIONAL_UNIT[town]
    if level == 2:
        return C.TOWN_GROUP[town]
    return SUPPRESSED


# ----------------------------------------------------------------------
# sex
# ----------------------------------------------------------------------
SEX_LEVELS = ["F/M", "suppressed"]


def gen_sex(sex: str, level: int) -> str:
    return sex if level == 0 else SUPPRESSED


# ----------------------------------------------------------------------
# dates (not used at the moment)
# ----------------------------------------------------------------------
# WP1 does not put any date in the extract (request.md, B3), so no candidate
# uses this. It is here in case the researchers come back and ask for the
# year of the reading, so the hierarchy is already written down.
DATE_LEVELS = ["exact date", "year and month", "year", "suppressed"]


def gen_date(value: str, level: int) -> str:
    if level == 0:
        return value[:10]
    if level == 1:
        return value[:7]
    if level == 2:
        return value[:4]
    return SUPPRESSED


# ----------------------------------------------------------------------
# helpers
# ----------------------------------------------------------------------
GEN = {"age": gen_age, "sex": gen_sex, "town": gen_town}
LEVEL_NAMES = {"age": AGE_LEVELS, "sex": SEX_LEVELS, "town": TOWN_LEVELS}


def describe(levels: dict) -> str:
    """e.g. 'age: analysis bands, sex: F/M, town: town group'"""
    return ", ".join("%s: %s" % (q, LEVEL_NAMES[q][levels[q]]) for q in QIS)


def generalise_row(row: dict, levels: dict) -> tuple:
    return tuple(GEN[q](row[q], levels[q]) for q in QIS)
