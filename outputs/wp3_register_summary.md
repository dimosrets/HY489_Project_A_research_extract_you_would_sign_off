# WP3 · The attacker's external register

Electoral-roll style file built by `attacks/external_register.py` (seed 489).

| | people |
|---|---|
| adults in the cohort on 2025-06-30 (the crowd) | 931 |
| in the register (coverage 70%) | 661 |
| of whom town missing | 35 |
| of whom town out of date | 28 |
| of whom birth year off by one | 20 |
| of whom name with a typo | 41 |
| patients of the extract who are in the register | 129 of 188 |

Fields the attacker holds: name, sex, year of birth, town. No diagnosis, no blood pressure.
The ground truth (`attacks/data/register_truth.csv`) is used only to score the attacks.
