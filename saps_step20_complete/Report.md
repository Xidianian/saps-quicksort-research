# STEP 20 — Final four-size scalability acceptance report

**Status: PASS for execution completeness, dataset integrity and defined computational checks. Conditional scientific interpretation; dedicated-hardware replication and independent human review outstanding.**

## Scope and frozen protocol
No new SAPS generation or parameter tuning. Reused verified Step 18/19 C++17 binaries and frozen Python input generators, four algorithms (controlled BM, frozen SAPS v4, std::sort, Boost PDQsort), CPU 0, six stochastic families x 30 seeds (30001–30030) and six deterministic families per size, ten measured repetitions plus one warm-up per algorithm-input, randomized order seed 31001. Separate instrumented executions for BM/v4. The 10,000-element measurements are reused from Step 19, not new runs. The million-element continuation follows Protocol20E.md and uses one subprocess per input. All five pre-run hashes and three continuation hashes match. New million-element manifest and randomized schedule checksums match. All 186 materialized million-element input fingerprints recomputed exactly; all are distinct and none overlap the 1,305 historical unique fingerprints screened during manifest preparation. The prior nine raw/count/manifest files for the three smaller sizes match the original partial ZIP byte-for-byte. See verify20E.py and acceptance20E.json.

## Execution accounting
| Size | Inputs | Measured sorts | Warmups | Instrumented sorts | Max depth BM/v4 | Budget |
|---:|---:|---:|---:|---:|---:|---:|
| 1,000 | 186 | 7,440 | 744 | 372 | 11/11 | 20 |
| 10,000 (Step 19) | 186 | 7,440 | 744 | 372 | 16/16 | 28 |
| 100,000 | 186 | 7,440 | 744 | 372 | 22/22 | 34 |
| 1,000,000 | 186 | 7,440 | 744 | 372 | 29/29 | 40 |
| Total | 744 | 29,760 | 2,976 | 1,488 | | |
Step 20 adds 558 arrays, 22,320 timed sorts, 2,232 warmups and 1,116 counted sorts; counts exclude pilot, correctness-only and interrupted attempts. All retained sorts passed exact reference-output checks. All measured times positive; complete repetition structure; zero observed CPU migrations, depth-budget violations or natural fallback calls. Counts obey writes >= 2*swaps. These tests are evidence of correctness for exercised workloads, not universal proofs. No new forced-fallback tests were necessary for the scalability protocol (Step 18 separately tested forced fallback).

## Runtime results
Family-weighted mean paired saving = mean across families of 100*(1 - median(SAPS)/median(BM)); positive favors SAPS. Median timings use ten repetitions per matched input. Each size has 30 seed blocks across six stochastic families plus six fixed deterministic cases. 10,000 seed-block bootstrap replications (seed 32001), resampling the same seed indices jointly across sizes. Intervals are conditional on observed timing sessions and fixed workload families, not hardware-session uncertainty.

| n | Saving (%) | 95% percentile CI (%) | Faster/slower inputs | Median paired runtime ratio |
|---:|---:|---|---|---:|
| 1,000 | -22.986655 | [-23.736472,-22.225028] | 33/153 | 1.135319 |
| 10,000 | -27.060320 | [-28.348324,-25.972954] | 35/151 | 1.113064 |
| 100,000 | -23.195861 | [-23.587299,-22.802201] | 3/183 | 1.099914 |
| 1,000,000 | -29.178071 | [-29.506353,-28.834624] | 4/182 | 1.088861 |

Four-size equal-weight family-size mean saving: -25.605227%, joint 95% interval [-25.987044,-25.266891]. Descriptive endpoint contrast (1,000,000 minus 1,000): -6.191416 percentage points, CI [-6.923830,-5.486759]. Contrast 1,000,000 minus 100,000: -5.982210 pp, CI [-6.501689,-5.454083]. These exploratory contrasts are unadjusted and confound size with sessions. See size_contrasts.csv. Median paired ratios and family-weighted means differ by construction. No runtime equivalence claim or use of the earlier comparison-count equivalence margin. PDQsort has lowest marginal median at each size; at n=1,000,000 marginal medians in milliseconds: BM 35.787499, SAPS 41.393931, std::sort 49.993345, PDQsort 12.777213. Marginal medians are not paired effects.

## Operation-count findings
At n=1,000,000: aggregate comparisons -0.016288%, writes +1.946128%, swaps +2.752922%; equal-family comparison savings +0.003983%; 27,134 nondefault decisions. Across all sizes the aggregate comparison changes are small negative, writes and swaps increase. At n=100,000 the equal-family comparison saving is negative. Swaps are included in writes, not additive. No causal attribution of runtime cost to any one mechanism. See size_summary.csv and algorithm_summary.csv for complete results.

## Deviations, limitations and scientific acceptance
The 100,000-element session was interrupted and resumed as documented in the prior deviation record. The million-element timing used separate per-input processes and multiple checkpoint batches. Incomplete subprocess results were not committed and cannot be recovered; complete blocks were retained without performance-based exclusions. The processor model and CPU affinity matched the archived environment, but virtualized host scheduling, frequency and session interference were uncontrolled. At the million-element level, 1,201/7,440 timed rows (16.14%) registered at least one involuntary context switch; no exclusions. Median relative IQR: BM 6.00%, SAPS 6.03%, std::sort 6.21%, PDQsort 8.65%. Size and session effects are confounded, so bootstrap intervals do not establish causal scaling differences or universal runtime disadvantage. Repeated-session independent hardware replication, full literature/retraction screening and human verification remain necessary before publication. No timing counter estimates, imputation, or retuning occurred.

**Acceptance:** 20A–20J complete within specified execution scope. All four input sizes, planned accepted repetitions, instrumented measurements, schedule and count verification, statistical tables and plots completed. STEP 21 was not started.
