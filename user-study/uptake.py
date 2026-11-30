#!/usr/bin/env python3
"""Per-step uptake of the provided list (PROTOCOL.md, amendment 2026-09-09: the primary reading of E5). Stdlib only.
Run from the walkthrough dir once raw/resolved.csv exists, i.e. when `score.py score` can run.

  python3 uptake.py

Tabulates the assisted case's adoption block (c2_adopt1-4 for pooling, c2_madopt1-3 for meta-analysis):
per step, how many persons marked it "already on my list anyway", "adding it because of the list" or "leaving
it out". Each answer is then checked against the assisted plan's classes in the agreed mapping, through the fixed
step-to-class map below: a step counts as in the plan when the plan has a row of one of its classes. score.py is
imported, not changed. Writes scoring/uptake.json (aggregates only; no record ids, no free text).
"""
import collections, json
from score import read, RAW, OUT

ANSWER = {"1": "already", "2": "added", "3": "left_out"}
STEPS = {                                  # field -> (step label, classes in RATER_GUIDE.md that carry out the step)
    "c2_adopt1": ("pooling 1 Definitions", {"C2", "C4"}),
    "c2_adopt2": ("pooling 2 Coding", {"C3"}),
    "c2_adopt3": ("pooling 3 Patient mix", {"C1"}),
    "c2_adopt4": ("pooling 4 Same relationship", {"C8"}),
    "c2_madopt1": ("meta 1 Outcome measurement", {"C2", "C4"}),
    "c2_madopt2": ("meta 2 Who was enrolled", {"C5"}),
    "c2_madopt3": ("meta 3 Patient mix", {"C1"}),
}
POOL_FIELDS = [f for f in STEPS if f.startswith("c2_adopt")]
META_FIELDS = [f for f in STEPS if f.startswith("c2_madopt")]


def main():
    key = {r["row_id"]: r for r in read(RAW / "rows_key.csv")}
    res = {r["row_id"]: r for r in read(RAW / "resolved.csv")}
    export = {r["record_id"]: r for r in read(sorted(RAW.glob("export*.csv"))[-1])}
    plan = collections.defaultdict(set)                 # record -> classes of its assisted plan
    for i, k in key.items():
        if k["arm"] == "assisted":
            plan[k["record_id"]].add(res[i]["class"])

    per_step = {STEPS[f][0]: collections.Counter() for f in STEPS}
    by_answer = {a: collections.Counter() for a in ANSWER.values()}
    added_per_person = []
    for rec in sorted(plan):
        e = export[rec]
        fields = POOL_FIELDS if (e.get("pkt_assisted") or "").split(".")[0] in {"1", "2", "3", "4"} else META_FIELDS
        added = 0
        for f in fields:
            label, classes = STEPS[f]
            a = ANSWER.get((e.get(f) or "").strip(), "no_answer")
            per_step[label][a] += 1
            if a in by_answer:
                by_answer[a]["in_plan" if plan[rec] & classes else "not_in_plan"] += 1
            added += a == "added"
        added_per_person.append(added)

    U = {
        "persons": len(added_per_person),
        "per_step": {s: dict(c) for s, c in per_step.items() if c},
        "answer_against_plan": {a: dict(c) for a, c in by_answer.items()},
        "persons_adding_at_least_one_step": f"{sum(n > 0 for n in added_per_person)} of {len(added_per_person)}",
        "steps_added_per_person": sorted(added_per_person),
        "step_class_map": {label: sorted(c) for label, c in STEPS.values()},
    }
    OUT.mkdir(exist_ok=True)
    json.dump(U, open(OUT / "uptake.json", "w"), indent=1)
    print(f"{U['persons']} assisted cases -> scoring/uptake.json")


if __name__ == "__main__":
    main()
