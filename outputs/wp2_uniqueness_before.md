# WP2 · Uniqueness of the minimised extract before any protection

188 patients. Quasi-identifiers age, sex, town. `unique`, `below_5`, `below_10` count patients. `pop_below_5`: patients whose combination is shared by fewer than 5 adults in the whole Lab 1 cohort (931 adults alive on 2025-06-30).

| generalisation | classes | min_k | unique | below_5 | below_10 | max_risk | avg_risk | homog_classes | homog_rows | pop_below_5 |
|---|---|---|---|---|---|---|---|---|---|---|
| exact age, sex, town | 164 | 1 | 143 | 188 | 188 | 1.0 | 0.872 | 154 | 166 | 188 |
| 5-year bands, sex, town | 119 | 1 | 74 | 183 | 188 | 1.0 | 0.633 | 96 | 124 | 41 |
| 10-year bands, sex, town | 79 | 1 | 23 | 152 | 188 | 1.0 | 0.42 | 43 | 75 | 6 |
| analysis bands, sex, town | 47 | 1 | 5 | 75 | 178 | 1.0 | 0.25 | 17 | 49 | 0 |
| analysis bands, sex, town group | 16 | 5 | 0 | 0 | 31 | 0.2 | 0.085 | 1 | 11 | 0 |
| exact age, town (no sex) | 150 | 1 | 118 | 188 | 188 | 1.0 | 0.798 | 135 | 154 | 175 |
| exact age, sex (no town) | 115 | 1 | 64 | 188 | 188 | 1.0 | 0.612 | 90 | 119 | 50 |

On the extract as WP1 hands it over, 143 of 188 patients (76%) are unique on exact age, sex and town, and all 188 are in a class smaller than 5.
