"""Translate NCHS' Classify_to_113_list.sas into Python lookup tables.

The SAS file assigns every ICD-9 underlying-cause code and every ICD-10
underlying-cause code into the SAME 113-category list. That shared target is
what makes the two revisions comparable at all, and it is the level at which
NCHS publishes its comparability ratios.

Emits `icd113_maps.json`:
    {"icd9": {code: category}, "icd10": {code: category}, "labels": {cat: name}}

Anything not matched by a rule stays in category 0, which in NCHS' scheme is the
residual "all other causes" bucket. We keep 0 explicit rather than dropping it,
because a code moving into or out of the residual bucket is itself a
correspondence failure and must be counted.
"""
import json
import re
from pathlib import Path

SRC = Path(__file__).with_name("Classify_to_113_list.sas")
OUT = Path(__file__).with_name("icd113_maps.json")

text = SRC.read_text(encoding="utf-8", errors="replace")

# Strip comments so /*CLASSIFY ICD-10 CODES */ etc. cannot be mistaken for rules,
# but remember where the ICD-10 section starts first.
split_at = text.index("/*CLASSIFY ICD-10 CODES")
sections = {"icd9": text[:split_at], "icd10": text[split_at:]}

RULE = re.compile(
    r"\bif\s+(\w+)\s+in\s*\((.*?)\)\s*then\s+(\w+)\s*=\s*(\d+)\s*;",
    re.IGNORECASE | re.DOTALL,
)
CODE = re.compile(r"'([^']*)'")

maps = {}
for name, chunk in sections.items():
    chunk = re.sub(r"/\*.*?\*/", " ", chunk, flags=re.DOTALL)
    table, dupes = {}, 0
    for var, codelist, target, cat in RULE.findall(chunk):
        cat = int(cat)
        for code in CODE.findall(codelist):
            code = code.strip()
            if not code:
                continue
            if code in table and table[code] != cat:
                dupes += 1          # categories are meant to be non-overlapping
            table[code] = cat
    maps[name] = table
    print(f"{name}: {len(table):,} codes -> {len(set(table.values()))} categories"
          f"{f'  [WARNING {dupes} conflicting assignments]' if dupes else ''}")

# Category labels come from the `proc format; value lista` block at the end.
# Keys are mostly integers, but section HEADINGS use decimals (95.3, 98.5,
# 104.5...) and are not categories -- keep only the integer keys. Leading tabs
# encode the heading hierarchy, so strip them.
labels = {}
fmt = re.search(r"proc\s+format\s*;\s*value\s+\w+(.*?)(?:;\s*RUN|$)",
                text, re.IGNORECASE | re.DOTALL)
if fmt:
    for num, lab in re.findall(r"(\d+(?:\.\d+)?)\s*=\s*'([^']*)'", fmt.group(1)):
        if "." in num:
            continue                      # section heading, not a category
        labels[int(num)] = re.sub(r"\s+", " ", lab).strip()
print(f"labels parsed: {len(labels)}")

only10 = sorted(set(maps["icd10"].values()) - set(maps["icd9"].values()))
for c in only10:
    print(f"  ICD-10-only category {c}: {labels.get(c, '(no label)')}")

json.dump({"icd9": maps["icd9"], "icd10": maps["icd10"], "labels": labels},
          open(OUT, "w"), indent=0)
print(f"wrote {OUT}")
