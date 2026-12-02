# WP3 · Homogeneity attack on `controlled`

Attacker: a neighbour who knows the target's sex, year of birth and town, and that the target is in the study. Definitions in `attacks/homogeneity.py`.

| version | targets | outcome learned with certainty | % | correct guess % | baseline guess % | confidence ≥ 90% | insider (exact class) certain | homogeneous classes |
|---|---|---|---|---|---|---|---|---|
| extract (no protection) | 188 | 134 | 71.3 | 88.8 | 64.9 | 134 | 166 | 154 classes |
| R-k5 | 188 | 10 | 5.3 | 70.2 | 64.9 | 13 | 11 | 60-79 / F / large: 11 of 11 uncontrolled |
| R-k5-l2 | 177 | 0 | 0.0 | 68.4 | 62.7 | 0 | 0 |  |
| R-k5-town | 172 | 19 | 11.0 | 71.5 | 64.0 | 19 | 19 | 60+ / F / Agios Nikolaos: 9 of 9 uncontrolled; 60+ / F / Chania: 10 of 10 uncontrolled |
| R-k10 | 188 | 0 | 0.0 | 68.6 | 64.9 | 17 | 0 |  |

The baseline is what the attacker gets right by guessing 'uncontrolled' for everybody, with no release at all. The gap between the two guess columns is what the release taught them.
