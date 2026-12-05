# Step 20 — Partial scalability evaluation

Status: complete at 1,000 and 100,000; 10,000 reused from Step 19. One-million-element size not executed. No claim of completion across all planned sizes.

## Method
Unmodified Step 19 binaries and frozen generators, CPU 0, four algorithms, 12 families, 30 stochastic seeds per family plus six fixed deterministic arrays per size; one warm-up and ten timed repetitions per algorithm/input. Random seed 31001 restarted per size. Fingerprint and schedule manifests frozen per new size prior to timing. SHA-256 screening against 945 accessible historical hashes; six deterministic overlaps per size, no screened stochastic overlap. Separate instrumented counts. No tuning. See Protocol20.md and Deviation20.md.

## Results
New: 372 arrays, 14,880 retained timed sorts, 1,488 warm-ups, 744 instrumented sorts. All retained sorts correct. Combined with Step 19: 558 arrays, 22,320 timed sorts, 2,232 warm-ups, 1,116 counted sorts. No depth violations or natural fallback. Complete raw timing and count data for three sizes included.

Family-weighted runtime saving (positive favors SAPS): 1,000: -22.986655%, CI [-23.736472,-22.225028]; 10,000: -27.060320%, CI [-28.348324,-25.972954]; 100,000: -23.195861%, CI [-23.587299,-22.802201]. Equal-weight family-size mean over the three completed sizes -24.414279%, joint seed-block percentile CI [-24.917489,-23.976905]. Difference in savings (100,000 minus 1,000): -0.209205 percentage points, CI [-1.174144,0.716458]. No evidence of a systematic size-related reduction in penalty across these endpoints. These intervals condition on observed timing medians, selected families and fixed deterministic inputs; they do not account for host/session variability.

Aggregate comparison changes: -0.038728%, -0.076543%, -0.055516%; writes +3.528560%, +2.260189%, +2.427289%; swaps +6.132380%, +3.543832%, +3.669299%, respectively. Family-weighted comparison savings +0.029784%, +0.065781%, -0.008905%. Distinguish aggregate counts from equal-family estimands. PDQsort has lowest marginal median time in all three sizes. No causal overhead attribution.

## Deviations and limitations
100,000 benchmark interrupted by tool timeout after 124 complete blocks and 43 rows from next block. Original raw records retained in 100000/raw_interrupted.csv; resumed records in resume_raw.csv; primary raw.csv combines completed blocks and full rerun of interrupted block. No performance-based filtering. Different timing sessions, virtualized hardware, possible host interference, timing noise, fixed deterministic observations, no dedicated hardware or hardware counters. Million-element size not started. Existing protocol and previous results unchanged. No external replication or human verification. Source and binaries reused rather than recompiled this step. Full-scale continuation and independent replication required before submission.
