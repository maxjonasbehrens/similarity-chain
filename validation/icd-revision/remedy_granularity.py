"""
The chain diagnoses the ICD splice as a signature-gate failure: the recoding is
not invertible. That is a diagnosis. Is there a remedy?

The catalogue's signature condition is about CORRESPONDENCE, not about the data,
so it points somewhere specific: if categories cannot be placed in one-to-one
correspondence at one granularity, ask whether they can at a coarser one. This
measures that.
"""
import json, re
from collections import defaultdict

d = json.load(open("comparability_counts.json"))
conf = {tuple(k.split("|")): v for k, v in d["confusion"].items()}
lab = d["labels"]
N = sum(conf.values())

# Coarse grouping by ICD chapter, derived from the published category names.
# Keyword rules are applied in order; the first match wins.
CHAPTERS = [
 ("Infectious",   r"salmonella|shigell|intestinal infect|tuberculosis|whooping|septicem|"
                  r"syphilis|HIV|human immunodef|viral hepatitis|meningococc|malaria|"
                  r"arthropod|other and unspecified infectious"),
 ("Neoplasms",    r"neoplasm"),
 ("Blood",        r"anemia"),
 ("Endocrine",    r"diabetes|nutritional|malnutrition|obesity|endocrine"),
 ("Nervous",      r"alzheimer|parkinson|meningitis|nervous system"),
 ("Circulatory",  r"heart|hypertens|cerebrovascular|atheroscler|aortic|arter|"
                  r"circulatory|pulmonary heart|endocarditis"),
 ("Respiratory",  r"influenza|pneumon|bronchitis|emphysema|asthma|respiratory|"
                  r"pneumoconios"),
 ("Digestive",    r"ulcer|hernia|liver|gallbladder|cholelith|pancrea|digestive|"
                  r"gastritis|enteritis|colitis"),
 ("Genitourinary",r"nephritis|nephrotic|renal|kidney|urinary|genitourinary|hyperplasia of prostate"),
 ("Pregnancy",    r"pregnan|childbirth|puerper"),
 ("Perinatal",    r"perinatal"),
 ("Congenital",   r"congenital|chromosom"),
 ("Ill-defined",  r"ill-defined|unknown cause|sudden infant|symptoms, signs"),
 ("External",     r"accident|transport|fall|drowning|smoke|fire|poison|suicide|"
                  r"homicide|firearm|undetermined intent|legal intervention|"
                  r"operations of war|complications of medical|assault|intentional"),
 ("Residual",     r"all other"),
]
def chapter(name):
    n = name.lower()
    for ch, pat in CHAPTERS:
        if re.search(pat, n): return ch
    return "Unmapped"

groups = {k: chapter(v) for k, v in lab.items()}
unmapped = sorted({lab[k] for k, g in groups.items() if g == "Unmapped"})
print(f"113 categories -> {len(set(groups.values()) - {'Unmapped'})} chapters; "
      f"unmapped: {len(unmapped)}")
for u in unmapped[:8]: print(f"    unmapped: {u[:76]}")

def stats(keyfun, label):
    agg = defaultdict(int)
    for (a, b), n in conf.items():
        agg[(keyfun(a), keyfun(b))] += n
    total = sum(agg.values())
    retained = sum(n for (a, b), n in agg.items() if a == b)
    cats_a = {a for a, _ in agg}; cats_b = {b for _, b in agg}
    out_deg = defaultdict(set); in_deg = defaultdict(set)
    for (a, b), n in agg.items():
        if n == 0: continue
        out_deg[a].add(b); in_deg[b].add(a)
    invertible = {a for a in cats_a if len(out_deg[a]) == 1
                  and len(in_deg[next(iter(out_deg[a]))]) == 1}
    inv_deaths = sum(n for (a, b), n in agg.items() if a in invertible and a == b)
    union = len(cats_a | cats_b)
    print(f"\n{label}")
    print(f"  categories                       {len(cats_a)} -> {len(cats_b)}")
    print(f"  distinct transitions             {len([1 for v in agg.values() if v]):,}")
    print(f"  deaths keeping their category    {retained:,} ({retained/total:.2%})")
    print(f"  invertible categories            {len(invertible)}")
    print(f"  schema-match proportion          {len(invertible)/union:.3f}")
    print(f"  deaths in invertible categories  {inv_deaths:,} ({inv_deaths/total:.2%})")
    return {"retained": retained/total, "schema_match": len(invertible)/union,
            "inv_deaths": inv_deaths/total, "n_cats": len(cats_a)}

r113 = stats(lambda k: k, "AT 113 CAUSES (the standard NCHS list)")
rch  = stats(lambda k: groups.get(k, "Unmapped"), "AT ICD CHAPTER LEVEL (the coarser alternative)")

print(f"""
=== The remedy, quantified ===
  deaths keeping their category   {r113['retained']:.2%}  ->  {rch['retained']:.2%}
  schema-match proportion         {r113['schema_match']:.3f}  ->  {rch['schema_match']:.3f}
  deaths in invertible categories {r113['inv_deaths']:.2%}  ->  {rch['inv_deaths']:.2%}""")
json.dump({"113": r113, "chapter": rch}, open("remedy_granularity.json","w"), indent=1)
