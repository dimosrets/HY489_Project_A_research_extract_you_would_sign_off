# R-k5 · log of transformations

Built by `release/build_releases.py` from `outputs/extract_minimised.csv`.

## Settings

- k = 5, l = 1 (distinct values of `controlled`), suppression budget 10%
- why this candidate: the usual minimum, the lowest k we would consider

## What was done, in order

1. `rid` removed. No identifier or pseudonym in the release.
2. Generalised: age → analysis bands, sex → F/M, town → town group.
3. Suppressed 0 of 188 patients (0.0%): every class that failed the rule, whole.
4. Rows shuffled (seed 489). Columns: `age_band`, `sex`, `town_group`, `controlled`.

## Classes suppressed

None.

## Risk

| | rows | classes | min k | in class < 5 | in class < 10 | homogeneous classes (rows) | max t | cohort crowd < 5 |
|---|---|---|---|---|---|---|---|---|
| generalised, before suppression | 188 | 16 | 5 | 0 | 31 | 1 (11) | 0.506 | 0 |
| released | 188 | 16 | 5 | 0 | 31 | 1 (11) | 0.506 | 0 |

## Other nodes that also met the rule (cheapest first)

| generalisation | suppressed | cost |
|---|---|---|
| age: analysis bands, sex: F/M, town: town group | 0 | 2.00 |
| age: 18-59 / 60+, sex: F/M, town: town group | 0 | 8.00 |
| age: 18-59 / 60+, sex: F/M, town: town | 16 | 8.13 |
| age: analysis bands, sex: suppressed, town: town | 5 | 8.66 |
| age: 18-59 / 60+, sex: F/M, town: regional unit | 13 | 8.73 |
| age: analysis bands, sex: suppressed, town: regional unit | 5 | 9.66 |

This log is for the custodians. The list of suppressed classes says which rare combinations exist in the extract, so it does not go to the researchers.
