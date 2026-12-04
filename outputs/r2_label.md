# R2 · Article 78 data quality and utility label, before and after protection

Written by `regulatory/r2_label.py`. `extract` is the minimised extract of WP1 before any protection (with the pseudonym `rid`, never released). Grades as in `lectures/week11/catalogue.py`: A ≥ 95, B ≥ 85, C ≥ 70, D ≥ 50, E below. Reference day 2026-11-30, the same as Week 11.

## 1. The source: the whole Lab 1 cohort (Week 11 `catalogue.py`)

| dimension | worst check | worst | grade | mean | grade |
|---|---|---|---|---|---|
| completeness | patients with a prescription | 65.42% | D | 94.65% | B |
| correctness | patient identifiers unique | 100.00% | A | 100.00% | A |
| concordance | encounter reason appears on the patient's problem list | 25.22% | E | 75.44% | C |
| plausibility | systolic pressure exceeds diastolic in the same reading | 99.96% | A | 100.00% | A |
| currency | living patient has a record inside 1 year | 21.25% | E | 54.50% | D |

## 2. Article 78(3)(b), technical quality

| element | extract | R-k5 | R-k10 | R-k5-l2 | R-k5-town | how |
|---|---|---|---|---|---|---|
| completeness: cells populated | 100.0% (A) | 100.0% (A) | 100.0% (A) | 100.0% (A) | 100.0% (A) | measured on the file |
| completeness: eligible patients in the file | 100.0% (A) | 100.0% (A) | 100.0% (A) | 94.1% (B) | 91.5% (B) | rows / 188 eligible |
| uniqueness: one row per patient | 100.00% | not checkable | not checkable | not checkable | not checkable | no identifier in the file; declared by the custodian |
| validity: values in the declared domain | 100.0% (A) | 100.0% (A) | 100.0% (A) | 100.0% (A) | 100.0% (A) | measured on the file |
| accuracy: value true of the patient behind it | 100.0% (A) | 100.0% (A) | 100.0% (A) | 100.0% (A) | 100.0% (A) | against the custodian's copy |
| accuracy: mean width of the age value (years) | 1.0 | 20.0 | 39.8 | 20.0 | 39.9 | 1 = exact age |
| accuracy: towns a place value allows (of 6) | 1.00 | 3.29 | 3.29 | 3.37 | 1.00 | 1 = exact town |
| timeliness: reading inside 1 year of the reference day | 35.1% (E) | 35.1% (E) | 35.1% (E) | 35.6% (E) | 34.9% (E) | no date in the file; declared by the custodian |
| timeliness: reading inside 2 years of the reference day | 67.0% (D) | 67.0% (D) | 67.0% (D) | 66.7% (D) | 65.7% (D) | same |
| timeliness: median age of the reading (days) | 536.5 | 536.5 | 536.5 | 535 | 537.0 | same |
| consistency: outcome agrees with the readings | 100.0% (A) | 100.0% (A) | 100.0% (A) | 100.0% (A) | 100.0% (A) | against the custodian's copy |

## 3. Article 78(3)(d), coverage

| element | extract | R-k5 | R-k10 | R-k5-l2 | R-k5-town | how |
|---|---|---|---|---|---|---|
| hypertensive patients of the cohort covered | 40.7% | 40.7% | 40.7% | 38.3% | 37.2% | rows / 462 |
| controlled, large towns | 38.8% | 38.8% | 38.8% | 46.4% | 37.7% | measured on the file |
| controlled, small towns | 33.1% | 33.1% | 33.1% | 33.1% | 35.1% | measured on the file |
| largest shift of a town-group rate from the extract (pp) | 0.0 | 0.0 | 0.0 | 7.6 | 2.1 | bias from suppression |

## 4. Utility: the researchers' answer on each version (WP1, `outputs/utility_table.md`)

| element | extract | R-k5 | R-k10 | R-k5-l2 | R-k5-town | how |
|---|---|---|---|---|---|---|
| difference small − large (pp) | -5.7 | -5.7 | -5.7 | -13.3 | -2.6 | original −5.7 |
| odds ratio small vs large | 0.72 | 0.72 | 0.73 | 0.62 | 0.81 | original 0.72 |
| 95% CI | 0.37-1.40 | 0.37-1.40 | 0.37-1.41 | 0.31-1.23 | 0.40-1.62 |  |
| cells of the 16-cell table that can be made | 16/16 | 16/16 | 0/16 | 15/16 | 0/16 | town group × 4 age bands × sex |

## 5. What gets worse from the extract to R-k10, and by how much

| dimension | extract | R-k10 | change |
|---|---|---|---|
| accuracy, precision of age | 1.0 years | 39.8 years | 40× wider |
| accuracy, precision of place | 1.00 of 6 towns | 3.29 of 6 towns | 3.3× wider |
| accuracy, values true of the patient | 100.0% | 100.0% | none |
| uniqueness | 100.00% | not checkable | measurable → declared |
| utility, cells of the 16-cell table | 16/16 | 0/16 | lost |
| utility, odds ratio | 0.72 | 0.73 | +1.4% |
| completeness, patients | 100.0% | 100.0% | none (nobody suppressed) |
| coverage, representativity shift | 0.0 pp | 0.0 pp | none |

