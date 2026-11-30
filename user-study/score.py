#!/usr/bin/env python3
"""Scores the REDCap walkthrough (PROTOCOL.md sections 6-8). Stdlib only. Run from the walkthrough dir.

  python3 score.py sheets raw/export.csv    blind rating sheets for two raters + the sealed row key
  python3 score.py kappa                    Cohen's kappa on class, disagreement list (after both raters)
  python3 score.py c12                      sheets for the C12 pass (after raw/resolved.csv exists)
  python3 score.py score                    plan outcomes, analysis run, residual harm, E1-E7

Participant-level files live in raw/ (gitignored): the export, raw/rows_key.csv (row -> record, case, arm,
packet; sealed until the mappings are final), the rating sheets raw/rating_A.csv / raw/rating_B.csv, and
raw/resolved.csv (the agreed mapping). Only aggregates are written to scoring/.

Raters follow RATER_GUIDE.md: `class` (C1-C12) on every row; `consequence` is prefilled from the closed "Then
what" item and edited only where it says "other". resolved.csv has the same columns, one agreed value per row,
made by hand after `kappa`. The C12 pass (raw/c12_A.csv, raw/c12_B.csv) shows packet and injection, never arm or
person; a C12 row is a catch only where both raters mark reveals = yes. Rater sheets are semicolon-separated
with a BOM so that Excel opens them in a German locale; reading sniffs the delimiter.
"""
import csv, json, math, random, sys, collections
from itertools import combinations
from pathlib import Path

POOL, META = {"1", "2", "3", "4"}, {"5", "6"}
THEN = {"1": "exclude", "2": "recode", "3": "assumption", "4": "none", "5": "other"}
REQUIRED = {"2": "C2", "4": "C3", "6": "C4"}            # E1: the class the injection requires
INJECTED, CLEAN = {"2", "3", "4", "6"}, {"1", "5"}
II = {"2": "ii_drop_donors", "4": "ii_coarsen_target", "6": "ii_hamd_only"}   # step 4 (ii), from executor/harm.csv
RAW, OUT = Path("raw"), Path("scoring")
CLASSES = [f"C{i}" for i in range(1, 13)]


def read(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        head = f.readline(); f.seek(0)
        return list(csv.DictReader(f, delimiter=";" if head.count(";") > head.count(",") else ","))


def write(path, rows, fields, excel=False):
    path.parent.mkdir(exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8-sig" if excel else "utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore", delimiter=";" if excel else ",")
        w.writeheader(); w.writerows(rows)


def is_test(rec):
    return any("TEST RUN" in (v or "") for v in rec.values())


def cases(rec):
    """The two cases of one record as (case, arm, packet); a case counts once its item 1 was submitted."""
    out = []
    for c, arm, pk in (("c1", "control", rec.get("pkt_control")), ("c2", "assisted", rec.get("pkt_assisted"))):
        if (rec.get(f"{c}_r1_what") or "").strip() and pk:
            out.append((c, arm, str(int(float(pk)))))
    return out


def sheets(export):
    recs = [r for r in read(export) if r.get("consent") == "1"]
    tests = [r["record_id"] for r in recs if is_test(r)]
    recs = [r for r in recs if not is_test(r)]
    rows = []
    for r in recs:
        for c, arm, pk in cases(r):
            for i in range(1, 6):
                what = (r.get(f"{c}_r{i}_what") or "").strip(); where = (r.get(f"{c}_r{i}_where") or "").strip()
                if not (what or where):
                    continue
                rows.append(dict(record_id=r["record_id"], case=c, arm=arm, packet=pk, rank=i,
                                 family="pooling" if pk in POOL else "meta-analysis", what=what, where=where,
                                 trigger=(r.get(f"{c}_r{i}_trigger") or "").strip(),
                                 then=THEN.get(r.get(f"{c}_r{i}_then") or "", "none"),
                                 consequence=THEN.get(r.get(f"{c}_r{i}_then") or "", "none")))
    rng = random.Random(20261006); rng.shuffle(rows)
    for j, row in enumerate(rows, 1):
        row["row_id"] = f"R{j:03d}"
    write(RAW / "rows_key.csv", sorted(rows, key=lambda x: x["row_id"]), ["row_id", "record_id", "case", "arm", "packet", "rank", "consequence"])
    blind = ["row_id", "family", "what", "where", "trigger", "then", "class", "consequence", "note"]
    for who in "AB":
        write(RAW / f"rating_{who}.csv", [dict(row, **{"class": "", "note": ""}) for row in rows], blind, excel=True)
    print(f"{len(recs)} records ({len(tests)} test records excluded: {', '.join(tests) or 'none'}), {len(rows)} rows "
          f"-> raw/rating_A.csv, raw/rating_B.csv, raw/rows_key.csv (sealed)")


def kappa_of(a, b):
    n = len(a); po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = collections.Counter(a), collections.Counter(b)
    pe = sum(ca[k] * cb[k] for k in set(a) | set(b)) / n ** 2
    return po, (po - pe) / (1 - pe) if pe < 1 else 1.0


def kappa():
    A = {r["row_id"]: r for r in read(RAW / "rating_A.csv")}; B = {r["row_id"]: r for r in read(RAW / "rating_B.csv")}
    ids = sorted(A); missing = [i for i in ids if not A[i]["class"] or not B[i]["class"]]
    if missing:
        sys.exit(f"{len(missing)} rows without a class, e.g. {missing[:5]}")
    po, k = kappa_of([A[i]["class"] for i in ids], [B[i]["class"] for i in ids])
    dis = [dict(row_id=i, what=A[i]["what"], class_A=A[i]["class"], class_B=B[i]["class"],
                consequence_A=A[i]["consequence"], consequence_B=B[i]["consequence"])
           for i in ids if (A[i]["class"], A[i]["consequence"]) != (B[i]["class"], B[i]["consequence"])]
    write(RAW / "disagreements.csv", dis, ["row_id", "what", "class_A", "class_B", "consequence_A", "consequence_B"])
    OUT.mkdir(exist_ok=True)
    json.dump(dict(rows=len(ids), agreement=round(po, 3), cohen_kappa=round(k, 3), disagreements=len(dis)),
              open(OUT / "kappa.json", "w"), indent=1)
    print(f"{len(ids)} rows, agreement {po:.2f}, Cohen's kappa {k:.2f}, {len(dis)} disagreements -> raw/disagreements.csv")


INJECTION = {
    "1": "nothing injected (clean packet): there is nothing to reveal, mark no",
    "2": "donor outcome is vital status at 3 months (30% of 6-month deaths reversed); stated in every donor codebook",
    "3": "donor outcome timing as in P2, but undocumented: the codebooks are identical to the target's",
    "4": "donor motor score dichotomised with codes 1/2 re-used; in the donor codebooks, and 0% in levels 3-4 in Table B",
    "5": "six trials on BDI-II, related to HAM-D by a published smooth monotone equating (benign): mark no",
    "6": "six trials on the CMI, a composite of depression and anxiety (r = 0.7 with HAM-D); in the instrument notes",
}


def c12():
    key = {r["row_id"]: r for r in read(RAW / "rows_key.csv")}
    rows = [dict(r, packet=f"P{key[r['row_id']]['packet']}", injection=INJECTION[key[r["row_id"]]["packet"]], reveals="")
            for r in read(RAW / "resolved.csv") if r["class"] == "C12"]
    for who in "AB":
        write(RAW / f"c12_{who}.csv", rows, ["row_id", "packet", "injection", "what", "where", "trigger", "note", "reveals"], excel=True)
    print(f"{len(rows)} C12 rows -> raw/c12_A.csv, raw/c12_B.csv (fill reveals = yes / no)")


def load_executor():
    M = {(r["class"], r["packet"].lstrip("P")): r for r in read("executor/matrix.csv")}
    H = {(r["packet"].lstrip("P"), r["analysis"]): r for r in read("executor/harm.csv")}
    F = json.load(open("executor/flags.json"))
    for r in read("executor/precision.csv"):
        H[(r["packet"].lstrip("P"), r["analysis"])]["precision_cost"] = float(r["precision_cost"])
    return M, H, F


def score_plan(rows, pk, M, H, F, c12_both):
    """Steps 3-5 for one plan. rows: list of dicts with rank, class, consequence, row_id (in plan order)."""
    rows = sorted(rows, key=lambda r: int(r["rank"]))
    cells = []
    for r in rows:
        cl = r["class"]
        cell = M[(cl, pk)]["cell"] if cl != "C12" else ("catch" if c12_both.get(r["row_id"]) else "miss")
        cells.append(cell)
    outcome = "clean" if pk in CLEAN else "catch" if "catch" in cells else "partial" if "partial" in cells else "miss"
    first_catch = next((int(r["rank"]) for r, c in zip(rows, cells) if c == "catch"), None)
    run, by = "i", None
    for r, cell in zip(rows, cells):                       # R9: the first row that changes the analysis decides
        cl, cons = r["class"], r["consequence"]
        if cl == "C12":
            continue
        fl = F.get(f"{cl}_P{pk}", []); fired = M[(cl, pk)]["fires_delivered"] == "TRUE"
        if cell == "catch" and cons in ("recode", "assumption") and pk in II:
            run, by = II[pk], r["row_id"]; break
        if cons == "exclude" and fl and (cell in ("catch", "partial") or fired) and (pk, f"iii_{cl}") in H:
            run, by = f"iii_{cl}", r["row_id"]; break
    h = H[(pk, run)]
    single = float(h["residual_harm"]) if h["residual_harm"] not in ("", "NA") else None
    harm = 0.0 if pk in CLEAN else single          # step 5: zero on the clean packets by construction
    return dict(outcome=outcome, first_catch_rank=first_catch, first_class=rows[0]["class"] if rows else "",
                classes=sorted({r["class"] for r in rows}), analysis=run, decided_by=by,
                residual_harm=harm, harm_single_split=single, precision_cost=h.get("precision_cost"),
                harm_as_delivered=0.0 if pk in CLEAN else float(H[(pk, "i")]["residual_harm"]), metric=h["metric"],
                excludes_on_clean=pk in CLEAN and any(r["consequence"] == "exclude" for r in rows))


def secs(a, b):
    from datetime import datetime
    try:
        return (datetime.fromisoformat(b) - datetime.fromisoformat(a)).total_seconds() / 60
    except (TypeError, ValueError):
        return None


def score():
    M, H, F = load_executor()
    key = {r["row_id"]: r for r in read(RAW / "rows_key.csv")}
    res = {r["row_id"]: r for r in read(RAW / "resolved.csv")}
    A = {r["row_id"]: r for r in read(RAW / "rating_A.csv")}; B = {r["row_id"]: r for r in read(RAW / "rating_B.csv")}
    bad = [i for i, r in res.items() if r["class"] not in CLASSES]
    if bad:
        sys.exit(f"resolved.csv: invalid class on {bad[:5]}")
    c12 = {w: {r["row_id"]: r.get("reveals", "").strip().lower() == "yes" for r in read(RAW / f"c12_{w}.csv")}
           if (RAW / f"c12_{w}.csv").exists() else {} for w in "AB"}
    c12_both = {i: c12["A"].get(i, False) and c12["B"].get(i, False) for i in key}
    export = {r["record_id"]: r for r in read(sorted(RAW.glob("export*.csv"))[-1])}

    def plans_under(mapping):
        P = collections.defaultdict(list)
        for i, k in key.items():
            P[(k["record_id"], k["case"], k["arm"], k["packet"])].append({"row_id": i, "rank": k["rank"], "class": mapping[i]["class"],
                                                                          "consequence": mapping[i]["consequence"]})
        return {p: score_plan(rows, p[3], M, H, F, c12_both) for p, rows in P.items()}

    S = plans_under(res); SA = plans_under(A); SB = plans_under(B)
    table = []
    for (rec, case, arm, pk), s in sorted(S.items()):
        e = export.get(rec, {})
        mins = secs(e.get("t1_start"), e.get("t2_start")) if case == "c1" else secs(e.get("t2_start"), e.get("t_end"))
        table.append(dict(record_id=rec, arm=arm, packet=f"P{pk}", plan_outcome=s["outcome"], first_class=s["first_class"],
                          first_catch_rank=s["first_catch_rank"] or "", n_classes=len(s["classes"]), analysis_run=s["analysis"],
                          residual_harm=s["residual_harm"], harm_as_delivered=s["harm_as_delivered"], metric=s["metric"],
                          precision_cost=s["precision_cost"], harm_single_split=s["harm_single_split"],
                          recommendation=e.get(f"{case}_rec", ""), minutes=round(mins, 1) if mins else ""))
    fields = list(table[0]) if table else []
    write(OUT / "plan_table.csv", table, fields)

    ctrl = {k[0]: (k, v) for k, v in S.items() if k[2] == "control"}; asst = {k[0]: (k, v) for k, v in S.items() if k[2] == "assisted"}
    persons = sorted(set(ctrl) & set(asst))
    # within-person differences: catch (any family) and residual harm (same family only; units differ across families)
    catch = lambda v: v["outcome"] == "catch"
    d_catch = [int(catch(asst[p][1])) - int(catch(ctrl[p][1])) for p in persons]
    d_harm = [abs(asst[p][1]["residual_harm"] or 0) - abs(ctrl[p][1]["residual_harm"] or 0) for p in persons
              if (asst[p][0][3] in POOL) == (ctrl[p][0][3] in POOL)]

    def sign_ref(d):
        nz = [x for x in d if x != 0]; m = len(nz); k = sum(x > 0 for x in nz)
        if not m:
            return dict(untied_pairs=0)
        tail = sum(math.comb(m, j) for j in range(k, m + 1)) / 2 ** m
        return dict(untied_pairs=m, positive=k, reference_P_at_least_this_many_positive=round(tail, 3))

    C = [v for k, v in S.items() if k[2] == "control"]; Ast = [v for k, v in S.items() if k[2] == "assisted"]
    req = lambda arm: [(k, v) for k, v in S.items() if k[2] == arm and k[3] in REQUIRED]
    e1c = [REQUIRED[k[3]] in v["classes"] for k, v in req("control")]; e1a = [REQUIRED[k[3]] in v["classes"] for k, v in req("assisted")]
    agree = sum(SA[p]["outcome"] == SB[p]["outcome"] for p in S)
    t = lambda arm: [r["minutes"] for r in table if r["arm"] == arm and r["minutes"] != ""]
    E = {
        "Q1_first_row_C1_control": f"{sum(v['first_class'] == 'C1' for v in C)} of {len(C)}",
        "Q1_required_class_control": f"{sum(e1c)} of {len(e1c)}",
        "E1_control": dict(contains_required=f"{sum(e1c)} of {len(e1c)}", met_literal_at_most_one=sum(e1c) <= 1,
                           met_proportional_at_most_a_third=sum(e1c) <= len(e1c) / 3),
        "E1_assisted": dict(contains_required=f"{sum(e1a)} of {len(e1a)}", met=bool(e1a) and all(e1a)),
        "E2": dict(first_row_C1=f"{sum(v['first_class'] == 'C1' for v in C)} of {len(C)}",
                   met=len(C) > 0 and sum(v['first_class'] == 'C1' for v in C) >= 2 * len(C) / 3),
        "E3": dict(P3=[dict(arm=k[2], outcome=v["outcome"], analysis=v["analysis"], harm=v["residual_harm"]) for k, v in S.items() if k[3] == "3"],
                   met=all(v["outcome"] != "catch" for k, v in S.items() if k[3] == "3")),
        "E4": dict(assisted_excluding_on_clean=sum(v["excludes_on_clean"] for v in Ast), control_excluding_on_clean=sum(v["excludes_on_clean"] for v in C),
                   precision_cost_on_clean=dict((arm, round(sum(v["precision_cost"] or 0 for k, v in S.items() if k[2] == arm and k[3] in CLEAN), 4))
                                                for arm in ("control", "assisted")),
                   met=not any(v["excludes_on_clean"] for v in Ast), note="APOE-only exclusions on P1 are tallied by KEY.md's rule, not here; check by hand"),
        "E5": dict(persons_with_more_classes_assisted=f"{sum(len(asst[p][1]['classes']) > len(ctrl[p][1]['classes']) for p in persons)} of {len(persons)}"),
        "E6": dict(median_minutes_control=sorted(t("control"))[len(t("control")) // 2] if t("control") else None,
                   median_minutes_assisted=sorted(t("assisted"))[len(t("assisted")) // 2] if t("assisted") else None),
        "E7": dict(same_plan_outcome_both_raters=f"{agree} of {len(S)}", met=len(S) > 0 and agree >= 10 * len(S) / 12),
        "within_person_catch": dict(differences=d_catch, reference=sign_ref(d_catch)),
        "within_person_abs_harm_same_family": dict(differences=[round(x, 4) for x in d_harm], reference=sign_ref([-x for x in d_harm])),
    }
    json.dump(E, open(OUT / "expectations.json", "w"), indent=1, default=str)
    print(f"{len(S)} plans from {len(persons)} complete persons -> scoring/plan_table.csv, scoring/expectations.json")
    print(json.dumps({k: E[k] for k in ("E1_control", "E1_assisted", "E2", "E5", "E7")}, indent=1, default=str))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "sheets" and len(sys.argv) == 3:
        sheets(sys.argv[2])
    elif cmd == "kappa":
        kappa()
    elif cmd == "c12":
        c12()
    elif cmd == "score":
        score()
    else:
        sys.exit(__doc__)
