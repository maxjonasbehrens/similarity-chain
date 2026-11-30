"""Parse the NCHS ICD-9/ICD-10 comparability file.

2,318,212 US deaths (1996), each coded under BOTH revisions. Record stride is
691 bytes: 689 of data plus CRLF. The SAS layout's lrecl=720 is padding.

Field offsets are 1-based in the SAS input statement; converted to 0-based here.

Outputs aggregate counts only -- no record-level data leaves this script.
"""
import json
import sys
from collections import Counter
from pathlib import Path

# Path to the NCHS file, as first argument or in the working directory (see README.md).
DAT = Path(sys.argv[1] if len(sys.argv) > 1 else "ICD9_ICD10_comparability_public_use_ASCII.dat")
HERE = Path(__file__).parent
STRIDE, DATA_LEN = 691, 689

# 1-based SAS position -> 0-based python slice
F = {
    "cause9":   (141, 145),   # @142 cause $4    ICD-9 underlying cause
    "uc10":     (443, 447),   # @444 uc10  $4    ICD-10 underlying cause
    "sex":      (58, 59),     # @59
    "ager27":   (68, 70),     # @69
    "year":     (114, 118),   # @115
    "compflag": (440, 441),   # @441
}

maps = json.load(open(HERE / "icd113_maps.json"))
M9 = maps["icd9"]
M10 = maps["icd10"]
LABELS = {int(k): v for k, v in maps["labels"].items()}


def cat(code, table):
    """Map a raw code to its 113-list category. 0 = residual 'all other causes'."""
    c = code.strip()
    if not c:
        return 0, False
    if c in table:
        return table[c], True
    if len(c) == 4 and c[:3] in table:      # 4-char code, 3-char rule
        return table[c[:3]], True
    return 0, False


def main():
    # NCHS documentation, p.101: 21,290 records (0.9%) lack ICD-10 information
    # and carry compflag='Y'. "records that should be excluded for the analysis
    # of comparability are identified by blank spaces in ... (ICD-10 underlying
    # cause code)". Causes: original MICAR input files lost; and records amended
    # after submission where the ICD-9 code was corrected but the ICD-10 was not.
    # NCHS retained them deliberately so users can check the excluded group for
    # selection bias -- so we count them rather than dropping them silently.
    n = 0                     # analytic sample (dual-coded)
    n_excluded = 0
    excl_profile = Counter()  # characteristics of the excluded, per NCHS' intent
    pair = Counter()          # (cat9, cat10) -> count   [the confusion matrix]
    unmatched9 = Counter()
    unmatched10 = Counter()
    years = Counter()
    flags = Counter()

    with open(DAT, "rb") as fh:
        while True:
            chunk = fh.read(STRIDE * 20000)
            if not chunk:
                break
            for i in range(0, len(chunk) - STRIDE + 1, STRIDE):
                rec = chunk[i:i + DATA_LEN].decode("latin-1")
                c9 = rec[F["cause9"][0]:F["cause9"][1]]
                c10 = rec[F["uc10"][0]:F["uc10"][1]]
                if not c10.strip():                 # NCHS exclusion rule
                    n_excluded += 1
                    excl_profile[("sex", rec[F["sex"][0]:F["sex"][1]])] += 1
                    excl_profile[("ager27", rec[F["ager27"][0]:F["ager27"][1]])] += 1
                    continue
                k9, ok9 = cat(c9, M9)
                k10, ok10 = cat(c10, M10)
                if not ok9:
                    unmatched9[c9.strip()] += 1
                if not ok10:
                    unmatched10[c10.strip()] += 1
                pair[(k9, k10)] += 1
                years[rec[F["year"][0]:F["year"][1]]] += 1
                flags[rec[F["compflag"][0]:F["compflag"][1]]] += 1
                n += 1

    print(f"analytic sample (dual-coded): {n:,}")
    print(f"excluded per NCHS rule:      {n_excluded:,} "
          f"({100*n_excluded/(n+n_excluded):.2f}%)")
    print(f"years: {dict(years.most_common(5))}")
    print(f"comparability flag values: {dict(flags.most_common(5))}")
    um9 = sum(unmatched9.values()); um10 = sum(unmatched10.values())
    print(f"unmatched ICD-9 codes:  {um9:,} ({100*um9/n:.2f}%) "
          f"across {len(unmatched9):,} distinct")
    print(f"unmatched ICD-10 codes: {um10:,} ({100*um10/n:.2f}%) "
          f"across {len(unmatched10):,} distinct")
    if unmatched9:
        print("  top unmatched ICD-9 :", unmatched9.most_common(5))
    if unmatched10:
        print("  top unmatched ICD-10:", unmatched10.most_common(5))

    tot9 = Counter(); tot10 = Counter()
    for (a, b), c in pair.items():
        tot9[a] += c
        tot10[b] += c

    out = {
        "n_records": n,
        "n_excluded": n_excluded,
        "confusion": {f"{a}|{b}": c for (a, b), c in pair.items()},
        "total_icd9": dict(tot9),
        "total_icd10": dict(tot10),
        "labels": {str(k): v for k, v in LABELS.items()},
        "unmatched": {"icd9": um9, "icd10": um10},
    }
    json.dump(out, open(HERE / "comparability_counts.json", "w"))
    print(f"wrote {HERE / 'comparability_counts.json'}")

    # agreement at the category level
    same = sum(c for (a, b), c in pair.items() if a == b)
    print(f"\nsame 113-category under both revisions: {same:,} ({100*same/n:.2f}%)")
    print(f"MOVED category: {n-same:,} ({100*(n-same)/n:.2f}%)")


if __name__ == "__main__":
    main()
