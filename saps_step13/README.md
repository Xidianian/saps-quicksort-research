# Step 13: Publication figures and tables

Seven numbered main figures (PDF vector, editable SVG text/paths, 600 dpi PNG), six editable Word tables and CSV versions. Publication_Figures.pdf is a seven-page proof with captions; Manuscript_Tables.pdf is a six-page proof. Individual vector PDFs have no external captions and are intended for submission; use Figure_Captions.md. Tables use a neutral provisional layout, not a specific journal template. Final journal-specific sizing and file-format requirements remain to be checked during Step 14.

## Reproduction
Run Python scripts from this directory: `python make_figures.py`, `python make_tables.py`, `python make_supplement.py`, `python make_preview.py`. Dependencies: matplotlib, numpy, pandas, scipy, python-docx, PyMuPDF, reportlab. Word PDF proof generated separately with LibreOffice. SVG files are editable in vector design software; the charts are also reproducible from source scripts and CSVs. No new sorting runs or algorithm tuning occurred.

## Evidence hierarchy
- Step 10: 930 primary executions on 186 inputs at n=10,000; 264 other executions descriptive only. Includes previously inspected 24 core inputs; not blind confirmatory.
- Step 11: 726 explanatory runs on 66 inputs, six deterministic cases repeated by design; exploratory intervals unadjusted.
- Step 12: 140 static targeted stress runs on 70 inputs, not full adaptive comparator adversarial tests. TOST uses 30 seed blocks and +/-1 percentage point margin fixed before retrospective calculation after primary results known. Mean comparison equivalence is conditional on input families, scale and assumptions, not individual performance, data movement or runtime.
- Supplement S1 uses absolute candidate-action cost MAPE and snapshot-weighted savings with pilot acquisition included; S2 uses relative cost MAPE and parent-weighted savings. Do not pool or compare MAPE scales directly.
- Movement analysis uses aggregate counts or explicitly identified family-weighted metric. Swaps overlap array writes. Break-even is a modeled operation-cost crossing, not measured time.

## File mapping
Source CSVs copied from archived steps 10–12, JSON summaries from steps 07BCD and 08F–J, and exact frozen policy JSON. All are available in source_data. Supplement contains S1/S2, earlier descriptive context, protocols and deviation notes. Original executable research packages remain separate. Tables and figures are generated from archived outputs; captions preserve dataset roles and limitations.
