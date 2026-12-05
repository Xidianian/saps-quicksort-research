# STEP 20K — Independent computational acceptance audit

Decision: PASS for archived data integrity, statistical reproduction and conditional scientific conclusions. Unlock Step 21 for additional experiments. This is an independently written computational audit within the same assistant workflow, not external peer review or human certification.

## Evidence and scope
Source: SAPS_step20_scalability_complete.zip; Step 19 archive and materialized input files used for supplementary checks. All 84 archived SHA-256 checksums and ZIP CRC checks passed. 744 distinct manifest fingerprints, 29,760 measured sorts, 2,976 warm-ups and 1,488 counted runs verified structurally. All recorded correctness flags equal one, no duplicate timing keys, missing repetitions, nonpositive timings, recorded CPU endpoint deviations, depth violations or natural fallbacks. Writes >= 2*swaps. All four schedules match (10K independently checked against Step 19 main_input.txt). All 186 million-element and 186 10K materialized input fingerprints independently recomputed; remaining 372 manifest fingerprints checked for uniqueness and archive integrity, not regenerated here. Correctness flags are archived evidence, not new executions.

## Statistical reproduction
Separate audit.py reconstructs medians, equal-family savings, seed blocks and joint bootstrap directly from raw CSVs, without invoking original analysis script. 10,000 bootstrap replications match to numerical tolerance. Original seed 32001 retained for exact reproduction. Joint mean -25.60522666527568%, 95% CI [-25.98704387234628,-25.26689056973525]. Per-size estimates and intervals, wins/losses, operation changes, family comparison savings, adaptive counts, depth maxima, algorithm medians/means/ratios, family savings and IQR summaries agree. See recalculated.csv and supplementary CSVs.

## Variability and sensitivity
1,333 of 29,760 measured rows show involuntary context switches; no voluntary switches. All retained in primary analysis. Exploratory sensitivity rules were chosen after observing the main results: no recorded switches per algorithm, jointly clean BM/v4 rounds, first five or last five repetitions. All size-level estimates remain negative. Jointly clean million-element rounds omit two arrays; no-switch individual algorithm medians retain all 186 but some use only two repetitions. These diagnostics are not replacement estimands or causal evidence. Virtual host frequency, scheduling, code generation and sessions remain uncontrolled. CPU endpoints do not exclude transient migrations. Size contrasts confound timing sessions, and interrupted process outputs are unavailable. Dedicated-hardware repeated-session replication remains outstanding.

## Figures
Visually inspected archived 6000x2640 PNGs, nominal 600 DPI, compared plotted directions, points, depth budgets and confidence intervals to recomputed tables and inspected original plotting source. No visible scientific contradiction. BM and v4 depth curves coincide; caption should explain overlap. This is not independent pixel-coordinate extraction. Preserve data-driven figures.

## Decision
Pass for continued research and Step 21, not unconditional journal submission. Findings support longer mean runtime under tested conditions, persistent write/swap increases, tiny comparison changes and exercised depth protection. Do not claim universally slower sorting, a causal size effect or identified mechanism for slowdown. No new timing experiments or algorithm tuning occurred. Literature/retraction screening, dedicated-hardware replication, full human verification and public artifact deposit remain open. Step 21 experiments not executed here.

## Reproduction
Place this audit folder alongside the source archives under /mnt/data (or adjust P in audit.py). Run python audit.py with numpy and pandas. extra.py checks materialized input files and Step 19 input schedule when those folders exist. Original archive remains unchanged. Logs record actual checks. Source archive SHA-256 below.
cb9679d6fef28af642c67e8cdf66a9e6627fc9e9dc9db4b9c557bfa9880b7e7f  /mnt/data/SAPS_step20_scalability_complete.zip
