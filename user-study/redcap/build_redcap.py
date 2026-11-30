#!/usr/bin/env python3
"""Build the REDCap delivery of protocol v2: data dictionary, record import (schedule), packet PDFs.
Revision 3 (2026-09-08): treatment is the verbatim catalogue entry plus definitions; time recorded but not budgeted; no agent skill. Packets are read, never modified.
Run from the walkthrough dir: python3 redcap/build_redcap.py"""
import csv, random, re, subprocess, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "redcap"
SEED, N, TWINS = 20260908, 12, [{2, 3}, {5, 6}]
POOL, META = [1, 2, 3, 4], [5, 6]
import re
BASE = "font-family:Arial,Helvetica,sans-serif;font-weight:normal;color:#1a1a1a;line-height:1.5;font-size:15px;text-align:left;max-width:760px;"
LAB = "font-size:12px;font-weight:normal;color:#666;letter-spacing:0.04em;text-transform:uppercase;margin:0 0 3px 0;"
def wrap(inner): return f'<div style="{BASE}">{inner}</div>'
def h(text, size=20): return f'<div style="font-size:{size}px;font-weight:600;color:#111;margin:0 0 10px 0;">{text}</div>'
def para(text, color="#1a1a1a", mb=8): return f'<div style="font-weight:normal;color:{color};margin:0 0 {mb}px 0;">{text}</div>'
def card(label, body, edge="#888"):
    return (f'<div style="background:#fff;border:1px solid #dcdcdc;border-left:5px solid {edge};border-radius:4px;padding:12px 14px;margin:0 0 12px 0;">'
            f'<div style="{LAB}">{label}</div>{body}</div>')
def kv(rows):
    out = ""
    for k, v in rows:
        out += (f'<div style="margin:0 0 6px 0;"><span style="font-weight:600;color:#111;">{k}</span> '
                f'<span style="font-weight:normal;">{v}</span></div>')
    return out
def ul(items): return "".join(f'<div style="font-weight:normal;margin:0 0 4px 12px;">&bull; {x}</div>' for x in items)


def md2html(text):
    h = subprocess.run(["pandoc", "-f", "gfm", "-t", "html"], input=text, capture_output=True, text=True, check=True).stdout
    return re.sub(r"\s+", " ", h).strip()

OBJ = {
 "pool": card("Your objective", para("Study T is a cohort of patients with moderate to severe traumatic brain injury. You have data on 120 of its patients. You want a model that predicts death within 6 months of injury from admission characteristics, for use in Study T's setting. Fourteen other studies with the same variables are available.", mb=0), "#2b6cb0"),
 "meta": card("Your objective", para("Twelve randomised placebo-controlled trials tested the same antidepressant. You want to combine them into one estimate of its effect on depression severity at 8 weeks, as a standardised mean difference, for a treatment guideline.", mb=0), "#2b6cb0"),
}
def objective(pid): return OBJ["pool" if pid in POOL else "meta"]

def md_table(text):
    lines = [l for l in text.splitlines() if l.startswith("|")]
    rows = [[c.strip() for c in l.strip("|").split("|")] for l in lines]
    return rows[0], rows[2:]

def html_table(hdr, body, bold_first=False, numeric=True):
    def cell(c, i, tag):
        al = "right" if (i > 0 and numeric) else "left"
        w = "600" if tag == "th" else "normal"
        return f'<{tag} style="text-align:{al};vertical-align:top;padding:4px 7px;font-weight:{w};border:1px solid #d0d0d0;white-space:nowrap;">{c}</{tag}>' if numeric else \
               f'<{tag} style="text-align:{al};vertical-align:top;padding:5px 8px;font-weight:{w};border:1px solid #d0d0d0;">{c}</{tag}>'
    hrow = '<tr style="background:#e9e9e9;">' + "".join(cell(c, i, "th") for i, c in enumerate(hdr)) + "</tr>"
    b = ""
    for j, r in enumerate(body):
        bg = "#f7f7f7" if j % 2 else "#fff"
        st = f'background:{bg};'
        if bold_first and j == 0: st += "font-weight:600;border-bottom:2px solid #444;"
        b += f'<tr style="{st}">' + "".join(cell(c, i, "td") for i, c in enumerate(r)) + "</tr>"
    return f'<div style="overflow-x:auto;margin:0 0 10px 0;"><table style="border-collapse:collapse;font-size:14px;font-weight:normal;">{hrow}{b}</table></div>'

def descriptives(pid):
    t = (ROOT / "packets" / f"P{pid}" / "descriptives.md").read_text()
    hdr, body = md_table(t)
    if pid in POOL:
        A = [0, 1, 2, 3, 7, 8, 9, 10]; B = [0, 4, 5, 6]
        hb = [h.replace("1/2, 3, 4, 5/6", "1-2 / 3 / 4 / 5-6").replace("Deaths", "Deaths (outcome)") for h in hdr]
        out = (f'<div style="{LAB}">Table A. Size, outcome and predictors, by study</div>' + html_table([hb[i] for i in A], [[r[i] for i in A] for r in body], True)
               + f'<div style="{LAB}">Table B. The three coded predictors, by study. Percent in each level, separated by slashes</div>' + html_table([hb[i] for i in B], [[r[i] for i in B] for r in body], True)
               + para("Percentages within study. Motor: GCS motor score, grouped. Pupils: pupillary reactivity. CT: Marshall CT class, grouped. tSAH: traumatic subarachnoid haemorrhage. EDH: extradural haematoma. Full definitions in the attached codebooks.", "#555"))
    else:
        out = f'<div style="{LAB}">Per-trial summary</div>' + html_table(hdr, body)
    return out

BRIEF = {
 "pool": card("Briefing, as you would get it in a first meeting", kv([
    ("Setting.", "Fifteen studies of adults with moderate to severe traumatic brain injury, trials and observational cohorts, collected at different hospitals over about twenty years. Study T is the one the model is for; the other fourteen are candidates to pool with it."),
    ("Variables.", "One outcome, eight predictors, same names in every study:<br>" + html_table(["role", "variable", "meaning", "in the tables"],
        [["<b>Outcome</b>", "<code>y</code>", "Death within 6 months of injury (1 = died)", "Table A, Deaths"],
         ["Predictor", "<code>age</code>", "Age at injury, years", "Table A, Age"],
         ["Predictor", "<code>motor</code>", "GCS motor score at admission, grouped", "Table B, Motor"],
         ["Predictor", "<code>pup</code>", "Pupillary reactivity at admission", "Table B, Pupils"],
         ["Predictor", "<code>ctc</code>", "Marshall CT class of the admission scan, grouped", "Table B, CT"],
         ["Predictor", "<code>hypox</code>", "Hypoxia before or at admission (yes/no)", "Table A, Hypoxia"],
         ["Predictor", "<code>hypots</code>", "Hypotension before or at admission (yes/no)", "Table A, Hypotension"],
         ["Predictor", "<code>tsah</code>", "Traumatic subarachnoid haemorrhage on CT (yes/no)", "Table A, tSAH"],
         ["Predictor", "<code>edh</code>", "Extradural haematoma on CT (yes/no)", "Table A, EDH"]], numeric=False)),
    ("Model.", "A prediction model, for example logistic regression, fitted on the pooled data and used for patients like those in Study T."),
    ("What you have.", "Patient-level data for all fifteen studies, a codebook for each study (attached PDF), and the tables below. You cannot talk to the study teams. Anything you would look up or compute, name it in your list: we do it for you afterwards, and it counts as if you had done it. Anything you would ask the teams, write in the box at the end.")]), "#2b6cb0"),
 "meta": card("Briefing, as you would get it in a first meeting", kv([
    ("Setting.", "Twelve randomised placebo-controlled trials of one antidepressant in adults with major depression, run by different groups, all randomised 1:1."),
    ("Outcome and effect.", "Depression severity at 8 weeks, measured on the instrument each trial used. The effect is the standardised mean difference (SMD), treatment against placebo.<br>" + html_table(["column", "meaning"],
        [["instrument", "The outcome scale the trial used"],
         ["n_treatment, n_control", "Patients per arm"],
         ["mean_treatment, sd_treatment", "Outcome score at 8 weeks in the treatment arm: mean and SD"],
         ["mean_control, sd_control", "Same for the placebo arm"]], numeric=False)),
    ("What you have.", "Per-arm summary statistics for each trial (table below), excerpts from each trial's protocol and notes on the outcome instruments (attached PDF). No patient-level data. You cannot talk to the trial teams. Anything you would look up or compute, name it in your list: we do it for you afterwards, and it counts as if you had done it. Anything you would ask the teams, write in the box at the end.")]), "#2b6cb0"),
}

ASK = {
 "pool": card("What we ask", para("Do not run an analysis. Tell us what you would look at before you combine these studies, in the order you would look. For each item, say what you would look at and how, where you would look, what result would make you act, and what you would do then. One short line per item is enough. Up to five items; fewer is fine.")
              + para("Codebooks for all studies are attached as a PDF. Its first page shows the table below. We will look up and run everything you name, for you, afterwards.", mb=0), "#2f855a"),
 "meta": card("What we ask", para("Do not run an analysis. Tell us what you would look at before you combine these trials, in the order you would look. For each item, say what you would look at and how, where you would look, what result would make you act, and what you would do then. One short line per item is enough. Up to five items; fewer is fine.")
              + para("Excerpts from each trial's protocol, with notes on the outcome instruments, are attached as a PDF. Its first page shows the table below. We will look up and run everything you name, for you, afterwards.", mb=0), "#2f855a"),
}

def task_html(pid, second=False):
    fam = "pool" if pid in POOL else "meta"
    head = "Combining patient data from several studies" if fam == "pool" else "Combining results from several trials"
    diff = "<p><i>This case uses different data from case 1.</i></p>" if second else ""
    return wrap(h(head) + (para("<i>This case uses different data from case 1.</i>", "#555") if second else "") + objective(pid) + BRIEF[fam] + ASK[fam] + descriptives(pid))

def spec_html(fam):
    """Card layout: one block per step, tag pill, left colour edge; every element sets font-weight (REDCap bolds descriptive text)."""
    t = (ROOT / "templates" / f"CHAIN_SPEC_{fam}.md").read_text()
    lines = t.splitlines()
    title = lines[0].lstrip("# ").replace("How the protocol says to go about this kind of task", "What to look at for this kind of task")
    intro = next(l for l in lines[1:] if l.strip() and not l.startswith("|"))
    rows = [[c.strip() for c in l.strip("|").split("|")] for l in lines if l.startswith("|")][2:]
    RED, AMB = "#b3261e", "#c98a1e"
    base = "font-family:Arial,Helvetica,sans-serif;font-weight:normal;color:#1a1a1a;line-height:1.5;font-size:15px;text-align:left;"
    lab = "font-size:12px;font-weight:normal;color:#666;letter-spacing:0.04em;text-transform:uppercase;margin:0 0 2px 0;"
    def pill(gate):
        return (f'<span style="display:inline-block;margin-left:10px;padding:1px 9px;font-size:12px;font-weight:normal;border-radius:10px;white-space:nowrap;'
                + ('color:#8a1c11;background:#fbe3e0;border:1px solid #e8b4ad;">must hold</span>' if gate else 'color:#7a5300;background:#fdf1d6;border:1px solid #ecd39a;">weakens the result</span>'))
    sents = [x.strip() for x in re.split(r"(?<=\.)\s+", intro) if x.strip()]
    head = f'<div style="{base}max-width:720px;">' \
           f'<div style="font-size:17px;font-weight:600;color:#111;margin:0 0 10px 0;">{title}</div>'
    for x in sents:
        if x.startswith("If step") and "cannot be interpreted" in x: head += f'<div style="font-weight:normal;border-left:3px solid {RED};padding-left:10px;margin:0 0 5px 0;">{x}</div>'
        elif x.startswith("If step"): head += f'<div style="font-weight:normal;border-left:3px solid {AMB};padding-left:10px;margin:0 0 8px 0;">{x}</div>'
        elif x.startswith("The list was written"): head += f'<div style="font-weight:normal;color:#5a5a5a;margin:0 0 14px 0;">{x}</div>'
        else: head += f'<div style="font-weight:normal;margin:0 0 8px 0;">{x}</div>'
    cards = ""
    for name, cond, how in rows:
        gate = "must hold" in name
        nm = re.sub(r"\*\*(.*?)\*\*.*", r"\1", name)
        col = RED if gate else AMB
        how_lines = "".join(f'<div style="font-weight:normal;color:#333;margin:0 0 3px 0;">{x.strip()}</div>' for x in re.split(r"(?<=\.)\s+", how) if x.strip())
        cards += (f'<div style="background:#fff;border:1px solid #dcdcdc;border-left:5px solid {col};border-radius:4px;padding:12px 14px;margin:0 0 10px 0;">'
                  f'<div style="margin:0 0 8px 0;"><span style="font-size:16px;font-weight:600;color:#111;">{nm}</span>{pill(gate)}</div>'
                  f'<div style="{lab}">What should be true</div><div style="font-weight:normal;margin:0 0 9px 0;">{cond}</div>'
                  f'<div style="{lab}">How you find out</div>{how_lines}</div>')
    return (f'<div style="background:#f1f1f1;border:1px solid #999;padding:10px 12px;{base}">'
            f'<div style="font-size:12px;font-weight:normal;color:#555;margin:0 0 8px 0;">The provided list. Please read it before writing yours.</div>' + head + cards + '</div></div>')

CONSENT = wrap(h("Thank you for taking part")
           + para("We want to know how statisticians decide whether data from several sources can be analysed together.")
           + para("You will see two short cases. For each case, tell us what you would look at before you start the analysis, and what you would do if you found a problem. There is no right answer. We want your reasoning.")
           + para("It takes about 20 to 30 minutes and needs some concentration, so it is best done in one quiet sitting. There is no time limit. We record how long each page takes. Best done on a laptop: the tables are wide.")
           + para("Your answers, and the time each page took, appear in a scientific paper and its supplement under a participant number only. No name or other identifying detail is stored with them. You may stop at any time, and may ask for your answers to be withdrawn until the manuscript is submitted.")
           + para("The data come from public sources and were changed for this exercise. They are not patient records.", mb=0))

W0 = wrap(h("How this works (practice, not scored)")
      + para("You will see two cases. For each case you write a short list: the things you would look at before you start the analysis. Each item on the list has four parts. This page shows what they mean, with two examples. Then you write one item yourself.")
      + card("Practice objective", para("Two hospitals each keep a registry of hip-fracture patients, each with its own documentation. You want to compare 30-day mortality between the two hospitals.", mb=0), "#2b6cb0")
      + card("Two example items",
             html_table(["part", "what it means", "example 1: nothing would change your plan", "example 2: a finding would make you act"],
                   [["What would you look at, and how", "The thing you want to look at, and what you would do with it: compare, count, test.", "Number of patients and deaths in each registry; count them", "Whether ages are within a plausible range in both registries; minimum and maximum age per registry"],
                    ["Where", "Where you would find it: a document, a table, a variable.", "The registry summary tables", "The age variable in each registry"],
                    ["What result would make you act", "The finding that would change your plan. Can be none.", "None; I just want to know the precision", "Ages above 110 or below 18"],
                    ["Then what", "What you would do if that finding came up.", "Nothing", "Recode or align it (set implausible ages to missing)"]], numeric=False), "#2f855a")
      + para("At the end of each case you also pick one overall recommendation: combine all as they are, combine after a fix, combine with a stated assumption, handle differences in the model, or leave some out.")
      + card("Your turn", para("Write one item of your own for the practice objective. Anything you would look at is fine. This item is not scored.", mb=0), "#c98a1e"))

PLAN_HDR = wrap(card("Your list", para("Fill in the items as in the practice example. This time you can add more things you would look at, up to five, in the order you would look at them. Only item 1 is required; leave the rest empty if you have nothing to add. Keywords are enough.")
            + f'<div style="{LAB}margin-top:10px;">Definition recap</div>'
            + kv([("What would you look at, and how:", "something about the studies or their documents, and what you would compare or count. A modelling choice (for example a random effect for study) belongs under the overall recommendation, not here."),
                  ("Where:", "which document, table or variable."),
                  ("What result would make you act:", "the finding that would change your plan. Can be none."),
                  ("Then what:", "what you would do if that finding came up.")]), "#c98a1e"))

REC = "e, Leave some studies out, or do not combine (say which below) | c, Combine after a fix, for example a recoding (say which below) | d, Combine, state an assumption you cannot test, and check how much it matters | b, Combine, and handle differences in the model, for example with a study effect | a, Combine all as they are"
ADOPT = "1, Already on my list anyway | 2, Adding it because of the list | 3, Leaving it out"
THEN = "1, Leave that study out | 2, Recode or align it | 3, Keep it, state the assumption, check sensitivity | 4, Nothing | 5, Something else"
CB = "0, No | 1, Skimmed | 2, Read in full"
CONF = "1, 1 (not at all) | 2, 2 | 3, 3 | 4, 4 | 5, 5 (very well)"
CHG = "0, No | 1, Partly | 2, A lot"
FAM = "1, Traumatic brain injury cohorts | 2, Antidepressant trials | 3, Both | 4, Neither"
YN = "1, Yes | 0, No"

rng = random.Random(SEED)
def ok(s, t): return all(a != b and {a, b} not in TWINS for a, b in zip(s, t)) and sum((a in POOL) != (b in POOL) for a, b in zip(s, t)) == 4
sched = []
for rnd in range(N // 6):
    s = list(range(1, 7)); rng.shuffle(s)
    while True:
        t = list(range(1, 7)); rng.shuffle(t)
        if ok(s, t): break
    sched += list(zip(s, t))
with open(OUT / "records_import.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["record_id", "pkt_control", "pkt_assisted"])
    for i, (c, a) in enumerate(sched, 1): w.writerow([i, c, a])

def nested(vals):
    expr = str(vals[-1])
    for i in range(len(vals) - 1, 0, -1):
        expr = f"if([slot]={i},{vals[i-1]},{expr})"
    return expr
NESTED_CTRL = nested([c for c, a in sched]); NESTED_ASST = nested([a for c, a in sched])

HDR = ["Variable / Field Name","Form Name","Section Header","Field Type","Field Label","Choices, Calculations, OR Slider Labels","Field Note","Text Validation Type OR Show Slider Number","Text Validation Min","Text Validation Max","Identifier?","Branching Logic (Show field only if...)","Required Field?","Custom Alignment","Question Number (surveys only)","Matrix Group Name","Matrix Ranking?","Field Annotation"]
rows = []
def F(name, ftype, label, section="", choices="", note="", valid="", branch="", req="", annot="", align=""):
    rows.append([name, "walkthrough", section, ftype, label, choices, note, valid, "", "", "", branch, req, align, "", "", "", annot])

def plan_rows(prefix, rows_n, req_first, tag=""):
    for r in range(1, rows_n + 1):
        rq = "y" if (req_first and r == 1) else ""
        F(f"{prefix}_r{r}_what",    "text",  f"<hr><b>{tag}{r} &middot; What would you look at, and how</b>", req=rq, note="about the studies or their documents, not the model" if r == 1 else "")
        F(f"{prefix}_r{r}_where",   "text",  f"{tag}{r} &middot; Where", req=rq, note="document, table or variable" if r == 1 else "")
        F(f"{prefix}_r{r}_trigger", "text",  f"{tag}{r} &middot; What result would make you act", req=rq, note="can be none" if r == 1 else "")
        F(f"{prefix}_r{r}_then",    "radio", f"{tag}{r} &middot; Then what", choices=THEN, req=rq, align="LV")

F("record_id", "text", "Record ID", annot="@HIDDEN-SURVEY")
F("consent_note", "descriptive", CONSENT, section="Before you start")
F("consent", "radio", "I have read this note and agree to take part", choices="1, Yes", req="y")
F("w0_desc", "descriptive", W0, section="How this works")
F("slot", "calc", "Slot (1-12, cycles with the record number)", choices="[record-name] - 12*rounddown(([record-name]-1)/12)", annot="@HIDDEN-SURVEY")
F("pkt_control", "calc", "Control packet", choices=NESTED_CTRL, annot="@HIDDEN-SURVEY")
F("pkt_assisted", "calc", "Assisted packet", choices=NESTED_ASST, annot="@HIDDEN-SURVEY")
plan_rows("w0", 1, False, tag="Practice ")
F("c1_head", "descriptive", wrap(h("Case 1 of 2", 24)), section="Case 1 of 2")
F("t1_start", "text", "Case 1 start", valid="datetime_seconds_ymd", annot="@NOW @HIDDEN-SURVEY")
for p in range(1, 7):
    F(f"c1_p{p}_task", "descriptive", task_html(p), note="Attached: the codebooks (PDF).", branch=f"[pkt_control] = '{p}'")
F("c1_plan_hdr", "descriptive", PLAN_HDR)
plan_rows("c1", 5, True)
F("c1_rec", "radio", "<hr><b>Overall, what would you recommend?</b>", choices=REC, req="y")
F("c1_rec_which", "text", "Which studies, or which fix?", branch="[c1_rec] = 'c' or [c1_rec] = 'e'", req="y")
F("c1_open", "text", "What would you ask the study teams, if you could? (optional)")
F("c1_codebooks", "radio", "Did you open the attached codebooks?", choices=CB)
F("c1_conf", "radio", "How well do the items on your list cover what matters for this objective?", choices=CONF)
F("c2_head", "descriptive", wrap(h("Case 2 of 2", 24)), section="Case 2 of 2")
F("t2_start", "text", "Case 2 start", valid="datetime_seconds_ymd", annot="@NOW @HIDDEN-SURVEY")
for p in range(1, 7):
    F(f"c2_p{p}_task", "descriptive", task_html(p, second=True), note="Attached: the codebooks (PDF).", branch=f"[pkt_assisted] = '{p}'")
F("c2_spec_hdr", "descriptive", wrap(card("One more thing for this case", para("Below is a short list from a protocol for combining data: what it says to look at for this type of task. It was written without seeing these studies, so it cannot say whether anything is wrong here. Please read it before you write your list. You may follow it, add to it, or disagree with it; then tell us, step by step, what you did with it.", mb=0), "#b3261e")))
F("c2_spec_pool", "descriptive", spec_html("pool"), branch="[pkt_assisted] = '1' or [pkt_assisted] = '2' or [pkt_assisted] = '3' or [pkt_assisted] = '4'")
F("c2_spec_meta", "descriptive", spec_html("meta"), branch="[pkt_assisted] = '5' or [pkt_assisted] = '6'")
F("c2_adopt_hdr", "descriptive", wrap(h("For each step of the provided list: will it be on your list?", 17)))
for k, lab in enumerate(["Step 1, Definitions", "Step 2, Coding", "Step 3, Patient mix", "Step 4, Same relationship"], 1):
    F(f"c2_adopt{k}", "radio", lab, choices=ADOPT, req="y", branch="[pkt_assisted] = '1' or [pkt_assisted] = '2' or [pkt_assisted] = '3' or [pkt_assisted] = '4'", align="RH")
for k, lab in enumerate(["Step 1, Outcome measurement", "Step 2, Who was enrolled", "Step 3, Patient mix"], 1):
    F(f"c2_madopt{k}", "radio", lab, choices=ADOPT, req="y", branch="[pkt_assisted] = '5' or [pkt_assisted] = '6'", align="RH")
F("c2_adopt_why", "text", "If you are leaving a step out: why? (optional)")
F("c2_plan_hdr", "descriptive", PLAN_HDR)
plan_rows("c2", 5, True)
F("c2_rec", "radio", "<hr><b>Overall, what would you recommend?</b>", choices=REC, req="y")
F("c2_rec_which", "text", "Which studies, or which fix?", branch="[c2_rec] = 'c' or [c2_rec] = 'e'", req="y")
F("c2_open", "text", "What would you ask the study teams, if you could? (optional)")
F("c2_codebooks", "radio", "Did you open the attached codebooks?", choices=CB)
F("c2_conf", "radio", "How well do the items on your list cover what matters for this objective?", choices=CONF)
F("c2_changed", "radio", "Overall, did the provided list change what you wrote in your list?", choices=CHG)
F("c2_changed_how", "notes", "In what way?", branch="[c2_changed] = '1' or [c2_changed] = '2'")
F("end_head", "descriptive", wrap(h("Finally", 24)), section="Finally")
F("t_end", "text", "End", valid="datetime_seconds_ymd", annot="@NOW @HIDDEN-SURVEY")
F("min_c1", "text", "Roughly how many minutes did case 1 take?", valid="integer")
F("min_c2", "text", "And case 2?", valid="integer")
F("rows_ceiling", "radio", "Did you want to list more than five items?", choices=YN)
F("familiar", "radio", "Have you worked with data like these before?", choices=FAM)
F("years", "text", "Years in statistical consulting or applied biostatistics", valid="integer")
F("unclear", "notes", "Was anything unclear or unrealistic?")

with open(OUT / "data_dictionary.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(HDR); w.writerows(rows)

(OUT / "pdf").mkdir(exist_ok=True)
for p in range(1, 7):
    cb = sorted((ROOT / "packets" / f"P{p}" / "codebooks").glob("*.md"))
    desc = (ROOT / "packets" / f"P{p}" / "descriptives.md").read_text()
    md = f"% Case materials, P{p}\n\n" + desc + "\n\n\\newpage\n\n" + "\n\n\\newpage\n\n".join(x.read_text() for x in cb)
    src = OUT / "pdf" / f"P{p}_codebooks.md"; src.write_text(md)
    subprocess.run(["pandoc", str(src), "-o", str(OUT / "pdf" / f"P{p}_codebooks.pdf"), "-V", "geometry:margin=1.5cm", "-V", "geometry:landscape", "--pdf-engine=xelatex"], check=True)
    src.unlink()
print(f"{len(rows)} fields; schedule {sched}")
