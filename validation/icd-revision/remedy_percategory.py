"""
Strict bijection turns out to be the wrong remediation guide: one stray death
makes a category "non-invertible", and coarsening to chapters made it worse, not
better (remedy_granularity.py).

The actionable question is not "is the whole classification invertible" but
"WHICH categories correspond well enough to trend across the break". That is
computable per category and gives the analyst a decision rather than a verdict.
"""
import json
from collections import defaultdict

d = json.load(open("comparability_counts.json"))
conf = {tuple(k.split("|")): v for k, v in d["confusion"].items()}
lab = d["labels"]

out9 = defaultdict(int); diag = defaultdict(int); in10 = defaultdict(int)
for (a, b), n in conf.items():
    out9[a] += n; in10[b] += n
    if a == b: diag[a] += n

rows = []
for c in sorted(out9, key=lambda x: -out9[x]):
    if out9[c] < 5000: continue                       # NCHS's own reporting floor
    kept = diag[c] / out9[c]                          # of ICD-9 deaths, share staying
    purity = diag[c] / in10[c] if in10[c] else 0.0    # of ICD-10 deaths, share that came from here
    ratio = in10[c] / out9[c] if out9[c] else float("nan")
    rows.append((c, lab[c], out9[c], kept, purity, ratio))

print(f"{len(rows)} categories with >= 5,000 ICD-9 deaths\n")
for thr in [0.99, 0.95, 0.90, 0.80]:
    ok = [r for r in rows if r[3] >= thr and r[4] >= thr]
    deaths = sum(r[2] for r in ok)
    tot = sum(r[2] for r in rows)
    print(f"  both retention and purity >= {thr:.0%}:  {len(ok):3d}/{len(rows)} categories, "
          f"{deaths:,} deaths ({deaths/tot:.1%})")

print("\n=== Safe to trend (retention and purity both >= 95%) ===")
for c, name, n, kept, pur, ratio in sorted(rows, key=lambda r: -r[2]):
    if kept >= 0.95 and pur >= 0.95:
        print(f"  {n:>8,}  keep {kept:6.1%}  purity {pur:6.1%}  ratio {ratio:5.3f}  {name[:52]}")

print("\n=== Refuse (either below 90%) — a ratio cannot repair these ===")
bad = [r for r in rows if r[3] < 0.90 or r[4] < 0.90]
for c, name, n, kept, pur, ratio in sorted(bad, key=lambda r: -r[2])[:14]:
    print(f"  {n:>8,}  keep {kept:6.1%}  purity {pur:6.1%}  ratio {ratio:5.3f}  {name[:52]}")
print(f"  ... {len(bad)} categories in total")
json.dump({"n_categories": len(rows),
           "safe_95": [r[1] for r in rows if r[3]>=.95 and r[4]>=.95],
           "refuse_90": [r[1] for r in bad]}, open("remedy_percategory.json","w"), indent=1)
