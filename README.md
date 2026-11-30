# The Similarity Chain

Resources for the paper "The Similarity Chain: A Specification Protocol for
Data Integration" (Behrens et al., manuscript in preparation).

The similarity chain is a protocol for stating, before the analysis, which
similarity between data sources an integration task requires. This repository
holds the catalogs, the agent skill, and the code of the validation studies
reported in the paper.

## Contents

| Path | What it is | License |
|---|---|---|
| `skill/similarity-chain/` | Agent skill that walks a researcher through the chain and writes a similarity report | CC BY 4.0 |
| `skill/similarity-chain/references/01-decision_catalogue.md` | Task catalog: twenty integration tasks with their required subspaces and gate sequences | CC BY 4.0 |
| `skill/similarity-chain/references/02-design_similarity.md`, `03-data_similarity.md`, `04-model_similarity.md` | Catalogs of conditions and dissimilarity functions, one per subspace | CC BY 4.0 |
| `skill/similarity-chain/references/05-failure_cases.md`, `06-report_template.md` | Failure cases and the report template | CC BY 4.0 |
| `validation/pooling-plasmode/` | Pooling plasmode on the IMPACT database, with protocol and results (`plasmode/`). The folders `impact/` and `rgbsg/` hold two earlier known-answer cases of the same protocol, which the paper does not report | MIT (code), CC BY 4.0 (protocol, results) |
| `validation/instrument-plasmode/` | Instrument plasmode on depression scales, with protocol and results | MIT (code), CC BY 4.0 (protocol, results) |
| `validation/icd-revision/` | Coding-revision case of the supplement: US deaths coded under ICD-9 and ICD-10 | MIT (code), CC BY 4.0 (results) |
| `user-study/` | User study: protocols, packets, survey instruments, scoring code and aggregated results (file guide in `user-study/README.md`) | MIT (code), CC BY 4.0 (text) |

The skill's catalogs follow the catalogs printed in the paper's supplement.
Where the two differ, the supplement is authoritative.

## Using the skill

Copy the folder `skill/similarity-chain/` into the skills directory of your
agent, for example `.claude/skills/similarity-chain/` for Claude Code. Then
describe your integration task to the agent. For the Claude apps, upload
`skill/similarity-chain.zip` as a custom skill in the settings. The skill has not yet been
evaluated with users: the user study in the paper tested a plain-language
specification drawn from the same catalog.

## Reproducing the validation studies

The plasmode studies and the user study use public data that ship with R
packages. The coding-revision case uses a public file of the National Center
for Health Statistics; see `validation/icd-revision/README.md`. No data file with
individual records is part of this repository; the scripts load or regenerate
them.

Requirements: R (tested with 4.4.0) with the packages `metamisc` (0.4.0),
`survival` (3.5-8) and `jsonlite`; Python 3.12 with `numpy`, `pandas` and
`scipy` (see `validation/instrument-plasmode/requirements.txt`).

Pooling plasmode (IMPACT database from `metamisc`):

```bash
cd validation/pooling-plasmode/plasmode
Rscript pool_plasmode.R sanity   # one target, two repeats, about 30 seconds
Rscript pool_plasmode.R          # full grid, about 11 minutes, writes cells.csv and summary.json
```

Instrument plasmode (Rotterdam cohort from `survival`):

```bash
cd validation/instrument-plasmode
Rscript export_rotterdam.R       # writes rotterdam.csv (not tracked)
python3 plasmode_meta.py         # about 20 seconds, writes plasmode_primary.json
```

Coding-revision case (Python standard library only; steps and the data source
are in `validation/icd-revision/README.md`):

```bash
cd validation/icd-revision
python3 correspondence_summary.py   # from the aggregated counts, no download needed
```

User study:

```bash
cd user-study
Rscript build_packets.R          # regenerates packets/ and KEY_numbers.json (seed 20260903)
Rscript executor.R               # which check class catches which difference, writes executor/
Rscript precision.R              # precision of the check classes on clean data, writes executor/precision.csv
```

Runtimes are from one laptop. The outputs in this
repository were reproduced byte for byte from a clean copy before the release.

`score.py`, `uptake.py` and `counterfactual.py` need the participants' check
plans, which are not public (see below). Their aggregated outputs are in
`user-study/scoring/`.

Each study folder has a `PROTOCOL.md`, written before the study ran. The
protocols are working documents, deposited as they stood: references to files
outside this repository and to manuscript section numbers point to the working
repository and to earlier drafts. Results are in `RESULTS.md` (plasmode
studies) and in `user-study/scoring/` and `user-study/executor/`.

## What is not included

- Individual check plans of the user-study participants. The participants
  consented to publication of their answers under a participant number in the
  paper and its supplement only.
- Row-level plasmode datasets of packets P1 to P4. `build_packets.R`
  regenerates them from the IMPACT data.
- The IMPACT and Rotterdam source data. They are available in the R packages
  `metamisc` and `survival`.
- The NCHS file with one record per death (1.6 GB) and the NCHS classification
  program. Both are public downloads.

- Files that the protocols name but that are not listed above (for example
  `pilot/`, `assign.R`, `raw/`, the survey app). They belong to the working
  repository.

## Data sources

- IMPACT: 15 studies of traumatic brain injury, as distributed with the R
  package `metamisc` (Steyerberg et al., Statistics in Medicine 2019;38:4290).
- Rotterdam and GBSG breast-cancer cohorts, as distributed with the R package
  `survival`; see its documentation for the original sources.
- Conversion between two depression scales: the published map cited in the
  paper (Furukawa et al. 2019); only its anchor points are used.
- US deaths of 1996 coded under ICD-9 and ICD-10: comparability file of the
  National Center for Health Statistics.

## Citation

Please cite the paper and this repository; see `CITATION.cff`. Version 1.0.0
is archived on Zenodo: https://doi.org/10.5281/zenodo.24687727. The DOI
https://doi.org/10.5281/zenodo.24687726 always resolves to the latest version.

## License

Code is released under the MIT License (`LICENSE`). The catalogs, the skill
text, the protocols and the study materials are released under the Creative
Commons Attribution 4.0 International License (`LICENSE-CC-BY-4.0.md`).

## Contact

Max Behrens, Institute of Medical Biometry and Statistics, Faculty of Medicine
and Medical Center, University of Freiburg.
ORCID: https://orcid.org/0000-0002-4185-4702
