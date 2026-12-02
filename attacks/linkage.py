#!/usr/bin/env python3
"""WP3 · Linkage attack: join the external register to every candidate release.

    python3 attacks/linkage.py

The attacker holds attacks/data/external_register.csv (name, sex, birth year,
town for 70% of the adults, with errors) and one release. For every person in
the register they find the release rows that person could be: same sex, a town
that fits (any town if the register has none), and an age band that fits some
age the person could have had at a reading in 2024-2026.

What is counted, per version (the ground truth is used only for scoring):

  matched              register people with at least one candidate row
  named, correct       exactly one candidate row, and it is them
  named, wrong         exactly one candidate row, and it is somebody else
                       (or they are not in the study at all)
  expected correct     sum over study members of 1/|candidates| when their
                       row is among the candidates: how many the attacker gets
                       right by picking one candidate at random
  in a group <= 5      study members whose candidate set has 5 rows or fewer
                       and contains their row
  membership, max/mean the attacker's chance that a register person is in the
                       study at all: candidate rows / adults of the cohort who
                       fit the same description. Everybody in the study is
                       hypertensive, so membership is itself a diagnosis.
  members >= 50%       register people for whom that chance is 50% or more

Writes outputs/wp3_linkage.md, outputs/wp3_linkage.csv and
attacks/results/linkage.json (read by attacks/risk_table.py).
"""

from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wp3common as W  # noqa: E402
import external_register as ER  # noqa: E402

FIELDS = ["version", "rows", "register", "targets", "matched", "named_correct", "named_wrong",
          "expected_correct", "expected_correct_pct", "in_group_le5", "membership_max",
          "membership_mean", "members_ge50"]


def attack(version: W.Version, register, truth):
    crowd_keys = [W.candidate_keys(c, version.levels) for c in W.crowd()]
    crowd_cache = {}

    res = {"version": version.name, "rows": len(version), "register": len(register),
           "targets": 0, "matched": 0, "named_correct": 0, "named_wrong": 0,
           "expected_correct": 0.0, "in_group_le5": 0, "membership": [], "examples": []}
    for person in register:
        rid = truth.get(person["reg_id"], "")
        mine = version.rid_row.get(rid) if rid else None
        if mine is not None:
            res["targets"] += 1
        keys = frozenset(W.candidate_keys(person, version.levels))
        cands = [i for k in keys for i in version.by_key.get(k, [])]
        if not cands:
            continue
        res["matched"] += 1
        if keys not in crowd_cache:
            crowd_cache[keys] = sum(1 for ck in crowd_keys if ck & keys)
        res["membership"].append(min(1.0, len(cands) / max(1, crowd_cache[keys])))
        if len(cands) == 1:
            if cands[0] == mine:
                res["named_correct"] += 1
                if len(res["examples"]) < 5:
                    res["examples"].append({"name": person["name"], "birth_year": person["birth_year"],
                                            "town": person["town"],
                                            "controlled": version.rows[mine]["controlled"]})
            else:
                res["named_wrong"] += 1
        if mine is not None and mine in cands:
            res["expected_correct"] += 1 / len(cands)
            if len(cands) <= 5:
                res["in_group_le5"] += 1

    m = res.pop("membership")
    res["membership_max"] = round(max(m), 3) if m else 0.0
    res["membership_mean"] = round(sum(m) / len(m), 3) if m else 0.0
    res["members_ge50"] = sum(1 for x in m if x >= 0.5)
    res["expected_correct"] = round(res["expected_correct"], 1)
    res["expected_correct_pct"] = round(100 * res["expected_correct"] / res["targets"], 1) if res["targets"] else 0.0
    return res


def main():
    register, truth = ER.load()
    results = [attack(v, register, truth) for v in W.all_versions()]

    os.makedirs(os.path.join(W.HERE, "results"), exist_ok=True)
    with open(os.path.join(W.HERE, "results", "linkage.json"), "w", encoding="utf-8") as fh:
        json.dump(results, fh, indent=2, ensure_ascii=False)
    W.write_csv(os.path.join(W.C.OUTPUTS, "wp3_linkage.csv"), results, FIELDS)

    headers = ["version", "rows", "register", "study members in register & release", "matched",
               "named, correct", "named, wrong", "expected correct", "expected correct %",
               "in a group ≤ 5", "membership max", "membership mean", "people with membership ≥ 50%"]
    md = ["# WP3 · Linkage attack against every version", "",
          "Attacker: the electoral-roll register (`outputs/wp3_register_summary.md`), joined on sex, "
          "year of birth and town. See `attacks/linkage.py` for the definitions.", "",
          W.md_table(results, FIELDS, headers), ""]
    base = results[0]
    if base["examples"]:
        md += ["## Named outright from the unprotected extract (synthetic people)", "",
               "| name | birth year | town (register) | controlled |", "|---|---|---|---|"]
        md += ["| %s | %s | %s | %s |" % (e["name"], e["birth_year"], e["town"] or "–", e["controlled"])
               for e in base["examples"]]
        md += ["", "Each of these people is now known to be hypertensive, and whether their blood "
               "pressure is under control. Nothing but a public list and a join was needed."]
    W.write_text(os.path.join(W.C.OUTPUTS, "wp3_linkage.md"), "\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
