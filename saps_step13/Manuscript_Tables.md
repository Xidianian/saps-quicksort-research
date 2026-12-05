## Table 1. Experimental design and evidence hierarchy

| Evaluation | Inputs | Size(s) | Stochastic seeds | Runs | Role |
| --- | --- | --- | --- | --- | --- |
| Primary (Step 10) | 186 | 10,000 | 20001–20030 | 930 | Primary comparison |
| Ablation (Step 11) | 66 | 10,000 | 23001–23010 | 726 | Explanatory |
| Stress (Step 12) | 70 | 1,000; 10,000 | 24001–24005 | 140 | Static targeted stress |
| Equivalence (Step 12) | 30 blocks | 10,000 | Archived Step 10 | 0 new | Retrospective TOST |

Note. Primary and ablation: six deterministic and six stochastic families; deterministic inputs repeat by design. Stress: seven constructed families, five seeds per size. Runs are executions, not independent observations. Another 264 earlier baseline runs are descriptive only. No optimized runtime or large-scale validation.

## Table 2. Primary comparative performance

| Algorithm | Mean comparisons | Mean writes | Mean swaps | Savings (%) | Win / tie / loss | Worst loss (%) |
| --- | --- | --- | --- | --- | --- | --- |
| BM | 98,309.31 | 53,094.66 | 17,395.22 | 0.0000 | — | — |
| SAPS v1 | 149,809.65 | 92,465.67 | 34,305.86 | -86.3733 | 0 / 0 / 186 | 520.7192 |
| SAPS v2 | 99,385.28 | 54,501.48 | 17,708.03 | -0.7258 | 83 / 0 / 103 | 13.0278 |
| SAPS v3 | 98,593.61 | 56,172.31 | 18,948.16 | -0.3167 | 26 / 101 / 59 | 7.7910 |
| SAPS v4 | 98,268.72 | 54,289.52 | 18,027.22 | +0.0278 | 57 / 95 / 34 | 7.4446 |

Note. 186 matched inputs per algorithm (n = 10,000). Operation means weight each input equally; comparison savings weight the 12 families equally. Win/tie/loss uses comparison counts. Worst loss is an observed individual maximum, not a theoretical bound. BM: controlled guarded Bentley–McIlroy adaptation.

## Table 3. Statistical uncertainty and equivalence

| Algorithm | Savings (%) | Stratified 95% CI | Seed-block 95% CI | Holm p | Rank-biserial | Nonzero pairs |
| --- | --- | --- | --- | --- | --- | --- |
| SAPS v1 | -86.3733 | [-86.9450, -85.7952] | [-86.8909, -85.8584] | 1.09e-30 | -1.0000 | 180 |
| SAPS v2 | -0.7258 | [-0.8992, -0.5555] | [-0.8894, -0.5712] | 1.56e-05 | -0.3842 | 180 |
| SAPS v3 | -0.3167 | [-0.4057, -0.2327] | [-0.3981, -0.2352] | 2.46e-06 | -0.6193 | 84 |
| SAPS v4 | +0.0278 | [-0.0364, +0.0836] | [-0.0388, +0.0864] | 0.0696 | +0.2203 | 90 |

Note. Bootstrap: 10,000 draws, seed 22001. Both CI estimands condition on fixed input families; deterministic cases fixed. Wilcoxon: 180 stochastic pairs, ties removed; pooled sensitivity analysis. Rank-biserial sign favors SAPS when positive. SAPS v4 TOST (30 seed blocks, df=29, ±1 pp): lower t=31.4613, p=2.879×10⁻²⁴; upper t=−29.7566, p=1.382×10⁻²³; 90% t CI [−0.0277%, +0.0834%]. Retrospective analysis; margin fixed before TOST, after primary results known. Conditional mean comparison equivalence only.

## Table 4. Family-level primary comparison savings (%)

| Input family | Inputs | SAPS v1 | SAPS v2 | SAPS v3 | SAPS v4 |
| --- | --- | --- | --- | --- | --- |
| Random | 30 | -8.1456 | -0.0980 | 0.0000 | 0.0000 |
| Sorted | 1 | -23.8654 | +0.0068 | 0.0000 | 0.0000 |
| Reverse sorted | 1 | -520.7192 | +0.0068 | 0.0000 | 0.0000 |
| Nearly sorted | 30 | -179.1895 | -0.3308 | 0.0000 | 0.0000 |
| Organ pipe | 1 | -1.4366 | +2.6946 | 0.0000 | 0.0000 |
| Sawtooth | 1 | -38.2343 | -1.1754 | -0.5100 | +0.2094 |
| Duplicate-rich | 30 | -26.0823 | -0.1564 | -1.2214 | +0.0613 |
| All equal | 1 | -0.0400 | +0.0100 | 0.0000 | 0.0000 |
| Alternating | 1 | -129.9203 | -1.8681 | 0.0000 | 0.0000 |
| Zipf-like | 30 | -27.2873 | -0.3205 | -1.9678 | -0.5423 |
| Sorted runs | 30 | -7.4768 | -0.4502 | 0.0000 | 0.0000 |
| Mixed structure | 30 | -74.0827 | -7.0287 | -0.1010 | +0.6058 |

Note. Positive values favor SAPS against BM. Each cell reports a within-family mean of paired percentage savings. Deterministic cases have one input; stochastic families have 30. No family-specific significance claims.

## Table 5. Ablation and sensitivity results

| Condition | Savings (%) | 95% CI | Nondefault actions | Write change (%) | Worst loss (%) |
| --- | --- | --- | --- | --- | --- |
| BM | 0.0000 | [+0.0000, +0.0000] | 0 | +0.00 | 0.0000 |
| Frozen v4 | +0.1171 | [+0.0248, +0.2436] | 847 | +2.41 | 1.4331 |
| No feedback | 0.0000 | [+0.0000, +0.0000] | 0 | +0.00 | 0.0000 |
| No equal fraction | 0.0000 | [+0.0000, +0.0000] | 0 | +0.00 | 0.0000 |
| No comparison ratio | -0.0242 | [-0.0560, +0.0060] | 204 | -0.58 | 1.2003 |
| No risk penalty | -2.2993 | [-2.4968, -2.0886] | 3,764 | +42.34 | 12.2068 |
| Threshold 64 | +0.2030 | [+0.1104, +0.3290] | 1,445 | +2.16 | 1.2585 |
| Threshold 512 | +0.0769 | [-0.0186, +0.2054] | 243 | +3.04 | 1.5742 |
| Threshold 2,048 | +0.0855 | [-0.0189, +0.2229] | 36 | +1.45 | 1.3413 |
| Pivot only | +0.0001 | [-0.0146, +0.0133] | 193 | -0.04 | 0.5021 |
| Partition only | +0.1118 | [+0.0204, +0.2368] | 848 | +2.35 | 1.5944 |

Note. 66 matched inputs, 726 executions. Unadjusted exploratory stratified bootstrap intervals. Feature removal retrains; threshold changes preserve the tree; action remapping changes trajectories. Write changes use aggregate counts. Frozen threshold remains 128.

## Table 6. Policy-targeted stress and tail-risk evidence

| Construction | Mean savings 1,000 (%) | Mean savings 10,000 (%) | Worst loss (%) | Nondefault actions |
| --- | --- | --- | --- | --- |
| Biased distinct | 0.0000 | 0.0000 | 0.0000 | 0 |
| 5% shuffled | 0.0000 | 0.0000 | 0.0000 | 0 |
| 5% alternating | 0.0000 | 0.0000 | 0.0000 | 0 |
| 8% shuffled | +0.3374 | +0.1542 | 1.7452 | 20 |
| 8% alternating | +0.9596 | +0.2304 | 0.8937 | 20 |
| 25% shuffled | +0.3941 | -0.2033 | 5.0326 | 20 |
| 25% alternating | +0.2278 | -0.6829 | 5.6756 | 20 |

Note. Five inputs per generator-size cell; static policy-targeted constructions, not a complete McIlroy adaptive comparator adversary. Stress: 140 executions, no observed natural fallback or depth violations, worst loss 5.6756% (25% alternating, n=1,000, seed 24004). Primary worst loss 7.4446% (Zipf-like, seed 20028); ablation worst loss 1.4331% (Zipf-like, seed 23006). Primary 34/186 losses; ablation 7/66. Mean equivalence does not imply individual-input equivalence.

