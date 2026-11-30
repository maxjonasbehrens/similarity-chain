# Audit trail for the plain-language extracts (2026-09-08)

The assisted arm receives `CHAIN_SPEC_pool.md` / `CHAIN_SPEC_meta.md`, plain-language renderings of the
catalogue entries 1.1 and 1.2. The verbatim entries with the manuscript's definitions are kept as
`CHAIN_SPEC_*_verbatim.md`; both go into the supplement. The rendering was checked by three independent
reviewers (Claude Opus 5 subagents, fresh context, no access to each other's reports) before it was frozen:

1. **Fidelity against the verbatim entry** (row-by-row mapping). Findings acted on: energy distance restored
   ("a whole-distribution distance"); signature's unit of record and time aggregation restored; measurement-error
   structure restored in the operationalisation rows; the case-mix versus contextual decomposition restored in
   pooling step 4 and the calibration check, which the entry does not name, removed; cluster-versus-individual
   sampling restored in the meta row 2; "characteristics that change the size of the effect" replaced by
   "baseline characteristics" (the entry says covariate SMDs). Order and gate status confirmed to match.
2. **Leak against the sealed key.** Findings acted on: "how often each level occurs in each study" removed from
   pooling step 2 (it named the key's revealing check for P4 and would have flagged the real APOE trace and
   invited over-caution on P1; the catalogue's signature check is documentary); "when it is measured" removed from
   step 1 (sharper than the entry; the documented P2 difference is found by comparing definitions anyway);
   the meta row 1 count made graded ("a proportion, not a yes or no"), as the entry's scale-alignment proportion
   is, so that P5's differing instruments are not pushed toward exclusion by the wording. Meta list otherwise
   cleared.
3. **Usability by a cold reader** (consultant persona, wrote the items it would enter). Findings acted on:
   must-hold / matter-of-degree folded into the step name and explained in the header line, "matter of degree"
   replaced by "weakens the result"; "count the variables" replaced by "list which match and which do not";
   "sample size relative to the number of predictors" replaced by "events per variable"; "or an average of them
   is what you want" replaced by "or you only want an average of them"; four columns reduced to three.
   Estimated use: 7-8 minutes, first row read, rest skimmed.

Not acted on: the cold reader's wish for a threshold per step (the entry gives none, and a threshold would be
the authors' judgement); "standardised differences with confidence intervals" kept without the interval
(the entry asks for intervals; the cold reader said practitioners skip them; the executor computes them).
