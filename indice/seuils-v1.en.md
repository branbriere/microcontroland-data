# Artificial-life index: thresholds, version 1

*Status: **FROZEN on 27 December 2026.** Written on 6 December 2026, approved by the author on 6 December 2026, frozen on 27 December 2026 (SHA-256 of this file recorded in `calcul_indice.py` and in the Zenodo deposit). No index value had been computed before that day; the first computation is due on Sunday 3 January 2027. This English version is the reference; `seuils-v1.md` is a faithful French translation.*

Grid: `documentation/grille-criteres-v2.md` (version 2, 19 October 2026). This file only adds what version 2 announced: the numerical threshold of each test, written down before the first computation.

## 1. General rules

| Rule | Value |
|---|---|
| Calculation day | Every Sunday (UTC date). First computation: Sunday 3 January 2027 at the earliest. |
| Data read | Only the public daily files `donnees/ere-001/quotidien/AAAA-MM-JJ.json`. Nothing from the firmware. |
| Window | The 28 days before the calculation day (Sunday excluded). Tests 02 and 06 (rare events) use every daily file since 15 October 2026. |
| Valid day | At least 20 of 24 hours present. Fewer than 21 valid days in the window: no computation that week (written "not computed", never estimated). |
| Statistics | Permutation or circular-shift controls, 2,000 draws, fixed seed 20270103, significance p < 0.05 (one-sided). |
| Battery of inputs | 64 input vectors of 9 values drawn uniformly in [0, 1] with the seed above. A brain is compared with itself or with others only through its outputs on this battery (grid rule 2). Outputs: hidden layer tanh, output sigmoid; "yes" when an output exceeds 0.5. |
| Scores | Present 1, partial 0.5, absent 0, not yet measurable 0 (shown as such, never as "absent"). Index = sum ÷ 18, rounded to the nearest whole percent. |
| Publication | `indice/AAAA-MM-JJ.json` (value, status and measurements of each criterion, grid, thresholds and script versions, SHA-256 of every file read) and a copy in `indice/actuel.json`. A published file is never rewritten; an error goes to the scientific corrections log. |
| Study 02 | Data from 9 January 2027 on are the test period of study 02 (pre-registration 10.5281/zenodo.23418066). The script refuses to read them until the study-02 hypotheses are recorded as frozen (before 9 January 2027). |

## 2. Criterion by criterion

"Data only" means that the grid asks for a control the public data cannot provide (simulator or programmed constants). Until that control is published, the criterion scores at most 0.5.

| No. | Test on the data | Present (1) | Partial (0.5) | Otherwise |
|---|---|---|---|---|
| 01 | (a) median standard deviation of citizen satisfaction within a region (0-255 scale); (b) median Spearman correlation of citizens' satisfaction ranks between day J and J+7, within each region; (c) no two citizens with identical weights on the last day (at least 100 citizens with weights). | a ≥ 15, b ≥ 0.5 and c | 2 of 3 | absent |
| 02 | For each regional storm or epidemic (event `n`, `sous` 0 or 2): mean fear 6 h after minus 6 h before, in the struck region minus the mean of the other regions. Control: random permutation of the struck region. At least 3 events. | difference > 0 and p < 0.05 | — | absent; fewer than 3 events: not yet measurable |
| 03 | Hourly Spearman correlation between anger and rebels, per region, median over regions (at least 3 regions with 14 days). Control: circular shift of the rebels series by at least 48 h. Censorship is reported, not scored. | ρ ≥ 0.3 and p < 0.05 | ρ > 0 and p < 0.05 | absent |
| 04 | Data only. Change of each citizen's battery responses between the first day of the window and 7 days later (mean change ≥ 0.02); is it still there 7 days later? Pearson correlation between the 7-day and the 14-day change, median over citizens (at least 10 citizens). | needs the simulator reset control | median ≥ 0.5 | absent |
| 05 | Data only. Change of battery responses between the first and last day of the window (mean absolute difference). | needs the simulator no-learning control | at least half of the citizens changed by ≥ 0.05 | absent |
| 06 | Data only. After each regional storm or epidemic: does the region's satisfaction come back within its usual range (mean ± 2 SD of the 48 h before) within 72 h? At least 3 shocks. | needs the comparison with the programmed constants | at least 2/3 of the shocks | absent; fewer than 3 shocks: not yet measurable |
| 07 | Code reading. | — | — | not yet measurable until the firmware is released |
| 08 | Partial correlation between a region's anger at t+1 and the mean anger of the other regions at t, its own anger at t removed; median over regions. Control: circular shift of the others' series by at least 48 h. Grid ceiling 0.5. | — | coefficient > 0 and p < 0.05 | absent |
| 09 | (a) longest run of consecutive days with the same idea marked common (≥ 5 regions); mean broadcast agreement (agreeing regions ÷ 6). Grid ceiling 0.5. | — | run ≥ 7 days and agreement ≥ 0.6 | absent |
| 10 | (a) Words that appear in the window in fewer than 5 regions: share reaching at least 5 of 6 regional lexicons within 7 days (at least 3 new words). Grid ceiling 0.5. | — | share ≥ 0.5 | absent; fewer than 3 words: not yet measurable |
| 11-14 | No births in the current design. | — | — | not yet measurable (update 5) |
| 15 | Mean change of battery responses per region over the window; number of regions whose change goes the same way as the national mean (positive correlation); size of the national change. Grid ceiling 0.5. | — | ≥ 4 regions of 6 and mean change ≥ 0.025 | absent |
| 16-17 | No mechanism in the current design. | — | — | not yet measurable (phase 3) |
| 18 | Last day: pairs of citizens of the same region whose "yes/no" decisions differ on at least 10 % of the battery outputs. | ≥ 90 % of pairs | ≥ 50 % | absent |

## 3. What these thresholds allow at most

Computed from the table, not a result: criteria 01, 02, 03, 18 up to 1 point each (4); criteria 04, 05, 06, 08, 09, 10, 15 up to 0.5 each (3.5); the other seven score 0. Highest possible index with the current design: **7.5 / 18 = 42 %**.

The grid announced 10 / 18 (56 %) with firmware 0.8. The 2.5-point gap is explained: 04, 05 and 06 need a control outside the public data (1.5 points) and 07 needs the firmware code (1 point). Nothing is assumed in their favour.

## 4. Known limits

- A single country: citizens and regions are not independent experiments.
- Several effects come from programmed rules; the "data only" criteria say so and stay at 0.5.
- The battery is made of synthetic inputs in [0, 1]; it compares brains with one another, it does not replay the country's real hours.
- The index measures closeness to our grid. It does not say the Waïnas are alive or conscious.

## 5. Who did what

Idea of the index, choice of the grid and decision to freeze: Bran Brière. Drafting of the thresholds, script and translation: Claude (Anthropic), declared as a writing and coding tool.
