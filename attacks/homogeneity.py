#!/usr/bin/env python3
"""WP3 · Homogeneity / background-knowledge attack on `controlled`.

    python3 attacks/homogeneity.py

The attacker here is a neighbour, a colleague or a relative. They know the
target's sex, year of birth and town exactly (no register errors), and they
know the target is in the study: the target mentioned the hypertension and the
hospital clinic, or the attacker saw them there. That is background knowledge
a neighbour plausibly has. They do not know the blood pressure.

For every study member still in the version, the attacker takes the rows the
target could be (as in the linkage attack) and looks at `controlled` in them:

  certain              every candidate row has the same value: the attacker
                       learns the outcome with certainty, without ever
                       knowing which row is the target
  correct guess        the attacker guesses the majority value among the
                       candidates (ties: the majority of the whole file)
  baseline             accuracy of guessing the majority of the whole file
                       for everybody, i.e. what the attacker knew without the
                       release
  confidence >= 90%    targets for whom at least 90% of the candidate rows
                       have the target's true value

A second, stronger attacker (an insider who knows the exact age at the
reading, so the exact class) is the structural number from WP2: rows in
homogeneous classes. It is repeated here for comparison.

Writes outputs/wp3_homogeneity.md / .csv and attacks/results/homogeneity.json.
"""

from __future__ import annotations

import json
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wp3common as W  # noqa: E402

FIELDS = ["version", "targets", "certain", "certain_pct", "correct_guess_pct", "baseline_pct",
          "conf_ge90", "insider_certain", "homogeneous_classes"]


def members():
    """Every study member as the neighbour knows them: rid, sex, birth_year, town."""
    by_rid = {}
    ex = {r["rid"] for r in W.load_extract()}
    for c in W.crowd():
        rid = W.C.pseudonym(c["Id"])
        if rid in ex:
            by_rid[rid] = c
    return by_rid


def attack(version: W.Version, people):
    ys = [r["controlled"] for r in version.rows]
    p_file = sum(ys) / len(ys)
    file_majority = int(p_file > 0.5)
    res = {"version": version.name, "targets": 0, "certain": 0, "correct": 0, "baseline": 0,
           "conf_ge90": 0, "certain_values": defaultdict(int)}
    for rid, row in version.rid_row.items():
        person = people.get(rid)
        if person is None:
            continue
        truth = version.rows[row]["controlled"]
        cands = W.candidates(version, person)
        assert row in cands, "the target's own row must be a candidate"
        vals = [version.rows[i]["controlled"] for i in cands]
        p1 = sum(vals) / len(vals)
        guess = 1 if p1 > 0.5 else 0 if p1 < 0.5 else file_majority
        res["targets"] += 1
        res["correct"] += guess == truth
        res["baseline"] += file_majority == truth
        conf = p1 if truth == 1 else 1 - p1
        res["conf_ge90"] += conf >= 0.9
        if len(set(vals)) == 1:
            res["certain"] += 1
            res["certain_values"]["controlled" if truth else "uncontrolled"] += 1

    # the insider: exact class known
    classes = defaultdict(list)
    for r in version.rows:
        classes[r["key"]].append(r["controlled"])
    homog = [(k, v) for k, v in classes.items() if len(set(v)) == 1]
    res["insider_certain"] = sum(len(v) for _, v in homog)
    res["homogeneous_classes"] = "; ".join("%s: %d of %d %s" % (" / ".join(k), len(v), len(v),
                                                               "controlled" if v[0] else "uncontrolled")
                                           for k, v in sorted(homog)) if len(homog) <= 4 else "%d classes" % len(homog)
    t = res["targets"]
    res["certain_pct"] = round(100 * res["certain"] / t, 1)
    res["correct_guess_pct"] = round(100 * res.pop("correct") / t, 1)
    res["baseline_pct"] = round(100 * res.pop("baseline") / t, 1)
    res["certain_values"] = dict(res["certain_values"])
    return res


def main():
    people = members()
    results = [attack(v, people) for v in W.all_versions()]
    os.makedirs(os.path.join(W.HERE, "results"), exist_ok=True)
    with open(os.path.join(W.HERE, "results", "homogeneity.json"), "w", encoding="utf-8") as fh:
        json.dump(results, fh, indent=2, ensure_ascii=False)
    W.write_csv(os.path.join(W.C.OUTPUTS, "wp3_homogeneity.csv"), results, FIELDS)
    headers = ["version", "targets", "outcome learned with certainty", "%", "correct guess %",
               "baseline guess %", "confidence ≥ 90%", "insider (exact class) certain", "homogeneous classes"]
    md = ["# WP3 · Homogeneity attack on `controlled`", "",
          "Attacker: a neighbour who knows the target's sex, year of birth and town, and that the target "
          "is in the study. Definitions in `attacks/homogeneity.py`.", "",
          W.md_table(results, FIELDS, headers), "",
          "The baseline is what the attacker gets right by guessing 'uncontrolled' for everybody, "
          "with no release at all. The gap between the two guess columns is what the release taught them."]
    W.write_text(os.path.join(W.C.OUTPUTS, "wp3_homogeneity.md"), "\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
