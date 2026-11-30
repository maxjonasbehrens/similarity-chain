# Plasmode protocol — task 1.2, meta-analysis across measurement instruments

**Fixed 2026-08-26, before any simulation was run.**

## Why plasmode, and why this injection

The real-data meta-analysis case has no ground truth: it shows divergence between
per-instrument estimates without establishing which is right, and the published
scale-equating literature suggests the divergence there is confounding rather
than incommensurability (`../metaanalysis/RESULTS_tier2.md`).

Plasmode fixes the ground-truth problem. The standing objection to it — that we
would choose a violation flattering to our own framework — is answered by not
choosing one:

> **The injected violation is the published HAMD → BDI-II equipercentile map**
> (Furukawa et al. 2019, *Epidemiol Psychiatr Sci* 29, doi:10.1017/S2045796019000088),
> estimated from patients rated on both scales simultaneously, years before this
> project and for unrelated reasons.

Base data is **rotterdam** (n = 2,982; R `survival` package), so covariate
structure, correlations and between-patient heterogeneity are real rather than
generated.

## Anchor points of the injected map

Total-score correspondences as published:

| HAMD | 0 | 10 | 20 | 30 |
|---|---:|---:|---:|---:|
| BDI-II | 0 | 13 | 32 | 50 |

Local slope 1.30, 1.90, 1.80 across successive segments — **materially
non-linear**, which is the property SMD assumes away. Monotone (PCHIP)
interpolation between anchors; linear extrapolation beyond 30 at the terminal
slope.

## Construction

1. Sample `k = 12` pseudo-trials from rotterdam with replacement, `n = 100` per arm.
2. Trials are drawn to differ in **baseline severity**, which is derived from the
   real covariates (age, meno, size, grade, nodes, pgr, er) rather than set by us.
   This matters: a non-linear map acts as a near-linear rescaling when every trial
   sits on the same part of the curve, and only bites when trials sit on different
   parts — which is what real meta-analyses pool.
3. Generate a HAMD-scale outcome from the real linear predictor plus noise,
   truncated to the HAMD range [0, 52].
4. Apply a known treatment effect `delta` on the HAMD scale.
5. Assign a fraction `p_bdi` of trials to be "measured on BDI-II": their outcomes
   are pushed through the published map. The rest stay on HAMD.
6. Compute per-trial SMD (Hedges' g), pool by DerSimonian-Laird.

## Ground truth

The pooled SMD obtained when **every** trial is measured on HAMD, same patients,
same effect, same noise draw. Any difference under mixed measurement is bias
attributable to the instrument mixture and nothing else.

## Endpoints, fixed before running

| | Endpoint | Prediction |
|---|---|---|
| **P1** | Bias of the pooled SMD under mixed measurement, as a fraction of the true SMD, at `p_bdi = 0.5` | **> 10%** |
| **P2** | Does I² rise with the instrument mixture? | **no** — I² should stay near its single-instrument value |
| **P3** | Does the within-instrument comparison (the chain's prescribed check) separate the two groups when bias is present? | **yes** |
| **P4** | Bias as a function of between-trial baseline-severity spread | increasing |

## Declared in advance

- **This can fail.** If P1 comes in under 10%, a documented real scale difference
  does not materially bias a pooled SMD, the operationalisation gate is not
  earning its place for this task, and we report that.
- P2 is the load-bearing test for the manuscript's argument. If I² *does* rise
  with instrument mixture, the conventional check suffices and the chain adds
  nothing here.
- Truncation at the HAMD range is a modelling choice and is reported; results are
  re-run without truncation as a sensitivity check.
- Everything is seeded and the seed is recorded.
