#!/usr/bin/env python3
"""WP3 · The external register an attacker could plausibly hold.

    python3 attacks/external_register.py

A Greek electoral roll (εκλογικός κατάλογος) style file: name, sex, year of
birth and municipality, for most but not all adults. Electoral rolls carry the
year of birth, not the full date, so that is what the attacker gets. Anyone
can look themselves and their neighbours up in one, and party offices hold
copies at every election.

Made from patients.csv (Lab 1 cohort, synthetic), from every adult alive on
REGISTER_DAY, the people with hypertension and the people without. The
attacker does not know who is hypertensive. Imperfections, all seeded:

  coverage          70% of adults are in it (not registered, abroad, removed)
  town missing      5% have no municipality (moved, registered elsewhere)
  town out of date  5% are listed in a different town of the six
  birth year error  3% have the year off by one (transcription)
  name typos        5% have one letter changed (does not affect matching,
                    which uses sex, birth year and town only)

Writes:
  attacks/data/external_register.csv  what the attacker holds:
                                      reg_id, name, sex, birth_year, town
  attacks/data/register_truth.csv     reg_id -> rid of the patient, or blank
                                      if they are not in the extract. Used ONLY
                                      to score the attacks. Stays with the
                                      custodians.
  outputs/wp3_register_summary.md
"""

from __future__ import annotations

import os
import random
import re
import string
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wp3common as W  # noqa: E402

COVERAGE = 0.70
P_TOWN_MISSING = 0.05
P_TOWN_WRONG = 0.05
P_YEAR_OFF = 0.03
P_TYPO = 0.05


def clean_name(s: str) -> str:
    return re.sub(r"\d+", "", s).strip()


def typo(name: str, rng: random.Random) -> str:
    i = rng.randrange(len(name))
    if name[i] == " ":
        return name
    return name[:i] + rng.choice(string.ascii_lowercase) + name[i + 1:]


def build(seed: int = W.SEED):
    rng = random.Random(seed)
    extract_rids = {r["rid"] for r in W.load_extract()}
    towns = list(W.C.TOWN_GROUP)
    register, truth = [], []
    stats = {"crowd": 0, "in_register": 0, "town_missing": 0, "town_wrong": 0, "year_off": 0, "typo": 0}
    for p in W.crowd():
        stats["crowd"] += 1
        if rng.random() > COVERAGE:
            continue
        name = "%s %s" % (clean_name(p["first"]), clean_name(p["last"]))
        town, year = p["town"], p["birth_year"]
        u = rng.random()
        if u < P_TOWN_MISSING:
            town = ""
            stats["town_missing"] += 1
        elif u < P_TOWN_MISSING + P_TOWN_WRONG:
            town = rng.choice([t for t in towns if t != p["town"]])
            stats["town_wrong"] += 1
        if rng.random() < P_YEAR_OFF:
            year += rng.choice((-1, 1))
            stats["year_off"] += 1
        if rng.random() < P_TYPO:
            name = typo(name, rng)
            stats["typo"] += 1
        rid = W.C.pseudonym(p["Id"])
        register.append(({"name": name, "sex": p["sex"], "birth_year": year, "town": town},
                         rid if rid in extract_rids else ""))
    # shuffle, then number, so neither order nor id says anything about the source
    rng.shuffle(register)
    entries, truth = [], []
    for i, (e, rid) in enumerate(register, 1):
        e["reg_id"] = "V%04d" % i
        entries.append(e)
        truth.append({"reg_id": e["reg_id"], "rid": rid})
    stats["in_register"] = len(entries)
    stats["members_in_register"] = sum(1 for t in truth if t["rid"])
    stats["members_total"] = len(extract_rids)
    return entries, truth, stats


def load():
    """(register, truth dict reg_id -> rid or '') — builds it if missing."""
    reg_p = os.path.join(W.DATA, "external_register.csv")
    tru_p = os.path.join(W.DATA, "register_truth.csv")
    if not (os.path.exists(reg_p) and os.path.exists(tru_p)):
        main(quiet=True)
    reg = W.read_rows(reg_p)
    truth = {t["reg_id"]: t["rid"] for t in W.read_rows(tru_p)}
    return reg, truth


def main(quiet=False):
    register, truth, s = build()
    W.write_csv(os.path.join(W.DATA, "external_register.csv"), register,
                ["reg_id", "name", "sex", "birth_year", "town"])
    W.write_csv(os.path.join(W.DATA, "register_truth.csv"), truth, ["reg_id", "rid"])
    md = ["# WP3 · The attacker's external register", "",
          "Electoral-roll style file built by `attacks/external_register.py` (seed %d)." % W.SEED, "",
          "| | people |", "|---|---|",
          "| adults in the cohort on %s (the crowd) | %d |" % (W.REGISTER_DAY, s["crowd"]),
          "| in the register (coverage %.0f%%) | %d |" % (100 * COVERAGE, s["in_register"]),
          "| of whom town missing | %d |" % s["town_missing"],
          "| of whom town out of date | %d |" % s["town_wrong"],
          "| of whom birth year off by one | %d |" % s["year_off"],
          "| of whom name with a typo | %d |" % s["typo"],
          "| patients of the extract who are in the register | %d of %d |" % (s["members_in_register"], s["members_total"]),
          "",
          "Fields the attacker holds: name, sex, year of birth, town. No diagnosis, no blood pressure.",
          "The ground truth (`attacks/data/register_truth.csv`) is used only to score the attacks."]
    W.write_text(os.path.join(W.C.OUTPUTS, "wp3_register_summary.md"), "\n".join(md))
    if not quiet:
        print("\n".join(md))


if __name__ == "__main__":
    main()
