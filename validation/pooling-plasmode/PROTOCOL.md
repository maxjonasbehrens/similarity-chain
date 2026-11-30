# Pooling-site validation cases — protocol

**Date:** 2026-09-02. **Status:** written before any result below was computed.
Supersedes the case selection in `../2026-08-05-retrospective-validation/` for
Section 5 of the manuscript: the first author decided on 2026-09-02 that §5 carries two
public *pooling* cases (the reader's own task), and that the ICD and
meta-analysis plasmode cases move to §6 as range examples.

Both cases follow the §5 presentation order fixed in the manuscript: the task,
the usual check and its verdict, the chain applied with a Table-1-style chain
table (links, statuses, recommendation), and the known answer deciding between
the two verdicts.

---

## Case R — Rotterdam → GBSG (public, `survival` package)

**Builds on** `../2026-08-05-retrospective-validation/rgbsg/` (incompatibility
analysis, blind-retested twice). Task row per the blind re-test: **1.1 Pool
cohorts**, gates operationalisation → signature, then distributional, then
predictive. The earlier "sampling gate" framing was wrong and is not used.

**Task.** Fit a prognostic Cox model for the GBSG population (node-positive
trial patients, n = 686, 299 events) by pooling the Rotterdam registry
(n = 2,982) with it. GBSG is the small target site; Rotterdam is the external
source that dominates any pooled fit.

**Usual check.** Standardised mean differences on the shared covariates (fires:
5 of 6 above 0.10) and a merge of shared columns after the minimal recoding
needed to run. Verdict: differences of degree, adjust and pool.

**Chain.**
- Operationalisation (gate): GBSG ships a recurrence-free-survival composite;
  Rotterdam ships recurrence and death separately, and two constructions
  circulate (A: `pmin(rtime, dtime)`; B: `rtime` if recurrence else `dtime`).
  They differ for 43 subjects by 1.77 years on average. B matches GBSG's
  definition (event at the actual death time). Status: not met; remediable.
- Signature (gate): size categorical vs mm (one-way mapping only), grade level
  1 absent in Rotterdam, chemo absent in GBSG. Schema-match 6/9. Status: not
  met; remediable (coarsen mm to Rotterdam's categories, recode grade 1 → 2,
  drop chemo).
- Distributional: node-negative 48.2% in Rotterdam, 0% in GBSG; SMDs above.
  Status: not met; **Integration with Modifications** (restrict Rotterdam to
  node-positive, the overlapping region).
- Predictive: assessed last, after remediation.

**Known answer.** Held-out GBSG outcomes. Repeated 5-fold cross-fitting on
GBSG (20 repeats): for each split, fit on {training folds + a Rotterdam
variant}, evaluate on the held-out fold. Metrics: calibration slope (1 is
perfect), Harrell's c, and 5-year calibration-in-the-large (observed
Kaplan–Meier minus mean predicted survival).

**Variants.**
- T: target only (GBSG training folds).
- N: naive pooling — all Rotterdam, construction A, minimal recoding.
- N+B: naive pooling with construction B only (operationalisation remediation
  alone).
- N+R: naive pooling restricted to node-positive only (modification alone).
- C: chain verdict — construction B, signature recodes, node-positive
  restriction.

**Pre-stated prediction.** C is closer to a calibration slope of 1 than N on
the GBSG folds, and the restriction (N+R) accounts for most of the gap; the
construction change (N+B) moves 43 subjects and is expected to matter little
for calibration. T has the widest variability. If N and C are indistinguishable
(slope difference inside the repeat-to-repeat spread), the remediations do not
matter for this target and the case is reported as a null for the modification
step.

**Not claimed.** These Cox models are a vehicle for comparing data variants,
not substantive breast-cancer prognosis. No competing-risks treatment.

---

## Case E — pooling hospitals (eICU-CRD): dropped 2026-09-02

The open-access eICU demo removes hospital identifiers, so it cannot support
pooling by site, and the full database needs PhysioNet credentialing the first
author does not want to wait for. Replaced by Case I below.

## Case I — pooling studies for a small target (IMPACT, `metamisc` package)

**Written 2026-09-02 before any pairwise or pooled model was fitted.** Only
descriptives (n, mortality, missingness) had been looked at.

**Data.** `metamisc::impact`: 11,022 TBI patients from 15 studies (11 RCTs,
4 observational), 6-month mortality, eight admission predictors, no missing
values (IMPACT's harmonised, imputed release). Public, CRAN, no DUA.

**Documented design facts** (Steyerberg et al. 2019, *Stat Med* 38:4290,
open access, Tables 1–3 and 5; Steyerberg et al. 2008, *PLoS Med* 5:e165):
- Enrolment 1984–2004. Observational: TCDB 1984–87 (n 603), UK4 1986–88
  (791), EBIC 1995 (822), APOE 1996–99 (756). RCTs from HIT I 1987–89 to
  PHARMOS 2001–04.
- Inclusion moderate and severe TBI (GCS ≤ 12); predictors harmonised by the
  IMPACT investigators to common scales.
- Outcome is 6-month GOS, **with 3-month GOS substituted where 6-month was
  unavailable (19% of patients)**; the shipped data do not flag which.
- Six-month mortality 15% (APOE) to 45% (UK4); study-specific models show
  intercept I² = 84%, age I² = 67%, pupils 65%, hypotension 49%; the age
  effect is 0.43 per decade in observational studies vs 0.22 in RCTs.

**Task.** Fit a 6-month mortality model for a small target study by pooling
the other studies (task row 1.1 Pool cohorts). Every study serves as target in
turn. To put the chain in the regime the paper is about, the target's
*available* data are a random slice A of min(120, 40% of n) patients; the
rest, B, is the known answer and is never used for fitting or checking.
20 random A/B splits per target.

**Usual check.** Case-mix comparability (membership c-statistic / maximum
SMD between target and donor) and the IPD-MA standard: pool every other study
with covariate adjustment and a study-specific intercept, the target's
intercept estimated on A. Verdict: pool all, adjust, recalibrate the intercept.

**Chain, per donor.**
- Operationalisation (gate): outcome timing is mixed (3-month substitution)
  and not identifiable per study in the shipped data. Status *assumed* for
  every pair; the verdict floor is therefore Assumption-based Integration.
- Signature (gate): met by construction of the harmonised release; recorded
  as such, with the harmonisation credited to IMPACT, not to the analyst.
- Distributional (not a gate): case-mix distance. Status per pair; response is
  adjustment (Integration with Modifications), never exclusion.
- Predictive (required, not a gate): the donor's fitted model is scored on the
  target slice A. Pass if the calibration slope on A lies in [0.7, 1.3] and
  |calibration-in-the-large| ≤ 0.05; fail otherwise. A failing donor is
  excluded (scope restriction). A documentation-only variant (C-doc) excludes
  donors of the other design type (observational vs RCT) instead, using no
  target outcomes.

**Variants evaluated on B.** T: fit on A only. N: naive pool of all donors + A
with a common intercept. U: usual IPD-MA pool, study intercepts, target
intercept from A. C: as U but donors restricted to those passing the
predictive check on A. C-doc: as U with same-design-type donors only.
Metrics: Brier score, c-statistic, calibration slope, calibration-in-the-large.

**Pairwise harm.** For each ordered pair (donor → target) and split: the
donor-only model with intercept recalibrated on A, scored on B; harm is its
Brier score minus U's Brier score on the same B.

**Pre-stated predictions and thresholds.**
- P1 (§4 claim 2, size does not predict consequence): Spearman ρ between
  case-mix distance (membership c) and pairwise harm, over the 210 pairs
  averaged across splits, is below 0.30.
- P2: the predictive check on A tracks harm on B: ρ between |1 − slope on A|
  and harm ≥ 0.50. Reliability of the check at n_A ≈ 120 is reported
  alongside (share of pass/fail decisions stable across splits).
- P3: pairs crossing the observational/RCT boundary carry higher mean harm
  than pairs within a type, by at least 0.005 in Brier score.
- P4: C has Brier ≤ N on B in at least 11 of 15 targets, and is within 0.005
  of U (or better) in at least 11 of 15. T is worst of all variants in the
  four smallest targets (SKB, HIT I, NABIS, SLIN).
A miss on any of these is reported as a miss.

**Not claimed.** Logistic models with the eight IMPACT predictors are a
vehicle for comparing pooling verdicts, not a new TBI prognostic model.

---

## Case P — plasmode pooling on the IMPACT base (written 2026-09-02, before any injected cell was run)

**Decision behind it.** The real-data cases (R, I) put the effects in the third
decimal, confounded with donor size, and mostly absorbed by IPD-MA practice.
The first author chose to centre §5 on plasmode: real covariate structure, injected
differences of known kind and size, so the usual check and the chain can each be
scored against a truth that is known. Cases R and I move to §6 as range
examples.

**Base.** `metamisc::impact`, 15 studies, real covariates. Outcomes are
simulated from the stratified model fitted to the real data (study-specific
intercepts, common slopes): real baseline-risk heterogeneity is kept, and in the
clean state the predictor–outcome relationship is the same in every study by
construction. One outcome draw per repeat.

**Target.** SKB, HIT I, NABIS, SLIN (the four smallest RCTs) and TCDB
(observational, 1984–87). The analyst holds slice A of min(120, 40% of n); B is
the known answer. 10 splits per target.

**Injections** (applied to a share of donors, 50% or 100%; benign arm 100%):

| id | kind | subspace | magnitudes | documented? |
|---|---|---|---|---|
| `timing` | share of donor deaths reversed to alive (3-month proxy) | operationalisation | 0.10, 0.20, 0.30 | no |
| `timing_doc` | same, codebook says "mortality at 3 months" | operationalisation | 0.10, 0.20, 0.30 | yes |
| `topcode` | donor age capped | operationalisation | 70, 60, 50 | no (spike is in the data) |
| `motor2` | motor score collapsed to two levels, re-using codes 1, 2 | signature | one | no |
| `ct2` | CT class III merged into IV/V | signature | one | no |
| `agerr` | classical error added to age, truncated to the target's range | operationalisation (invisible) | SD 5, 10, 15 y | no |
| `drift` | donor outcomes generated with the age coefficient multiplied | model | ×1.5, ×2.0, ×2.5 | no |
| `casemix` (benign) | donor restricted to age above a cut | distributional | 40, 50, 60 | n/a |
| `recode` (benign) | motor score order reversed, mapping documented | signature, invertible | one | yes |

**The usual check** (fires if either): maximum |SMD| between A and the pooled
donors above 0.10 on any recorded covariate; likelihood-ratio test of
study × (age, motor, pupils, CT) interactions among the donors, p < 0.05.
Reported separately. The usual response to a fired check is adjustment, which
the pooled model already does.

**The chain's design/signature function** (fires if any, before outcomes):
outcome definition differs in the codebook; a categorical level with pooled
prevalence above 5% is absent from a donor of more than 300 patients after
documented mappings are applied (structural zero); a continuous variable has
more than 2% of a donor's values at its maximum while that maximum lies below
the target's (top-code spike). **Predictive check** (only where the design
function is silent): pooled donor model recalibrated on A, fires if slope on A
outside [0.7, 1.3] or |CITL| > 0.05.

**Harm.** The IPD-MA pooled model (study intercepts, target intercept from A)
fitted on injected donors + A, scored on B, minus the same model fitted on clean
donors + A on the same split and outcome draw. Material harm: |ΔCITL| > 0.02 or
|Δslope| > 0.10. For `recode`, harm is reported both without the mapping (naive
pooling by column name) and with it (the chain's action).

**Pre-stated predictions and thresholds.**
- P1 (usual check misses invisible operationalisation): at the top magnitude
  of `timing` and `agerr`, harm is material in ≥ 75% of cells and the SMD
  component fires in ≤ 25% of them.
- P2 (structure is catchable before outcomes): for `topcode`, `motor2`, `ct2`
  and `timing_doc`, the design function fires in every cell (by construction;
  the informative part is the harm) and harm is material in ≥ 75% of
  top-magnitude cells.
- P3 (the chain's limit): the design function fires in 0% of `agerr` and
  `drift` cells; the predictive check fires in ≥ 50% of top-magnitude cells
  for at most one of the two. Stated as a limitation whichever way it falls.
- P4 (specificity): in benign cells the SMD component fires in ≥ 90%, the
  design function fires in ≤ 10%, and harm is material in ≤ 10% (with the
  mapping applied for `recode`).
- P5 (agreement is not adequacy): the interaction test fires in ≥ 50% of
  50%-share cells with material harm and in ≤ 10% of 100%-share cells, while
  harm at 100% share is at least as large as at 50%.
Misses are reported as misses.

**Clarifications logged before the first run (2026-09-02).** (i) Top-code caps
set to 70/60/50 rather than 80/70/60: TBI cohorts are young (median age about
30) and a cap at 80 touches too few patients to constitute an injection.
(ii) The predictive check's CITL clause is vacuous once the intercept is
recalibrated on A, so the check is slope-only, [0.7, 1.3]. (iii) Share is
applied at study level: 7 of the 14 donor studies at 50%, all 14 at 100%,
the subset drawn at random per cell. (iv) Outcomes are drawn with one uniform
per patient per repeat, so a drifted donor outcome is paired with its clean
counterpart.

**Amendment after the sanity run (1 target, 2 repeats), before the main run.**
(a) The absolute SMD check fires in the clean state for every split
(max |SMD| 0.20–0.34 between a 120-patient slice and the pooled donors: real
IMPACT case-mix), so it cannot discriminate injected from natural difference.
The operative SMD statistic is the *increment* over the clean state on the same
split, fires if > 0.10; the absolute rate is reported beside it. P1 and P4 use
the incremental version. (b) A no-injection control cell is added so that the
baseline firing rate of every check and the harm floor are measured rather
than assumed. (c) The top-code spike rule gets the same donor-size guard
(> 300 patients) as the structural-zero rule; without it, donors reduced to
20–40 patients by the benign age restriction produced spurious "spikes".
Thresholds unchanged.

**Note of 2026-11-30, after a review of the code before its release. Code and results are unchanged.**
(a) The top-code rule of the design check compares a cap with the oldest
patient of the whole target study (`pool_plasmode.R`, `age_max`), including
the part held out for evaluation, not with the oldest patient of the analysis
slice. At the cap of 70 the rule therefore stays silent for SKB (oldest
patient 70) and NABIS (68). (b) The incremental SMD statistic is the increase
of the maximum SMD over all covariates. The executor of the user study uses a
different rule, the maximum of the per-covariate increases; see the note of
the same date in the protocol of the user study.
