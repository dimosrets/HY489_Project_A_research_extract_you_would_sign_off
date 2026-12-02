# WP3 · Differencing attacks

## A · Two releases, subtracted

Each pair is brought to the coarsest level both share and subtracted class by class. 'Passes rule' is the primary microdata check (k ≥ 5, l ≥ 2) on each release alone.

| release A | release B | common level | A passes rule | B passes rule | cells that differ | patients in the differences | disclosive cells | patients disclosed |
|---|---|---|---|---|---|---|---|---|
| R-k5 | R-k5-l2 | age: analysis bands, sex: F/M, town: town group | no | yes | 1 | 11 | 1 | 11 |
| R-k5 | R-k5-town | age: 18-59 / 60+, sex: F/M, town: town group | no | no | 4 | 16 | 4 | 16 |
| R-k5 | R-k10 | age: 18-59 / 60+, sex: F/M, town: town group | no | yes | 0 | 0 | 0 | 0 |
| R-k5-l2 | R-k5-town | age: 18-59 / 60+, sex: F/M, town: town group | yes | no | 5 | 27 | 5 | 27 |
| R-k5-l2 | R-k10 | age: 18-59 / 60+, sex: F/M, town: town group | yes | yes | 1 | 11 | 1 | 11 |
| R-k5-town | R-k10 | age: 18-59 / 60+, sex: F/M, town: town group | no | yes | 4 | 16 | 4 | 16 |

**R-k5-l2 and R-k10 both pass the rule on their own, and leak together:**

| class | in R-k5-l2 | in R-k10 | difference | of which controlled | disclosive |
|---|---|---|---|---|---|
| 60+ / F / large | 7 | 18 | 11 | 0 | yes: all uncontrolled |

## B · Two tables: the paper's table, and the same table without the 90+

Each cell is checked on its own with the output rule (n ≥ 10, ≥ 2 of each outcome).

| town | sex | table 1: all ages | table 2: under 90 | difference | controlled in difference | leaks |
|---|---|---|---|---|---|---|
| Heraklion | F | 24 (8 controlled) | 23 (7 controlled) | 1 | 1 | **yes** |
| Heraklion | M | 6 (3 controlled) ✘ suppressed | 6 (3 controlled) ✘ suppressed | 0 | 0 |  |
| Chania | F | 19 (5 controlled) | 18 (5 controlled) | 1 | 0 | **yes** |
| Chania | M | 18 (10 controlled) | 17 (10 controlled) | 1 | 0 | **yes** |
| Rethymno | F | 10 (2 controlled) | 10 (2 controlled) | 0 | 0 |  |
| Rethymno | M | 15 (5 controlled) | 15 (5 controlled) | 0 | 0 |  |
| Agios Nikolaos | F | 19 (6 controlled) | 17 (6 controlled) | 2 | 0 | **yes** |
| Agios Nikolaos | M | 11 (2 controlled) | 11 (2 controlled) | 0 | 0 |  |
| Sitia | F | 17 (6 controlled) | 17 (6 controlled) | 0 | 0 |  |
| Sitia | M | 13 (7 controlled) | 12 (6 controlled) | 1 | 1 | **yes** |
| Ierapetra | F | 17 (6 controlled) | 13 (5 controlled) | 4 | 1 | **yes** |
| Ierapetra | M | 19 (6 controlled) | 16 (5 controlled) | 3 | 1 | **yes** |

7 cells pass in both tables and differ by fewer than 10 patients; in 4 of them the difference is a single person, whose outcome is the difference in the controlled column.

## C · Every age cut-off, by town and sex

Pairs 'aged c and over' / 'aged c+1 and over' where both cells pass the rule and the difference is 1 to 9 patients: **54 pairs**, of which **45** isolate one person.

Example: Heraklion, F: aged 24+ is 24 patients, aged 25+ is 23. The difference is 1 patient(s), 1 controlled.

None of this is caught by checking each output alone. It is caught by the cumulative release register (`attacks/release_register.py`, `outputs/wp3_release_register.md`).
