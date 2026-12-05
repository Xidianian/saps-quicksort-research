# Step 17 literature and originality audit
Date: 2026-12-04. Basis: SAPS_JEA_ACM_Submission_update.docx, exact 28 bibliography entries.

## Status
All 28 entries have matching bibliographic search evidence or the supplied published article. This is a record-level check, not a complete DOI metadata field-by-field validation. 26 published records and two arXiv preprints. The matrix distinguishes inspected sections from abstract/metadata evidence. No algorithm or numerical data changed.

## Integrity screening
Targeted searches for AS2 and AHS correction/retraction notices returned no relevant notice in retrieved results. A direct Crossref request failed due to DNS/network restrictions. The registry-wide check is unfinished. No reference is certified retraction-free. Obtain https://gitlab.com/crossref/retraction-watch-data/-/raw/main/retraction_watch.csv and check all identifiers and normalized titles, then publisher Crossmark records; see https://www.crossref.org/documentation/retrieve-metadata/retraction-watch/.

## Closest-work interpretation
AS2: publisher excerpts and university record support workload/system-conditioned whole-sort selection, including 100K, 1M and 10M workloads. Full publisher article inaccessible. AHS: journal record confirms XGBoost and range/size/entropy selection; 2025 preprint methodology p.4 describes FSM and whole-sort selection including small-array insertion sort. Do not transfer exact preprint thresholds to published version without checking.
Martinez/Roura: published PDF introduction establishes sample overhead and exchange-sensitive pivot choice; no claim of novelty for acquisition accounting in general. Brodal et al.: 2004 report abstract shows runtime and swap adaptivity to inversions. Peters: preprint overview uses bad-partition feedback, duplicate handling and fallback. Elmachtoub et al.: published ICML PDF section 2 defines decision loss, so SAPS is a restricted application, not new decision theory. Juge: supplied PDF introduction describes run-based natural mergesort optimality. Complete line-by-line examination remains pending.
Kocamaz 2013 and Lagoudakis/Littman 2000 materially narrow the novelty claim: recursive learned selection is established. Add these references before submission; review their complete methods and reproducibility artifacts.

## Revised contribution
Controlled comparison of alternative pivot/partition actions on identical recursive states with fixed continuation; empirical accounting for structural acquisition costs and reference-relative downside; measured discrepancy between prediction accuracy and decision gains; multidimensional operation-count and tail-risk evidence. No universal superiority, priority or theoretical optimality claim. Runtime and scalability are prospective outcomes, not present contributions.

## Gate
Partial pass for design continuation; not submission clearance. Obtain AS2, final AHS, Kocamaz and Lagoudakis full texts, complete DOI metadata and retraction screening before final originality claims. Proceed to frozen equivalent C++ verification without retuning.
