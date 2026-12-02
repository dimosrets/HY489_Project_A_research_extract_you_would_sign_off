#!/usr/bin/env python3
"""WP3 · The output-checking rule, as code. The text of the rule is attacks/OUTPUT_RULE.md.

    python3 attacks/output_rule.py        # checks every candidate release and the researchers' model

Every output that leaves the hospital during the project is one of three kinds,
and each kind has its own primary check. On top of the primary check, every
output goes through the cumulative release register (attacks/release_register.py),
which compares it with everything released before.

  table       a count, a percentage or a cross-tabulation of patients
              T1  every published cell (and every margin) has n >= THRESHOLD
              T2  in every cell at least MIN_EACH patients are controlled and
                  at least MIN_EACH are not (no 0%, no 100%, no 'all but one')
              T3  a cell that fails T1/T2 is suppressed; if margins are
                  published, every row and column holding a suppressed cell
                  must hold at least two (complementary suppression)
  microdata   a record-level release
              M1  every equivalence class on the quasi-identifiers has k >= K
              M2  every class has both values of `controlled` (l >= 2)
              M3  no direct identifier, no pseudonym, no date
  model       a fitted model (the logistic regression)
              R1  n - parameters >= THRESHOLD (residual degrees of freedom)
              R2  every level of every categorical predictor has n >= THRESHOLD
                  and at least MIN_EACH patients with each outcome
              R3  only coefficients / odds ratios with intervals and n; no
                  residuals, fitted values, or predictions for single patients
  all         X1  the output passes the cumulative register check
                  (no difference against an earlier output isolates fewer
                  than THRESHOLD patients, or a group with one outcome)
"""

from __future__ import annotations

import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wp3common as W  # noqa: E402

THRESHOLD = 10
MIN_EACH = 2
K = 5
L = 2


# ----------------------------------------------------------------------
# tables
# ----------------------------------------------------------------------
def check_cell(n: int, controlled: int) -> list[str]:
    """Reasons a single table cell may not be published ([] = it may)."""
    why = []
    if 0 < n < THRESHOLD:
        why.append("T1: n = %d < %d" % (n, THRESHOLD))
    if n and (controlled < MIN_EACH or n - controlled < MIN_EACH):
        why.append("T2: %d of %d controlled" % (controlled, n))
    return why


def check_table(cells: list[dict], margins: dict | None = None) -> dict:
    """cells: [{label, n, controlled, row, col}] -> {label: reasons}; T3 when margins are given."""
    out = {c["label"]: check_cell(c["n"], c["controlled"]) for c in cells}
    if margins:
        for axis in ("row", "col"):
            groups = defaultdict(list)
            for c in cells:
                groups[c[axis]].append(c["label"])
            for g, labels in groups.items():
                sup = [lab for lab in labels if out[lab]]
                if len(sup) == 1:
                    out[sup[0]].append("T3: only suppressed cell in %s %s; needs a complementary suppression"
                                       % (axis, g))
    return out


# ----------------------------------------------------------------------
# microdata
# ----------------------------------------------------------------------
FORBIDDEN_COLUMNS = {"rid", "id", "patient", "name", "birthdate", "date", "bp_date", "zip", "ssn"}


def check_microdata(version: W.Version, columns=None) -> list[str]:
    why = []
    classes = defaultdict(list)
    for r in version.rows:
        classes[r["key"]].append(r["controlled"])
    small = [k for k, v in classes.items() if len(v) < K]
    homog = [k for k, v in classes.items() if len(set(v)) < L]
    if small:
        why.append("M1: %d classes with k < %d" % (len(small), K))
    if homog:
        names = "; ".join(" / ".join(k) for k in sorted(homog)) if len(homog) <= 4 else "e.g. " + \
            "; ".join(" / ".join(k) for k in sorted(homog)[:2])
        why.append("M2: %d classes with one value of controlled (%s)" % (len(homog), names))
    bad = [c for c in (columns or []) if c.lower() in FORBIDDEN_COLUMNS]
    if bad:
        why.append("M3: identifier or date column(s) %s" % ", ".join(bad))
    return why


# ----------------------------------------------------------------------
# models
# ----------------------------------------------------------------------
def check_model(rows: list[dict], predictors=("town_group", "age_band", "sex")) -> list[str]:
    """rows: dicts with the predictors and `controlled` (ints)."""
    why = []
    n = len(rows)
    levels = {p: defaultdict(lambda: [0, 0]) for p in predictors}
    for r in rows:
        for p in predictors:
            levels[p][r[p]][r["controlled"]] += 1
    params = 1 + sum(len(v) - 1 for v in levels.values())
    if n - params < THRESHOLD:
        why.append("R1: residual df %d < %d" % (n - params, THRESHOLD))
    for p, lv in levels.items():
        for value, (unc, con) in sorted(lv.items()):
            if unc + con < THRESHOLD or unc < MIN_EACH or con < MIN_EACH:
                why.append("R2: %s = %s has n = %d (%d controlled)" % (p, value, unc + con, con))
    return why


def model_rows(version: W.Version) -> list[dict]:
    """The rows the researchers' model would use, from any version."""
    out = []
    for r in version.rows:
        age, sex, town = r["key"]
        if version.levels["age"] == 0:
            age = W.C.age_band(int(age))
        tg = W.C.TOWN_GROUP.get(town, town)
        out.append({"age_band": age, "sex": sex, "town_group": tg, "controlled": r["controlled"]})
    return out


def main():
    rows = []
    for v in W.all_versions():
        m = check_microdata(v)
        mod = check_model(model_rows(v))
        rows.append({"version": v.name,
                     "microdata": "pass" if not m else "FAIL: " + " · ".join(m),
                     "model": "pass" if not mod else "FAIL: " + " · ".join(mod)})
    md = ["# WP3 · Output rule applied to every version", "",
          "Rule: `attacks/OUTPUT_RULE.md` (code: `attacks/output_rule.py`). Thresholds: n ≥ %d per table cell, "
          "≥ %d of each outcome per cell, microdata k ≥ %d and l ≥ %d." % (THRESHOLD, MIN_EACH, K, L), "",
          "This is the primary check only. Every output also has to pass the cumulative register "
          "(`outputs/wp3_release_register.md`).", "",
          W.md_table(rows, ["version", "microdata", "model"],
                     ["version", "as a microdata release (M1–M3)", "the researchers' model on it (R1–R2)"])]
    W.write_text(os.path.join(W.C.OUTPUTS, "wp3_output_rule.md"), "\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
