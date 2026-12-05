# SAPS Quicksort Research Artifact

## Research Title

**When Does Adaptivity Pay Off? An Empirical Investigation of Information Acquisition, Decision Regret, and Risk-Aware Policies in Quicksort**

## Author

**Hussain Ali**

School of Electronic Engineering, Xidian University, Xi'an, China.

## Overview

This repository provides the computational research artifact for an empirical investigation of adaptive partition selection in Quicksort. The research examines information acquisition, decision regret, risk-aware policies, computational efficiency, and the trade-offs between comparison counts, data movement, and native execution time.

The repository contains frozen algorithm implementations, experimental protocols, input generators, benchmark datasets, raw experimental observations, statistical analysis scripts, verification procedures, and scientific figures.

## Repository Structure

| Directory | Description |
|---|---|
| saps_step04–08 | Algorithm development and preliminary experiments |
| saps_step09 | Frozen algorithm implementations and policies |
| saps_step10_core | Primary benchmark experiments |
| saps_step11 | Ablation and sensitivity analysis |
| saps_step12 | Static stress testing and validation |
| saps_step13 | Original scientific figures and statistical summaries |
| saps_step18 | C++ implementation and native verification |
| saps_step19 | Native runtime benchmarking |
| saps_step20_complete | Four-size scalability experiments |
| saps_step21 | Static and real-data-derived workloads |
| saps_step22 | Statistical verification and repeated-session diagnostics |
| scripts | Artifact verification and reproduction scripts |
| provenance | Research provenance and archived file information |

## System Requirements

The original native experiments used the following computational environment:

- Linux x86-64
- Python 3.13.5
- GCC 14.2.0
- C++17
- Boost.Sort 1.83
- GNU coreutils and taskset

Python dependencies appear in requirements.txt. Alternative computing environments require fresh verification.

## Installation and Verification

Clone the repository:

```bash
git clone https://github.com/Xidianian/saps-quicksort-research.git
cd saps-quicksort-research
```

Create a Python virtual environment and install dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Verify artifact integrity:

```bash
python scripts/verify_artifact.py
```

Reproduce principal statistical results:

```bash
python scripts/reproduce_statistics.py
```

Compile and test the native implementations:

```bash
bash scripts/build_native.sh
python scripts/smoke_native.py
```

## Figure Reproduction

Execute:

```bash
bash scripts/regenerate_figures.sh ../SAPS_regenerated_figures
```

Use a separate output directory to preserve the original research records.

The individual figure-generation scripts passed internal computational checks. Complete end-to-end execution of the combined wrapper requires further confirmation. Execution times and regenerated file hashes depend on the computational environment and software versions.

## Experimental Reproduction

Follow the protocols and README files within the respective experimental directories.

Fresh benchmark execution requires a separate working copy, compatible compiler dependencies, regenerated inputs where necessary, and renewed implementation-equivalence checks.

Some historical verification procedures require original executable hashes or private archival records excluded from this repository. The release verification scripts provide the primary checks for the distributed source-only artifact.

Do not overwrite the archived experimental measurements.

## Principal Experimental Results

| Evaluation | Result |
|---|---:|
| Family-weighted comparison savings | +0.027847% |
| Comparison savings, seed-block 95% CI | −0.038787% to +0.086419% |
| Four-size runtime savings | −25.605227% |
| Expanded static workload runtime savings | −26.986745% |
| Real-data-derived runtime savings | −12.635004% |
| Forced-reference timing diagnostic | −20.736216% |
| Phase II timed observations | 42,800 |

Negative runtime savings favor the Bentley–McIlroy reference implementation.

## Reproducibility and Limitations

The repository preserves archived experimental observations, frozen implementations, statistical verification procedures, and research provenance.

The reported results depend on the selected workloads, computational environment, and experimental assumptions. Timing repetitions do not represent independent workload samples. The timing-overhead diagnostics do not establish isolated causal component costs.

Internal computational verification supports the reported results. Independent external replication and complete clean-environment reproduction remain outstanding.

## Citation

Please refer to CITATION.cff for citation information.

## Licensing

Original author-owned software follows the MIT License.

Original author-owned research data, figures, and documentation follow the Creative Commons Attribution 4.0 International License.

Third-party materials retain their respective original licensing terms. See LICENSE, LICENSE-DATA.md, LICENSE_STATUS.md, and THIRD_PARTY_NOTICES.md.

## Repository and Release Status

Repository: https://github.com/Xidianian/saps-quicksort-research

Current version: 0.9.0-review

Public release and permanent DOI registration remain subject to completion of the outstanding release requirements.
