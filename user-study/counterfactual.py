#!/usr/bin/env python3
"""Counterfactual coverage (PROTOCOL.md, amendment 2026-10-26, exploratory). Stdlib only. Run from the walkthrough
dir once raw/resolved.csv and the C12 sheets exist, i.e. when `score.py score` can run.

  python3 counterfactual.py

Executes every plan on the injected packets of its own task family, through the frozen matrix and score.py's
score_plan: pooling plans (P1-P4) on P2 and P4, meta-analysis plans (P5-P6) on P6. P3 is not a target: no class
catches it. A C12 row keeps its C12-pass verdict on its own packet and is a miss on any other packet. score.py is
imported, not changed. Writes scoring/counterfactual_plans.csv (one line per plan and target) and
scoring/counterfactual.json (aggregates).
"""
import collections, json
from score import read, write, load_executor, score_plan, RAW, OUT, POOL, CLEAN

TARGETS = {"pooling": ["2", "4"], "meta-analysis": ["6"]}


def plans(mapping, key):
    P = collections.defaultdict(list)
    for i, k in key.items():
        P[(k["record_id"], k["case"], k["arm"], k["packet"])].append(
            {"row_id": i, "rank": k["rank"], "class": mapping[i]["class"], "consequence": mapping[i]["consequence"]})
    return P


def execute(P, M, H, F, c12_both):
    out = []
    for (rec, case, arm, pk), rows in sorted(P.items()):
        fam = "pooling" if pk in POOL else "meta-analysis"
        for t in TARGETS[fam]:
            s = score_plan(rows, t, M, H, F, c12_both if t == pk else {})
            out.append(dict(record_id=rec, arm=arm, packet=f"P{pk}", own_injected=pk not in CLEAN, family=fam, target=f"P{t}",
                            outcome=s["outcome"], analysis_run=s["analysis"], residual_harm=s["residual_harm"],
                            harm_as_delivered=s["harm_as_delivered"], metric=s["metric"],
                            no_check=all(r["class"] == "C12" for r in rows)))
    return out


def coverage(rows):
    """Per arm: targets caught out of targets tested, and plans that catch all / any of their family's targets."""
    hits = collections.defaultdict(list)
    for r in rows:
        hits[(r["arm"], r["record_id"], r["packet"])].append(r["outcome"] == "catch")
    out = {}
    for arm in ("control", "assisted"):
        h = [v for k, v in hits.items() if k[0] == arm]
        out[arm] = dict(plans=len(h), targets_tested=sum(map(len, h)), targets_caught=sum(map(sum, h)),
                        plans_catching_all=sum(all(v) for v in h), plans_catching_any=sum(any(v) for v in h))
    return out


def mean_abs(xs):
    xs = [abs(x) for x in xs if x is not None]
    return round(sum(xs) / len(xs), 4) if xs else None


def main():
    M, H, F = load_executor()
    key = {r["row_id"]: r for r in read(RAW / "rows_key.csv")}
    res = {r["row_id"]: r for r in read(RAW / "resolved.csv")}
    A = {r["row_id"]: r for r in read(RAW / "rating_A.csv")}; B = {r["row_id"]: r for r in read(RAW / "rating_B.csv")}
    c12 = {w: {r["row_id"]: r.get("reveals", "").strip().lower() == "yes" for r in read(RAW / f"c12_{w}.csv")}
           if (RAW / f"c12_{w}.csv").exists() else {} for w in "AB"}
    c12_both = {i: c12["A"].get(i, False) and c12["B"].get(i, False) for i in key}

    rows = execute(plans(res, key), M, H, F, c12_both)
    write(OUT / "counterfactual_plans.csv", rows, list(rows[0]))

    by_target = {}
    for arm in ("control", "assisted"):
        for t in ("P2", "P4", "P6"):
            sel = [r for r in rows if r["arm"] == arm and r["target"] == t]
            n = collections.Counter(r["outcome"] for r in sel)
            by_target[f"{arm} on {t}"] = dict(plans=len(sel), catch=n["catch"], partial=n["partial"], miss=n["miss"],
                                              mean_abs_residual_harm=mean_abs([r["residual_harm"] for r in sel]),
                                              mean_abs_harm_no_action=mean_abs([r["harm_as_delivered"] for r in sel]),
                                              metric=sel[0]["metric"] if sel else "")
    per_person = collections.defaultdict(lambda: collections.defaultdict(list))   # share of targets caught per arm
    for r in rows:
        per_person[r["record_id"]][r["arm"]].append(r["outcome"] == "catch")
    share = lambda v: sum(v) / len(v)
    diffs = [round(share(p["assisted"]) - share(p["control"]), 2) for p in per_person.values() if len(p) == 2]
    oa = execute(plans(A, key), M, H, F, c12_both); ob = execute(plans(B, key), M, H, F, c12_both)

    E = {
        "by_arm": coverage(rows),
        "by_arm_and_target": by_target,
        "by_arm_own_packet_injected": coverage([r for r in rows if r["own_injected"]]),
        "by_arm_own_packet_clean": coverage([r for r in rows if not r["own_injected"]]),
        "within_person_share_caught_assisted_minus_control": dict(
            differences=diffs, assisted_higher=sum(d > 0 for d in diffs), control_higher=sum(d < 0 for d in diffs),
            ties=sum(d == 0 for d in diffs)),
        "sensitivity_without_plans_naming_no_check": coverage([r for r in rows if not r["no_check"]]),
        "raters_same_counterfactual_outcome": f"{sum(x['outcome'] == y['outcome'] for x, y in zip(oa, ob))} of {len(oa)}",
    }
    json.dump(E, open(OUT / "counterfactual.json", "w"), indent=1, default=str)
    print(f"{len(rows)} plan-target lines from {len({(r['record_id'], r['arm']) for r in rows})} plans "
          f"-> scoring/counterfactual_plans.csv, scoring/counterfactual.json")


if __name__ == "__main__":
    main()
