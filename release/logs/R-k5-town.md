# R-k5-town · log of transformations

Built by `release/build_releases.py` from `outputs/extract_minimised.csv`.

## Settings

- k = 5, l = 1 (distinct values of `controlled`), suppression budget 10%
- why this candidate: what it costs to keep the exact town (the by-town table)
- fixed by hand: town at level 0

## What was done, in order

1. `rid` removed. No identifier or pseudonym in the release.
2. Generalised: age → 18-59 / 60+, sex → F/M, town → town.
3. Suppressed 16 of 188 patients (8.5%): every class that failed the rule, whole.
4. Rows shuffled (seed 489). Columns: `age_band`, `sex`, `town`, `controlled`.

## Classes suppressed

| class (age, sex, town) | patients | failed |
|---|---|---|
| 60+ / M / Rethymno | 4 | k |
| 18-59 / F / Rethymno | 3 | k |
| 18-59 / M / Heraklion | 3 | k |
| 60+ / M / Agios Nikolaos | 3 | k |
| 60+ / M / Heraklion | 3 | k |

## Risk

| | rows | classes | min k | in class < 5 | in class < 10 | homogeneous classes (rows) | max t | cohort crowd < 5 |
|---|---|---|---|---|---|---|---|---|
| generalised, before suppression | 188 | 24 | 3 | 16 | 111 | 4 (26) | 0.449 | 0 |
| released | 172 | 19 | 6 | 0 | 95 | 2 (19) | 0.440 | 0 |

## Other nodes that also met the rule (cheapest first)

| generalisation | suppressed | cost |
|---|---|---|
| age: 18-59 / 60+, sex: F/M, town: town | 16 | 8.13 |
| age: analysis bands, sex: suppressed, town: town | 5 | 8.66 |
| age: suppressed, sex: F/M, town: town | 0 | 12.00 |
| age: 18-59 / 60+, sex: suppressed, town: town | 0 | 14.00 |
| age: suppressed, sex: suppressed, town: town | 0 | 20.00 |

This log is for the custodians. The list of suppressed classes says which rare combinations exist in the extract, so it does not go to the researchers.
