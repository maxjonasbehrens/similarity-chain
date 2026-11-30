# How the protocol says to go about this kind of task: combining patient data from several studies

Go through the four steps in order. If step 1 or 2 fails, the later steps compare things that do not correspond, and their numbers cannot be interpreted. If step 3 or 4 fails, the pooled result is weaker but still interpretable. The list was written for this type of task, not for these studies.

| step | what should be true | how you find out |
|---|---|---|
| **1. Definitions** (must hold) | Each variable, and the outcome above all, is defined and measured the same way in every study as in the target study: the same thing, on the same scale, with the same kind of measurement error. | Look in each study's documentation and compare it with the target study's, variable by variable. List which variables match and which do not. |
| **2. Coding** (must hold) | Each variable can be matched one to one across studies: the same codes and levels, the same unit of record (per patient, per visit), the same time aggregation. | Compare the coded levels and their meanings in the documentation. List which variables match and which do not. |
| **3. Patient mix** (weakens the result) | The studies overlap enough in patient characteristics that one model is fitted to comparable people. | Compare each study's characteristics with the target study's: standardised differences, a whole-distribution distance, events per variable. |
| **4. Same relationship** (weakens the result) | The relation between predictors and outcome is the same in every study, or you only want an average of them. | Compare each study's coefficients with the pooled ones. Where they differ, split the difference into the part explained by patient mix and the part that is not; only the second means a single pooled relation is not meaningful. |
