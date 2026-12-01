#!/usr/bin/env python3
"""WP2 · Build the candidate releases from the minimised extract.

    python3 release/build_releases.py

Input:  outputs/extract_minimised.csv  (from analysis/build_extract.py, WP1)

Output:
  release/R-k5.csv, R-k10.csv, R-k5-l2.csv     the candidates, no rid, rows shuffled
  release/logs/<name>.md and .json             what each one generalised and suppressed
  release/custodian/<name>_key.csv             line of the release -> rid, plus the
                                               suppressed rids. For WP3 to score the
                                               attacks. NEVER leaves the hospital
  outputs/wp2_uniqueness_before.md             risk before any protection
  outputs/wp2_lattice.md                       every generalisation we allow, with its k
  outputs/wp2_risk_table.md / .csv             risk of every candidate side by side

How a candidate is made (full-domain generalisation + record suppression,
the same idea as lectures/week08/anonymise.py):
  1. pick one level per quasi-identifier (a node of the lattice)
  2. generalise every row to that node
  3. drop every class with fewer than k rows (or fewer than l distinct
     values of `controlled`, for the l-diverse candidate)
  4. if more than MAX_SUPPRESS of the rows were dropped, the node is out
  5. of the nodes left, keep the one with the lowest cost (below)
"""

from __future__ import annotations

import csv
import json
import os
import random
import sys
from collections import defaultdict
from itertools import product

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import common as C  # noqa: E402
import hierarchies as H  # noqa: E402
import measure as M  # noqa: E402

RELEASE_DIR = HERE
LOG_DIR = os.path.join(HERE, "logs")
KEY_DIR = os.path.join(HERE, "custodian")

SEED = 489             # for the row shuffle, so the files are reproducible
MAX_SUPPRESS = 0.10    # at most 10% of the patients may be dropped

# The candidates. `force` pins a quasi-identifier to a level.
CANDIDATES = [
    {"name": "R-k5", "k": 5, "l": 1,
     "why": "the usual minimum, the lowest k we would consider"},
    {"name": "R-k10", "k": 10, "l": 1,
     "why": "stricter, for the case the file ends up on the shared server"},
    {"name": "R-k5-l2", "k": 5, "l": 2,
     "why": "k = 5 and no class where everybody has the same outcome"},
    {"name": "R-k5-town", "k": 5, "l": 1, "force": {"town": 0},
     "why": "what it costs to keep the exact town (the by-town table)"},
]

# ----------------------------------------------------------------------
# which levels are allowed in a release, and what each one costs
# ----------------------------------------------------------------------
# Age finer than the analysis bands is never released: the analysis only uses
# the bands, so anything finer is extra information with no use (minimisation).
# The costs are our judgement of how much each level hurts the researchers'
# analysis, not a formula:
#   - age 18-59/60+ breaks the 4 bands of the descriptive table, and
#     suppressing age removes it from the model
#   - town -> regional unit loses only the split of the 3 Lasithi towns,
#     town group is exactly what the model needs, suppressing it kills the question
#   - suppressing sex removes it from both the table and the model
ALLOWED = {"age": [3, 4, 5], "sex": [0, 1], "town": [0, 1, 2, 3]}
COST = {
    "age": {3: 0, 4: 6, 5: 12},
    "sex": {0: 0, 1: 8},
    "town": {0: 0, 1: 1, 2: 2, 3: 12},
}
# Dropped patients also cost: 4% of the rows count as much as one level step.
# Suppression is not neutral, the dropped patients are the ones in rare
# combinations, so dropping them can bias the answer.
SUPPRESS_WEIGHT = 0.25   # per percentage point of rows dropped


def load_extract():
    path = os.path.join(C.OUTPUTS, "extract_minimised.csv")
    if not os.path.exists(path):
        sys.exit("%s not found. Run analysis/build_extract.py first (WP1)." % path)
    with open(path, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    for r in rows:
        r["age"] = int(r["age"])
        r["controlled"] = int(r["controlled"])
    return rows


def nodes():
    for a, s, t in product(ALLOWED["age"], ALLOWED["sex"], ALLOWED["town"]):
        yield {"age": a, "sex": s, "town": t}


def level_cost(levels):
    return sum(COST[q][levels[q]] for q in H.QIS)


def apply_node(rows, levels, k, l):
    """Generalise to `levels` and drop the classes that fail k or l."""
    cls = defaultdict(list)
    for r in rows:
        cls[H.generalise_row(r, levels)].append(r)
    kept, dropped, failed = [], [], []
    for key, members in cls.items():
        too_small = len(members) < k
        too_uniform = len(set(m["controlled"] for m in members)) < l
        if too_small or too_uniform:
            dropped += [(key, m) for m in members]
            failed.append({"class": list(key), "size": len(members),
                           "reason": "k" if too_small else "l"})
        else:
            kept += [(key, m) for m in members]
    return kept, dropped, failed


def search(rows, k, l, force=None):
    """Every allowed node that meets k and l within the budget, best first."""
    out = []
    for levels in nodes():
        if force and any(levels[q] != v for q, v in force.items()):
            continue
        kept, dropped, failed = apply_node(rows, levels, k, l)
        share = len(dropped) / len(rows)
        if share > MAX_SUPPRESS:
            continue
        cost = level_cost(levels) + SUPPRESS_WEIGHT * 100 * share
        out.append({"levels": levels, "cost": round(cost, 2), "kept": kept,
                    "dropped": dropped, "failed": failed})
    out.sort(key=lambda c: (c["cost"], len(c["dropped"])))
    return out


# ----------------------------------------------------------------------
# writing a release
# ----------------------------------------------------------------------
def release_columns(levels):
    """Column names, chosen so analysis/yardstick.py can read every release."""
    geo = {0: ["town"], 1: ["area", "town_group"], 2: ["town_group"], 3: ["town_group"]}[levels["town"]]
    return ["age_band", "sex"] + geo + ["controlled"]


def release_row(key, levels):
    age, sex, town = key
    row = {"age_band": age, "sex": sex}
    if levels["town"] == 0:
        row["town"] = town
    elif levels["town"] == 1:
        row["area"] = town
        row["town_group"] = H.RU_GROUP[town]
    else:
        row["town_group"] = town
    return row


def write_candidate(cand, best, rows, pop):
    name, levels = cand["name"], best["levels"]
    kept = list(best["kept"])
    random.Random(SEED).shuffle(kept)       # no order that leaks the source

    cols = release_columns(levels)
    with open(os.path.join(RELEASE_DIR, name + ".csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        for key, r in kept:
            out = release_row(key, levels)
            out["controlled"] = r["controlled"]
            w.writerow(out)

    # custodian key: release line i <-> rid. Suppressed patients at the end.
    with open(os.path.join(KEY_DIR, name + "_key.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["release_row", "rid", "status"])
        for i, (_, r) in enumerate(kept, start=1):
            w.writerow([i, r["rid"], "released"])
        for _, r in sorted(best["dropped"], key=lambda x: x[1]["rid"]):
            w.writerow(["", r["rid"], "suppressed"])

    before = M.risk([(H.generalise_row(r, levels), r["controlled"]) for r in rows], pop)
    after = M.risk([(key, r["controlled"]) for key, r in kept], pop)
    log = {
        "name": name,
        "settings": {"k": cand["k"], "l": cand["l"], "max_suppress": MAX_SUPPRESS,
                     "force": cand.get("force", {}), "why": cand["why"]},
        "levels": {q: H.LEVEL_NAMES[q][levels[q]] for q in H.QIS},
        "level_numbers": levels,
        "columns": cols,
        "rows_in": len(rows),
        "rows_released": len(kept),
        "rows_suppressed": len(best["dropped"]),
        "suppressed_classes": sorted(best["failed"], key=lambda f: (-f["size"], f["class"])),
        "cost": best["cost"],
        "risk_generalised_before_suppression": before,
        "risk_released": after,
    }
    return log


def log_markdown(log, alternatives):
    s, r0, r1 = log["settings"], log["risk_generalised_before_suppression"], log["risk_released"]
    L = ["# %s · log of transformations" % log["name"], "",
         "Built by `release/build_releases.py` from `outputs/extract_minimised.csv`.", "",
         "## Settings", "",
         "- k = %d, l = %d (distinct values of `controlled`), suppression budget %.0f%%"
         % (s["k"], s["l"], 100 * s["max_suppress"]),
         "- why this candidate: %s" % s["why"]]
    if s["force"]:
        L.append("- fixed by hand: %s" % ", ".join("%s at level %d" % kv for kv in s["force"].items()))
    L += ["", "## What was done, in order", "",
          "1. `rid` removed. No identifier or pseudonym in the release.",
          "2. Generalised: " + ", ".join("%s → %s" % kv for kv in log["levels"].items()) + ".",
          "3. Suppressed %d of %d patients (%.1f%%): every class that failed the rule, whole."
          % (log["rows_suppressed"], log["rows_in"], 100 * log["rows_suppressed"] / log["rows_in"]),
          "4. Rows shuffled (seed %d). Columns: `%s`." % (SEED, "`, `".join(log["columns"])),
          "", "## Classes suppressed", ""]
    if log["suppressed_classes"]:
        L += ["| class (age, sex, town) | patients | failed |", "|---|---|---|"]
        for f in log["suppressed_classes"]:
            L.append("| %s | %d | %s |" % (" / ".join(f["class"]), f["size"],
                                          "k" if f["reason"] == "k" else "l (all same outcome)"))
    else:
        L.append("None.")
    L += ["", "## Risk", "",
          "| | rows | classes | min k | in class < 5 | in class < 10 | homogeneous classes (rows) | max t | cohort crowd < 5 |",
          "|---|---|---|---|---|---|---|---|---|"]
    for label, r in (("generalised, before suppression", r0), ("released", r1)):
        L.append("| %s | %d | %d | %d | %d | %d | %d (%d) | %.3f | %d |"
                 % (label, r["rows"], r["classes"], r["min_k"], r["below_5"], r["below_10"],
                    r["homog_classes"], r["homog_rows"], r["max_t"], r["pop_below_5"]))
    L += ["", "## Other nodes that also met the rule (cheapest first)", "",
          "| generalisation | suppressed | cost |", "|---|---|---|"]
    for a in alternatives[:6]:
        L.append("| %s | %d | %.2f |" % (H.describe(a["levels"]), len(a["dropped"]), a["cost"]))
    L += ["", "This log is for the custodians. The list of suppressed classes says which "
          "rare combinations exist in the extract, so it does not go to the researchers."]
    return "\n".join(L) + "\n"


# ----------------------------------------------------------------------
# the tables for the report
# ----------------------------------------------------------------------
RISK_FIELDS = ["version", "generalisation", "rows", "suppressed", "classes", "min_k", "unique",
               "below_5", "below_10", "max_risk", "avg_risk", "min_l", "homog_classes",
               "homog_rows", "max_t", "pop_below_5"]


def risk_line(version, desc, r, suppressed):
    return {"version": version, "generalisation": desc, "suppressed": suppressed,
            **{f: r[f] for f in RISK_FIELDS if f in r}}


def md_table(lines, fields):
    out = ["| " + " | ".join(fields) + " |", "|" + "---|" * len(fields)]
    out += ["| " + " | ".join(str(x.get(f, "")) for f in fields) + " |" for x in lines]
    return "\n".join(out)


def uniqueness_before(rows):
    """Risk of the extract before protection, at a few levels of detail."""
    views = [
        ("exact age, sex, town", {"age": 0, "sex": 0, "town": 0}),
        ("5-year bands, sex, town", {"age": 1, "sex": 0, "town": 0}),
        ("10-year bands, sex, town", {"age": 2, "sex": 0, "town": 0}),
        ("analysis bands, sex, town", {"age": 3, "sex": 0, "town": 0}),
        ("analysis bands, sex, town group", {"age": 3, "sex": 0, "town": 2}),
        ("exact age, town (no sex)", {"age": 0, "sex": 1, "town": 0}),
        ("exact age, sex (no town)", {"age": 0, "sex": 0, "town": 3}),
    ]
    lines = []
    for label, lv in views:
        pop = M.population_counts(lv)
        r = M.risk([(H.generalise_row(x, lv), x["controlled"]) for x in rows], pop)
        lines.append(risk_line("extract", label, r, 0))
    fields = ["generalisation", "classes", "min_k", "unique", "below_5", "below_10",
              "max_risk", "avg_risk", "homog_classes", "homog_rows", "pop_below_5"]
    n = len(rows)
    md = ["# WP2 · Uniqueness of the minimised extract before any protection", "",
          "%d patients. Quasi-identifiers age, sex, town. `unique`, `below_5`, `below_10` "
          "count patients. `pop_below_5`: patients whose combination is shared by fewer than "
          "5 adults in the whole Lab 1 cohort (%d adults alive on %s)."
          % (n, len(M.cohort_adults()), M.POPULATION_DAY), "",
          md_table(lines, fields), ""]
    first = lines[0]
    md.append("On the extract as WP1 hands it over, %d of %d patients (%.0f%%) are unique on "
              "exact age, sex and town, and all %d are in a class smaller than 5."
              % (first["unique"], n, 100 * first["unique"] / n, first["below_5"]))
    return "\n".join(md) + "\n", lines


def lattice_table(rows):
    lines = []
    for lv in nodes():
        r = M.risk([(H.generalise_row(x, lv), x["controlled"]) for x in rows])
        lines.append({"age": H.AGE_LEVELS[lv["age"]], "sex": H.SEX_LEVELS[lv["sex"]],
                      "town": H.TOWN_LEVELS[lv["town"]], "cost": level_cost(lv),
                      "classes": r["classes"], "min_k": r["min_k"], "below_5": r["below_5"],
                      "below_10": r["below_10"], "homog_classes": r["homog_classes"],
                      "homog_rows": r["homog_rows"]})
    lines.sort(key=lambda x: (x["cost"], x["below_5"]))
    fields = ["age", "sex", "town", "cost", "classes", "min_k", "below_5", "below_10",
              "homog_classes", "homog_rows"]
    md = ["# WP2 · Every generalisation a release may use", "",
          "No suppression yet. `below_5` / `below_10` = patients that would have to be "
          "suppressed for k = 5 / k = 10 at that node. Cheapest first.", "",
          md_table(lines, fields)]
    return "\n".join(md) + "\n"


def main():
    rows = load_extract()
    for d in (LOG_DIR, KEY_DIR, C.OUTPUTS):
        os.makedirs(d, exist_ok=True)

    md, before_lines = uniqueness_before(rows)
    with open(os.path.join(C.OUTPUTS, "wp2_uniqueness_before.md"), "w", encoding="utf-8") as fh:
        fh.write(md)
    with open(os.path.join(C.OUTPUTS, "wp2_lattice.md"), "w", encoding="utf-8") as fh:
        fh.write(lattice_table(rows))
    print(md)

    table = [before_lines[0]]
    for cand in CANDIDATES:
        found = search(rows, cand["k"], cand["l"], cand.get("force"))
        if not found:
            print("  %-10s no node meets k=%d, l=%d within %.0f%% suppression"
                  % (cand["name"], cand["k"], cand["l"], 100 * MAX_SUPPRESS))
            continue
        best = found[0]
        pop = M.population_counts(best["levels"])
        log = write_candidate(cand, best, rows, pop)
        with open(os.path.join(LOG_DIR, cand["name"] + ".json"), "w", encoding="utf-8") as fh:
            json.dump(log, fh, indent=2, ensure_ascii=False)
        with open(os.path.join(LOG_DIR, cand["name"] + ".md"), "w", encoding="utf-8") as fh:
            fh.write(log_markdown(log, found))
        table.append(risk_line(cand["name"], H.describe(best["levels"]),
                               log["risk_released"], log["rows_suppressed"]))
        print("  %-10s %-60s suppressed %3d  min k %2d  homogeneous rows %3d"
              % (cand["name"], H.describe(best["levels"]), log["rows_suppressed"],
                 log["risk_released"]["min_k"], log["risk_released"]["homog_rows"]))

    with open(os.path.join(C.OUTPUTS, "wp2_risk_table.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=RISK_FIELDS)
        w.writeheader()
        w.writerows(table)
    with open(os.path.join(C.OUTPUTS, "wp2_risk_table.md"), "w", encoding="utf-8") as fh:
        fh.write("# WP2 · Risk of each candidate (structural, before WP3's attacks)\n\n"
                 + md_table(table, RISK_FIELDS) + "\n")
    print("\n  wrote release/*.csv, release/logs/, release/custodian/, outputs/wp2_*.md")


if __name__ == "__main__":
    main()
