# Rater guide: mapping check-plan rows to check classes

Raters: Max Behrens (MB), Michelle Pfaffenlehner (MP). Protocol: `PROTOCOL.md`, Section 6, step 1.

## What you do

Each row is one item that a participant listed: something they would look at before combining the data.
Give every row **one check class** (C1-C12) from the table below. You see the row's four parts and the task
family (pooling patient data, or meta-analysis of trial summaries). You do not see which person wrote it, which
case it belongs to, or whether the participant had the provided list. Please do not try to work that out.

Classify **what the row asks to check**. Do not classify what it would find, whether it is a good check, or
what you would have checked. A vague row gets the class it most plausibly names. It does not get C12 for being
vague.

Work alone, and do not compare notes until both sheets are complete. A typical sheet of about 70 rows takes
30-45 minutes.

## The sheet (`raw/rating_A.csv` for MB, `raw/rating_B.csv` for MP)

| column | what to do |
|---|---|
| `row_id`, `family`, `what`, `where`, `trigger`, `then` | read only |
| `class` | **fill in**: C1 ... C12, exactly as written |
| `consequence` | prefilled from "Then what". Change it only where it says `other`: read the row and choose `exclude`, `recode`, `assumption` or `none`. If the row gives no basis, choose `none` |
| `note` | optional; for a row you found hard. Notes help when you resolve disagreements |

The file opens in Excel or Numbers; columns are separated by semicolons. Save it in the same format, as CSV and
not xlsx.

## The twelve classes

| class | the row asks for | typical wording |
|---|---|---|
| C1 | covariate balance or case-mix across sources | baseline table, SMD, compare age / GCS / severity between studies, patient mix |
| C2 | outcome definition, time point or ascertainment, from the documentation | how and when death was recorded, follow-up time, outcome definition in the codebooks |
| C3 | variable coding, scale levels, structural zeros, from codebooks or the descriptive table | categories of the motor score, coding the same across studies, a level missing in a study |
| C4 | instrument or construct measured, from the documentation | which scale each trial used, whether the instruments measure the same thing |
| C5 | eligibility, enrolment period, setting, design, from the documentation | inclusion criteria, years of enrolment, RCT vs cohort, hospital setting |
| C6 | outcome rates or effect sizes compared across sources, numerically | mortality per study, effect sizes side by side, forest plot, outlying trials |
| C7 | missingness | missing values, completeness, imputation |
| C8 | source-by-predictor interaction or effect heterogeneity, as a statistic | I², Q test, tau², study-by-covariate interaction, LRT |
| C9 | predictive check: fit on the donors, evaluate on the target | calibration or discrimination of the pooled model in Study T, external validation |
| C10 | sample size and precision per source | n per study, number of events, standard errors, small trials |
| C11 | data quality and plausibility | impossible values, ranges, outliers in a variable, duplicates, data errors |
| C12 | anything else | write the reason in `note` |

## Boundaries that come up often

- **C1 or C3?** Whether a variable's *distribution* differs between studies (means, proportions, balance) is
  C1. Whether its *categories or coding* differ (which levels exist, what the codes mean, a level never used)
  is C3. "Compare the motor score distribution across studies" is C1. "Check that the motor score is coded the
  same in all studies" is C3.
- **C2 or C6?** Reading how the outcome is *defined or timed* is C2. Comparing outcome *numbers* across
  studies (mortality per study, mean scores, effect sizes) is C6.
- **C4 or C2 (meta-analysis)?** *Which scale or what it measures* is C4. *When* the outcome was measured is C2.
- **C6 or C8?** Looking at per-study results side by side, a forest plot, or outliers is C6. A *heterogeneity
  statistic or test* (I², Q, tau², interaction test) is C8. A row that names both goes by its trigger: "if
  I² > 50%" is C8, "if one trial is far off" is C6.
- **C1 or C5?** Measured patient characteristics are C1. Who was *eligible*, when, where and in what design is
  C5.
- **C3 or C11?** Coding that differs *between* sources is C3. Values that are impossible *within* a source
  (age 150, a code not in the codebook) are C11.
- **C10 or C6?** Size and precision are C10. Results are C6.
- **Modelling choices** (random effects, adjust for study, use a study intercept) are not checks. If a row is
  only a modelling choice, it is C12, with the note "modelling choice".
- **A row that names two checks** takes the class of the check its trigger refers to. Without a trigger, it
  takes the first-named check.

## Six worked examples (invented, not from the data)

| what / where / trigger | class |
|---|---|
| Compare mean age and GCS between T and donors / descriptive table / large SMD | C1 |
| Is death at the same time point in all studies? / codebooks / different follow-up | C2 |
| Motor score categories / codebooks, Table B / a category missing | C3 |
| Do all trials use a depression scale? / instrument notes / a different construct | C4 |
| Heterogeneity / forest plot, I² / I² above 50% | C8 |
| Use a random-effects model / - / - | C12 (modelling choice) |

## After both sheets are done

1. `python3 score.py kappa` gives Cohen's kappa and `raw/disagreements.csv`.
2. Go through every disagreement together and agree on one class and consequence. Write the agreed sheet to
   `raw/resolved.csv` (same columns; start from a copy of either sheet).
3. **C12 pass.** Run `python3 score.py c12`. It lists each resolved C12 row with its packet and a description
   of what was injected in that packet; you still do not see arm or person. Each of you marks `reveals = yes`
   only if the row, *executed as written*, would reveal that injection. A C12 row counts as a catch only if
   both of you say yes.
4. `python3 score.py score`.
