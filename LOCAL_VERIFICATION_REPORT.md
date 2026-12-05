# Local Computational Verification Report

## Research Artifact

SAPS Quicksort Research Artifact

**Author:** Hussain Ali  
**Affiliation:** School of Electronic Engineering, Xidian University, Xi'an, China.

## Verification Environment

- Operating system: Windows with Ubuntu WSL
- Linux Python: 3.13.5
- GCC: 15.2.0
- Boost: 1.90
- NumPy: 2.3.5
- pandas: 2.2.3
- SciPy: 1.17.0
- Matplotlib: 3.10.8

## Verification Results

| Verification procedure | Result |
|---|---|
| Archived research file integrity | PASS (671/671) |
| Release checksum manifest | PASS |
| Frozen source and protocol checksums | PASS (13/13) |
| Archived figure checksums | PASS (14/14) |
| Principal statistical reproduction | PASS |
| Ablation verification | PASS (11 variants) |
| Four-size scalability statistics | PASS |
| Extended workload statistics | PASS |
| Repeated-session diagnostic statistics | PASS |
| Native C++ compilation | PASS with warnings |
| Counted implementation correctness | PASS (24/24) |
| Release implementation correctness | PASS (24/24) |
| Complete figure-generation wrapper | PASS (exit code 0) |
| PNG figure inventory | PASS (14/14) |
| SVG figure inventory | PASS (14/14) |
| Matched figure pairs | PASS (14/14) |
| Post-regeneration archive integrity | PASS |

## Verification Limitations

The local verification reproduced selected statistical results from archived observations, compiled the native implementations, passed the correctness smoke tests, and successfully executed the figure-generation workflow.

The compiler reported return-type warnings in two archived C++ source files. The original sources remain unchanged.

These checks establish artifact integrity and limited computational reproducibility. They do not establish full independent benchmark replication or byte-identical figure regeneration. Verification of redesigned manuscript figures against their numerical sources remains necessary.

## Repository

https://github.com/Xidianian/saps-quicksort-research

## Reserved Zenodo DOI

10.5281/zenodo.24867984

DOI registration remains pending publication of the approved research artifact.
