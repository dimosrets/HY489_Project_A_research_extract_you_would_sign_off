# WP3 · Risk and utility of every candidate

Risk from the three attacks (`outputs/wp3_linkage.md`, `wp3_homogeneity.md`, `wp3_differencing.md`) and WP2's structural numbers; utility from WP1 (`outputs/utility_table.md`). The original answer: difference −5.7 points, OR 0.72.

| version | rows | suppressed | min k | linkage: named correctly | linkage: expected correct % | membership max | homogeneity: neighbour certain | homogeneity: insider certain | passes output rule | differencing leak if released with | difference pp | Δ difference pp | OR | OR 95% CI | cells comparable (of 16) | same conclusion |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| extract (no protection) | 188 | 0 | 1 | 54 | 61.6 | 1.0 | 134 | 166 | no (M1, M2) | n/a | -5.7 | 0.0 | 0.72 | 0.37-1.40 | 16 | yes |
| R-k5 | 188 | 0 | 5 | 0 | 7.5 | 0.269 | 10 | 11 | no (M2) | R-k5-l2 (11), R-k5-town (16) | -5.7 | 0.0 | 0.72 | 0.37-1.40 | 16 | yes |
| R-k5-l2 | 177 | 11 | 5 | 0 | 7.6 | 0.25 | 0 | 0 | yes | R-k5 (11), R-k5-town (27), R-k10 (11) | -13.3 | -7.6 | 0.62 | 0.31-1.23 | 15 | yes |
| R-k5-town | 172 | 16 | 6 | 0 | 9.7 | 0.312 | 19 | 19 | no (M2) | R-k5 (16), R-k5-l2 (27), R-k10 (16) | -2.6 | 3.1 | 0.81 | 0.40-1.62 | 0 | yes |
| R-k10 | 188 | 0 | 11 | 0 | 4.0 | 0.269 | 0 | 0 | yes | R-k5-l2 (11), R-k5-town (16) | -5.7 | 0.0 | 0.73 | 0.37-1.41 | 0 | yes |

- *named correctly*: register people with exactly one candidate row, and it is theirs.
- *expected correct %*: share of study members in the register the attacker gets right by picking one candidate row at random.
- *membership max*: the attacker's highest chance that a register person is in the study at all (being in the study means being hypertensive).
- *neighbour / insider certain*: study members whose outcome the attacker learns with certainty, knowing birth year, or the exact class.
- *differencing leak*: the other candidate that, released as well, discloses (patients in brackets).

## Draft decision (WP3 with WP1, for the group to agree)

**Recommended: R-k10, under the conditions of request.md B2, with every later output through the
output rule and the cumulative register.**

- R-k10 is the only candidate that passes the output rule without suppressing anybody, and none of
  the three attacks we designed gets anything definite out of it: nobody is named, a random guess
  inside the candidate group is right for about 4% of the study members in the register, and
  no neighbour learns an outcome with certainty (though for 17 of them the candidate group
  is at least 90% one way, close to certainty). It moves the researchers' answer by almost nothing
  (odds ratio 0.73 against 0.72, the same difference in percentage points).
- What it costs: the descriptive table by the four age bands cannot be made (0 of 16 cells), because
  age is 18–59 / 60+. The model still adjusts for age, only more coarsely.
- R-k5 gives the researchers exactly the original answer, but 11 women aged 60–79 in the large
  towns form a class in which every one is uncontrolled. A neighbour who knows one of them is in the
  study learns her outcome. It fails rule M2.
- R-k5-l2 removes those 11, which repairs the risk and breaks the answer: the difference doubles
  (−13.3 against −5.7 points), and the researchers could not tell. Released next to R-k10 it also
  gives back what it removed (differencing, 11 patients, all uncontrolled).
- R-k5-town keeps the towns, but needs 16 patients suppressed, still has two homogeneous classes
  (19 patients) and halves the difference. The question does not need towns.
- If the researchers need the four age bands, the answer is not a fifth release but the analysis in
  a trusted research environment at the hospital (Settings 1 → 3 in request.md B5), with the
  descriptive table taken out through the output rule.

What the attacks do **not** show: that R-k10 is anonymous. Membership is itself disclosive (everyone
in the file is hypertensive) and in the worst group the attacker's chance that a register person is
in the study is about 27%. The release stays personal data under the GDPR; the conditions of B2 are
what makes it acceptable, not the generalisation alone.
