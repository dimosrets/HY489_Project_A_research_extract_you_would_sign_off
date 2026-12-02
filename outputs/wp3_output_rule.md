# WP3 · Output rule applied to every version

Rule: `attacks/OUTPUT_RULE.md` (code: `attacks/output_rule.py`). Thresholds: n ≥ 10 per table cell, ≥ 2 of each outcome per cell, microdata k ≥ 5 and l ≥ 2.

This is the primary check only. Every output also has to pass the cumulative register (`outputs/wp3_release_register.md`).

| version | as a microdata release (M1–M3) | the researchers' model on it (R1–R2) |
|---|---|---|
| extract (no protection) | FAIL: M1: 164 classes with k < 5 · M2: 154 classes with one value of controlled (e.g. 19 / F / Ierapetra; 19 / M / Chania) | pass |
| R-k5 | FAIL: M2: 1 classes with one value of controlled (60-79 / F / large) | pass |
| R-k5-l2 | pass | pass |
| R-k5-town | FAIL: M2: 2 classes with one value of controlled (60+ / F / Agios Nikolaos; 60+ / F / Chania) | pass |
| R-k10 | pass | pass |
