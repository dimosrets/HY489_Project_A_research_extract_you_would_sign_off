#!/usr/bin/env python3
"""WP3 · The cumulative release register, and the check it makes on every new output.

    python3 attacks/release_register.py

Every output that leaves the hospital during the project is entered here:
what it was, when, to whom, and, for the custodians only, exactly which
patients stand behind every number in it. Before a new output goes out, every
one of its cells is compared with every cell already released:

  - two cells with the same definition (the same class in two releases), or
  - a cell whose patients are a subset of another's (a table of 'under 90'
    inside a table of 'all ages', a town inside its town group)

and the patients in the difference are looked at as if the difference were a
cell of its own. If that difference has fewer than THRESHOLD patients, or they
all have the same outcome, the new cell is blocked (X1 in the output rule),
unless the difference is itself a cell that has already been published (then
the subtraction teaches nothing new).

A blocked cell in a table is suppressed and the check runs again, which is
complementary suppression across outputs. A microdata release with a blocked
cell is refused as a whole: rows cannot be half-released.

What the check does not catch: differences of a union of three or more
outputs, and bounds from linear programming (Week 10). The register makes
those possible to audit later, because it keeps the patient sets.

The script replays the project's likely sequence of outputs, first with the
primary rule only and then with the register, and writes:

  attacks/register/release_register.json   the register with patient sets
                                           (custodians only, never released)
  outputs/wp3_release_register.md          the register as the custodians
                                           would show it to an auditor, and
                                           what it caught
"""

from __future__ import annotations

import itertools
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wp3common as W  # noqa: E402
import output_rule as O  # noqa: E402
import differencing as D  # noqa: E402

H = W.H
REGISTER_JSON = os.path.join(W.HERE, "register", "release_register.json")


# ----------------------------------------------------------------------
# cells
# ----------------------------------------------------------------------

# The date written on every register entry. It is the date of the scenario, not
# the day the script runs, so that running the script twice gives the same file.
SCENARIO_DATE = "2026-12-02"

class Cell:
    __slots__ = ("output", "label", "defn", "rids", "n", "controlled")

    def __init__(self, output, label, defn, rids, extract):
        self.output, self.label, self.defn = output, label, defn
        self.rids = frozenset(rids)
        self.n = len(self.rids)
        self.controlled = sum(int(extract[r]["controlled"]) for r in self.rids)


def _domain(q, level):
    if q == "age":
        return sorted({H.gen_age(a, level) for a in range(W.C.MIN_AGE, 111)})
    if q == "sex":
        return sorted({H.gen_sex(s, level) for s in ("F", "M")})
    return sorted({H.gen_town(t, level) for t in W.C.TOWN_GROUP})


def microdata_cells(version: W.Version, extract):
    """Every class of the release, and every coarser cell a researcher can add up from it.

    Empty classes are kept: a class that exists in one release and is empty
    in another is exactly what differencing finds.
    """
    cells = []
    ranges = {q: range(version.levels[q], len(H.LEVEL_NAMES[q])) for q in H.QIS}
    for lv in itertools.product(*(ranges[q] for q in H.QIS)):
        levels = dict(zip(H.QIS, lv))
        groups = {}
        for rid in version.truth:
            groups.setdefault(H.generalise_row(extract[rid], levels), []).append(rid)
        for key in itertools.product(*(_domain(q, levels[q]) for q in H.QIS)):
            label = "age=%s, sex=%s, town=%s" % key
            cells.append(Cell(version.name, label, ("microdata", lv, key), groups.get(key, []), extract))
    return cells


def table_cells(name, tab, extract):
    return [Cell(name, "%s %s" % k, ("table", name, k), v[2], extract) for k, v in tab.items()]


# ----------------------------------------------------------------------
# the register
# ----------------------------------------------------------------------
class Register:
    def __init__(self):
        self.entries = []          # dicts: id, date, recipient, kind, description, decision, cells
        self.cells = []            # every published Cell

    def published_sets(self, extra=()):
        return {c.rids for c in itertools.chain(self.cells, extra) if c.n}

    def compare(self, new_cells):
        """Findings for the new cells against everything in the register."""
        findings = []
        published = self.published_sets(new_cells)
        for nc in new_cells:
            for oc in self.cells:
                diffs = []
                if nc.defn[0] == oc.defn[0] == "microdata" and nc.defn[1:] == oc.defn[1:]:
                    diffs = [nc.rids - oc.rids, oc.rids - nc.rids]
                elif nc.n and oc.n and nc.rids < oc.rids:
                    diffs = [oc.rids - nc.rids]
                elif nc.n and oc.n and oc.rids < nc.rids:
                    diffs = [nc.rids - oc.rids]
                for d in diffs:
                    if not d or d in published:
                        continue
                    n = len(d)
                    c = sum(int(W_EXTRACT[r]["controlled"]) for r in d)
                    why = []
                    if n < O.THRESHOLD:
                        why.append("%d patient%s" % (n, "" if n == 1 else "s"))
                    if c == 0 or c == n:
                        why.append("all %s" % ("controlled" if c == n else "uncontrolled"))
                    if why:
                        findings.append({"new": nc, "old": oc, "n": n, "controlled": c, "why": ", ".join(why),
                                         "d": d})
        return findings

    def submit(self, name, kind, description, recipient, cells, use_register=True):
        """Primary rule, then (optionally) the register. Returns the entry."""
        entry = {"id": "OUT-%02d" % (len(self.entries) + 1), "date": SCENARIO_DATE, "name": name,
                 "recipient": recipient, "kind": kind, "description": description,
                 "primary_suppressed": [], "register_blocked": [], "findings": []}
        if kind == "table":
            keep = []
            for c in cells:
                if O.check_cell(c.n, c.controlled):
                    entry["primary_suppressed"].append(c.label)
                else:
                    keep.append(c)
            cells = keep
        if use_register:
            while True:
                found = self.compare(cells)
                if not found:
                    break
                seen = {tuple(sorted(x["rids"])) for x in entry["findings"]}
                for f in found:
                    k = tuple(sorted(f["d"]))
                    if k in seen:
                        continue          # the same patients, reached through another cell
                    seen.add(k)
                    entry["findings"].append({"new_cell": f["new"].label,
                                              "against": "%s: %s" % (f["old"].output, f["old"].label),
                                              "difference_n": f["n"], "difference_controlled": f["controlled"],
                                              "why": f["why"], "rids": list(k)})
                if kind == "microdata":
                    entry["decision"] = "REFUSED"
                    entry["register_blocked"] = ["%d cells" % len({f["new"].label for f in found})]
                    entry["cells_published"] = "0 rows"
                    self.entries.append(entry)
                    return entry
                blocked = {id(f["new"]) for f in found}
                entry["register_blocked"] += [c.label for c in cells if id(c) in blocked]
                cells = [c for c in cells if id(c) not in blocked]
        entry["decision"] = "APPROVED" if not (entry["primary_suppressed"] or entry["register_blocked"]) \
            else "APPROVED with suppression"
        entry["cells_published"] = (sum(1 for c in cells if c.n) if kind == "table"
                                    else "%d rows" % max(c.n for c in cells))
        self.entries.append(entry)
        self.cells += cells
        return entry

    def save(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        out = []
        for e in self.entries:
            e = dict(e)
            e["cells"] = [{"label": c.label, "n": c.n, "controlled": c.controlled, "rids": sorted(c.rids)}
                          for c in self.cells if c.output == e["name"] and c.n]
            out.append(e)
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(out, fh, indent=2, ensure_ascii=False)


W_EXTRACT = {}


# ----------------------------------------------------------------------
# the replay
# ----------------------------------------------------------------------
def main():
    extract_rows = W.load_extract()
    W_EXTRACT.update({r["rid"]: r for r in extract_rows})
    rel = {v.name: v for v in W.all_versions()}
    if "R-k10" not in rel or "R-k5-l2" not in rel:
        sys.exit("The replay uses R-k10 and R-k5-l2. Run release/build_releases.py first.")

    t1 = D.table(extract_rows, lambda r: True)
    t2 = D.table(extract_rows, lambda r: int(r["age"]) < 90)
    seq = [
        ("R-k10", "microdata", "candidate release R-k10 (age 18-59/60+, sex, town group)",
         lambda: microdata_cells(rel["R-k10"], W_EXTRACT)),
        ("T1 town x sex", "table", "paper, Table 2: % controlled by town and sex, all ages",
         lambda: table_cells("T1 town x sex", t1, W_EXTRACT)),
        ("T2 town x sex <90", "table", "reviewer's sensitivity analysis: the same table without patients aged 90+",
         lambda: table_cells("T2 town x sex <90", t2, W_EXTRACT)),
        ("R-k5-l2", "microdata", "follow-up request: the four age bands (R-k5-l2)",
         lambda: microdata_cells(rel["R-k5-l2"], W_EXTRACT)),
    ]

    # 1 · primary rule only
    plain = Register()
    plain_rows = []
    for name, kind, desc, mk in seq:
        before = list(plain.cells)
        e = plain.submit(name, kind, desc, "research team", mk(), use_register=False)
        new = [c for c in plain.cells if c.output == name]
        probe = Register()
        probe.cells = before
        found = probe.compare(new)
        cells_hit = {id(f["new"]) for f in found}
        exposed = set()
        for f in found:
            exposed |= f["d"]
        plain_rows.append({"id": e["id"], "output": name, "decision": e["decision"],
                           "leaks_against_earlier": len(cells_hit), "patients_exposed": len(exposed)})

    # 2 · primary rule and the register
    reg = Register()
    for name, kind, desc, mk in seq:
        reg.submit(name, kind, desc, "research team (PI)", mk(), use_register=True)
    reg.save(REGISTER_JSON)

    md = ["# WP3 · Cumulative release register", "",
          "Replay of the outputs the researchers are likely to take out, in order. Code and definitions: "
          "`attacks/release_register.py`; the rule: `attacks/OUTPUT_RULE.md`. The full register with the "
          "patients behind every cell is `attacks/register/release_register.json` and stays with the custodians.",
          "", "## 1 · With the primary output rule only", "",
          "| id | output | decision | cells whose difference with an earlier output discloses | patients exposed |",
          "|---|---|---|---|---|"]
    md += ["| %s | %s | %s | %d | %d |" % (r["id"], r["output"], r["decision"], r["leaks_against_earlier"],
                                         r["patients_exposed"]) for r in plain_rows]
    md += ["", "Every output passes on its own. Taken together they expose the patients in the last column.",
           "", "## 2 · With the register", "",
           "| id | output | kind | description | decision | suppressed by primary rule | blocked by register | published |",
           "|---|---|---|---|---|---|---|---|"]
    for e in reg.entries:
        md.append("| %s | %s | %s | %s | **%s** | %s | %s | %s |" % (
            e["id"], e["name"], e["kind"], e["description"], e["decision"],
            ", ".join(e["primary_suppressed"]) or "–", ", ".join(e["register_blocked"]) or "–",
            e["cells_published"]))
    md += ["", "## What the register caught", ""]
    for e in reg.entries:
        if not e["findings"]:
            continue
        md += ["**%s · %s**" % (e["id"], e["name"]), "",
               "| new cell | against | difference (patients) | of which controlled | why |", "|---|---|---|---|---|"]
        for f in e["findings"]:
            md.append("| %s | %s | %d | %d | %s |" % (f["new_cell"], f["against"], f["difference_n"],
                                                     f["difference_controlled"], f["why"]))
        md.append("")
    md += ["Reading it: a T1 cell blocked against R-k10 is complementary suppression across outputs (the "
           "suppressed cell could be recovered from the release's town-group total). T2 cells are the 90+ "
           "differencing attack. R-k5-l2 is refused because, next to R-k10, it shows that every woman aged "
           "60–79 in the large towns has uncontrolled blood pressure."]
    W.write_text(os.path.join(W.C.OUTPUTS, "wp3_release_register.md"), "\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
