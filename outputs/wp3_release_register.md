# WP3 · Cumulative release register

Replay of the outputs the researchers are likely to take out, in order. Code and definitions: `attacks/release_register.py`; the rule: `attacks/OUTPUT_RULE.md`. The full register with the patients behind every cell is `attacks/register/release_register.json` and stays with the custodians.

## 1 · With the primary output rule only

| id | output | decision | cells whose difference with an earlier output discloses | patients exposed |
|---|---|---|---|---|
| OUT-01 | R-k10 | APPROVED | 0 | 0 |
| OUT-02 | T1 town x sex | APPROVED with suppression | 1 | 6 |
| OUT-03 | T2 town x sex <90 | APPROVED with suppression | 7 | 19 |
| OUT-04 | R-k5-l2 | APPROVED | 10 | 18 |

Every output passes on its own. Taken together they expose the patients in the last column.

## 2 · With the register

| id | output | kind | description | decision | suppressed by primary rule | blocked by register | published |
|---|---|---|---|---|---|---|---|
| OUT-01 | R-k10 | microdata | candidate release R-k10 (age 18-59/60+, sex, town group) | **APPROVED** | – | – | 188 rows |
| OUT-02 | T1 town x sex | table | paper, Table 2: % controlled by town and sex, all ages | **APPROVED with suppression** | Heraklion M | Chania M | 10 |
| OUT-03 | T2 town x sex <90 | table | reviewer's sensitivity analysis: the same table without patients aged 90+ | **APPROVED with suppression** | Heraklion M | Heraklion F, Chania F, Chania M, Agios Nikolaos F, Sitia M, Ierapetra F, Ierapetra M | 4 |
| OUT-04 | R-k5-l2 | microdata | follow-up request: the four age bands (R-k5-l2) | **REFUSED** | – | 9 cells | 0 rows |

## What the register caught

**OUT-02 · T1 town x sex**

| new cell | against | difference (patients) | of which controlled | why |
|---|---|---|---|---|
| Chania M | R-k10: age=*, sex=M, town=large | 6 | 3 | 6 patients |

**OUT-03 · T2 town x sex <90**

| new cell | against | difference (patients) | of which controlled | why |
|---|---|---|---|---|
| Heraklion F | T1 town x sex: Heraklion F | 1 | 1 | 1 patient, all controlled |
| Chania F | T1 town x sex: Chania F | 1 | 0 | 1 patient, all uncontrolled |
| Chania M | R-k10: age=*, sex=M, town=large | 7 | 3 | 7 patients |
| Agios Nikolaos F | T1 town x sex: Agios Nikolaos F | 2 | 0 | 2 patients, all uncontrolled |
| Sitia M | T1 town x sex: Sitia M | 1 | 1 | 1 patient, all controlled |
| Ierapetra F | T1 town x sex: Ierapetra F | 4 | 1 | 4 patients |
| Ierapetra M | T1 town x sex: Ierapetra M | 3 | 1 | 3 patients |

**OUT-04 · R-k5-l2**

| new cell | against | difference (patients) | of which controlled | why |
|---|---|---|---|---|
| age=80+, sex=F, town=large | R-k10: age=60+, sex=F, town=large | 11 | 0 | all uncontrolled |

Reading it: a T1 cell blocked against R-k10 is complementary suppression across outputs (the suppressed cell could be recovered from the release's town-group total). T2 cells are the 90+ differencing attack. R-k5-l2 is refused because, next to R-k10, it shows that every woman aged 60–79 in the large towns has uncontrolled blood pressure.
