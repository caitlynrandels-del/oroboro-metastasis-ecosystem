# How Cancer Cells Spread Between Organs: A Computer Simulation

An exploratory model of how the body's linings and organ environments affect where spreading cancer cells settle (speculative, no clinical claims).

**Speculative computational model; no clinical claims.** Every result here describes how a simulation behaves. None of it describes patients, and none of it is medical advice.

This repository holds a concurrent, three-dimensional stochastic model of metastatic dissemination. The model follows on from the sequential cascade models in [oroboro-multidb-sim-v3](https://github.com/caitlynrandels-del/oroboro-multidb-sim-v3) and [oroboro-multidb-sim-v4](https://github.com/caitlynrandels-del/oroboro-multidb-sim-v4). The earlier write-ups are in [metastatic-cascade-analysis](https://github.com/caitlynrandels-del/metastatic-cascade-analysis).

## Paper

*From a sequential cascade to a concurrent three-dimensional ecosystem: a stochastic model of metastatic dissemination with physiologically grounded organs, a ciliated-lining construct and provisional cell shading.* Caitlyn Randels, 28 November 2026. 18 pages, 16 figures, 11 tables, 27 references.

- Full text in Markdown: [`paper/Concurrent_3D_Metastasis_Ecosystem_Bio_Grounded.md`](paper/Concurrent_3D_Metastasis_Ecosystem_Bio_Grounded.md)
- Full text in plain text: [`paper/Concurrent_3D_Metastasis_Ecosystem_Bio_Grounded.txt`](paper/Concurrent_3D_Metastasis_Ecosystem_Bio_Grounded.txt)
- Page images of the typeset PDF: [`paper/view.html`](paper/view.html) and [`paper/pages/`](paper/pages/)
- Build scripts: [`paper/build/`](paper/build/). These read every number in the paper from the analysis files.

**The PDF is not in this repository.** The interface used to upload these files accepts text only, so the PDF (and the DOCX) stayed on the project computer. The page SVGs show the typeset pages, and the `.md` and `.txt` files hold the complete text.

## Summary of findings

- **The earlier models are sequential.** v3 and v4 move every cell through a fixed sequence of stages each month. Cells do not interact within a month, and the model has no space.
- **Schematic ecosystem (`schematic/`).** In this run, all cells, organs, a circulation medium, an absorptive reservoir and auxiliary layers update from one shared snapshot per month inside a 3D tank. Parameters are sampled jointly, and Poisson-timed shocks perturb runs partway through.
  - The run simulated 187,200 tanks and performed 22,464,000 monthly reconciliation checks, with 0 failures.
  - P(overt) rose from 0.172 (v4) to 0.269 (95% CI 0.260–0.278).
  - The rise came entirely from seed-wave shocks: C0→C +0.120 (0.112 to 0.128). The other shocks, joint variability and update order had small or null effects.
- **Bio-grounded ecosystem (`bio/`).** Seven organs were given sourced values for oxygen tension, blood flow, mass, capillary type, stiffness and resident-immune properties. The run also used circulation order (venous return to lung, portal drainage to liver) and volumes scaled to organ mass. Nine couplings were retuned against the v4 targets and checked on held-out data.
  - The run simulated 242,000 tanks and performed 29,040,000 checks, with 0 failures.
  - Overt rates did not change: paired differences ranged from −0.004 to 0.000.
  - Organ involvement shifted. Fit loss was 12.93, compared with 11.40 for the schematic run and 6.10 for v4. Held-out first-site error (TVD) was 0.215, compared with 0.143 and 0.140.
- **Ciliated-lining construct ("carpet" and "strings").** This is a modelling construct of this project, loosely grounded in measured ciliary beat frequencies.
  - It lowered P(overt) by 0.029 (0.025 to 0.033).
  - The effect required the inter-hair strings. Organ–organ tethers had no detectable effect.
- **Provisional cell shading.** Each cell is given one of four bands: dark, quiet, active or overt. Per month, "active" dormant cells became overt 7.5× faster than "quiet" ones. These bands are an observable defined by the model, not a measured phenotype.
- **Overall.** In this model, concurrency and spatial coupling do not overturn the conclusions of the sequential model. Physiological grounding changes where lesions form, not how often. It did not improve agreement with the calibration targets or the held-out targets.

## Layout

| Path | Contents |
|---|---|
| `schematic/` | Schematic run: `code/`, docs (`EXECUTION_MODEL_VERDICT.md`, `MAPPING.md`, `RESULTS_SUMMARY.md`, `ITERATION_LOG.md`, `README_PLAIN.md`), analysis tables in `data/analysis/`, run logs, `charts/`, `midi/` |
| `bio/` | Bio-grounded run: `code/`, `params/` (organ properties), docs (`SOURCES.md`, `MAPPING.md`, `CELL_SHADING.md`, `LAUNCHER_NOTE.md`, `RESULTS_SUMMARY.md`, `ITERATION_LOG.md`), `data/analysis/`, `data/tune/`, `charts/`, `midi/`, `viewer/index.html` (3D viewer) |
| `bio/launcher/` | Copy of the `oro` launcher used to run the bio stages, the job file `jobs/eco-bio/main.py`, and stage and console logs |
| `paper/` | The paper as `.md` and `.txt`, figures, page SVGs, `view.html`, and build scripts |

Charts and figures are stored as SVG files that wrap the original PNG renders.

The MIDI output is a supplementary encoding of simulated cell states. The repository includes the bit-string state files (`*_states.txt`) and the `encoding_summary.json` files. The `.mid` binaries are not included.

## Not included

- Binary files: the paper PDF and DOCX, the `.mid` files, and intermediate `.pkl` files.
- Compressed raw row, tank and shock tables (`*.csv.gz`), and the per-arm raw run outputs in `data/runs/`. The analysis tables in `data/analysis/` are derived from these.
- Copies of third-party source documents (`bio/sources/`: article HTML and text captures, and the ICRP report PDF). The citations and URLs are listed in `bio/SOURCES.md` and in the paper's references.
- Host process details: `bio/launcher/logs/eco-bio_manifest.json` is a sanitised copy that keeps only the launcher and job process lines.

## Status

This is a speculative modelling exercise. The parameters, couplings and constructs (in particular the ciliated lining and the shading bands) are assumptions unless the paper explicitly gives a source for them. No clinical claims are made.

## Copyright / License
Copyright (c) 2026 Caitlyn Connor Randels. All rights reserved.

Viewing and interacting with the site at https://ccrandels.com/ is permitted. Copying, modifying, redistributing, or reusing the code, design, data, or concepts (including Oroboro, Orb logic, Unified System, and RMF) without written permission is prohibited.
