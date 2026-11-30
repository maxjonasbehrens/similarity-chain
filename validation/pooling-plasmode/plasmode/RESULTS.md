# Case P results — plasmode pooling on the IMPACT base

**2026-09-02.** `pool_plasmode.R`, seed 20260902, targets SKB, HIT I, NABIS,
SLIN, TCDB; 10 splits per target; 39 cells (38 injected + 1 clean control);
1,950 evaluations. Per-cell rows in `cells.csv`, aggregates and prediction
scoring in `summary.json`. Protocol, clarifications and the post-sanity
amendment: `../PROTOCOL.md`, Case P. Thresholds were not changed after the
sanity run.

## Scorecard against the pre-stated predictions

| | threshold | observed | verdict |
|---|---|---|---|
| P1 invisible operationalisation: harm material, SMD silent | material ≥ 0.75, SMD ≤ 0.25 | material 0.42, SMD 0.00 | **miss** (age error is nearly harmless; timing at 100% share is material in 98%) |
| P2 structural differences caught before outcomes, and harmful | design 1.00, material ≥ 0.75 | design 0.90, material 0.39 | **miss** (top-codes are caught and harmless; caps above the target's own age range are, correctly, not flagged) |
| P3 the chain's limit: design function blind to error and drift | design 0, pred ≥ 0.5 for at most one | design 0.00, pred 0.25 / 0.46 | met |
| P4 specificity on benign differences | SMD ≥ 0.9, design ≤ 0.1, material ≤ 0.1 | SMD 0.75, design 0.00, material 0.135 | **miss** (the incremental SMD does not see the reversed coding; extreme age restriction leaves a donor pool too small to fit stably) |
| P5 agreement is not adequacy | LRT ≥ 0.5 at 50% share, ≤ 0.10 at 100%, harm₁₀₀ ≥ harm₅₀ | 0.61, **0.109**, 0.123 vs 0.050 | **miss by 0.009**: the 100%-share rate equals the clean-state rate (0.10) |

The clean control cell gives the baselines the thresholds should have been set
against: absolute SMD fires in 100% of clean splits (real IMPACT case-mix),
the between-donor interaction test in 10% (not the nominal 5%), and the
predictive check on a 120-patient slice in 24%.

## Catch/miss table (means over 5 targets × 10 splits; harm on the held-out slice B)

| injection | mag | share | Δslope | Δcitl | material | SMD abs | SMD inc | donor LRT | design fn | pred check |
|---|---|---|---|---|---|---|---|---|---|---|
| clean control | | | 0.000 | 0.000 | 0.00 | 1.00 | 0.00 | 0.10 | 0.00 | 0.24 |
| outcome timing, undocumented | 0.3 | 0.5 | +0.104 | 0.000 | 0.60 | 1.00 | 0.00 | 0.52 | 0.00 | 0.24 |
| | 0.3 | 1.0 | +0.245 | 0.000 | 0.98 | 1.00 | 0.00 | 0.20 | 0.00 | 0.38 |
| outcome timing, documented | 0.3 | 0.5 | +0.106 | 0.000 | 0.56 | 1.00 | 0.00 | 0.38 | **1.00** | — |
| | 0.3 | 1.0 | +0.241 | 0.000 | 1.00 | 1.00 | 0.00 | 0.12 | **1.00** | — |
| age top-code | 50 | 1.0 | −0.037 | −0.001 | 0.00 | 1.00 | 0.00 | 0.14 | 1.00 | — |
| | 70 | 1.0 | −0.002 | 0.000 | 0.00 | 1.00 | 0.00 | 0.12 | 0.60 | 0.16 |
| motor score collapsed | | 0.5 | −0.049 | 0.000 | 0.02 | 1.00 | 0.06 | 0.74 | 1.00 | — |
| | | 1.0 | −0.239 | +0.001 | 0.96 | 1.00 | 0.74 | 0.12 | 1.00 | — |
| CT class collapsed | | 1.0 | −0.106 | +0.001 | 0.54 | 1.00 | 0.54 | 0.08 | 1.00 | — |
| age measurement error | 15 y | 1.0 | +0.028 | +0.001 | 0.06 | 1.00 | 0.00 | 0.14 | 0.00 | 0.26 |
| model drift (age effect) | ×2.0 | 0.5 | −0.084 | −0.001 | 0.40 | 1.00 | 0.00 | 1.00 | 0.00 | 0.28 |
| | ×2.0 | 1.0 | −0.203 | −0.002 | 0.94 | 1.00 | 0.00 | 0.12 | 0.00 | 0.42 |
| | ×2.5 | 1.0 | −0.317 | −0.003 | 1.00 | 1.00 | 0.00 | **0.02** | 0.00 | 0.60 |
| benign: donors restricted to age > 40 | | 1.0 | −0.012 | 0.000 | 0.02 | 1.00 | 1.00 | 0.16 | 0.00 | 0.20 |
| benign: donors restricted to age > 60 | | 1.0 | −0.056 | +0.001 | 0.40 | 1.00 | 1.00 | 0.22 | 0.00 | 0.22 |
| benign: motor order reversed, documented | | 1.0 | −0.243 naive / 0.00 with mapping | | 0.78 / **0.00** | 1.00 | 0.00 | 0.10 | 0.00 | 0.30 |

Full grid with all magnitudes and shares in `summary.json`. "Material" is
|Δcitl| > 0.02 or |Δslope| > 0.10. Calibration-in-the-large never moves
because every pooled model takes its intercept from the target slice; the
harm from these injections is entirely in the slope, i.e. in how strongly the
predictors are applied.

## What the numbers say

1. **Agreement is not adequacy, again.** A difference shared by every donor
   (100% share, the field-wide convention) does 2.5 times the harm of the same
   difference in half the donors (0.123 vs 0.050) and the between-donor
   heterogeneity test fires at its clean-state rate: 11% against a 10%
   baseline, and 2% for the most harmful drift. At 50% share it fires in 61%
   of materially harmful cells. This is the meta-analysis plasmode's result
   (I² silent at +45% bias) reproduced for pooling cohorts.
2. **The balance table sees case-mix and nothing else.** Absolute SMD fires
   in every split including the clean control. The incremental SMD fires only
   where covariate coding changes (collapsed motor score 0.74, collapsed CT
   0.54) or eligibility changes (benign restriction 1.00). For outcome timing,
   measurement error and model drift it fires in 0% of cells at every
   magnitude and share.
3. **Documentation is the difference between 100% and 0%.** The identical
   outcome-timing injection is caught in every cell before any outcome is
   read when the codebook says "3-month", and in none when it does not; the
   downstream fallbacks then catch it in 20–52% (donor LRT, and only at 50%
   share) or 24–38% (predictive check, against a 24% false-positive baseline).
4. **Structure is catchable before outcomes, and not always consequential.**
   Collapsed motor score and CT class are caught in 100% and carry material
   harm at full share (0.96, 0.54). Top-coded age is caught in 100% below the
   target's range and carries no harm at all (Δslope ≤ 0.04): a design
   difference the estimand is nearly invariant to, the pooling counterpart of
   the smooth-monotone instrument row. Caps at or above the target's own
   maximum are, correctly, not flagged (60% rate at cap 70 is the two targets
   whose oldest patient is 68 or 66). §4's second claim holds here: the size
   and visibility of a difference do not predict its consequence.
5. **The chain's limit is model drift.** A doubled age effect in every donor
   costs 0.20 in calibration slope and is invisible to balance, to the design
   function, to between-donor heterogeneity (12%, baseline 10%) and, at the
   target sizes the paper is about, largely to the predictive check (42%,
   baseline 24%). Study B found the same on synthetic data. The manuscript
   must state it as the chain's limit rather than as something the chain
   handles.
6. **Specificity.** Benign eligibility restriction: balance fires, design
   function silent, harm immaterial until the restriction guts the donor pool
   (age > 60 leaves ~10% of donors; the "harm" there is a noisier fit, Δslope
   −0.056 on average with wide spread). Documented invertible recoding: naive
   pooling by column name costs 0.24 in slope; the chain applies the mapping
   and pools with zero harm. Neither benign case triggers the design function.

## Reading for §5

The two plasmode cases now tell one story on two tasks. Usual checks answer
"do the sources look alike" (balance) or "do the sources agree with each
other" (I², donor heterogeneity), and both go silent exactly when a difference
is shared by all sources, which is when it does the most harm. The chain's
design function answers a different question, "is this the same measurement",
from documentation and data structure before any outcome is modelled; it
catches every documented or structural difference, including some that turn
out harmless, and it cannot see undocumented differences in error or in the
outcome model. The honest summary is not "the chain catches what the usual
check misses" but "the chain catches what is written down, the usual checks
catch what is disagreed about, and what is neither written down nor disagreed
about is caught by nothing a small target can compute".

## Limits

- The generating model has common slopes, so clean-state contextual
  similarity is exact; real IMPACT heterogeneity in slopes (Steyerberg 2019,
  age I² 67%) is removed by construction and re-introduced only as the drift
  injection.
- Harm is measured on a logistic main-effects model; nonlinear or interaction
  models would react differently to top-coding and measurement error.
- Five targets, ten splits; cell means carry SDs of roughly 0.05–0.10 in
  Δslope, so single-cell differences below that are noise.
- Material-harm thresholds (0.02 CITL, 0.10 slope) were set before the run
  and are coarse; a Brier-based threshold would have classed fewer cells as
  material.
