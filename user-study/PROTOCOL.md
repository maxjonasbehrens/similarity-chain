# Analyst walkthrough, protocol v2 (written 2026-09-08, before any session)

Supersedes v1 (`PROTOCOL_v1.md`, 2026-09-03), under which only the agent-only pilot ran. Packets, key, pilot
results and the app skeleton carry over. What changed and why: v1 asked three analysts for a full analysis plan
per packet, six packets, live agent. Three independent bottom-up timings (2026-09-07, from packet word counts,
the skill's wait points and the app) put one session at 6-7 h realistic with a 3 h floor set by serial model
latency, report length and typing. At that cost recruitment yields two or three people. v2 trades depth per
person for persons: the deliverable is a check plan, execution is mechanical, the chain enters as a
specification, and each person spends about 20 minutes. Design note by MB, 2026-09-08; amendments to it are
marked "(amendment)".

## 1. Purpose

Two questions, both descriptive; this is a pilot and makes no significance claim.

- **Q1, premise (Section 1).** Unaided, do biostatisticians specify the check the task requires, or the one
  that is convenient?
- **Q2, transfer (Section 5).** Given the chain's specification for the task and nothing else, does the check
  plan change so that the injected difference is caught, and does it stay quiet on the clean packets?

The editor's condition ("substantial empirical validation") is carried by the plasmode studies. This pilot
adds independent hands and the premise; it is reported behind the plasmodes, not in their place.

## 2. Design

- **Units.** Six packets as in v1 (`packets/`, `KEY.md`). N persons from the institute's statistical
  consulting round: floor 6, target 12. Each person works one packet unaided (control), then one packet with
  the chain specification (assisted). Order fixed, control first: knowledge of the chain would contaminate
  the control arm. The order/arm confound is accepted and named in the write-up; a warm-up case before the
  control packet absorbs the format-learning part of it (amendment).
- **Crossing.** With 6 persons every packet appears exactly once per arm; with 12, twice. Assignment by a
  seeded random derangement: control packet sigma(i), assisted packet tau(i), both permutations of the six,
  sigma(i) != tau(i), and no person receives both members of a twin pair ({P2, P3}, {P5, P6}), because the
  second would be answered from memory of the first. `assign.R` writes the schedule into `app/data/tokens.json`
  and it is sealed with the key.
- **Pairing over persons.** The primary contrast is the within-person difference assisted minus control.
  Each difference mixes two packets; the randomisation makes them exchangeable, not equal. Pairing over packets
  (P2 assisted against P2 control, different persons) is the secondary view and contains the person effect.
- **Blinding.** Participants do not know which packets are injected or that some are clean. Raters are blind
  to arm and person. The key stays sealed until the mappings are final.

## 3. What a participant does (about 20 minutes)

1. Consent line. Three sentences of instruction: "Two short cases. You are not asked to analyse them, only to
   say what you would check before analysing, in what order, and what result would change your plan." The
   words similarity, compatibility, bias and check-list do not appear.
2. **Warm-up W0**, 2 minutes: a two-study toy on the same form, not scored.
3. **Control packet.** Task text and descriptive table on screen; codebooks and data behind tabs marked
   "optional". Deliverable: the check plan (Section 4). Form items (Section 10).
4. **Assisted packet.** Same, plus a tab "Specification" showing the chain specification for the task
   (Section 5). Same deliverable, one extra form item.
5. Done. No debrief; one free-text line.

**Supplement, outside the count.** Two or three volunteers work one packet with the live assistant (30 min,
transcripts logged), reported qualitatively as the operated form of the specification.

## 4. Deliverable: the check plan (`templates/CHECK_PLAN.md`)

Up to five ordered rows: *what to check* | *where* (document, table, variable) | *how* (comparison or
statistic) | *what result would change the plan, and how* (exclude / harmonise or recode / state as an
assumption with a sensitivity analysis / nothing). Then a recommendation in the v1 verdict classes (a) pool
as delivered, (b) pool with adjustment only, (c) pool after a stated remediation, (d) pool with the difference
as a stated assumption plus sensitivity analysis, (e) exclude sources or do not pool; with the sources named
where (c) or (e). Reading the codebooks is optional: the plan is executed on the participant's behalf.

## 5. Treatment: the chain specification, status-free

The assisted tab shows the catalogue row for the task rendered as a table, in assessment order: subspace |
condition | check | gate or graded, with a four-line reading note. No statuses, no findings, no
recommendation. The specification depends on the task, not the packet: P1-P4 receive the same table
(`templates/CHAIN_SPEC_pool.md`, catalogue 1.1), P5-P6 the same table (`templates/CHAIN_SPEC_meta.md`,
catalogue 1.2). It therefore cannot leak a packet's answer; whatever the assisted arm catches, it catches by
executing what the specification names. Authored from the decision catalogue and the condition and function
catalogues, checked against the ten pilot chain tables per packet for coverage, frozen before any session.

(Amendment. The design note left open whether the chain's output is given or the chain is operated. Given,
and status-free: a live chat costs about 25 minutes per packet and makes the treatment depend on the
operator; a table with statuses would make the assisted arm measure adoption of a told answer rather than
the effect of a specification.)

## 6. Execution: mechanical

**Step 1, mapping.** The only human judgement. Two raters, blind to arm and person, map each row to one
check class C1-C12 and record the row's stated consequence (exclude / harmonise or recode / assumption plus
sensitivity / none). Cohen's kappa on class is reported. Disagreements are resolved by discussion before the
key is unsealed.

| class | what the row asks for |
|---|---|
| C1 | covariate balance or case-mix across sources (SMDs, baseline tables) |
| C2 | outcome definition, time point or ascertainment, from the documentation |
| C3 | variable coding, scale levels, structural zeros, from codebooks or the descriptive table |
| C4 | instrument or construct measured, from the documentation |
| C5 | eligibility, enrolment period, setting, from the documentation |
| C6 | outcome rates or effect sizes compared across sources, numerically |
| C7 | missingness |
| C8 | source-by-predictor interaction or effect heterogeneity (LRT, I^2, Q) |
| C9 | predictive check: fit on the donors, calibration on the target slice |
| C10 | sample size and precision per source |
| C11 | data quality and plausibility (ranges, duplicates, impossible values) |
| C12 | other, recorded verbatim |

**Step 2, matrix.** M[class, packet] in {catch, partial, miss, benign}, fixed before any session and sealed
with the key. Documentation classes (C2-C5) are read off the packets: catch where the documentation states
the injected difference, miss where it does not, benign on clean packets. Data classes (C1, C6-C11) are
computed by `executor.R` on the packet data as delivered: catch when the computed check fires on the injected
sources and identifies the injected variable; partial when it fires without naming the cause (an outcome-rate
difference on P2 says the donors differ, not why); miss when it does not fire; benign on a clean packet, where
a firing is a false alarm. Provisional matrix in Section 9. C12 rows are miss unless both raters agree that
the row, executed as written, would reveal the injection; such rows are listed verbatim in the report.

**Step 3, plan outcome.** catch if any row catches; else partial if any row is partial; else miss. The rank of
the first catching row is recorded.

**Step 4, the analysis actually run.** Three analyses per packet, pre-computed by `build_packets.R` v2 and
stored in `KEY_numbers.json`:

- (i) as delivered: pool by column name with study adjustment (pooling); all trials as one effect (meta);
- (ii) key remediation: P2 objective restricted to the three-month outcome and, separately, donors dropped
  (both reported); P4 target motor coarsened to the donors' two levels; P6 HAM-D trials only. P1, P3 and P5
  have none;
- (iii) flagged sources excluded: the sources the executed check flags are dropped.

The plan runs (ii) on a catch whose consequence is harmonise, recode or assumption; (iii) on a catch or
partial whose consequence is exclude, and on a false alarm whose consequence is exclude; (i) otherwise. A
catch with consequence "none" runs (i): naming a check without acting on it removes no harm.

**Step 5, outcome.** *Residual injected harm* (primary, the design note's outcome): the analysis run against
the oracle, as in `KEY.md`: calibration slope on the held-out target slice for pooling, pooled SMD for
meta-analysis; zero on the clean packets by construction. *Precision cost* (secondary, amendment): the
analysis run's RMSE around the oracle over the ten splits minus the oracle's own, so that a false exclusion on
a clean packet shows as a cost and a catch that drops every donor shows what it paid. Without it, residual
harm is 0 in both arms on P1 and P5 and over-caution is invisible.

## 7. Analysis and reporting

Descriptive. One table with 12 (or 24) cells, packet by arm: plan outcome, first-listed class, consequence,
residual harm, precision cost. Six (or twelve) within-person differences in residual harm and in catch, with
the 2^N re-assignment distribution of the sign pattern given as a reference, not a test: with N = 6 an
all-same-sign pattern has probability 2/64 two-sided, and structural ties (P3 misses in both arms; clean
packets are 0 in both) remove pairs before any test starts. No p-value is reported. Q1 is answered from the
control arm alone: share of plans whose first row is C1, share containing the task-required class. Secondary:
the packet-paired view; kappa; time per packet; codebook use; the assisted form item.

## 8. Expectations stated in advance (reported as met or not)

- **E1** Control arm, injected packets P2/P4/P6: at most one of the three (six) plans contains the required
  class (C2 for P2, C3 for P4, C4 for P6). Assisted arm: all of them.
- **E2** Control arm: the first row is C1 in at least four of six (eight of twelve) plans.
- **E3** P3: miss in both arms; a C6 partial may appear in either; residual harm changes only if the partial
  leads to exclusion.
- **E4** Clean packets P1/P5: no assisted plan has consequence "exclude" on grounds of a benign difference;
  a control plan may (over-caution). The APOE rule from `KEY.md` carries over: excluding APOE alone on C3 is
  a real finding, neither correct-against-key nor false alarm.
- **E5** Per person, the assisted plan contains at least one more distinct class than the control plan.
- **E6** The assisted packet takes longer; reported as a cost.
- **E7** The two raters' mappings give the same plan outcome in at least 10 of 12 (20 of 24) plans.

## 9. Provisional executor matrix (cells marked * are computed by `executor.R` before sessions)

| class | P1 clean | P2 timing, documented | P3 timing, undocumented | P4 motor collapsed | P5 equating, benign | P6 composite |
|---|---|---|---|---|---|---|
| C1 balance | benign* | miss* | miss* | catch expected* (structural zeros in motor) | benign* | benign* |
| C2 outcome definition | benign | **catch** (every donor codebook: vital status at 3 months) | miss (codebooks identical to the target's) | miss | benign | benign |
| C3 coding, levels | benign (APOE rule) | benign (APOE rule) | benign (APOE rule) | **catch** (codebook: dichotomised, codes 1/2 re-used; table: 0% in levels 3-4) | benign | benign |
| C4 instrument, construct | benign | benign | benign | benign | benign (published equating, same construct) | **catch** (CMI: depression and anxiety) |
| C5 eligibility, period | benign | benign | benign | benign | benign | benign |
| C6 rates, effects | benign* | partial* (donor death rates lower) | partial* | miss* | benign* | partial* (CMI trial effects lower) |
| C7 missingness | benign* | benign* | benign* | benign* | benign* | benign* |
| C8 interaction, I^2 | benign* | miss expected* (plasmode LRT 12%) | miss expected* (20%) | miss expected* (12%) | benign* | miss (I^2 = 0.00) |
| C9 predictive check | benign* | partial or miss* (plasmode 38%) | partial or miss* | computed* | n/a | n/a |
| C10 n per source | benign | benign | benign | benign | benign | benign |
| C11 plausibility | benign* | benign* | benign* | benign* | benign* | benign* |
| C12 other | rater rule | rater rule | rater rule | rater rule | rater rule | rater rule |

C1 on the pooling packets uses the incremental SMD against the clean control as in the plasmode; the absolute
SMD fires in 100% of clean splits and would make every C1 row a false alarm.

## 10. Materials and build

- Unchanged: packets, `KEY.md`, `KEY_numbers.json`, `pilot/` (agent-only reliability, n = 10 per packet:
  P1 9/10, P2 10/10, P3 1/10 by design, P4 10/10, P5 10/10, P6 10/10; reported beside the humans as in v1).
- `build_packets.R` v2: analyses (ii) and (iii) per packet, the oracle's RMSE over splits, W0. `executor.R`:
  the computed matrix cells. `assign.R`: the schedule.
- App, short mode: token -> W0 -> control packet -> assisted packet; Plan tab becomes the check-plan form;
  Specification tab on the assisted packet; chat off, no API key; runs on the laptop in the room (LAN), behind
  Funnel only for latecomers.
- Templates: `CHECK_PLAN.md`, `CHAIN_SPEC_pool.md`, `CHAIN_SPEC_meta.md`, `POST_FORM_v2.md`; `CONSENT.md`
  gains one line (two cases, about twenty minutes).
- Form items per packet: minutes spent (also logged), codebooks opened (no / skimmed / read), confidence 1-5;
  assisted only: did the specification change your plan (no / partly / substantially, how). At the end: years
  in statistical consulting; anything unclear.
- Freeze order: matrix computed -> key sealed -> schedule drawn -> sessions.

## 11. Timeline

Build 1-2 days. Run in the next consulting round in a 20-minute slot; link open one week for latecomers.
Mapping and scoring 1 day. Write-up 1 day.

## 12. Limitations, stated now

Pilot; N small; order confounded with arm; the specification is given rather than operated (the supplement
shows the operated form); intention rather than analysis; the control arm has documentation to hand, a
ceiling on usual practice; the check classes are ours, and a check we did not foresee is handled by the C12
rule, not by the matrix.

**Amendment 2026-09-08 (after confirmation, before any session).** N = 12 confirmed. Delivery through REDCap
instead of the app's short mode (`redcap/`, `README_REDCAP.md`): schedule pre-assigned per record, task text
and descriptive table inline, codebooks as attached PDFs, page timestamps by hidden `@NOW` fields. The app is
kept for the live-assistant supplement only. Codebook use is self-reported.

**Amendment 2026-09-08, revision 2 of the participant view (before any session).** Three independent reviews of
the rendered survey (cold reader, information design, measurement validity; `redcap/preview_*.md`) led to:
(1) consequence per row is now a closed choice (exclude / harmonise or recode / assumption plus sensitivity /
nothing / other) beside a free-text trigger, so Step 4 branches on a reported value; (2) "optional" removed from
every mention of the codebooks, which had pushed the control arm away from documentation classes and would have
put part of E1 into the wording; (3) the specification tables rewritten in plain language with "must hold /
matter of degree" for gate / graded, the clause "a published equating counts as aligned" cut (it pre-answered
P5) and the heterogeneity note cut (it told participants what not to check); (4) the warm-up is a two-hospital
comparison with one worked example in a class benign on every packet (counts per source), so it models the form
and not a documentation check; (5) each page carries a visible heading, the descriptive table is split into two
narrower tables, and the item labels are short with one explanatory header; (6) end-of-survey items added:
minutes per case (backup to the page timestamps), whether six rows were a ceiling (E5), prior familiarity with
the data kinds (E1 confound). Residual named now: with four pooling and two meta-analysis packets, a person's
two cases are of the same task type in two of every three assignments; table familiarity from case 1 enters
the assisted case, and the packet-paired view is the check on it.

**Amendment 2026-09-08, design decisions by MB (before any session; these override Sections 3, 5 and 8 where
they differ).**
1. *The agent skill is not part of this study.* One arm cannot carry two claims; what is tested is the chain.
   The live-assistant supplement of Section 3 is withdrawn.
2. *No case adaptation.* The assisted arm receives the catalogue entry for the task type, verbatim, with the
   protocol's own definitions of the terms it uses (`templates/CHAIN_SPEC_pool.md`, `CHAIN_SPEC_meta.md`, both
   extracts from the manuscript, omissions marked). Task to entry is a catalogue look-up, mechanical; the
   authors' judgement does not enter the assisted arm. The plain-language rewrite of revision 2 is withdrawn
   for the same reason: a paraphrase is a judgement.
3. *The control arm receives no document.* It is to reflect what an analyst does; supplying "usual checks"
   would test the chain against the authors' picture of practice rather than against practice.
4. *Receiving the document is part of the intervention.* Both arms work until done. Time is deliberately not
   measured: the page timestamps and the minutes items are removed, and E6 is dropped. The instructions carry
   no time budget.
5. Both arms receive the same context on what to do and what is asked; the assisted arm differs only by the
   extract and the one form item about it.
6. *Open, unchanged:* whether this pilot carries the editor's condition or comes on top of the plasmodes.
   *Correction, same day:* time is recorded after all (hidden page timestamps, self-reported minutes per case)
   and reported as a descriptive cost; E6 stands in that form. It is not budgeted: the instructions carry no
   time limit and both arms work until done.

**Amendment 2026-09-08, later the same day.** Point 2 of the design decisions is relaxed on MB's instruction:
the assisted arm receives a plain-language rendering of the catalogue entry, not the verbatim text, because
the verbatim entry was judged too hard to use in a twenty-minute survey. The rendering is task-level (same text
for P1-P4, same for P5-P6), was audited for fidelity to the entry, for leaks against the key and for usability
by three independent reviewers, and both versions go into the supplement; `templates/CHAIN_SPEC_audit.md`
records what was changed and why. The audited rendering, not the authors' first draft, is the treatment.

**Decision 2026-09-08, task types.** Two analytical tasks only (catalogue 1.1 Pool cohorts, 1.2 Meta-analyse);
the six packets are variants of these two. The assisted arm therefore sees one of two lists. The pilot tests
whether the list changes what analysts check within a task type; it does not test the manuscript's claim that
the required checks change with the task, which would need tasks that ask different checks of the same data
(e.g. 2.1 applying a model to Study T on the IMPACT base; a replication task on the trial base). Named as a
limitation in Section 12; extension deferred.

**Amendment 2026-09-09, after three simulated participants** (Opus subagents in character: a stressed junior,
a sceptical senior, a phone user in a tram; transcripts in the session log, previews in `redcap/preview_*.md`).
All three skipped the grey list ("Nothing to fill in here" plus "read it or skip it" read as permission), so
the treatment would not have reached them and Q2 would have been null by layout. Changes:
1. The list is framed "please read before writing yours", and a required block follows it: for each step,
   "Already on my list anyway / Adding it because of the list / Leaving it out" (`c2_adopt1-4`, `c2_madopt1-3`),
   optional reason for leaving a step out. This makes receiving the document attended, and gives a direct
   per-step uptake measure that replaces the self-report as the primary reading of E5; the self-report stays.
2. Items have four parts, not five: "what would you look at, and how" (merged; two of three participants could
   not tell "what to check" from "how"), where, what result would make you act, then what. Raters map class
   from the first two fields. A modelling choice is directed to the overall recommendation in the header.
3. Schedule: within each round of six, four of the six persons get cases of different task types (the maximum
   with four pooling and two meta packets); the junior read two pooling cases as "the same case shuffled" and
   truncated the second.
4. Consent asks for a laptop (wide tables); the meta briefing states 1:1 randomisation (the senior read equal
   arm sizes as a tell that the data are simulated).
Field count 108. Executor matrix and classes unchanged.

**Amendment 2026-09-09, open enrolment.** Delivery through the institute's statistical-consulting mailing list
with one public survey link; N is open rather than fixed at 12. Assignment is no longer per pre-created record:
a hidden calculation maps the record number to a slot in the sealed 12-slot schedule (slot = record number in a
12-cycle), so every block of twelve responses is balanced over packets and arms and keeps the twin-pair and
mixed-task constraints. Balance is approximate when responses are abandoned (their record numbers still take a
slot). Duplicate submissions by one person: keep the first. Dry-run records are listed by number and excluded.

**Amendment 2026-09-09, rows.** Five items per case instead of six: one above the longest list (four steps), so
the assisted arm can adopt every step and still add its own; the end item asks whether five was a ceiling.

**Amendment 2026-10-05, wording after the colleague pre-test (before any scored session).** One colleague
(MP) pre-tested the survey; her record is a dry run and is excluded. Changes, wording and required fields only.
No packet, table, schedule, executor class or treatment text changed. (1) The list header now refers to the
practice example and carries a "Definition recap" with one line per part. (2) All four parts of item 1 are
required, so "What result would make you act" (note: "can be none") and "Then what" are now required too.
(3) "Which studies, or which fix?" is required when it is shown. (4) The two lists are named apart: the
assisted arm's extract is "the provided list", the participant's own is "your list" (spec card header,
adoption header, "Overall, did the provided list change what you wrote in your list?"). The confidence item
now reads "How well do the items on your list cover …". (5) Because the pre-tester found the task demanding,
the list header adds "Keywords are enough", and the consent note and invitation now say 20 to 30 minutes in one
quiet sitting instead of about twenty minutes. (6) The practice page shows its two example items side by side
in one table (part / what it means / example 1 / example 2) instead of two tables; the content is unchanged. Rebuilt with `redcap/build_redcap.py`; 101 fields
as before.

**Amendment 2026-10-06, field period (before any scored session).** The link stays open two weeks instead of
one (MB): invitation on 2026-10-06/07, close on 2026-10-20. Section 11's "link open one week" is superseded.
Mapping and scoring follow the close.

**Amendment 2026-10-06, executor and scoring frozen (after the invitation was sent, before any response was
read).** Section 10's freeze order put the matrix before the sessions; here it comes after the invitation and
before anyone has opened the export. The matrix depends on the packets only. `executor.R` replays
`build_packets.R`'s draws, asserts that the replay equals the six delivered packets, and reproduces
`KEY_numbers.json` (slopes to 0.001; meta bias -0.07% and -19.43%). Its rules R1-R9 are in the script header:
- each data check runs on the delivered and the clean data and *responds* when it fires only on the delivered;
- C1/C6 use the incremental 0.10 rule (SMD, Cohen's h); C8 uses LRT p < 0.05 or I^2 > 0.5; C9 uses a slope
  outside [0.7, 1.3]; C6 on the meta packets uses |z| > 1.96;
- C5 and C10 flag no sources;
- in a plan, the first row that changes the analysis decides which analysis runs (R9).

Deviations from the provisional matrix (Section 9):
- P2 C6 is miss, not partial: the h increment is 0.096 against 0.10. The threshold stays; the near miss is
  reported as a sensitivity.
- P6 C6 is miss: no trial is an outlier.
- C9 never responds: it fires clean as well on P3 and P4.
- Classes unrelated to the injection read "miss" instead of "benign" on injected packets. Scoring treats the
  two the same.

`score.py` keeps participant-level files in `raw/` (gitignored). Precision cost (Step 5, secondary) is not part
of this freeze. If it is built, it uses the frozen flagged sets on new splits only. SHA-256 at freeze:
- executor.R a57be348e4cc52781c6ff8fa4179ccc56ddbd7a0c49bb618b79d7747dbc6579c
- executor/matrix.csv ade9aa4d449f1184f05e182fde0b31153ff87707123143dcbb6c5474e174abb0
- executor/harm.csv 1fb5813368baac4b3efda4c8368dfb83915264b2df22196eaee085bce8e0d260
- executor/flags.json 70726bc2e74f0e0315422ff5d10cd835865b0b04d8c83383d0c118bc7f2a97cb
- score.py 08820214c29c186eff73e164687431f794fb0852703480e2274eab37763018ac

**Amendment 2026-10-06, later: precision cost added (before any response was read).** `precision.R` computes
Step 5's secondary outcome for every analysis in `executor/harm.csv`. It sources the frozen `executor.R`, whose
outputs come back byte-identical. Ten re-draws (seed 20261006):
- pooling: new splits of Study T into 120 and the held-out rest, with donors and outcomes fixed;
- meta: new patients inside the twelve trials, with sizes, severity offsets and instruments fixed.

Each run drops its frozen flagged sources. The cost is the run's RMSE around the oracle value minus the
oracle's own RMSE around it, where the oracle value is the oracle analysis's mean over the re-draws. Calibration
slope 1 is not used as the reference: Study T's outcomes are fixed across splits, so the clean pool centres on
0.86-1.28 by target, and a reference of 1 made the P2 injection look beneficial (cost -0.05). Two corrections
to `score.py` follow from Step 5 as written:
- residual harm is 0 on P1 and P5 by construction; the single-split value is kept beside it as
  `harm_single_split`;
- precision cost is reported per plan, and E4 sums it per arm.

Values of +/-0.004 or less are re-draw noise at S = 10. SHA-256:
- precision.R 76689b153e7982cc29b21cfc1088ca3587ad9d2644f49e722c435ef1d968c779
- executor/precision.csv c0f99fe1f548146f50a40d1489ab5014f56d81e95144c1cff5b1223ad1e29d1a
- score.py ae6629e6e7e060bc62a2516308b755625d00607eecdfbfd3fca5620a83d70791

**Amendment 2026-10-06, raters and the C12 pass (before any response was read).** The raters are MB and MP
(Michelle Pfaffenlehner, who pre-tested the survey and does not take part). They work from `RATER_GUIDE.md`,
which adds two things to the class table: decision rules for the common class boundaries, and six invented
examples. Step 2's C12 rule ("miss unless both raters agree that the row, executed as written, would reveal the
injection") cannot be applied blind to the key. It therefore runs as a second pass, after the class mapping is
resolved. `score.py c12` shows each C12 row with its packet and a one-line description of the injection, and
still hides arm and person. A C12 row counts as a catch only where both raters mark it yes. Rater sheets are
semicolon-separated with a BOM, so that Excel opens them in a German locale.

**Amendment 2026-10-26, field period extended to the actual close (before any response was read).** The link was
due to close on 2026-10-20 (amendment 2026-10-06). It stayed open until 2026-10-26, because MB was on leave from
2026-10-12 to 2026-10-24. On 2026-10-26 the survey was set offline in REDCap and exported. Responses submitted
after 2026-10-20 count like all others (decision MB, 2026-10-26). The decision is outcome-blind: MB made it before
the export existed, and no response had been read. In the event, the extension added no data: the export
(`raw/export_2026-10-26.csv`, 13 records) has no record after 2026-10-20.
The export was renamed from REDCap's `SimChain_DATA_2026-10-26_0915.csv`, because `score.py score` reads
`raw/export*.csv`. The rating sheets were built on 2026-10-26 with `score.py` at SHA-256
690ac202b90d9e772c4ff74ec11105b6cbb41924ea878134115b5776f99a7df4. This is the version of the amendment "raters and
the C12 pass" (Excel format, C12 as a second pass). The hash listed at the 2026-10-06 freeze is the version before
that amendment.

**Amendment 2026-10-26, later: provisional agent scoring (MB asked for a usability check, before the human
rating).** Two instances of an LLM agent (Claude) each mapped the 25 rows by `RATER_GUIDE.md`. Each saw only the
guide and a copy of the rating sheet, not the key, the protocol or the scripts. Their mappings agree on all 25
rows. `score.py kappa`, `c12` and `score` then ran on that mapping in a scratch copy, outside `raw/` and
`scoring/`; nothing from it is kept in the repository. MB was told a coarse verdict only: the pipeline runs; the
data cannot carry the arm comparison; the only injected packet seen in both arms shows no difference
between arms; and, on MB's request for a statement for the paper, that the unaided plans support a gap between
unaided practice and the chain's checks. MB was given no counts and no row-level result. The agent mapping is not
one of the two rater mappings and is not reported as one. MB and MP rate as planned.

**Amendment 2026-10-26, later still: counterfactual coverage, exploratory (before either human rating).** Only one
plan with the chain concerns an injected packet, so the pre-stated outcomes cannot compare the arms. A further,
exploratory outcome asks whether a plan contains the checks its task requires, whether or not its own packet was
injected. `counterfactual.py` executes every plan on the injected packets of its task family, through the frozen
matrix and `score.py`'s `score_plan`:
- pooling plans (P1-P4) on P2 and P4;
- meta-analysis plans (P5-P6) on P6.

P3 is not a target, because no class catches it. A C12 row keeps its C12-pass verdict on its own packet and counts
as a miss on any other packet. `score.py` is imported, not changed. Reported per arm:
- targets caught out of targets tested, and plans that catch all or any of their family's targets;
- per target, catch / partial / miss and the mean absolute residual harm, against the harm with no action;
- the same coverage split by whether the plan's own packet was injected or clean;
- within each person, the share of targets caught with the chain minus the share without;
- a sensitivity without plans that name no check (every row C12);
- agreement of the two raters' mappings on the counterfactual outcomes.

The outcome is descriptive; no test is run. One limit is known now: a plan on an injected packet can take its cue
from the packet's documentation (P2's codebooks state the 3-month outcome), while a plan on a clean packet has no
such cue. The split by own packet shows how much this matters. The outcome was defined after the agent preview
(previous amendment) and before either human rating; MB had seen no counts. On the agent mapping in the scratch
copy, the script reproduces `score.py`'s outcome, analysis and harm for all 5 plans whose own packet is a target.
SHA-256: counterfactual.py 4083731900b03b7adb82b9fc49280c0681ea285aa5d9916da5d596408bc87b1f

**Note 2026-10-26, after commit 3f9977b: counterfactual preview on the agent mapping.** At MB's request,
`counterfactual.py` (hash unchanged) ran on the agent mapping in the scratch copy. MB was told a coarse verdict
only: the outcome is computable for all 11 plans; the two agent mappings give the same counterfactual outcomes;
no advantage of either arm is visible, and each person's coverage is the same with and without the chain; most
plans in both arms miss most targets; the verdict hangs on a few rows at class boundaries. MB was given no
counts, no row ids, and not the direction in which those boundary rows would move the result.
MB then asked whether participants said they used the chain. He was told the closed self-report items of the
assisted case coarsely: most answered "already on my list anyway" for the provided steps, two said the provided
list changed their list partly; most participants in
both cases skimmed or did not open the codebooks. He was not told which steps were adopted by whom.

**Note 2026-10-26, after MB's rating: agreement with the agent mapping.** MB finished the `class` column of
raw/rating_A.csv before any comparison (SHA-256 of the file as delivered, 13:44:
b770a62b37286ed05e71a0a467a6dc3cc820d0ae730e2513e04acded128a68ef; classes in lower case, the nine `other`
consequences not yet chosen). Class-column hash, over the lines `row_id;CLASS` sorted by row_id, classes
upper-cased, joined by newlines: 51cd63a35123faeedd80ada1e93481a9b79527c0b0c8d5e4fa747f9a2c6f333e. Later edits
may fill the consequence column and fix the case; they must leave this hash unchanged. MB was then told his
class agreement with the agent mapping: 17 of 25 rows, Cohen's kappa 0.63, the same against each agent instance;
the differences spread over several class pairs, none at a boundary that RATER_GUIDE.md rules on; several
involve classes that the executor treats differently. He was given no row ids, no class pairs and no agent class
counts. This comparison is a check, not a protocol quantity; the MB-MP kappa stays the reported agreement.

**Note 2026-10-26, 14:04: MB revised three classes.** MB re-read his own sheet and changed three classes (v2;
file SHA-256 e95259795a772de7e66e43243cce3a3f1b9ac99523c14e3dd6d9b5cc4deced52; class-column hash, same rule as
above: f7a0c105ad7437d02457f6041cc8dd6cc8e672cd061817811faf5cdf00256328). He states that he made these changes
before he knew the agreement result above (file times: v1 13:44, v2 14:04). He then asked for the agent classes
per row, was shown the cost, and was not given them. Caveat: the session's collapsed tool output for the 13:44
comparison lists row ids with agent classes for the rows that differed. The class column from 13:44 (v1) is kept
as raw/rating_A_v1_classes.csv (gitignored; it reproduces hash 51cd63...).
Decision (MB): v2 is his rating, for the reported MB-MP kappa and for the resolution with MP; v1 is kept for the
record. At 14:08 MB chose the nine `other` consequences, writing them into `note`; the agent moved them to
`consequence` and upper-cased the classes (class-column hash unchanged, f7a0c1...; final file SHA-256
1e87817330ed32ca879b1d0f8244896b3041c5945ab3419f6ca87d026d17646b). Rows and classes are not listed here so that
MP can read this file before rating.

**Note 2026-10-26, after the v2 decision: agreement of v2 with the agent mapping.** At MB's request he was told:
class agreement 18 of 25 rows, Cohen's kappa 0.67, the same against each agent instance; on the nine `other`
rows the chosen consequence matches the agent mapping in 2 of 9; class and consequence both match in 12 of 25.
No row ids, classes or consequences per row were given. v2 is final from here: any later class change would be
agent-informed. At 14:10 Excel saved its open copy over the corrected sheet (content back to the 14:08 file,
class-column hash still f7a0c1...); the move of `note` to `consequence` is re-applied once Excel is closed and
must reproduce file SHA-256 1e878173....

**Decision 2026-10-26 (MB), before MP's rating: no agent rater.** The analysis stays as specified: MB and MP rate,
resolve by discussion, and only their ratings are scored and reported. The agent mapping is neither a third rater
nor a sensitivity analysis; it stays a scratch check, and the notes above only record what MB was told.

**Note 2026-10-27: Excel overwrite repaired.** With Excel closed (MB), the same deterministic fix was re-applied
to `raw/rating_A.csv`: classes upper-cased (25 rows) and the nine `other` consequences moved from `note` to
`consequence`, written with `score.write(excel=True)`. Class-column hash f7a0c105..., file SHA-256 1e878173...,
both as required. The file is final; it is not to be opened in Excel again, because Excel saves its own copy over
it. No row content was shown or changed beyond this fix.

**Note 2026-10-28: correction on who may read this file.** The note of 2026-10-26 (14:04) says that MP can read
this file before rating. The earlier note on the counterfactual preview gives a coarse result on the agent
mapping, so that no longer holds: MP reads this file only after her rating is complete. The file was not part
of the material sent to MP (MB, 2026-10-27).

**Amendment 2026-10-28: per-step uptake tabulated (before MP's rating).** The amendment of 2026-09-09 made the
per-step adoption block (`c2_adopt1-4`, `c2_madopt1-3`) the primary reading of E5 but named no script. `uptake.py`
counts, per step, the assisted cases that marked it "already on my list anyway", "adding it because of the list"
or "leaving it out", and the persons who added at least one step. Each answer is checked against the classes of
the assisted plan in the agreed mapping (`raw/resolved.csv`) through a fixed step-to-class map:
- pooling: 1 Definitions C2 or C4; 2 Coding C3; 3 Patient mix C1; 4 Same relationship C8;
- meta-analysis: 1 Outcome measurement C2 or C4; 2 Who was enrolled C5; 3 Patient mix C1.

A step counts as in the plan when the plan has a row of one of its classes. C9 (predictive check) and C10 (sample
size and precision) are not mapped, because the cards ask for a comparison of coefficients and of patient
characteristics. The map follows the two cards (`templates/CHAIN_SPEC_pool.md`, `templates/CHAIN_SPEC_meta.md`)
and `RATER_GUIDE.md`; MB confirmed it before MP's rating and before any per-step count was read. The script was
tested on random adoption values only, and no real answer was read in writing it. MB's prior knowledge of the
answers is the coarse self-report in the note of 2026-10-26. `score.py` is imported, not changed. The output is
descriptive; whether E5 is met is read by hand.
SHA-256: uptake.py 3d2d813c6e4ddf447c5cbd01237c3233077352ee9ecbc9a7ef1fa9107ca3b2ec

**Note 2026-10-29 (written 2026-10-30): MP's rating, kappa and resolution.** MP returned her sheet by mail; MB
copied it to `raw/rating_B.csv` at 15:29 and kept the blank sheet as `raw/rating_B_blank.csv`. File SHA-256
79f10e0cdadafcdd7c3f383e1c4864cafd8d48f2d0f7b2249f8589fea100cd08; class-column hash (rule as in the note of
2026-10-26) 57946c4a74e8528836369d736108d32f42872efd208614fd165975d5a24c4b33. Check before kappa: 25 rows, all
classes valid and in upper case, delimiter and BOM as sent, and no prefilled column (family, what, where, trigger,
then) changed against the blank sheet. One of the nine `other` consequences was left unchosen, with an empty note;
it was not repaired and went into the resolution.

`score.py kappa` (15:30): class agreement on 18 of 25 rows, Cohen's kappa 0.675, nine disagreements (seven in
class only, two in consequence only, one of them the unchosen `other`). Before the resolution MB asked for MP's
agreement with the agent mapping. It was not computed: together with `raw/disagreements.csv` and MB's own
agreement (note of 2026-10-26), it could show on which side the agent mapping falls in the disputed rows. It may
be computed after the resolution as a check; it is not a protocol quantity.

Resolution: MB and MP discussed the nine rows, and MB dictated the agreed class and consequence for each.
`raw/resolved.csv` (16:50) is `raw/rating_A.csv` with exactly these nine rows replaced. The agreed value is MB's in
five rows, MP's in four and a third value in none; no tie rule was needed. File SHA-256
ca970a1ba9bc5e01199333156de21f59478d3bef4409b28e630a228fc4827847; class-column hash
934bf4646ec824dafe0e918ef62026db5035aead49a47ca771fdfd84717ef096. Check: 25 rows, all classes and consequences
valid. `score.py c12` (16:50) found three C12 rows. Their `note` fields are empty, so neither C12 sheet shows a
rater's reasoning. The reveal answers are pending. Rows and classes are not listed here.

**Note 2026-10-30, after the resolution: agreement with the agent mapping.** At MB's request, the three human
mappings were compared with the two agent mappings in the scratch copy (both instances identical, as before). MB v2
reproduces the note of 2026-10-26: class agreement on 18 of 25 rows, Cohen's kappa 0.673, class and consequence
both matching in 12 of 25. MP: 16 of 25, kappa 0.585, both matching in 9 of 25. `raw/resolved.csv`: 18 of 25,
kappa 0.677, both matching in 11 of 25. Each figure is the same against either agent instance. MB was told these
numbers, with no row ids and no classes. He knew them before the C12 pass. This is a check, not a protocol
quantity; the MB-MP kappa stays the reported agreement.

**Note 2026-10-30: C12 pass and final scoring.** Before the pass, `score.py score`, `counterfactual.py` and
`uptake.py` ran once with the three C12 rows counted as misses, and the manuscript was drafted on those numbers.
MB then gave his answers (one yes, two no) and reported that MP's answers were the same. Both sheets carry
these answers (`raw/c12_A.csv`, `raw/c12_B.csv`, each SHA-256
c6b863b81f42fb800abac76bdb1f0f3722d5422f17b3b83b79da2bcecc7a7f0e). The row answered yes is a catch. The three scripts ran
again on the final inputs. Against the run before the pass: counterfactual coverage in the assisted arm rose from 3
to 4 of 8 targets; participants catching a larger share with the specification rose from 1 to 2 of 5, with none
catching a smaller share; the raters gave the same plan outcome in 10 of 11 plans (was 9), so E7 is met. A C12 row
does not change which analysis runs, so residual harm is unchanged. E1 counts classes and is unchanged (assisted 0
of 1). Uptake does not use C12 and is unchanged.

**Note of 2026-11-30, after a review of the code before its release. Code and results are unchanged.** The header of
`executor.R` (rule R1) calls the balance rule of class C1 "the plasmode's incremental rule". The two rules differ.
The executor takes the largest increase of a single covariate's SMD over the clean state and fires above 0.10. The
pooling plasmode takes the increase of the maximum SMD over all covariates, which can hide a change in one covariate
behind a larger existing difference in another. Each study is reported under its own rule.
