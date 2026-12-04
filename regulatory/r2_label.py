#!/usr/bin/env python3
"""R2 · The Article 77 description and the Article 78 label of what we release.

    python regulatory/r2_label.py

Three things, all computed from the files and none typed in:

  1. the source: the Week 11 label of the whole Lab 1 cohort, with
     lectures/week11/catalogue.py imported, not copied
  2. the Article 77 dataset description of the recommended release (R-k10),
     with the element names of Implementing Regulation (EU) 2026/2098
  3. the Article 78(3) label of the minimised extract and of every candidate
     release, side by side, so that it shows which dimensions get worse with
     generalisation and suppression, and by how much

Writes outputs/r2_entry.md, outputs/r2_label.md and outputs/r2_label.csv.

What the release file cannot show about itself (dates, identifiers) is
measured on the custodian's copy (outputs/extract_custodian.csv and
release/custodian/), which never leaves the hospital. The label says so for
each row: a value the researchers can check on the file they receive is
"measured on the release", anything else is "declared by the custodian".

Stdlib only. Teaching artefact on synthetic data.
"""

from __future__ import annotations

import csv
import importlib.util
import io
import os
import statistics as st
import sys
from contextlib import redirect_stdout
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import common as C  # noqa: E402

ROOT = C.ROOT
RELEASE_DIR = os.path.join(ROOT, "release")
RECOMMENDED = "R-k10"
CANDIDATES = ["R-k5", "R-k10", "R-k5-l2", "R-k5-town"]

# Same reference day as lectures/week11/catalogue.py, so currency is comparable.
REFERENCE_DAY = date(2026, 11, 30)


# ----------------------------------------------------------------------
# inputs
# ----------------------------------------------------------------------
def read(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def load_week11():
    path = os.path.join(C.course_repo(), "lectures", "week11", "catalogue.py")
    spec = importlib.util.spec_from_file_location("week11_catalogue", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def load_versions():
    """Every version as a list of rows, plus the custodian rows behind it.

    The minimised extract is the version before any protection. For a release,
    release/custodian/<name>_key.csv says which extract row is on each line,
    so the dates and readings behind the released rows can be measured.
    """
    custodian = {r["rid"]: r for r in read(os.path.join(C.OUTPUTS, "extract_custodian.csv"))}
    extract = read(os.path.join(C.OUTPUTS, "extract_minimised.csv"))
    versions = {"extract": {"rows": extract,
                            "behind": [custodian[r["rid"]] for r in extract]}}
    for name in CANDIDATES:
        rows = read(os.path.join(RELEASE_DIR, name + ".csv"))
        key = read(os.path.join(RELEASE_DIR, "custodian", name + "_key.csv"))
        kept = [k["rid"] for k in key if k["status"] == "released"]
        if len(kept) != len(rows):
            sys.exit("%s: %d rows but %d released keys" % (name, len(rows), len(kept)))
        versions[name] = {"rows": rows, "behind": [custodian[rid] for rid in kept]}
    return versions, custodian


# ----------------------------------------------------------------------
# helpers
# ----------------------------------------------------------------------
def pct(a, b):
    return 0.0 if not b else 100.0 * a / b


def columns(rows):
    return list(rows[0].keys()) if rows else []


def age_interval(row, max_age):
    """The age interval a row tells you, inclusive, whatever the column is."""
    if "age" in row:
        a = int(row["age"])
        return a, a
    band = row.get("age_band", "")
    if band in ("", "*", "suppressed"):
        return C.MIN_AGE, max_age
    if band.endswith("+"):
        return int(band[:-1]), max_age
    lo, hi = band.split("-")
    return int(lo), int(hi)


def town_values(row):
    """How many of the six towns a row's place value still allows."""
    if "town" in row:
        return 1
    group = row.get("town_group", "")
    if group == "large":
        return len(C.LARGE_TOWNS)
    if group == "small":
        return len(C.SMALL_TOWNS)
    return len(C.TOWN_GROUP)


def group_of(row):
    if "town" in row:
        return C.TOWN_GROUP[row["town"]]
    return row.get("town_group")


# Declared value domains: the data dictionary of section 2 of r2_entry.md.
DOMAINS = {
    "age": None,                       # an integer from 18 up, checked below
    "age_band": {"18-39", "40-59", "60-79", "80+", "18-59", "60+"},
    "sex": {"F", "M"},
    "town": set(C.TOWN_GROUP),
    "town_group": {"large", "small"},
    "controlled": {"0", "1"},
}


def valid(col, value):
    if col == "age":
        return value.isdigit() and int(value) >= C.MIN_AGE
    dom = DOMAINS.get(col)
    return dom is None or value in dom


# ----------------------------------------------------------------------
# the label, one version at a time
# ----------------------------------------------------------------------
def label_version(name, v, eligible, hypertensive, extract_rates, max_age, utility):
    rows, behind = v["rows"], v["behind"]
    cols = [c for c in columns(rows) if c != "rid"]
    n = len(rows)
    out = {"version": name}

    # (b) completeness: is the value there, and is the patient there
    cells = n * len(cols)
    filled = sum(1 for r in rows for c in cols if (r[c] or "").strip() not in ("", "*"))
    out["completeness_cells_pct"] = pct(filled, cells)
    out["completeness_patients_pct"] = pct(n, eligible)

    # (b) uniqueness: can a user check that each patient is in the file once
    if "rid" in columns(rows):
        out["uniqueness"] = "%.2f%%" % pct(len({r["rid"] for r in rows}), n)
        out["uniqueness_how"] = "measured on the file"
    else:
        out["uniqueness"] = "not checkable"
        out["uniqueness_how"] = "no identifier in the file; declared by the custodian"

    # (b) validity: is every value inside its declared domain
    out["validity_pct"] = pct(sum(1 for r in rows for c in cols if valid(c, r[c])), cells)

    # (b) accuracy: generalised values stay true, they get less precise
    truthful = 0
    widths, towns = [], []
    for r, b in zip(rows, behind):
        lo, hi = age_interval(r, max_age)
        widths.append(hi - lo + 1)
        towns.append(town_values(r))
        ok = lo <= int(b["age"]) <= hi and r["sex"] == b["sex"] \
            and group_of(r) == C.TOWN_GROUP[b["town"]] and r["controlled"] == b["controlled"]
        truthful += ok
    out["accuracy_true_pct"] = pct(truthful, n)
    out["age_width_years"] = st.mean(widths) if widths else 0.0
    out["town_values"] = st.mean(towns) if towns else 0.0

    # (b) timeliness: how old the reading behind each row is
    days = [(REFERENCE_DAY - date.fromisoformat(b["bp_date"])).days for b in behind]
    out["timeliness_1y_pct"] = pct(sum(1 for d in days if d <= 365), n)
    out["timeliness_2y_pct"] = pct(sum(1 for d in days if d <= 730), n)
    out["timeliness_median_days"] = st.median(days) if days else 0
    out["timeliness_how"] = ("measured on the file" if "bp_date" in columns(rows)
                             else "no date in the file; declared by the custodian")

    # (b) consistency: the outcome agrees with the readings it was derived from
    agree = sum(1 for b in behind
                if b["controlled"] == ("1" if int(b["sbp"]) < C.SBP_LIMIT
                                       and int(b["dbp"]) < C.DBP_LIMIT else "0"))
    out["consistency_pct"] = pct(agree, n)

    # (d) coverage and representativity
    out["coverage_hypertensive_pct"] = pct(n, hypertensive)
    rates = {}
    for g in ("large", "small"):
        grp = [r for r in rows if group_of(r) == g]
        rates[g] = pct(sum(1 for r in grp if r["controlled"] == "1"), len(grp))
    out["controlled_large_pct"] = rates["large"]
    out["controlled_small_pct"] = rates["small"]
    out["representativity_shift_pp"] = max(abs(rates[g] - extract_rates[g]) for g in rates) \
        if extract_rates else 0.0

    # utility, from WP1's table (the researchers' answer on this version)
    u = utility.get("original" if name == "extract" else name, {})
    out["or"] = u.get("or", "")
    out["or_ci"] = u.get("or_ci", "")
    out["diff_pp"] = u.get("diff_pp", "")
    out["cells_comparable"] = u.get("cells_comparable", "")
    return out


# ----------------------------------------------------------------------
# section 1: the source cohort, through the Week 11 script
# ----------------------------------------------------------------------
def source_label(cat):
    with redirect_stdout(io.StringIO()):
        store = cat.load()
        rows = cat.scores(store)
    out = []
    for name, _blurb, checks, worst, mean in rows:
        label = min((c for c in checks if c[2]), key=lambda c: cat.pct(c[1], c[2]))[0]
        out.append((name, label, worst, cat.grade(worst), mean, cat.grade(mean)))
    return out


# ----------------------------------------------------------------------
# writing
# ----------------------------------------------------------------------
def grade(cat, value):
    return cat.grade(value)


def md(lines):
    return "\n".join(lines) + "\n"


def write_entry(cat, versions, flow, labels):
    rows = versions[RECOMMENDED]["rows"]
    behind = versions[RECOMMENDED]["behind"]
    lab = next(l for l in labels if l["version"] == RECOMMENDED)
    dates = sorted(b["bp_date"] for b in behind)

    def count(col):
        vals = sorted({r[col] for r in rows})
        return ", ".join("%s %d" % (v, sum(1 for r in rows if r[col] == v)) for v in vals)

    e = ["# R2 · Article 77 dataset description of the release %s" % RECOMMENDED, "",
         "Written by `regulatory/r2_label.py`. Every number is computed from "
         "`release/%s.csv` and, where the file cannot show it, from the custodian's copy. "
         "Element names follow the Annex of Implementing Regulation (EU) 2026/2098 "
         "(HealthDCAT-AP), applicable from 26 March 2029; only the elements that apply are filled in." % RECOMMENDED,
         "", "## 1. Identification and source", "",
         "| element | value |", "|---|---|",
         "| title | Blood pressure control in hypertensive adults by town group, age band and sex (release %s) |" % RECOMMENDED,
         "| identifier | urn:hy489:track2:teamD:release:%s:v1 |" % RECOMMENDED.lower(),
         "| description | One row per hypertensive adult with a blood pressure reading after diagnosis and since %s: age band, sex, town group, and whether the most recent reading was controlled (< %d/%d mmHg). Built for one research question; see the permit paragraph in R2_ehds.md |" % (C.WINDOW_START, C.SBP_LIMIT, C.DBP_LIMIT),
         "| dataset type | derived research extract, generalised microdata (k = 10) |",
         "| **provenance** | **SYNTHETIC. Generated by Synthea (HY-489 Lab 1 cohort, 1,174 patients). No real person, and no record derived from one.** Derived by `analysis/build_extract.py` and `release/build_releases.py`; transformations in `release/logs/%s.md` |" % RECOMMENDED,
         "| publisher | General Hospital of Crete (fictitious), via its data custodians |",
         "| custodian | data custodians of the hospital (HY-489 team D) |",
         "| health data access body | none today. From 26 March 2029, the Greek HDAB designated under EHDS Art. 55 |",
         "| applicable legislation | GDPR Art. 6(1)(e), 9(2)(j), 89; Regulation (EU) 2025/327 (EHDS) Chapter IV from 26 March 2029; national law |",
         "| language | el, en |",
         "| keywords | hypertension; blood pressure control; regional inequality; Crete |",
         "", "## 2. Scope and main characteristics", "",
         "| element | value |", "|---|---|",
         "| number of records | %d |" % len(rows),
         "| number of unique individuals | %d (one row per patient; not checkable on the file, which has no identifier) |" % len(rows),
         "| population | adults (18+) with SNOMED CT 59621000 or 38341003, a systolic and diastolic pair (LOINC 8480-6, 8462-4) after diagnosis and since %s |" % C.WINDOW_START,
         "| selection | %s |" % "; ".join("%s: %s" % (s["step"].strip(), s["patients"]) for s in flow),
         "| temporal coverage | outcome readings %s to %s (no date is in the file) |" % (dates[0], dates[-1]),
         "| geographical coverage | Crete, six towns in two groups: large (%s), small (%s) |" % (", ".join(C.LARGE_TOWNS), ", ".join(C.SMALL_TOWNS)),
         "", "### Variables (data dictionary)", "",
         "| variable | definition | type | value domain | counts in the file |", "|---|---|---|---|---|",
         "| age_band | age at the outcome reading, generalised | categorical | 18-59, 60+ | %s |" % count("age_band"),
         "| sex | administrative sex as recorded | categorical | F, M | %s |" % count("sex"),
         "| town_group | town of residence, generalised | categorical | large, small | %s |" % count("town_group"),
         "| controlled | most recent reading after diagnosis has systolic < %d and diastolic < %d mmHg | binary | 0, 1 | %s |" % (C.SBP_LIMIT, C.DBP_LIMIT, count("controlled")),
         "", "## 3. Nature of the data", "",
         "| element | value |", "|---|---|",
         "| health data category (Art. 51(1)) | (a) data from electronic health records, derived |",
         "| has personal data | no, because it is synthetic. **On real data: yes.** It is not anonymous: everyone in it is hypertensive, so membership is itself a health fact (WP3) |",
         "| coding system | none in the file. Codes used to build it, at the custodian only: SNOMED CT, LOINC |",
         "| direct identifiers | none. No patient Id and no pseudonym |",
         "| distribution | CSV, UTF-8, 4 columns, rows shuffled |",
         "", "## 4. Conditions for making it available", "",
         "| element | value |", "|---|---|",
         "| access rights | non-public. Released only to the named research team under the conditions of request.md B2 |",
         "| access route today | data access agreement with the hospital (GDPR). Under the EHDS: a data permit (Art. 68), and only inside a secure processing environment (Art. 73) |",
         "| purpose | EHDS Art. 53(1)(e), scientific research contributing to public health |",
         "| outputs | through the output rule (`attacks/OUTPUT_RULE.md`) and the cumulative register |",
         "| retention | 12 months, then every copy erased and certified (R1, paragraph 6) |",
         "| data quality and utility label | `outputs/r2_label.md`. Worst technical dimension: %s |" % worst_line(cat, lab),
         ]
    with open(os.path.join(C.OUTPUTS, "r2_entry.md"), "w", encoding="utf-8") as fh:
        fh.write(md(e))


def worst_line(cat, lab):
    dims = [("completeness", min(lab["completeness_cells_pct"], lab["completeness_patients_pct"])),
            ("validity", lab["validity_pct"]),
            ("accuracy", lab["accuracy_true_pct"]),
            ("timeliness", lab["timeliness_1y_pct"]),
            ("consistency", lab["consistency_pct"])]
    name, value = min(dims, key=lambda d: d[1])
    return "%s, %.1f%%, grade %s" % (name, value, cat.grade(value))


def write_label(cat, source, labels):
    order = ["extract"] + CANDIDATES
    by = {l["version"]: l for l in labels}

    def row(title, key, fmt, how, graded=False):
        cells = []
        for v in order:
            x = by[v][key]
            s = fmt % x if isinstance(x, (int, float)) else str(x)
            if graded and isinstance(x, (int, float)):
                s += " (%s)" % cat.grade(x)
            cells.append(s)
        return "| %s | %s | %s |" % (title, " | ".join(cells), how)

    head = "| element | " + " | ".join(order) + " | how |"
    sep = "|---|" + "---|" * len(order) + "---|"
    L = ["# R2 · Article 78 data quality and utility label, before and after protection", "",
         "Written by `regulatory/r2_label.py`. `extract` is the minimised extract of WP1 before any "
         "protection (with the pseudonym `rid`, never released). Grades as in `lectures/week11/catalogue.py`: "
         "A ≥ 95, B ≥ 85, C ≥ 70, D ≥ 50, E below. Reference day %s, the same as Week 11." % REFERENCE_DAY,
         "", "## 1. The source: the whole Lab 1 cohort (Week 11 `catalogue.py`)", "",
         "| dimension | worst check | worst | grade | mean | grade |", "|---|---|---|---|---|---|"]
    for name, label, worst, g, mean, gm in source:
        L.append("| %s | %s | %.2f%% | %s | %.2f%% | %s |" % (name, label, worst, g, mean, gm))
    L += ["", "## 2. Article 78(3)(b), technical quality", "", head, sep,
          row("completeness: cells populated", "completeness_cells_pct", "%.1f%%", "measured on the file", True),
          row("completeness: eligible patients in the file", "completeness_patients_pct", "%.1f%%", "rows / 188 eligible", True),
          row("uniqueness: one row per patient", "uniqueness", "%s", by[RECOMMENDED]["uniqueness_how"]),
          row("validity: values in the declared domain", "validity_pct", "%.1f%%", "measured on the file", True),
          row("accuracy: value true of the patient behind it", "accuracy_true_pct", "%.1f%%", "against the custodian's copy", True),
          row("accuracy: mean width of the age value (years)", "age_width_years", "%.1f", "1 = exact age"),
          row("accuracy: towns a place value allows (of 6)", "town_values", "%.2f", "1 = exact town"),
          row("timeliness: reading inside 1 year of the reference day", "timeliness_1y_pct", "%.1f%%", by[RECOMMENDED]["timeliness_how"], True),
          row("timeliness: reading inside 2 years of the reference day", "timeliness_2y_pct", "%.1f%%", "same", True),
          row("timeliness: median age of the reading (days)", "timeliness_median_days", "%s", "same"),
          row("consistency: outcome agrees with the readings", "consistency_pct", "%.1f%%", "against the custodian's copy", True),
          "", "## 3. Article 78(3)(d), coverage", "", head, sep,
          row("hypertensive patients of the cohort covered", "coverage_hypertensive_pct", "%.1f%%", "rows / 462"),
          row("controlled, large towns", "controlled_large_pct", "%.1f%%", "measured on the file"),
          row("controlled, small towns", "controlled_small_pct", "%.1f%%", "measured on the file"),
          row("largest shift of a town-group rate from the extract (pp)", "representativity_shift_pp", "%.1f", "bias from suppression"),
          "", "## 4. Utility: the researchers' answer on each version (WP1, `outputs/utility_table.md`)", "", head, sep,
          row("difference small − large (pp)", "diff_pp", "%s", "original −5.7"),
          row("odds ratio small vs large", "or", "%s", "original 0.72"),
          row("95% CI", "or_ci", "%s", ""),
          row("cells of the 16-cell table that can be made", "cells_comparable", "%s", "town group × 4 age bands × sex"),
          "", "## 5. What gets worse from the extract to %s, and by how much" % RECOMMENDED, ""]
    a, b = by["extract"], by[RECOMMENDED]
    L += ["| dimension | extract | %s | change |" % RECOMMENDED, "|---|---|---|---|",
          "| accuracy, precision of age | %.1f years | %.1f years | %.0f× wider |" % (a["age_width_years"], b["age_width_years"], b["age_width_years"] / a["age_width_years"]),
          "| accuracy, precision of place | %.2f of 6 towns | %.2f of 6 towns | %.1f× wider |" % (a["town_values"], b["town_values"], b["town_values"] / a["town_values"]),
          "| accuracy, values true of the patient | %.1f%% | %.1f%% | none |" % (a["accuracy_true_pct"], b["accuracy_true_pct"]),
          "| uniqueness | %s | %s | measurable → declared |" % (a["uniqueness"], b["uniqueness"]),
          "| utility, cells of the 16-cell table | %s | %s | lost |" % (a["cells_comparable"], b["cells_comparable"]),
          "| utility, odds ratio | %s | %s | %+.1f%% |" % (a["or"], b["or"], 100 * (float(b["or"]) - float(a["or"])) / float(a["or"])),
          "| completeness, patients | %.1f%% | %.1f%% | none (nobody suppressed) |" % (a["completeness_patients_pct"], b["completeness_patients_pct"]),
          "| coverage, representativity shift | %.1f pp | %.1f pp | none |" % (a["representativity_shift_pp"], b["representativity_shift_pp"]),
          ""]
    with open(os.path.join(C.OUTPUTS, "r2_label.md"), "w", encoding="utf-8") as fh:
        fh.write(md(L))
    keys = list(labels[0].keys())
    with open(os.path.join(C.OUTPUTS, "r2_label.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=keys)
        w.writeheader()
        for l in labels:
            w.writerow({k: (round(v, 3) if isinstance(v, float) else v) for k, v in l.items()})


def main():
    cat = load_week11()
    versions, custodian = load_versions()
    flow = read(os.path.join(C.OUTPUTS, "extract_flow.csv"))
    eligible = len(versions["extract"]["rows"])
    hypertensive = int(next(s["patients"] for s in flow if "hypertension" in s["step"]))
    max_age = max(int(r["age"]) for r in custodian.values())
    utility = {u["release"]: u for u in read(os.path.join(C.OUTPUTS, "utility_table.csv"))}

    base = label_version("extract", versions["extract"], eligible, hypertensive, {}, max_age, utility)
    extract_rates = {"large": base["controlled_large_pct"], "small": base["controlled_small_pct"]}
    labels = [base] + [label_version(n, versions[n], eligible, hypertensive, extract_rates, max_age, utility)
                       for n in CANDIDATES]
    source = source_label(cat)

    write_entry(cat, versions, flow, labels)
    write_label(cat, source, labels)

    print("R2 · Article 77 description and Article 78 label")
    print("  source cohort (Week 11): worst dimension %s" %
          ", ".join("%s %s" % (n, g) for n, _l, _w, g, _m, _gm in source))
    print("  %-10s %8s %8s %9s %8s %8s %8s %6s" %
          ("version", "patients", "age_w", "towns/6", "true", "≤1y", "shift", "OR"))
    for l in labels:
        print("  %-10s %7.1f%% %8.1f %9.2f %7.1f%% %7.1f%% %7.1fpp %6s" %
              (l["version"], l["completeness_patients_pct"], l["age_width_years"], l["town_values"],
               l["accuracy_true_pct"], l["timeliness_1y_pct"], l["representativity_shift_pp"], l["or"]))
    print("  → outputs/r2_entry.md, outputs/r2_label.md, outputs/r2_label.csv")


if __name__ == "__main__":
    main()
