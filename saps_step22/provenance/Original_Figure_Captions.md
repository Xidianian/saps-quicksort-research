**Figure 1.** Integrated research design. Development experiments precede the freeze; primary, explanatory and static stress-test datasets remain separate. Counts denote sorting executions, not independent statistical units.

**Figure 2.** Guarded SAPS v4 execution and actual exported decision tree (thresholds rounded for display only). Root and subarrays below 128 elements use A0; insertion and introspective guards take precedence. BM denotes the controlled guarded Bentley–McIlroy adaptation.

**Figure 3.** Primary benchmark: 186 matched arrays of 10,000 elements. Panel (a) reports arithmetic mean comparisons per input; panel (b) reports within-family mean paired percentage savings against BM. Six deterministic families contribute one input each; six stochastic families contribute 30 each.

**Figure 4.** Primary benchmark uncertainty. Panel (a) compares stratified and seed-block percentile bootstrap 95% intervals (10,000 replicates; seed 22001). SAPS v1, whose mean savings are −86.37%, is omitted from the magnified panel and retained in Table 3. Panel (b) shows the SAPS v4 90% t interval and the ±1 percentage-point margin fixed before the retrospective TOST calculation; 30 seed blocks, conditional on fixed families and assumptions. No equivalence claim extends to runtime or individual inputs.

**Figure 5.** Explanatory evaluation on 66 matched inputs at n = 10,000. Intervals are unadjusted exploratory stratified bootstrap 95% intervals. Feature removal retrains the original learner; action ablation remaps the fixed tree. Risk removal is reported separately to preserve the panel scale. No retuning follows these results.

**Figure 6.** Primary benchmark data movement and analytical cost sensitivity. Operation changes use aggregate counts; swaps are included in array writes and must not be added to writes. Modeled savings use J = rC + W, excluding sample writes, inference, feedback arithmetic and machine-level effects. Break-even ratios are 29.44 (aggregate) and 59.17 (family-weighted); these are not measured execution times.

**Figure 7.** Static policy-targeted stress tests and observed deterioration tails. Panel (a) uses five constructed instances per size and generator (70 inputs total). Panel (b) shows positive deterioration frequencies, using all inputs as denominators; Step 10 and Step 11 are not pooled. Both maximum historical losses occur on Zipf-like inputs. No claim of complete adaptive-comparator adversarial coverage.
