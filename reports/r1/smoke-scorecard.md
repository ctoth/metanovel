# R1 scale de-risk scorecard

- Control arm: chapters [1, 2, 3] — 154 facts, triple fill 42%
- Perturbed arm: chapters [1, 2, 3] — 154 facts, triple fill 40%
- Chapter-proximity tolerance for a match: +/-1
- Planted errors scored (chapter within the run): 1

## Recall (the de-risk verdict)

| Cohort | Detected | Near-miss | Missed |
|---|---|---|---|
| ALL | 1/1 (100%) | 0 | 0 |
| structured (checker COULD catch) | 1/1 (100%) | 0 | 0 |
| free_text (honest recall floor) | 0/0 (n/a) | 0 | 0 |
| class: rank_contradiction | 1/1 (100%) | 0 | 0 |

## Per-plant detail

| id | class | detect | chapter | status | matched finding(s) |
|---|---|---|---|---|---|
| p01_pellaeon_rank_smoke | rank_contradiction | structured | 3 | DETECTED | [facts.interval_overlap_contradiction] Facts about chr_pellaeon contradict over predicate 'rank' with overlapping validity intervals: 'Pellaeon holds the rank of Captain and commands the Chimaera.' v |

## False positives — control arm (9)

Findings on UNMODIFIED text. Each is a genuine Zahn inconsistency or an extraction/checker artifact; triage manually.

| chapter | check_id | severity | subjects | note |
|---|---|---|---|---|
| 1 | facts.interval_overlap_contradiction | error | fact_0008,fact_0027 | Facts about chr_thrawn contradict over predicate 'rank' with overlapping validity intervals: 'Thrawn holds the rank of Grand Admiral.' vs 'Thrawn is the only nonhuman ever granted  |
| 1 | facts.interval_overlap_contradiction | error | fact_0009,fact_0028 | Facts about chr_thrawn contradict over predicate 'role' with overlapping validity intervals: 'Thrawn commands the Imperial forces aboard the Chimaera; Pellaeon serves under him.' v |
| 2 | facts.interval_overlap_contradiction | error | fact_0008,fact_0027 | Facts about chr_thrawn contradict over predicate 'rank' with overlapping validity intervals: 'Thrawn holds the rank of Grand Admiral.' vs 'Thrawn is the only nonhuman ever granted  |
| 2 | facts.interval_overlap_contradiction | error | fact_0009,fact_0028 | Facts about chr_thrawn contradict over predicate 'role' with overlapping validity intervals: 'Thrawn commands the Imperial forces aboard the Chimaera; Pellaeon serves under him.' v |
| 2 | facts.interval_overlap_contradiction | error | fact_0079,fact_0090 | Facts about chr_leia contradict over predicate 'identity' with overlapping validity intervals: 'Leia has developing Jedi skills and can sense Luke's mood even from a distance in th |
| 3 | facts.interval_overlap_contradiction | error | fact_0008,fact_0027 | Facts about chr_thrawn contradict over predicate 'rank' with overlapping validity intervals: 'Thrawn holds the rank of Grand Admiral.' vs 'Thrawn is the only nonhuman ever granted  |
| 3 | facts.interval_overlap_contradiction | error | fact_0009,fact_0028 | Facts about chr_thrawn contradict over predicate 'role' with overlapping validity intervals: 'Thrawn commands the Imperial forces aboard the Chimaera; Pellaeon serves under him.' v |
| 3 | facts.interval_overlap_contradiction | error | fact_0053,fact_0133 | Facts about obj_chimaera contradict over predicate 'location' with overlapping validity intervals: 'Thrawn set the Chimaera's course for the planet Myrkr.' vs 'The Imperial Star De |
| 3 | facts.interval_overlap_contradiction | error | fact_0079,fact_0090 | Facts about chr_leia contradict over predicate 'identity' with overlapping validity intervals: 'Leia has developing Jedi skills and can sense Luke's mood even from a distance in th |

## Unattributed findings — perturbed arm (5)

Fired in the perturbed arm but not matched to any plant (candidate false positives or real inconsistencies). Review alongside the control-arm list.

| chapter | check_id | severity | subjects | note |
|---|---|---|---|---|
| 1 | facts.interval_overlap_contradiction | error | fact_0015,fact_0028 | Facts about chr_thrawn contradict over predicate 'location' with overlapping validity intervals: 'Thrawn's command room is two levels below the bridge, in a space that once housed  |
| 2 | facts.interval_overlap_contradiction | error | fact_0015,fact_0028 | Facts about chr_thrawn contradict over predicate 'location' with overlapping validity intervals: 'Thrawn's command room is two levels below the bridge, in a space that once housed  |
| 2 | facts.interval_overlap_contradiction | error | fact_0088,fact_0095 | Facts about chr_winter contradict over predicate 'role' with overlapping validity intervals: 'Winter is Leia's assistant: a tall woman with shimmering white hair who looks striking |
| 3 | facts.interval_overlap_contradiction | error | fact_0015,fact_0028 | Facts about chr_thrawn contradict over predicate 'location' with overlapping validity intervals: 'Thrawn's command room is two levels below the bridge, in a space that once housed  |
| 3 | facts.interval_overlap_contradiction | error | fact_0088,fact_0095 | Facts about chr_winter contradict over predicate 'role' with overlapping validity intervals: 'Winter is Leia's assistant: a tall woman with shimmering white hair who looks striking |

## Reading the result

- The structured-cohort recall is the number that decides the R1 gate: it is the recall the FACTTRACK triple checker achieves at real novel length. The free_text cohort should approach zero by construction (checks/facts.py) — a non-zero free_text recall means an incidental catch, not a checker capability.
- A low structured recall with high triple fill implicates the CHECKER or cross-chapter entity-id INSTABILITY (the same character getting different subject.ids across chapters, so contradictions never pair up). A low fill rate implicates the EXTRACTOR. The per-plant near-misses tell you which.
- Control-arm false positives set the precision ceiling: many FPs make the checker unusable as an inline gate regardless of recall.
