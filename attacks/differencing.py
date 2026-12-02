#!/usr/bin/env python3
"""WP3 · Differencing attacks: two outputs that pass one by one, and leak together.

    python3 attacks/differencing.py

Part A · two releases. The researchers get one release now and, later, ask
for another ("can we have the four age bands after all?"). The attacker (or a
careless researcher) brings both to the coarsest level they share and
subtracts. Whatever one release suppressed and the other kept falls out.

Part B · two tables the researchers could ask for later. The paper reports
% controlled by town and sex. A reviewer asks for a sensitivity analysis
without the very old (90+), and the same table comes back without them. Every
cell of both tables passes the output rule on its own (n >= 10, at least two
of each outcome). The difference between them is the 90+ patients of each
town and sex, often one person.

Part C · how many such pairs exist. Like Week 10's disclosure.py, a search
over every age cut-off: 'patients aged c and over' against 'aged c+1 and over',
by town and sex. Every pair where both cells pass the rule and the difference
is between 1 and THRESHOLD - 1 patients is a differencing attack waiting for
the right two requests.

The tables in Parts B and C are computed on the custodian's extract, because
that is who would produce them. Writes outputs/wp3_differencing.md and
attacks/results/differencing.json.
"""

from __future__ import annotations

import itertools
import json
import os
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wp3common as W  # noqa: E402
import output_rule as O  # noqa: E402

H = W.H


# ----------------------------------------------------------------------
# Part A · release against release
# ----------------------------------------------------------------------
def counts_at(version: W.Version, levels: dict, extract: dict):
    """Counts per class of the version, brought to coarser `levels`.

    The hierarchies nest, so coarsening the released labels and re-generalising
    the source rows give the same classes; we do the second because it is one
    line. The attacker only needs the released labels to do the same.
    """
    cnt = defaultdict(lambda: [0, 0])                 # key -> [n, controlled]
    for rid in version.truth:
        r = extract[rid]
        k = H.generalise_row(r, levels)
        cnt[k][0] += 1
        cnt[k][1] += int(r["controlled"])
    return cnt


def release_pairs(versions, extract):
    out = []
    rel = [v for v in versions if v.levels != {"age": 0, "sex": 0, "town": 0}]
    for a, b in itertools.combinations(rel, 2):
        common = {q: max(a.levels[q], b.levels[q]) for q in H.QIS}
        ca, cb = counts_at(a, common, extract), counts_at(b, common, extract)
        leaks = []
        for k in sorted(set(ca) | set(cb)):
            (na, sa), (nb, sb) = ca.get(k, [0, 0]), cb.get(k, [0, 0])
            dn, dc = na - nb, sa - sb
            if dn == 0:
                continue
            n, c = abs(dn), abs(dc)
            reasons = []
            if n < O.THRESHOLD:
                reasons.append("only %d patient%s" % (n, "" if n == 1 else "s"))
            if c == 0 or c == n:
                reasons.append("all %s" % ("controlled" if c == n else "uncontrolled"))
            leaks.append({"class": " / ".join(k), "in_" + a.name: na, "in_" + b.name: nb,
                          "difference": n, "controlled_in_difference": c,
                          "disclosive": "yes: " + ", ".join(reasons) if reasons else "no"})
        pass_a, pass_b = not O.check_microdata(a), not O.check_microdata(b)
        out.append({"a": a.name, "b": b.name,
                    "common_level": H.describe(common),
                    "a_passes_rule": pass_a, "b_passes_rule": pass_b,
                    "cells_that_differ": len(leaks),
                    "patients_in_differences": sum(x["difference"] for x in leaks),
                    "disclosive_cells": sum(1 for x in leaks if x["disclosive"] != "no"),
                    "patients_disclosed": sum(x["difference"] for x in leaks if x["disclosive"] != "no"),
                    "detail": leaks})
    return out


# ----------------------------------------------------------------------
# Parts B and C · two tables
# ----------------------------------------------------------------------
def table(extract_rows, keep):
    """% controlled by town x sex over the rows `keep` selects -> {(town, sex): [n, controlled, rids]}"""
    t = {}
    for town in W.C.LARGE_TOWNS + W.C.SMALL_TOWNS:
        for sex in ("F", "M"):
            t[(town, sex)] = [0, 0, []]
    for r in extract_rows:
        if keep(r):
            cell = t[(r["town"], r["sex"])]
            cell[0] += 1
            cell[1] += int(r["controlled"])
            cell[2].append(r["rid"])
    return t


def sensitivity_pair(extract_rows):
    t1 = table(extract_rows, lambda r: True)
    t2 = table(extract_rows, lambda r: int(r["age"]) < 90)
    rows = []
    for k in t1:
        (n1, c1, _), (n2, c2, _) = t1[k], t2[k]
        ok1, ok2 = not O.check_cell(n1, c1), not O.check_cell(n2, c2)
        dn, dc = n1 - n2, c1 - c2
        rows.append({"town": k[0], "sex": k[1],
                     "table_1_all_ages": "%d (%d controlled)%s" % (n1, c1, "" if ok1 else " ✘ suppressed"),
                     "table_2_under_90": "%d (%d controlled)%s" % (n2, c2, "" if ok2 else " ✘ suppressed"),
                     "difference": dn, "controlled_in_difference": dc,
                     "both_pass": ok1 and ok2,
                     "leak": ok1 and ok2 and 0 < dn < O.THRESHOLD})
    return rows


def cutoff_search(extract_rows):
    found = []
    for town in W.C.LARGE_TOWNS + W.C.SMALL_TOWNS:
        for sex in ("F", "M"):
            ages = Counter()
            ctrl = Counter()
            for r in extract_rows:
                if r["town"] == town and r["sex"] == sex:
                    ages[int(r["age"])] += 1
                    ctrl[int(r["age"])] += int(r["controlled"])
            for c in range(W.C.MIN_AGE, 110):
                n1 = sum(v for a, v in ages.items() if a >= c)
                c1 = sum(v for a, v in ctrl.items() if a >= c)
                n2 = sum(v for a, v in ages.items() if a >= c + 1)
                c2 = sum(v for a, v in ctrl.items() if a >= c + 1)
                if n1 == n2 or O.check_cell(n1, c1) or O.check_cell(n2, c2):
                    continue
                if n1 - n2 < O.THRESHOLD:
                    found.append({"town": town, "sex": sex, "cut": c, "n_ge_c": n1, "n_ge_c1": n2,
                                  "difference": n1 - n2, "controlled_in_difference": c1 - c2})
    return found


def main():
    extract_rows = W.load_extract()
    extract = {r["rid"]: r for r in extract_rows}
    versions = W.all_versions()

    pairs = release_pairs(versions, extract)
    sens = sensitivity_pair(extract_rows)
    search = cutoff_search(extract_rows)

    os.makedirs(os.path.join(W.HERE, "results"), exist_ok=True)
    with open(os.path.join(W.HERE, "results", "differencing.json"), "w", encoding="utf-8") as fh:
        json.dump({"release_pairs": pairs, "sensitivity": sens, "cutoff_search": search}, fh,
                  indent=2, ensure_ascii=False)

    md = ["# WP3 · Differencing attacks", "",
          "## A · Two releases, subtracted", "",
          "Each pair is brought to the coarsest level both share and subtracted class by class. "
          "'Passes rule' is the primary microdata check (k ≥ %d, l ≥ %d) on each release alone." % (O.K, O.L), "",
          "| release A | release B | common level | A passes rule | B passes rule | cells that differ | "
          "patients in the differences | disclosive cells | patients disclosed |",
          "|---|---|---|---|---|---|---|---|---|"]
    for p in pairs:
        md.append("| %s | %s | %s | %s | %s | %d | %d | %d | %d |" % (
            p["a"], p["b"], p["common_level"], "yes" if p["a_passes_rule"] else "no",
            "yes" if p["b_passes_rule"] else "no", p["cells_that_differ"], p["patients_in_differences"],
            p["disclosive_cells"], p["patients_disclosed"]))
    both = [p for p in pairs if p["a_passes_rule"] and p["b_passes_rule"] and p["disclosive_cells"]]
    for p in both:
        md += ["", "**%s and %s both pass the rule on their own, and leak together:**" % (p["a"], p["b"]), "",
               "| class | in %s | in %s | difference | of which controlled | disclosive |" % (p["a"], p["b"]),
               "|---|---|---|---|---|---|"]
        for x in p["detail"]:
            md.append("| %s | %d | %d | %d | %d | %s |" % (x["class"], x["in_" + p["a"]], x["in_" + p["b"]],
                                                       x["difference"], x["controlled_in_difference"],
                                                       x["disclosive"]))
    md += ["", "## B · Two tables: the paper's table, and the same table without the 90+", "",
           "Each cell is checked on its own with the output rule (n ≥ %d, ≥ %d of each outcome)."
           % (O.THRESHOLD, O.MIN_EACH), "",
           "| town | sex | table 1: all ages | table 2: under 90 | difference | controlled in difference | leaks |",
           "|---|---|---|---|---|---|---|"]
    for r in sens:
        md.append("| %s | %s | %s | %s | %d | %d | %s |" % (r["town"], r["sex"], r["table_1_all_ages"],
                                                          r["table_2_under_90"], r["difference"],
                                                          r["controlled_in_difference"],
                                                          "**yes**" if r["leak"] else ""))
    leaks = [r for r in sens if r["leak"]]
    one = [r for r in leaks if r["difference"] == 1]
    md += ["", "%d cells pass in both tables and differ by fewer than %d patients; in %d of them the "
           "difference is a single person, whose outcome is the difference in the controlled column."
           % (len(leaks), O.THRESHOLD, len(one))]
    md += ["", "## C · Every age cut-off, by town and sex", "",
           "Pairs 'aged c and over' / 'aged c+1 and over' where both cells pass the rule and the difference "
           "is 1 to %d patients: **%d pairs**, of which **%d** isolate one person."
           % (O.THRESHOLD - 1, len(search), sum(1 for s in search if s["difference"] == 1))]
    if search:
        s = search[0]
        md += ["", "Example: %s, %s: aged %d+ is %d patients, aged %d+ is %d. The difference is %d patient(s), "
               "%d controlled." % (s["town"], s["sex"], s["cut"], s["n_ge_c"], s["cut"] + 1, s["n_ge_c1"],
                                   s["difference"], s["controlled_in_difference"])]
    md += ["", "None of this is caught by checking each output alone. It is caught by the cumulative release "
           "register (`attacks/release_register.py`, `outputs/wp3_release_register.md`)."]
    W.write_text(os.path.join(W.C.OUTPUTS, "wp3_differencing.md"), "\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
