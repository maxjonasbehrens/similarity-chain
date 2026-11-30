# Extract from a data-integration protocol: the entry for this kind of task, and the definitions it relies on

Verbatim from the protocol's decision catalogue (entry "Pool cohorts") and its definitions. It was written without seeing these particular sources. Sentences omitted are marked [...].

## Pool cohorts

| | |
|---|---|
| **Analytical task** | Merge individual-level data from two or more cohorts for joint analysis |
| **Required subspaces** | Design: operationalisation → Data: signature → Data: distributional → Model: predictive |
| **Assessment order** | 1. Operationalisation (gate) → 2. Signature (gate) → 3. Distributional → 4. Predictive |
| **Gate logic** | If constructs or scales do not match, pooling produces artefacts. If variables cannot be placed in correspondence, merging is impossible. The model condition is not a gate: where the predictor-outcome relationship differs across sources, a pooled fit still estimates something, namely an average of them, and that average answers the intended question if it was the estimand. It is required nonetheless, because the distributional check does not settle it. Coefficients that differ across sources are equally consistent with a difference in case-mix, which shared linear terms absorb over different regions of one non-linear relationship, and with comparable individuals standing in different relationships to the outcome; only the second bears on whether a single pooled relationship is meaningful |
| **Dissimilarity functions** | Scale-alignment proportion; schema-match proportion; energy distance (equivalently MMD with the distance kernel) and SMDs, with confidence intervals and the n-to-p ratio reported; source-specific coefficients against a pooled fit, and the case-mix versus contextual decomposition that separates the two sources of that difference |

## Definitions used above

**Subspaces.** Design similarity captures the research process: how constructs are operationalised, how participants are sampled, and what eligibility criteria apply. Data similarity refers to the observations: whether covariates overlap, whether dependence structures are preserved, and whether missingness patterns are comparable. Model similarity concerns how the chosen mathematical representation (an estimated prediction rule, a causal mechanism, or a theoretically postulated structure) corresponds to the phenomenon it describes, and whether that correspondence holds across contexts.

**Condition and dissimilarity function.** Each selected subspace carries a condition and a dissimilarity function. The condition is a plain-language requirement that must hold for the similarity claim to be sound, such as operational equivalence (outcomes and exposures are defined and measured the same way across sources) or predictive exchangeability (a model's predictions remain reliable in all sources). The dissimilarity function makes the condition assessable by reducing it to a quantity that can be computed and reported. [...] Design conditions are frequently assessed from documentation, by comparing codebooks, protocols, or variable dictionaries, and are computed and reported just as a distributional distance would be. Data and model conditions, by contrast, are typically assessed from the observations.

**Gates.** Some subspaces act as gates: prerequisites that must pass before downstream assessments are meaningful. A gate that is not met renders downstream comparisons ill-defined (comparing quantities that do not correspond) rather than merely imprecise (estimating the right quantity with limited certainty).

**Operationalisation.** We call two study designs operationally equivalent if they measure the same constructs on the same measurement scales and with the same measurement-error structure. This implies that both studies quantify the same latent or observed variables in a structurally comparable way.

**Signature.** We call two datasets signature-equivalent if their variables can be placed in one-to-one correspondence with matching data types, encodings, units of analysis, and time aggregation. [...] It does not imply equality of values or distributions, only that the variables refer to the same quantities.

**Distributional.** We call two datasets distributionally comparable if their observed variables have been placed in correspondence (i.e., signature equivalence holds) and are measured on scales that permit quantitative comparison. This is a minimal condition. It asserts that computing a distance between the empirical distributions is meaningful.

**Predictive.** We call two contexts predictively exchangeable if the conditional distribution P(Y | X) is the same in both, where Y is the outcome and X the predictor set relevant to the decision. [...] Covariate shift is compatible with predictive exchangeability as long as the conditional relationship is preserved.
