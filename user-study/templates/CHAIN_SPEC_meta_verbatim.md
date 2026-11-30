# Extract from a data-integration protocol: the entry for this kind of task, and the definitions it relies on

Verbatim from the protocol's decision catalogue (entry "Meta-analyse") and its definitions. It was written without seeing these particular trials. Sentences omitted are marked [...].

## Meta-analyse

| | |
|---|---|
| **Analytical task** | Combine effect estimates across studies (aggregate-level) |
| **Required subspaces** | Design: operationalisation → Design: sampling → Data: distributional |
| **Assessment order** | 1. Operationalisation (gate) → 2. Sampling → 3. Distributional |
| **Gate logic** | If outcome definitions differ, effects are not comparable. Sampling differences drive heterogeneity. |
| **Dissimilarity functions** | Scale-alignment proportion; per-criterion eligibility concordance (graded, not binary); covariate SMDs |

## Definitions used above

**Subspaces.** Design similarity captures the research process: how constructs are operationalised, how participants are sampled, and what eligibility criteria apply. Data similarity refers to the observations: whether covariates overlap, whether dependence structures are preserved, and whether missingness patterns are comparable. Model similarity concerns how the chosen mathematical representation (an estimated prediction rule, a causal mechanism, or a theoretically postulated structure) corresponds to the phenomenon it describes, and whether that correspondence holds across contexts.

**Condition and dissimilarity function.** Each selected subspace carries a condition and a dissimilarity function. The condition is a plain-language requirement that must hold for the similarity claim to be sound, such as operational equivalence (outcomes and exposures are defined and measured the same way across sources) or predictive exchangeability (a model's predictions remain reliable in all sources). The dissimilarity function makes the condition assessable by reducing it to a quantity that can be computed and reported. [...] Design conditions are frequently assessed from documentation, by comparing codebooks, protocols, or variable dictionaries, and are computed and reported just as a distributional distance would be. Data and model conditions, by contrast, are typically assessed from the observations.

**Gates.** Some subspaces act as gates: prerequisites that must pass before downstream assessments are meaningful. A gate that is not met renders downstream comparisons ill-defined (comparing quantities that do not correspond) rather than merely imprecise (estimating the right quantity with limited certainty).

**Operationalisation.** We call two study designs operationally equivalent if they measure the same constructs on the same measurement scales and with the same measurement-error structure. This implies that both studies quantify the same latent or observed variables in a structurally comparable way.

**Sampling.** We call two studies sampling-equivalent if (i) the unit of randomisation or sampling is the same (e.g., both sample individuals, or both sample clusters), and (ii) inclusion and exclusion criteria target the same population. Sampling equivalence does not require identical covariate distributions (those are assessed under data similarity), but it does require that the same kind of entity is sampled under criteria that define the same target population.

**Distributional.** We call two datasets distributionally comparable if their observed variables have been placed in correspondence (i.e., signature equivalence holds) and are measured on scales that permit quantitative comparison. This is a minimal condition. It asserts that computing a distance between the empirical distributions is meaningful.
