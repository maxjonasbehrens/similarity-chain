"""ICD-9/ICD-10 worked demonstration.

The analytical task: pool US mortality data across the 1999 coding revision to
estimate a cause-specific trend. A combined-data integration task (catalogue
task 1/2), whose gate is Design/operationalisation -> Data/signature.

What makes this case unanswerable by the conventional check: the ICD-9 and
ICD-10 codings here describe the SAME 2,296,922 deaths. Age, sex, race, state,
education, month -- every covariate a Table 1 could compare -- are identical by
construction. Every distributional check returns "no difference". And 171,872
deaths still change cause-of-death category.

Ground truth is NCHS' own dual coding, not a model. Counts were validated
against NCHS' published Table 1: 106/106 categories exact on both revisions.

Outputs aggregate tables only.
"""
import json
from pathlib import Path

HERE = Path(__file__).parent
C = json.load(open(HERE / "comparability_counts.json"))

N = C["n_records"]
LAB = {int(k): v for k, v in C["labels"].items()}
T9 = {int(k): v for k, v in C["total_icd9"].items()}
T10 = {int(k): v for k, v in C["total_icd10"].items()}
CONF = {}
for key, v in C["confusion"].items():
    a, b = key.split("|")
    CONF[(int(a), int(b))] = v


def rule(t=""):
    print("\n" + "=" * 78)
    if t:
        print(t)
        print("=" * 78)


# ---------------------------------------------------------------- 1
rule("1. THE CONVENTIONAL CHECK, ON THIS DATA")
print(f"""
Deaths analysed             {N:,}
Same 2.3M people under both codings, so:

  age distribution          IDENTICAL   (SMD = 0.000)
  sex distribution          IDENTICAL   (SMD = 0.000)
  race, state, education    IDENTICAL   (SMD = 0.000)
  month of death            IDENTICAL   (SMD = 0.000)
  sample size               IDENTICAL

Any Table 1 comparison, any standardised mean difference, any propensity
overlap diagnostic, any distributional distance: all return exactly zero
difference. Not "small". Zero.

The conventional check is not merely insensitive here. There is nothing
distributional to detect, because the covariates are the same numbers.""")

# ---------------------------------------------------------------- 2
rule("2. WHAT THE GATE CHECK ASKS INSTEAD")
same = sum(v for (a, b), v in CONF.items() if a == b)
moved = N - same
print(f"""
The chain's question for this task is not "do the populations look alike" but
"is the outcome variable the same construct in both sources".

  deaths keeping their cause category   {same:,}  ({100*same/N:.2f}%)
  deaths CHANGING cause category        {moved:,}  ({100*moved/N:.2f}%)

Same person, same death, same certificate. Different answer.""")

# ---------------------------------------------------------------- 3
rule("3. COMPARABILITY RATIOS FROM THE MICRODATA")
print("""
Ratio = (deaths in category under ICD-10) / (same deaths under ICD-9).
1.000 would mean the revision left the category's count untouched.
Restricted to categories with >= 5,000 ICD-9 deaths so ratios are stable.
""")
rows = []
for c in sorted(set(T9) | set(T10)):
    n9, n10 = T9.get(c, 0), T10.get(c, 0)
    if n9 >= 5000:
        rows.append((n10 / n9, c, n9, n10))
rows.sort(reverse=True)
print(f"{'ratio':>7}  {'ICD-9':>9} {'ICD-10':>9}  category")
print("-" * 78)
for r, c, n9, n10 in rows[:8]:
    print(f"{r:7.3f}  {n9:9,} {n10:9,}  {LAB.get(c,'?')[:44]}")
print(f"{'...':>7}")
for r, c, n9, n10 in rows[-8:]:
    print(f"{r:7.3f}  {n9:9,} {n10:9,}  {LAB.get(c,'?')[:44]}")

# ---------------------------------------------------------------- 4
rule("4. WHERE THE MOVED DEATHS GO")
print("""
The ratio says how many; the confusion matrix says where. For the categories
that move most, here are the ICD-9 categories that feed them.
""")
for _, c, n9, n10 in rows[:3]:
    src = sorted(((v, a) for (a, b), v in CONF.items() if b == c and a != c),
                 reverse=True)[:3]
    print(f"\n{LAB.get(c,'?')[:60]}")
    print(f"  ICD-9 {n9:,} -> ICD-10 {n10:,}   (ratio {n10/n9:.3f})")
    for v, a in src:
        print(f"    +{v:7,} arrive from: {LAB.get(a,'?')[:50]}")

# ---------------------------------------------------------------- 5
rule("5. WHAT THIS DOES TO A TREND")
print("""
A researcher pools 1996-1998 (ICD-9) with 1999-2001 (ICD-10) and reports the
change in cause-specific mortality. Assume the TRUE underlying rate is flat --
nothing about disease incidence changed at midnight on 31 December 1998.

The apparent change from the coding revision alone:
""")
print(f"{'apparent change':>16}  category")
print("-" * 78)
for r, c, n9, n10 in rows[:5]:
    print(f"{(r-1)*100:+15.1f}%  {LAB.get(c,'?')[:56]}")
for r, c, n9, n10 in rows[-5:]:
    print(f"{(r-1)*100:+15.1f}%  {LAB.get(c,'?')[:56]}")
print("""
Every one of these is an artifact. No epidemiology, no change in risk factors,
no change in diagnosis or treatment. Only the coding rules changed.""")

# ---------------------------------------------------------------- 6
rule("6. SUMMARY")
big = [r for r, _, _, _ in rows]
n_10pct = sum(1 for r in big if abs(r - 1) >= 0.10)
print(f"""
Categories examined (>= 5,000 deaths)          {len(rows)}
  with >= 10% apparent change from coding      {n_10pct}
  largest inflation                            {max(big):.3f}x
  largest deflation                            {min(big):.3f}x

Conventional check would report                NO DIFFERENCE (all SMD = 0)
Gate check would report                        outcome construct not equivalent

The gate failure is real, large, heterogeneous across causes, and completely
invisible to every distributional comparison -- not because the check is weak,
but because it is answering a different question.""")
