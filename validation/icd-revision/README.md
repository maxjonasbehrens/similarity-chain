# Coding revisions in mortality data (ICD-9 to ICD-10)

Code for the supplement section "Coding revisions in mortality data: when the
field's own remedy cannot work".

## Data

The National Center for Health Statistics (NCHS) coded the US deaths of 1996
under both revisions and released the file for public use, without
registration:

`ftp.cdc.gov/pub/health_statistics/nchs/datasets/Comparability/icd9_icd10/`

The scripts need two files from that folder. Neither is part of this
repository:

- `ICD9_ICD10_comparability_public_use_ASCII.ZIP` (130 MB, 1.6 GB unpacked,
  2,318,212 records), for `parse_comparability.py` and
  `excluded_selection_check.py`.
- `Classify_to_113_list.sas`, for `build_113_map.py`.

Without the download, everything from step 3 on runs from the aggregated
counts in `comparability_counts.json` (deaths per pair of ICD-9 and ICD-10
category; no individual records).

## Steps

Python 3, standard library only. Run from this folder.

```bash
python3 build_113_map.py              # 1. icd113_maps.json, from Classify_to_113_list.sas
python3 parse_comparability.py ICD9_ICD10_comparability_public_use_ASCII.dat
                                      # 2. comparability_counts.json
python3 correspondence_summary.py     # 3. correspondence_summary.json
python3 demonstration.py              # 4. prints the tables in demonstration_output.txt
python3 remedy_percategory.py         # 5. remedy_percategory.json
python3 remedy_granularity.py         # 6. remedy_granularity.json
python3 excluded_selection_check.py ICD9_ICD10_comparability_public_use_ASCII.dat
                                      # 7. excluded_profile.json
```

## Where the numbers of the paper come from

| Number in the supplement | File |
|---|---|
| 2,296,922 deaths, 171,872 (7.48%) change category | `correspondence_summary.json` |
| Comparability ratios 0.695 (pneumonia) and 1.581 (Alzheimer's disease), with retention and purity | `correspondence_summary.json`, `demonstration_output.txt` |
| 59 causes with at least 5,000 ICD-9 deaths: 21 met, 24 not met, 14 between | `correspondence_summary.json`, `remedy_percategory.json` |
| 46.0% of the ICD-9 deaths in the 59 causes | `correspondence_summary.json` |
| Ratio ranges 0.979 to 1.036 and 0.695 to 1.632 | `correspondence_summary.json` |
| Spearman correlation -0.908 | `correspondence_summary.json` |
| Alcoholic liver disease: ratio 1.001, retention and purity about 87% | `correspondence_summary.json` |
| 16 chapter groups: 92.5% to 95.2% of deaths keep their category | `remedy_granularity.json` |

`excluded_selection_check.py` profiles the 21,290 records that NCHS flags for
exclusion; the paper does not report it.
