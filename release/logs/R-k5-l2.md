# R-k5-l2 · log of transformations

Built by `release/build_releases.py` from `outputs/extract_minimised.csv`.

## Settings

- k = 5, l = 2 (distinct values of `controlled`), suppression budget 10%
- why this candidate: k = 5 and no class where everybody has the same outcome

## What was done, in order

1. `rid` removed. No identifier or pseudonym in the release.
2. Generalised: age → analysis bands, sex → F/M, town → town group.
3. Suppressed 11 of 188 patients (5.9%): every class that failed the rule, whole.
4. Rows shuffled (seed 489). Columns: `age_band`, `sex`, `town_group`, `controlled`.

## Classes suppressed

| class (age, sex, town) | patients | failed |
|---|---|---|
| 60-79 / F / large | 11 | l (all same outcome) |

## Risk

| | rows | classes | min k | in class < 5 | in class < 10 | homogeneous classes (rows) | max t | cohort crowd < 5 |
|---|---|---|---|---|---|---|---|---|
| generalised, before suppression | 188 | 16 | 5 | 0 | 31 | 1 (11) | 0.506 | 0 |
| released | 177 | 15 | 5 | 0 | 31 | 0 (0) | 0.484 | 0 |

## Other nodes that also met the rule (cheapest first)

| generalisation | suppressed | cost |
|---|---|---|
| age: analysis bands, sex: F/M, town: town group | 11 | 3.46 |
| age: 18-59 / 60+, sex: F/M, town: town group | 0 | 8.00 |
| age: analysis bands, sex: suppressed, town: town group | 0 | 10.00 |
| age: analysis bands, sex: F/M, town: suppressed | 0 | 12.00 |
| age: suppressed, sex: F/M, town: town | 0 | 12.00 |
| age: suppressed, sex: F/M, town: regional unit | 0 | 13.00 |

This log is for the custodians. The list of suppressed classes says which rare combinations exist in the extract, so it does not go to the researchers.
