"""Summary numbers of the coding-revision case, from the aggregated counts.

Reads comparability_counts.json (deaths per pair of ICD-9 and ICD-10 category
on the NCHS list of 113 causes) and writes correspondence_summary.json.

For each cause with at least 5,000 ICD-9 deaths:
  retention = share of its ICD-9 deaths that stay in the category under ICD-10
  purity    = share of its ICD-10 deaths that were in the category under ICD-9
  ratio     = ICD-10 deaths / ICD-9 deaths (the comparability ratio)
"""
import json
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).parent
d = json.load(open(HERE / "comparability_counts.json"))
conf = {tuple(k.split("|")): v for k, v in d["confusion"].items()}
lab = d["labels"]

out9 = defaultdict(int); in10 = defaultdict(int); diag = defaultdict(int)
for (a, b), n in conf.items():
    out9[a] += n; in10[b] += n
    if a == b:
        diag[a] += n

rows = [dict(cause=lab[c], icd9=out9[c], icd10=in10[c], retention=diag[c] / out9[c],
             purity=diag[c] / in10[c], ratio=in10[c] / out9[c])
        for c in out9 if out9[c] >= 5000]


def ranks(x):
    """Average ranks, ties shared."""
    order = sorted(range(len(x)), key=lambda i: x[i])
    r = [0.0] * len(x); i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and x[order[j + 1]] == x[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman(x, y):
    rx, ry = ranks(x), ranks(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    sxy = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    return sxy / (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** 0.5


low = [min(r["retention"], r["purity"]) for r in rows]
rho = spearman([abs(r["ratio"] - 1) for r in rows], low)

safe = [r for r in rows if r["retention"] >= 0.95 and r["purity"] >= 0.95]
broken = [r for r in rows if r["retention"] < 0.90 or r["purity"] < 0.90]
between = [r for r in rows if r not in safe and r not in broken]
tot = sum(r["icd9"] for r in rows)
same = sum(diag.values())


def rng(g):
    return [round(min(r["ratio"] for r in g), 3), round(max(r["ratio"] for r in g), 3)]


def pick(name):
    r = next(r for r in rows if r["cause"].startswith(name))
    return {k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()}


out = {
    "deaths": d["n_records"],
    "deaths_changing_category": d["n_records"] - same,
    "share_changing_category": round(1 - same / d["n_records"], 4),
    "causes_with_5000_icd9_deaths": len(rows),
    "both_at_least_95": {"causes": len(safe), "ratio_range": rng(safe),
                         "share_of_icd9_deaths_in_assessed_causes": round(sum(r["icd9"] for r in safe) / tot, 3)},
    "either_below_90": {"causes": len(broken), "ratio_range": rng(broken)},
    "between": {"causes": len(between)},
    "spearman_abs_ratio_minus_1_vs_min_retention_purity": round(rho, 3),
    "examples": [pick("Pneumonia"), pick("Alzheimer"), pick("Alcoholic liver")],
}
json.dump(out, open(HERE / "correspondence_summary.json", "w"), indent=1)
print(json.dumps(out, indent=1))
