# Plasmode results — task 1.2, meta-analysis

**2026-08-26.** Protocol in `PROTOCOL.md`, endpoints fixed before running.
Base data: rotterdam, n = 2,982, real covariates. Injection: the published
HAMD → BDI-II equipercentile map (Furukawa et al. 2019), estimated from patients
rated on both scales. Seed 20260826. Code: `plasmode_meta.py`.

Ground truth throughout is the pooled SMD with the same patients, the same effect
and the same noise draw, every trial measured on one scale.

---

## Result 1 — a real scale difference does not bias a pooled SMD. At all.

Pre-registered P1 predicted bias above 10%. Observed at `p_bdi = 0.5`:

| | |
|---|---|
| true pooled SMD | −0.9947 |
| mixed-measurement SMD | −0.9951 |
| **bias** | **−0.0005 (−0.0% of truth)** |

**P1 fails.** And it fails everywhere we pushed it:

| swept | range | bias |
|---|---|---|
| between-trial severity spread (P4) | 0.0 – 2.0 | −0.3% to +0.3% |
| treatment effect | SMD −0.33 to −3.45 | +0.1% to +2.5% |
| within-trial noise | σ 2 – 14 | −0.4% to +0.4% |
| scale confounded with severity | spread 0.5 – 2.0 | −0.1% to +0.7% |
| floor/ceiling truncation removed | — | no change |

**P4 also fails**: bias does not increase with severity spread. It is flat at zero.

**The mechanism, which we should state rather than bury.** An SMD is a mean
difference divided by a standard deviation. Under any smooth monotone
transformation both numerator and denominator are multiplied by approximately the
same local derivative, so the ratio survives. **Standardisation is invariant to
smooth monotone reparameterisation to first order.** The published map varies its
local factor from 1.16 to 1.70 across the range and still moves the pooled
estimate by nothing.

This is a real negative result for the operationalisation gate as we would have
applied it. "These trials used different scales" is not, by itself, grounds to
halt a pooled SMD.

## Result 2 — the violation that does bite is unequal reliability

Same design, same base data. The second instrument now differs in measurement
*error magnitude* rather than in scale — which is not a reparameterisation, since
error inflates the SD without moving the mean difference.

| added error SD | bias | I² |
|---:|---:|---:|
| 0 | +0.0% | 0.116 |
| 2 | +2.6% | 0.121 |
| 4 | +8.4% | 0.216 |
| 6 | +14.7% | 0.425 |
| 9 | **+22.4%** | 0.660 |

Adding the published scale map *on top* of unequal reliability changes the bias
by 0.2 percentage points (8.4% → 8.5%, 22.4% → 22.6%). **The scale difference
contributes essentially nothing; the reliability difference does all the work.**

This confirms, on real covariate structure with known truth, the appendix
condition we corrected in August: what matters is measurement-error structure and
magnitude, not the identity of the instrument.

## Result 3 — and here is the case the conventional check cannot see

The violation is held constant (added error SD = 9). What varies is whether it is
*mixed* within the meta-analysis or *uniform* across the field.

| share of trials affected | bias | I² | I² > 0.50 alarm |
|---:|---:|---:|---|
| 0% | +0.0% | 0.091 | silent — correctly |
| 25% | +11.6% | 0.583 | **fires** |
| 50% | +22.4% | 0.660 | **fires** |
| 75% | +33.6% | 0.587 | **fires** |
| **100%** | **+45.4%** | **0.102** | **silent** |

**Bias rises monotonically with the share affected. I² peaks in the middle and
returns to baseline at both ends.** The worst case in the table — a pooled
estimate wrong by 45% — is the one the heterogeneity check reports as clean.

The reason is the argument of the paper, and it is now demonstrated rather than
asserted: heterogeneity statistics detect *disagreement between studies*. When
every trial in a field measures the outcome the same convenient way, they agree
with each other and miss the target together. No disagreement, no alarm, and a
confidently wrong answer.

## Endpoint scorecard

| | prediction | outcome |
|---|---|---|
| P1 bias > 10% from the scale map | yes | **failed — 0.0%** |
| P2 I² does not rise with instrument mixture | yes | **confirmed for scale**; rises for *mixed* reliability, silent for uniform |
| P3 within-instrument check separates the groups when bias is present | yes | **confirmed** — subgroup gap −0.44 at error SD 9 |
| P4 bias increases with severity spread | yes | **failed — flat** |

Two of four pre-registered predictions failed and are reported as failures.

## What this licenses the manuscript to say

**Can say.** For meta-analysis, the operationalisation gate should ask whether the
instruments carry comparable measurement error, not whether they share a name. A
uniform attenuating instrument biases a pooled SMD by up to 45% while I² stays at
0.10, which no heterogeneity check can detect, because there is no disagreement
to detect. That claim rests on real covariate structure, a published injection and
known truth.

**Cannot say.** That pooling across differently-named instruments biases the
estimate. It does not, and a published equating with a local factor ranging 1.16
to 1.70 produces zero bias. Our earlier Tier 2 reading of PMC12380541 — a sign
flip between HAMD and BDI-II — cannot be attributed to the instruments, and this
simulation is the reason why.

**Should say.** That the check discriminates: it earns its place against uniform
attenuation and is unnecessary against scale reparameterisation. A framework that
tells you when it is *not* needed is more useful than one that always fires.

## Limits

- One outcome type (continuous, symmetric noise) and one pooling method
  (DerSimonian–Laird on Hedges' *g*). Binary outcomes and other estimators are
  untested.
- Classical additive measurement error only. Differential or heteroscedastic error
  would behave differently and is not covered.
- Trial sizes are equal (n = 100 per arm). Unequal sizes interact with
  inverse-variance weighting and were not swept.
- The severity index uses fixed coefficients on real covariates; between-trial
  variation is real, but the mapping from covariates to severity is ours.
