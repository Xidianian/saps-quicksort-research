# SAPS research Step 08F–08J

Reproduce using Python 3.13.5 and scikit-learn 1.8.0:

```
python -m pip install -r requirements.txt
python research.py
python audit.py
```

`research.py` generates actual counterfactual cost labels, fits bounded-depth multi-output regression trees, exports tree arrays for direct Python evaluation, and tests 12 configured policies plus a disabled control. `audit.py` checks the highest-ranked genuinely active feedback policy on the same development split as a secondary exploratory check, tests forced depth-budget exhaustion, and audits dataset alignment.

The six actions, ordered by ID, are ninther/split-end, ninther/DNF, ninther/Hoare, med3/split-end, med3/DNF, med3/Hoare. The first action uses med3 for m<=40 to match the reference. All controlled algorithms use a 24-element insertion cutoff and the original introspective depth budget. At root the policy always uses the reference; adaptation is possible only in descendants. Parent feedback is derived from existing partition counts, excludes pivot-selection writes, and includes a child/parent ratio, imbalance, finalized equal-key fraction, partition writes/key, partition comparisons/key, parent action ID and feedback-available flag. Hoare's equal-key removal fraction is zero by construction, not a duplicate estimator. No extra key comparisons are incurred to compute these features. Runtime overhead is not measured here.

Snapshots are actual depth-1 and depth-2 descendants from both branches of three fixed ninther trajectories (split-end, DNF, Hoare). Minimum size 64. Exact arrays deduplicated globally, retaining the first encountered feedback state, so some trajectory contexts are lost. Each action is followed by fixed guarded Bentley–McIlroy continuation under the remaining root depth budget. Target is action cost divided by reference action cost on the same snapshot. The reported MAPE concerns relative costs, not absolute-cost prediction; the actual reference is needed only for offline evaluation. Models use depth-4 trees with minimum 15 observations per leaf. Size/depth control includes remaining budget. Feedback model additionally receives parent statistics. No model sees distribution labels or actual action outcomes at inference.

Calibration thresholds 128/512/2048 and margins 0/0.02 were fixed before full-sort calibration. The acceptance criteria in acceptance.json are development engineering gates, not external journal standards. The reference is a controlled adaptation, not original production code. The primary calibration objective averages paired percentage savings within family-size cells then averages cells equally. Independent seeds and exact root deduplication apply within this stage; some deterministic arrays may overlap previous stages. Development has six stochastic families only. The secondary active check reuses the development split and is not independent confirmation. No final benchmark was accessed. No optimized runtime claim is supported.

Result: acceptance gate failed. Do not present the selected near-inactive configuration as an improved sorting algorithm. Preserve all negative findings. Training snapshots are limited in size/depth and derived from fixed trajectories; deeper on-policy behavior and generalization to larger arrays remain unresolved.
