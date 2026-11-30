# Case R results — Rotterdam → GBSG, known answer on held-out GBSG folds

**2026-09-02.** `known_answer.R`, seed 20260902, 5-fold × 20 repeats on GBSG
(n = 686, 299 events), Rotterdam n = 2,982. Numbers in `results.json`.
Protocol and pre-stated prediction: `../PROTOCOL.md`, Case R.

## Held-out GBSG performance (mean over 100 splits, SD across splits)

| variant | calibration slope | c-index | 5-y calibration-in-the-large (obs − pred) |
|---|---|---|---|
| T: target only | 0.935 (0.257) | 0.681 (0.028) | +0.009 (0.056) |
| N: naive pooled (all Rotterdam, construction A) | 0.969 (0.301) | 0.671 (0.029) | **−0.055** (0.047) |
| N+B: construction B only | 0.966 (0.302) | 0.671 (0.029) | −0.057 (0.047) |
| N+R: node-positive restriction only | 1.128 (0.304) | 0.679 (0.028) | −0.011 (0.048) |
| C: chain verdict (B + recodes + restriction) | 1.141 (0.319) | 0.674 (0.028) | **−0.005** (0.048) |

Paired against N across the same splits: C changes |1 − slope| by +0.064
(5th–95th percentile −0.158 to +0.310), i.e. inside the split-to-split noise;
N+B changes it by +0.000 (−0.007 to +0.005).

## Full-data log hazard ratios, target vs pooled

| covariate | T (GBSG only) | N (naive) | C (chain) |
|---|---|---|---|
| hormon | **−0.344** | −0.139 | **−0.334** |
| meno | 0.204 | 0.069 | 0.168 |
| log1p(pgr) | −0.199 | −0.043 | −0.051 |
| size > 50 | 0.201 | 0.619 | 0.532 |
| nodes | 0.056 | 0.067 | 0.053 |

## Reading against the pre-stated prediction

- **Prediction on calibration slope: not supported.** N (0.97) sits closer to 1
  than C (1.14). Both are inside the split noise (SD ≈ 0.30 on folds of ~137
  patients, ~60 events); the metric cannot separate them here. Reported as a
  miss, not reinterpreted.
- **Calibration-in-the-large: supported, and this is where the harm was.**
  Naive pooling predicts 5-year survival 5.5 percentage points too high for
  GBSG patients, because half of its training data are node-negative patients
  who cannot occur in the target. The restriction (the chain's *Integration
  with Modifications* verdict on the distributional check) removes it:
  −0.055 → −0.011 alone, −0.005 with the full chain verdict, against +0.009
  for the target-only model.
- **The treatment coefficient is recovered.** The hormonal-therapy log hazard
  ratio is −0.34 in GBSG alone, −0.14 under naive pooling (HR 0.87 vs 0.71),
  and −0.33 under the chain verdict. Menopausal status likewise. Progesterone
  receptor is not recovered by any pooled variant: Rotterdam dominates the fit
  and its pgr effect differs from GBSG's, a difference the chain's predictive
  link would report but no remediation removes.
- **Construction A vs B (operationalisation remediation): null**, as
  pre-stated. It moves 43 subjects and no metric.
- **c-index**: all variants within 0.01, within SD 0.03. Discrimination does
  not separate the verdicts; calibration does.

## What the case shows for §5

The usual check (SMDs, five of six above 0.10) says "differences of degree,
adjust". Adjusting inside a naive pool leaves a 5.5-point calibration error
and halves the treatment effect. The chain's distributional verdict, restrict
to the overlapping region, removes both, and the size of the correction is
visible on held-out target outcomes. The operationalisation gate's remediation
is real but inconsequential here, which the case reports as such.

## Limits

- Slope is too noisy on 137-patient folds to adjudicate; a larger target would
  be needed for that metric.
- Cox models are a vehicle for comparing data variants, not substantive
  prognosis; no competing-risks treatment.
- Rotterdam dominates every pooled fit (2,982 vs ~550 training patients), so
  the pooled coefficients are essentially Rotterdam's; the case is about
  which Rotterdam patients belong in the pool, not about weighting.
