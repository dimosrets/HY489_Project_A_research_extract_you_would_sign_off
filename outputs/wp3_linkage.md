# WP3 · Linkage attack against every version

Attacker: the electoral-roll register (`outputs/wp3_register_summary.md`), joined on sex, year of birth and town. See `attacks/linkage.py` for the definitions.

| version | rows | register | study members in register & release | matched | named, correct | named, wrong | expected correct | expected correct % | in a group ≤ 5 | membership max | membership mean | people with membership ≥ 50% |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| extract (no protection) | 188 | 661 | 129 | 402 | 54 | 160 | 79.5 | 61.6 | 115 | 1.0 | 0.207 | 14 |
| R-k5 | 188 | 661 | 129 | 661 | 0 | 0 | 9.7 | 7.5 | 3 | 0.269 | 0.182 | 0 |
| R-k5-l2 | 177 | 661 | 119 | 641 | 0 | 0 | 9.0 | 7.6 | 3 | 0.25 | 0.177 | 0 |
| R-k5-town | 172 | 661 | 117 | 543 | 0 | 0 | 11.3 | 9.7 | 0 | 0.312 | 0.217 | 0 |
| R-k10 | 188 | 661 | 129 | 661 | 0 | 0 | 5.2 | 4.0 | 0 | 0.269 | 0.194 | 0 |

## Named outright from the unprotected extract (synthetic people)

| name | birth year | town (register) | controlled |
|---|---|---|---|
| Vasilios Samaras | 1990 | Sitia | 0 |
| Stavros Vlachos | 1971 | Chania | 1 |
| Emmanouil Vlachos | 2007 | Heraklion | 1 |
| Despina Petrakis | 1990 | Ierapetra | 0 |
| Christos Markakis | 1932 | Sitia | 1 |

Each of these people is now known to be hypertensive, and whether their blood pressure is under control. Nothing but a public list and a join was needed.
