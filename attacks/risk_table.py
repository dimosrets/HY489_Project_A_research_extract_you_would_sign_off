#!/usr/bin/env python3
"""WP3 · Risk and utility for every candidate, in one table.

    python3 attacks/risk_table.py

Reads what the other scripts wrote and puts it side by side:

  outputs/wp2_risk_table.csv          structural risk (WP2)
  attacks/results/linkage.json        the linkage attack
  attacks/results/homogeneity.json    the homogeneity attack
  attacks/results/differencing.json   release-against-release differencing
  outputs/utility_table.csv           what each release does to the answer (WP1)

and the primary output rule (attacks/output_rule.py) on each release.
Writes outputs/wp3_risk_utility.md / .csv.
"""

from __future__ import annotations

import csv
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wp3common as W  # noqa: E402
import output_rule as O  # noqa: E402

FIELDS = ["version", "rows", "suppressed", "min_k", "named_correct", "expected_correct_pct",
          "membership_max", "neighbour_certain", "insider_certain", "passes_rule",
          "leaks_with", "diff_pp", "d_diff_pp", "or", "or_ci", "cells_comparable", "same_conclusion"]
HEADERS = ["version", "rows", "suppressed", "min k", "linkage: named correctly",
           "linkage: expected correct %", "membership max", "homogeneity: neighbour certain",
           "homogeneity: insider certain", "passes output rule", "differencing leak if released with",
           "difference pp", "Δ difference pp", "OR", "OR 95% CI", "cells comparable (of 16)",
           "same conclusion"]


def need(path, script):
    if not os.path.exists(path):
        sys.exit("%s not found. Run %s first." % (os.path.relpath(path, W.ROOT), script))
    return path


def load_json(name, script):
    with open(need(os.path.join(W.HERE, "results", name), script), encoding="utf-8") as fh:
        return json.load(fh)


def load_csv(name, script):
    with open(need(os.path.join(W.C.OUTPUTS, name), script), newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def build():
    link = {r["version"]: r for r in load_json("linkage.json", "attacks/linkage.py")}
    homog = {r["version"]: r for r in load_json("homogeneity.json", "attacks/homogeneity.py")}
    diff = load_json("differencing.json", "attacks/differencing.py")["release_pairs"]
    wp2 = {r["version"]: r for r in load_csv("wp2_risk_table.csv", "release/build_releases.py")}
    util = {r["release"]: r for r in load_csv("utility_table.csv", "analysis/utility.py")}

    rows = []
    for v in W.all_versions():
        base = v.name.startswith("extract")
        w2 = wp2.get("extract" if base else v.name, {})
        u = util.get("original" if base else v.name, {})
        leaks = []
        for p in diff:
            if v.name in (p["a"], p["b"]) and p["disclosive_cells"]:
                other = p["b"] if p["a"] == v.name else p["a"]
                leaks.append("%s (%d)" % (other, p["patients_disclosed"]))
        rule = O.check_microdata(v)
        rows.append({
            "version": v.name, "rows": len(v), "suppressed": w2.get("suppressed", 0),
            "min_k": w2.get("min_k"),
            "named_correct": link[v.name]["named_correct"],
            "expected_correct_pct": link[v.name]["expected_correct_pct"],
            "membership_max": link[v.name]["membership_max"],
            "neighbour_certain": homog[v.name]["certain"],
            "insider_certain": homog[v.name]["insider_certain"],
            "passes_rule": "yes" if not rule else "no (%s)" % ", ".join(x.split(":")[0] for x in rule),
            "leaks_with": ", ".join(leaks) if leaks else ("–" if not base else "n/a"),
            "diff_pp": u.get("diff_pp"), "d_diff_pp": u.get("d_diff_pp"),
            "or": u.get("or"), "or_ci": u.get("or_ci"),
            "cells_comparable": u.get("cells_comparable", "").split("/")[0],
            "same_conclusion": u.get("same_conclusion"),
        })
    return rows


DECISION = """
## Draft decision (WP3 with WP1, for the group to agree)

**Recommended: R-k10, under the conditions of request.md B2, with every later output through the
output rule and the cumulative register.**

- R-k10 is the only candidate that passes the output rule without suppressing anybody, and none of
  the three attacks we designed gets anything definite out of it: nobody is named, a random guess
  inside the candidate group is right for about {k10_exp}% of the study members in the register, and
  no neighbour learns an outcome with certainty (though for {k10_conf} of them the candidate group
  is at least 90% one way, close to certainty). It moves the researchers' answer by almost nothing
  (odds ratio 0.73 against 0.72, the same difference in percentage points).
- What it costs: the descriptive table by the four age bands cannot be made (0 of 16 cells), because
  age is 18–59 / 60+. The model still adjusts for age, only more coarsely.
- R-k5 gives the researchers exactly the original answer, but 11 women aged 60–79 in the large
  towns form a class in which every one is uncontrolled. A neighbour who knows one of them is in the
  study learns her outcome. It fails rule M2.
- R-k5-l2 removes those 11, which repairs the risk and breaks the answer: the difference doubles
  (−13.3 against −5.7 points), and the researchers could not tell. Released next to R-k10 it also
  gives back what it removed (differencing, 11 patients, all uncontrolled).
- R-k5-town keeps the towns, but needs 16 patients suppressed, still has two homogeneous classes
  (19 patients) and halves the difference. The question does not need towns.
- If the researchers need the four age bands, the answer is not a fifth release but the analysis in
  a trusted research environment at the hospital (Settings 1 → 3 in request.md B5), with the
  descriptive table taken out through the output rule.

What the attacks do **not** show: that R-k10 is anonymous. Membership is itself disclosive (everyone
in the file is hypertensive) and in the worst group the attacker's chance that a register person is
in the study is about {k10_memb:.0%}. The release stays personal data under the GDPR; the conditions of B2 are
what makes it acceptable, not the generalisation alone.
"""


def main():
    rows = build()
    W.write_csv(os.path.join(W.C.OUTPUTS, "wp3_risk_utility.csv"), rows, FIELDS)
    md = ["# WP3 · Risk and utility of every candidate", "",
          "Risk from the three attacks (`outputs/wp3_linkage.md`, `wp3_homogeneity.md`, `wp3_differencing.md`) "
          "and WP2's structural numbers; utility from WP1 (`outputs/utility_table.md`). The original answer: "
          "difference −5.7 points, OR 0.72.", "",
          W.md_table(rows, FIELDS, HEADERS), "",
          "- *named correctly*: register people with exactly one candidate row, and it is theirs.",
          "- *expected correct %*: share of study members in the register the attacker gets right by picking one "
          "candidate row at random.",
          "- *membership max*: the attacker's highest chance that a register person is in the study at all "
          "(being in the study means being hypertensive).",
          "- *neighbour / insider certain*: study members whose outcome the attacker learns with certainty, "
          "knowing birth year, or the exact class.",
          "- *differencing leak*: the other candidate that, released as well, discloses (patients in brackets)."]
    k10 = next((r for r in rows if r["version"] == "R-k10"), None)
    if k10:
        conf = {r["version"]: r for r in load_json("homogeneity.json", "attacks/homogeneity.py")}["R-k10"]["conf_ge90"]
        md.append(DECISION.format(k10_exp=round(k10["expected_correct_pct"]), k10_conf=conf,
                                  k10_memb=k10["membership_max"]))
    W.write_text(os.path.join(W.C.OUTPUTS, "wp3_risk_utility.md"), "\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
