"""Are the 21,290 excluded records different from the analytic sample?

NCHS retained them deliberately: "in order to provide a means to assess
potential selection bias using the characteristics of the records flagged for
exclusion." This script does that.

The excluded records HAVE ICD-9 codes -- only the ICD-10 side is missing. So the
ICD-9 cause distribution is comparable between groups, and it is the comparison
that matters: comparability ratios are computed per cause category, so exclusion
concentrated in particular causes biases those categories' ratios.

Documented reasons for exclusion:
  1. original MICAR/SuperMICAR input files lost
  2. records amended after submission (cause pending investigation, or later
     determined incorrect) -- ICD-9 corrected, ICD-10 not

Reason 2 predicts over-representation of causes requiring investigation, i.e.
external causes. Tested below.
"""
import json
import sys
from collections import Counter
from math import sqrt
from pathlib import Path

# Path to the NCHS file, as first argument or in the working directory (see README.md).
DAT = Path(sys.argv[1] if len(sys.argv) > 1 else "ICD9_ICD10_comparability_public_use_ASCII.dat")
HERE = Path(__file__).parent
STRIDE, DATA_LEN = 691, 689

F = {"sex": (58, 59), "ager27": (68, 70), "racer3": (61, 62), "educ": (51, 53),
     "month": (54, 56), "place": (74, 75), "marital": (76, 77),
     "hisprrec": (81, 82), "cause9": (141, 145), "uc10": (443, 447)}

maps = json.load(open(HERE / "icd113_maps.json"))
M9 = maps["icd9"]
LAB = {int(k): v for k, v in maps["labels"].items()}


def cat9(code):
    c = code.strip()
    if c in M9:
        return M9[c]
    if len(c) == 4 and c[:3] in M9:
        return M9[c[:3]]
    return 0


def smd(p1, p0):
    """Standardised difference for a proportion."""
    v = (p1 * (1 - p1) + p0 * (1 - p0)) / 2
    return abs(p1 - p0) / sqrt(v) if v > 0 else 0.0


def main():
    inc = {k: Counter() for k in F if k not in ("cause9", "uc10")}
    exc = {k: Counter() for k in F if k not in ("cause9", "uc10")}
    inc_cat, exc_cat = Counter(), Counter()
    n_inc = n_exc = 0

    with open(DAT, "rb") as fh:
        while True:
            chunk = fh.read(STRIDE * 20000)
            if not chunk:
                break
            for i in range(0, len(chunk) - STRIDE + 1, STRIDE):
                rec = chunk[i:i + DATA_LEN].decode("latin-1")
                excluded = not rec[F["uc10"][0]:F["uc10"][1]].strip()
                tgt, tcat = (exc, exc_cat) if excluded else (inc, inc_cat)
                for k in tgt:
                    tgt[k][rec[F[k][0]:F[k][1]]] += 1
                tcat[cat9(rec[F["cause9"][0]:F["cause9"][1]])] += 1
                if excluded:
                    n_exc += 1
                else:
                    n_inc += 1

    print(f"analytic sample {n_inc:,}   excluded {n_exc:,} "
          f"({100*n_exc/(n_inc+n_exc):.2f}%)\n")

    print("=" * 76)
    print("DEMOGRAPHICS  (max |SMD| across levels of each variable)")
    print("=" * 76)
    for k in inc:
        worst = (0.0, None, 0, 0)
        for lvl in set(inc[k]) | set(exc[k]):
            p1 = exc[k][lvl] / n_exc
            p0 = inc[k][lvl] / n_inc
            d = smd(p1, p0)
            if d > worst[0]:
                worst = (d, lvl, p0, p1)
        d, lvl, p0, p1 = worst
        flag = "  <-- ALARM" if d > 0.10 else ""
        print(f"  {k:9s} max|SMD| = {d:.3f}   (level {lvl!r}: "
              f"{100*p0:.2f}% incl vs {100*p1:.2f}% excl){flag}")

    print("\n" + "=" * 76)
    print("ICD-9 CAUSE DISTRIBUTION  -- the comparison that matters")
    print("=" * 76)
    rows = []
    for c in set(inc_cat) | set(exc_cat):
        tot = inc_cat[c] + exc_cat[c]
        if tot < 2000:
            continue
        rows.append((exc_cat[c] / tot, c, inc_cat[c], exc_cat[c]))
    rows.sort(reverse=True)
    base = n_exc / (n_inc + n_exc)
    print(f"\noverall exclusion rate: {100*base:.2f}%")
    print(f"\n{'excl%':>7} {'x base':>7} {'n_excl':>7}  category (>=2,000 deaths)")
    print("-" * 76)
    for r, c, ni, ne in rows[:10]:
        print(f"{100*r:7.2f} {r/base:7.1f} {ne:7,}  {LAB.get(c,'?')[:44]}")
    print("  ...")
    for r, c, ni, ne in rows[-3:]:
        print(f"{100*r:7.2f} {r/base:7.1f} {ne:7,}  {LAB.get(c,'?')[:44]}")

    json.dump({"n_included": n_inc, "n_excluded": n_exc,
               "excl_by_cause": {str(c): exc_cat[c] for c in exc_cat},
               "incl_by_cause": {str(c): inc_cat[c] for c in inc_cat}},
              open(HERE / "excluded_profile.json", "w"))


if __name__ == "__main__":
    main()
