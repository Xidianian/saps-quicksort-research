# SAPS Quicksort Research Artifact

**Hussain Ali** — School of Electronic Engineering, Xidian University, Xi’an, China.

**Zhu Hao** — School of Artificial Intelligence, Xidian University, Xi’an, China.

Research artifact for the accompanying manuscript. Author information follows the current manuscript; release approval remains pending.

Version 0.9.0-review. Do not publish until release gates in RELEASE_CHECKLIST.md pass. This package supports the paper *When Does Adaptivity Pay Off? An Empirical Investigation of Information Acquisition, Decision Regret, and Risk-Aware Policies in Quicksort*. Author metadata follows the manuscript, pending author approval. No public repository or DOI exists yet.

## Evidence and layout
The step directories preserve original archived relative paths and bytes. `saps_step09/frozen/` holds frozen Python implementations and policy files; `saps_step18/native18.cpp` holds the native port. Original benchmark inputs and results reside in `saps_step10_core`, `saps_step11`, and `saps_step12`. Step 19 has native 10K records; `saps_step20_complete` includes all four sizes; Step 21 contains 182 workload cases, including the real-derived NPZ arrays and adversary diagnostics; Step 22 contains six-session diagnostics and 14 archived PNG/SVG figure pairs, tables, and the claims matrix. Steps 04–08 retain development evidence. Early stages 01–03 are retrospective records; see `provenance/original_EARLY_STAGES_RETROSPECTIVE.md`. Step 23 author-review manuscript and supplement belong in the separate private manuscript package. Historical source archive SHA-256 digests, source paths, selected-file digests, and exclusions appear in `provenance/`. The full original private master remains unchanged. No research activity dates were reassigned.

## Installation
Linux x86-64 with Python 3.13.5, GCC 14.2.0 (C++17), Boost.Sort headers (original Boost 1.83), and GNU coreutils/taskset. The current verification environment uses the recorded Python dependencies; equivalent environments require fresh verification. Install system compiler and Boost development headers using your Linux distribution package manager. Create and activate a virtual environment, then:

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/verify_artifact.py
python scripts/reproduce_statistics.py
bash scripts/build_native.sh
python scripts/smoke_native.py
```

The verification scripts read archived data; build products go into `_build/`. They do not replace raw records. The new statistical audit checks principal estimates and intervals; it does not replicate every statistic, full original execution or independent hardware measurement. The archived Step 22 full audit reports more extensive checks. Rebuild hashes differ from archived binary hashes when the environment changes.

## Reproduce figures and numerical summaries

```sh
bash scripts/regenerate_figures.sh ../SAPS_regenerated_figures
```

Use a new output directory. The wrapper runs the archived Step 13, 19, 20 and 21 scripts and a standalone extraction of the Step 22 diagnostic plotting routine. All constituent scripts passed individually; the combined wrapper reached the execution time limit in Step 24, so its full end-to-end exit status remains unverified. New output may differ in file bytes due to renderer versions. Original 14 figure pairs remain unchanged.

## Fresh experiments (separate working copy only)
1. Follow the per-step README/protocol, build fresh executables, retain compiler/environment hashes, and verify Python–C++ equivalence before timing. For the original 930 comparisons, run `python saps_step22/replay22.py` in a copy; its output replaces the replay CSV in that copy only. For Step 18, run the original build/verification commands from its directory. Some archival verification scripts check original binary hashes or require the original ZIPs, including the private master; obtain those through the authorized private record and preserve the original layouts. The source-only candidate intentionally omits original binaries and full private archives, so these legacy archive-level checks are not turnkey with this release alone. Use `scripts/verify_artifact.py` for release checks instead.
2. Step 19 `reproduce.sh` retains the original schedule. The stored input text is included. CPU 0 must be available or document a prospective affinity amendment; do not silently edit archived records. New measured times differ from archived ones.
3. For Step 20, regenerate million-element arrays using `regenerate20E.py` (approximately 1 GB space) in a copy; compare fingerprints. Original checkpoint runner expects archived executable checksums. Use the private original binary records on a compatible host or document a separate rebuilt-binary replication protocol with renewed equivalence tests. The source-only build is not a substitute for original executable identity. See `saps_step20_complete/README.md`.
4. Step 21 runner expects `adversary21`, `timing20`, and `counted20` in its folder. Rebuild from the retained sources and verify; the NPZ inputs and original schedule are retained. Step 22 runner expects `diagnostic22` in its folder. Copy fresh executables into a disposable replication workspace before launching. Do not overwrite archived timing or count files. Full timing benchmarks and all legacy validation workflows have not been rerun in Step 24.

## Principal results reproduced in Step 24
- Original family-weighted mean comparison saving: +0.027847%, seed-block 95% CI [-0.038787%, +0.086419%].
- Joint four-size runtime saving: -25.605227%, 95% CI [-25.987044%, -25.266891%].
- Static and real-derived means: -26.986745%, -12.635004% respectively (real-derived descriptive only).
- Forced-reference diagnostic: -20.736216%, not a pure feedback-cost estimate.
- Main/diagnostic Phase II timed observations: 42,800; repetitions are not independent workload samples.

These results are conditional on selected workloads, virtualized timing environment, and statistical assumptions. No universal superiority, causal size effect, or external replication claim is made. Review Step 22 Acceptance_Report.md and Claims_Matrix.csv.

## Licensing and release
Read LICENSE_STATUS.md and THIRD_PARTY_NOTICES.md. No new license granted. The metadata draft is not a valid deposit submission until required rights, author names (including correct family/given-name order), visibility, and release version receive approval. Read RELEASE_CHECKLIST.md and UPLOAD_GUIDE.md. Nothing has been uploaded or published.
