# Case I results — IMPACT, pooling studies for a small target

**2026-09-02.** `known_answer.R`, seed 20260902, 15 targets × 20 A/B splits,
target slice A = min(120, 40% of n), B = the rest (known answer). One bug fix
before the first complete run (`membership_c` name mangling; no results were
seen before it). Numbers in `results.json`, per-split pairs in
`pairs_all_splits.csv`. Protocol and pre-stated predictions: `../PROTOCOL.md`,
Case I.

## Pre-registered predictions

| | threshold | observed | verdict |
|---|---|---|---|
| P1 case-mix distance does not track harm | ρ < 0.30 | **0.296** | met, barely |
| P2 predictive check on A tracks harm on B | ρ ≥ 0.50 | **0.289** | **miss** |
| P3 cross-design pairs harm more than within-design | diff ≥ 0.005 Brier | 0.0061 vs 0.0030, diff 0.0031 | **miss** (right direction, half the size) |
| P4a chain (C) ≤ naive (N) on Brier | ≥ 11 of 15 targets | **4 of 15** | **miss** |
| P4b chain within 0.005 of usual IPD-MA (U) | ≥ 11 of 15 | 13 of 15 | met |
| P4c target-only worst in the four smallest targets | 4 of 4 | 4 of 4 | met |

Predictive-check stability across splits at n_A ≈ 120: 0.71 (share of splits
agreeing with the majority pass/fail decision per pair). The check is not
reliable at the sample size the paper is about.

## Brier score on B (mean over 20 splits)

| target | n | type | T target-only | N naive pool | U usual IPD-MA | C chain (pred. check) | C-doc chain (design type) | CITL of N | CITL of U |
|---|---|---|---|---|---|---|---|---|---|
| SKB | 126 | RCT | 0.215 | **0.175** | 0.179 | 0.190 | 0.178 | −0.043 | −0.023 |
| HIT I | 350 | RCT | 0.183 | **0.162** | 0.165 | 0.166 | 0.165 | +0.030 | +0.004 |
| NABIS | 385 | RCT | 0.174 | **0.155** | 0.156 | 0.157 | 0.157 | −0.023 | −0.005 |
| SLIN | 409 | RCT | 0.157 | **0.144** | 0.145 | 0.145 | 0.146 | +0.012 | −0.006 |
| CSTAT | 517 | RCT | 0.156 | **0.141** | 0.142 | 0.143 | 0.142 | −0.006 | +0.001 |
| TCDB | 603 | OBS | 0.172 | 0.171 | 0.159 | 0.159 | **0.159** | **+0.107** | +0.008 |
| APOE | 756 | OBS | 0.099 | 0.091 | 0.090 | 0.090 | **0.088** | −0.051 | −0.003 |
| UK4 | 791 | OBS | 0.172 | 0.176 | 0.161 | 0.159 | **0.158** | **+0.116** | +0.003 |
| HIT II | 819 | RCT | 0.167 | **0.148** | 0.150 | 0.151 | 0.149 | −0.016 | +0.008 |
| EBIC | 822 | OBS | 0.154 | **0.140** | 0.141 | 0.141 | 0.140 | +0.015 | +0.010 |
| PHARMOS | 856 | RCT | 0.148 | 0.135 | 0.132 | 0.140 | **0.132** | −0.042 | +0.013 |
| SAP | 919 | RCT | 0.164 | **0.153** | 0.153 | 0.156 | 0.153 | −0.012 | −0.004 |
| TIUS | 1041 | RCT | 0.153 | **0.139** | 0.140 | 0.141 | 0.139 | −0.017 | 0.000 |
| TINT | 1118 | RCT | 0.157 | 0.148 | 0.148 | 0.150 | **0.147** | +0.036 | −0.005 |
| PEG | 1510 | RCT | 0.162 | 0.149 | **0.146** | 0.146 | 0.146 | −0.063 | −0.010 |
| mean | | | 0.162 | 0.149 | 0.147 | 0.149 | **0.147** | | |

## What the numbers say

1. **Borrowing helps every target.** Target-only on a 120-patient slice is
   worst everywhere (P4c). The small-n motivation holds on real data.
2. **The naive pool's failure is calibration-in-the-large, and it is confined
   to the observational-era targets.** For TCDB (1984–87) and UK4 (1986–88)
   the common-intercept pool predicts mortality 10.7 and 11.6 percentage
   points too low; for APOE and PEG, 5–6 points off in the other direction.
   On Brier, N is the best variant for 9 of 11 RCT targets: within the RCTs
   the studies are compatible enough that pooling everything wins.
3. **The usual IPD-MA practice (study intercepts, target intercept from A)
   already removes that failure.** U is within 0.001–0.003 of the best
   variant everywhere. The chain's contribution is not to beat U.
4. **The predictive check on a 120-patient slice is too unstable to select
   donors** (stability 0.71) and excluding donors on it costs accuracy: C is
   worse than U for 10 of 15 targets. This is the miss on P2 and P4a, and it
   should be stated in the manuscript as a limit of statistical checks at
   the target sizes the paper addresses.
5. **The documentation-only verdict is the best or tied-best variant for
   every observational target and never worse than U by more than 0.002.**
   C-doc uses no target outcomes at all. On small targets, a design-level
   judgement read from the study descriptions matched full-data best
   practice and beat the statistical check.

## Exploratory (not pre-registered)

- Pairwise harm is confounded with donor size (ρ = −0.27 with donor n):
  small donors give noisy models. Restricting to donors with n ≥ 600 (140
  pairs): ρ(case-mix, harm) = 0.16, ρ(predictive check, harm) = 0.49,
  cross-design 0.0054 vs within 0.0017. With adequately sized donors the
  predictive check tracks harm and case-mix distance does not, which is the
  ordering the chain asserts; the pre-registered pooled analysis blurred it
  with donor noise.
- The design-type effect is asymmetric. Observational targets are harmed by
  RCT donors (mean harm 0.0073) and not by observational donors (0.0005);
  RCT targets are barely affected either way (0.0033 vs 0.0048). The 1980s
  observational cohorts are the different context, not the trials.

## Reading for §5

Usual check: case-mix comparability (membership c) plus pool-and-adjust.
Chain: gates assumed (outcome timing mixed, 3-month substitution not
identifiable in the release; harmonisation credited to IMPACT), distributional
adjusted, predictive assessed last. Known answer: the observational targets.
The story the data support: (i) borrowing is right and target-only is worst;
(ii) case-mix distance says nothing about harm (P1, and 0.16 among adequate
donors); (iii) what harms an observational target is a context difference the
balance table cannot see and the documentation states in one line (enrolment
1984–88, observational); (iv) a statistical check on the target's own 120
patients cannot replace that documentation, and using it to exclude donors
costs accuracy. The chain earns its place by *ordering*: documentation before
statistics, design before data. It does not earn it by beating the IPD-MA
intercept model, and the case must not claim that.

## Limits

- IMPACT is a harmonised release; the operationalisation and signature gates
  were passed by the data providers, not assessed here, so the case tests the
  downstream links only.
- Eight predictors, main-effects logistic models; no interactions, no
  recalibration of slopes. Differences between variants are small in Brier
  terms (third decimal) except calibration-in-the-large for the observational
  targets.
- 20 splits per target; SKB (n = 126) has B = 76 patients, so its row is noisy.
