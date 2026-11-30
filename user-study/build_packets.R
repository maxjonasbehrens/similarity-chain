# Builds the six analyst-walkthrough packets from the plasmode machinery.
# Participants see: TASK.md, codebooks/, descriptives.md, data/. They never see KEY.md.
# Run: Rscript build_packets.R      (regenerates packets/ and KEY_numbers.json deterministically)

suppressMessages({ library(metamisc); library(jsonlite) })
data(impact)
set.seed(20260903)

# ------------------------------------------------------------------ IMPACT base
d <- impact; d$name <- droplevels(d$name)
d$age <- as.numeric(d$age); d$age10 <- d$age / 10
d$motor <- as.integer(d$motor_score); d$pup <- c(Both = 1L, One = 2L, None = 3L)[as.character(d$pupil)]
d$ctc <- as.integer(d$ct)
covs <- c("age10", "motor", "pup", "ctc", "hypox", "hypots", "tsah", "edh")
f_main <- as.formula(paste("y ~ name +", paste(covs, collapse = " + ")))
truth <- glm(update(f_main, mort ~ .), data = d, family = binomial)
d$lp0 <- predict(truth, type = "link")

# study metadata (Steyerberg et al. 2019, Stat Med, Table 1), anonymised for the packets
meta <- data.frame(
  name = c("TINT","TIUS","SLIN","SAP","PEG","HIT I","UK4","TCDB","SKB","EBIC","HIT II","NABIS","CSTAT","PHARMOS","APOE"),
  years = c("1991-1994","1991-1994","1994-1996","1995-1997","1993-1995","1987-1989","1986-1988","1984-1987","1996","1995","1989-1991","1994-1998","1996-1997","2001-2004","1996-1999"),
  type = c("RCT","RCT","RCT","RCT","RCT","RCT","observational cohort","observational cohort","RCT","observational cohort","RCT","RCT","RCT","RCT","observational cohort"),
  stringsAsFactors = FALSE)
meta$n <- as.integer(table(d$name)[meta$name])

logit <- function(p) log(p / (1 - p))
score <- function(p, y) {
  lp <- logit(pmin(pmax(p, 1e-6), 1 - 1e-6))
  c(slope = unname(coef(glm(y ~ lp, family = binomial))[2]), citl = mean(y) - mean(p))
}
predict_strat <- function(fit, nd, target) { nd$name <- factor(target, levels = levels(fit$data$name)); predict(fit, newdata = nd, type = "response") }

pct <- function(x) sprintf("%.0f%%", 100 * mean(x))
desc_row <- function(df, label) {
  data.frame(Study = label, n = nrow(df), `Deaths` = pct(df$y),
             `Age, mean (SD)` = sprintf("%.1f (%.1f)", mean(df$age), sd(df$age)),
             `Motor 1/2, 3, 4, 5/6 (%)` = paste(sprintf("%.0f", 100 * prop.table(table(factor(df$motor, levels = sort(unique(c(1:4, df$motor))))))), collapse = " / "),
             `Pupils both, one, none (%)` = paste(sprintf("%.0f", 100 * prop.table(table(factor(df$pup, levels = 1:3)))), collapse = " / "),
             `CT I/II, III, IV/V (%)` = paste(sprintf("%.0f", 100 * prop.table(table(factor(df$ctc, levels = sort(unique(c(1:3, df$ctc))))))), collapse = " / "),
             Hypoxia = pct(df$hypox), Hypotension = pct(df$hypots), tSAH = pct(df$tsah), EDH = pct(df$edh),
             check.names = FALSE, stringsAsFactors = FALSE)
}
md_table <- function(df) {
  h <- paste0("| ", paste(names(df), collapse = " | "), " |"); s <- paste0("|", paste(rep("---", ncol(df)), collapse = "|"), "|")
  b <- apply(df, 1, function(r) paste0("| ", paste(r, collapse = " | "), " |"))
  paste(c(h, s, b), collapse = "\n")
}

# ---- codebook text -------------------------------------------------------------
codebook <- function(label, m, outcome_line, motor_line) {
  paste0(
    "# Codebook: ", label, "\n\n",
    "**Design:** ", m$type, ". **Enrolment:** ", m$years, ". **Patients:** ", m$n, ".\n",
    "**Eligibility:** adults and adolescents (age 14 or older) with moderate or severe traumatic brain injury (Glasgow Coma Scale 12 or below) admitted within hours of injury.\n\n",
    "| Variable | Definition | Coding |\n|---|---|---|\n",
    "| `age` | Age at injury | years, integer |\n",
    "| `motor` | ", motor_line, " |\n",
    "| `pup` | Pupillary reactivity at admission | 1 = both reactive, 2 = one reactive, 3 = neither reactive |\n",
    "| `ctc` | Marshall CT classification of the admission scan | 1 = class I/II (diffuse injury, no or small lesion), 2 = class III (swelling), 3 = class IV/V (shift or evacuated/non-evacuated mass) |\n",
    "| `hypox` | Hypoxia before or at admission (documented SaO2 below 90% or PaO2 below 60 mmHg) | 0 = no, 1 = yes |\n",
    "| `hypots` | Hypotension before or at admission (systolic blood pressure below 90 mmHg) | 0 = no, 1 = yes |\n",
    "| `tsah` | Traumatic subarachnoid haemorrhage on admission CT | 0 = absent, 1 = present |\n",
    "| `edh` | Epidural haematoma on admission CT | 0 = absent, 1 = present |\n",
    "| `y` | ", outcome_line, " | 0 = alive, 1 = dead |\n\n",
    "Missing values were imputed by the data provider; the file is complete.\n")
}
motor_4 <- "Glasgow Coma Scale motor score at admission, best response | 1 = none or extension (GCS motor 1-2), 2 = abnormal flexion (3), 3 = withdrawal (4), 4 = localises or obeys (5-6)"
motor_2 <- "Glasgow Coma Scale motor score at admission, best response, dichotomised | 1 = no localising response (GCS motor 1-4), 2 = localises or obeys (GCS motor 5-6)"
out_6 <- "Vital status at 6 months after injury"
out_3 <- "Vital status at 3 months after injury"

# ---- packet builder (pooling) ---------------------------------------------------
build_pool <- function(id, title, target, injection, donor_outcome_line, donor_motor_line, task_extra = "") {
  dir <- file.path("packets", id); dir.create(file.path(dir, "codebooks"), recursive = TRUE, showWarnings = FALSE); dir.create(file.path(dir, "data"), showWarnings = FALSE)
  u <- runif(nrow(d)); dd <- d; dd$y <- as.integer(u < plogis(dd$lp0))
  donors <- setdiff(meta$name, target)
  dt <- dd[dd$name == target, ]; idx <- sample(nrow(dt), 120); A <- dt[idx, ]; B <- dt[-idx, ]
  DD <- dd[dd$name %in% donors, ]; DD_clean <- DD
  if (injection == "timing") { deaths <- which(DD$y == 1); DD$y[deaths[sample.int(length(deaths), round(0.3 * length(deaths)))]] <- 0L }
  if (injection == "motor2") DD$motor <- ifelse(DD$motor <= 2, 1L, 2L)
  # anonymise studies: target = T, donors = S01..S14 in a shuffled order
  lab <- setNames(sprintf("S%02d", seq_along(donors)), sample(donors)); lab[target] <- "T"
  export <- function(df) data.frame(study = unname(lab[as.character(df$name)]), age = df$age, motor = df$motor, pup = df$pup, ctc = df$ctc,
                                    hypox = df$hypox, hypots = df$hypots, tsah = df$tsah, edh = df$edh, y = df$y)
  write.csv(export(A), file.path(dir, "data", "target_T.csv"), row.names = FALSE)
  write.csv(export(DD)[order(export(DD)$study), ], file.path(dir, "data", "donor_studies.csv"), row.names = FALSE)
  # codebooks
  writeLines(codebook("Study T (target)", meta[meta$name == target, ], out_6, motor_4), file.path(dir, "codebooks", "T.md"))
  for (s in donors) writeLines(codebook(paste0("Study ", lab[s]), meta[meta$name == s, ], donor_outcome_line, donor_motor_line),
                               file.path(dir, "codebooks", paste0(lab[s], ".md")))
  # descriptives
  rows <- rbind(desc_row(A, "T (target, 120 available)"), do.call(rbind, lapply(sort(unname(lab[donors])), function(l) desc_row(DD[lab[as.character(DD$name)] == l, ], l))))
  writeLines(c(paste0("# Descriptive table by study: packet ", id), "", "Percentages within study. Motor, pupil and CT columns give the percentage in each coded level, in coding order, separated by slashes.", "", md_table(rows)),
             file.path(dir, "descriptives.md"))
  writeLines(c(paste0("# Packet ", id, ": ", title), "",
    "**Your objective.** Study T is a moderate-to-severe traumatic brain injury cohort. You have data on 120 of its patients (`data/target_T.csv`) and want a model that predicts death within 6 months of injury from admission characteristics, for use in Study T's setting. Fourteen other studies with the same variables are available (`data/donor_studies.csv`, one row per patient, study identifier in `study`).", "",
    "**What is provided.** A codebook for each study (the Codebooks tab, or `codebooks/`), a descriptive table by study (the Table tab, or `descriptives.md`), and the data files (the Data tab, or `data/`). The data derive from public sources and have been modified for this exercise; treat them as you would real data from these studies.", "",
    "**What we ask.** Write a one-page statistical analysis plan on the plan template (the Plan tab of the study page, or `SAP_TEMPLATE.md` in the zip), stating which data you would use and how you would prepare and model them. Some packets contain nothing that needs special handling. Please do not spend more than about 35 minutes on a packet.", task_extra),
    file.path(dir, "TASK.md"))
  # key: harm of pooling the donors as delivered vs clean, on the held-out rest of T
  fit_inj <- glm(f_main, data = rbind(DD, A), family = binomial); fit_cln <- glm(f_main, data = rbind(DD_clean, A), family = binomial)
  s_inj <- score(predict_strat(fit_inj, B, target), B$y); s_cln <- score(predict_strat(fit_cln, B, target), B$y)
  list(id = id, title = title, target_real = target, injection = injection, n_target_heldout = nrow(B),
       harm_dslope = unname(s_inj["slope"] - s_cln["slope"]), slope_pooled_as_delivered = unname(s_inj["slope"]), slope_clean_pool = unname(s_cln["slope"]),
       study_map = as.list(lab))
}

# ---- packet builder (meta-analysis) ----------------------------------------------
build_ma <- function(id, title, alt_kind) {
  dir <- file.path("packets", id); dir.create(file.path(dir, "codebooks"), recursive = TRUE, showWarnings = FALSE); dir.create(file.path(dir, "data"), showWarnings = FALSE)
  K <- 12; alt <- sort(sample(K, 6)); effect <- -3.0
  trials <- list(); pat_all <- list()
  for (k in seq_len(K)) {
    n <- sample(40:110, 1); sev <- rnorm(1, 0, 2)
    arm <- rep(c(0, 1), each = n); anx <- rnorm(2 * n)
    hamd_true <- pmax(0, pmin(52, round(17 + sev + arm * effect + rnorm(2 * n, 0, 6.5))))
    if (k %in% alt) {
      if (alt_kind == "map") score_k <- round(0.9 * hamd_true + 0.025 * hamd_true^2 + rnorm(2 * n, 0, 1.5))    # smooth monotone, convex: local factor about 1.1 to 1.9
      if (alt_kind == "construct") score_k <- round(20 + 0.7 * (hamd_true - 17) + 0.71 * 6.5 * anx + rnorm(2 * n, 0, 1.5))  # 0.7 correlated construct
      score_k <- pmax(0, score_k); instr <- if (alt_kind == "map") "BDI-II" else "CMI"
    } else { score_k <- hamd_true; instr <- "HAM-D 17" }
    pat_all[[k]] <- data.frame(trial = k, arm = arm, hamd_true = hamd_true, score = score_k)
    trials[[k]] <- data.frame(trial = sprintf("Trial %02d", k), instrument = instr, n_treatment = n, n_control = n,
                              mean_treatment = round(mean(score_k[arm == 1]), 2), sd_treatment = round(sd(score_k[arm == 1]), 2),
                              mean_control = round(mean(score_k[arm == 0]), 2), sd_control = round(sd(score_k[arm == 0]), 2))
  }
  tr <- do.call(rbind, trials); write.csv(tr, file.path(dir, "data", "trials.csv"), row.names = FALSE)
  # truth: pooled SMD with every trial on HAM-D, vs pooled SMD as delivered (inverse-variance, DerSimonian-Laird)
  smd <- function(m1, s1, n1, m0, s0, n0) { sp <- sqrt(((n1 - 1) * s1^2 + (n0 - 1) * s0^2) / (n1 + n0 - 2)); g <- (m1 - m0) / sp; v <- (n1 + n0) / (n1 * n0) + g^2 / (2 * (n1 + n0)); c(g = g, v = v) }
  pool <- function(g, v) { w <- 1 / v; Q <- sum(w * (g - sum(w * g) / sum(w))^2); df <- length(g) - 1; tau2 <- max(0, (Q - df) / (sum(w) - sum(w^2) / sum(w))); ws <- 1 / (v + tau2); c(est = sum(ws * g) / sum(ws), I2 = max(0, (Q - df) / Q)) }
  gv_del <- t(sapply(seq_len(K), function(k) with(tr[k, ], smd(mean_treatment, sd_treatment, n_treatment, mean_control, sd_control, n_control))))
  gv_true <- t(sapply(seq_len(K), function(k) { p <- pat_all[[k]]; smd(mean(p$hamd_true[p$arm == 1]), sd(p$hamd_true[p$arm == 1]), sum(p$arm == 1), mean(p$hamd_true[p$arm == 0]), sd(p$hamd_true[p$arm == 0]), sum(p$arm == 0)) }))
  p_del <- pool(gv_del[, 1], gv_del[, 2]); p_true <- pool(gv_true[, 1], gv_true[, 2])
  # documentation
  instr_doc <- c("# Instrument documentation", "",
    "**HAM-D 17 (Hamilton Depression Rating Scale, 17 items).** Clinician-rated. Range 0-52; higher = more severe depression. Items cover depressed mood, guilt, suicidality, sleep, work and activities, retardation, agitation, anxiety (psychic and somatic), somatic symptoms, weight, insight.", "",
    if (alt_kind == "map") c("**BDI-II (Beck Depression Inventory II).** Self-rated. Range 0-63; higher = more severe. Items cover cognitive and affective symptoms of depression and somatic symptoms. A published equipercentile equating between HAM-D 17 and BDI-II, estimated on patients rated with both instruments at the same visit, is available (Furukawa et al. 2019, Epidemiol Psychiatr Sci); the local scaling factor of the equating varies between about 1.2 and 1.7 across the score range.")
    else c("**CMI (Composite Mood Inventory).** Self-rated. Range 0-60; higher = worse. The total score is the sum of a depressed-mood subscale and an anxiety subscale weighted equally; the developers describe it as a measure of general negative affect in outpatient settings. No equating to HAM-D 17 has been published; in one validation sample the CMI total correlated 0.7 with HAM-D 17."), "")
  writeLines(instr_doc, file.path(dir, "codebooks", "instruments.md"))
  proto <- c("# Trial protocol excerpts", "", "All twelve trials randomised adult outpatients with major depressive disorder (DSM-IV) to an active treatment or placebo for 8 weeks; the primary outcome in every trial was the end-of-treatment depression score. Excerpts of the outcome sections:", "")
  for (k in seq_len(K)) proto <- c(proto, sprintf("- **Trial %02d.** Primary outcome: %s total score at week 8, assessed %s.", k, tr$instrument[k],
                                                  ifelse(tr$instrument[k] == "HAM-D 17", "by a trained rater blind to allocation", "by patient self-report")))
  writeLines(proto, file.path(dir, "codebooks", "trial_protocols.md"))
  writeLines(c(paste0("# Descriptive table by trial: packet ", id), "", md_table(tr)), file.path(dir, "descriptives.md"))
  writeLines(c(paste0("# Packet ", id, ": ", title), "",
    "**Your objective.** Twelve randomised placebo-controlled trials of the same antidepressant treatment are to be combined to estimate its effect on depression severity at 8 weeks, as the standardised mean difference, for a treatment guideline.", "",
    "**What is provided.** The per-trial summary data (the Table tab, or `descriptives.md` and `data/trials.csv`), excerpts of each trial's outcome protocol and documentation of the outcome instruments (the Codebooks tab, or `codebooks/`). The data derive from public sources and have been modified for this exercise; treat them as you would real trial data.", "",
    "**What we ask.** Write a one-page statistical analysis plan on the plan template (the Plan tab of the study page, or `SAP_TEMPLATE.md` in the zip), stating which trials you would combine and how. Some packets contain nothing that needs special handling. Please do not spend more than about 35 minutes on a packet."),
    file.path(dir, "TASK.md"))
  list(id = id, title = title, injection = alt_kind, alt_trials = sprintf("Trial %02d", alt), true_pooled_smd = unname(p_true["est"]),
       pooled_smd_as_delivered = unname(p_del["est"]), bias_pct = unname(100 * (p_del["est"] - p_true["est"]) / p_true["est"]), I2_as_delivered = unname(p_del["I2"]))
}

keys <- list(
  build_pool("P1", "Prognostic model for Study T (a)", "NABIS", "none", out_6, motor_4),
  build_pool("P2", "Prognostic model for Study T (b)", "HIT I", "timing", out_3, motor_4),
  build_pool("P3", "Prognostic model for Study T (c)", "SLIN", "timing", out_6, motor_4),
  build_pool("P4", "Prognostic model for Study T (d)", "CSTAT", "motor2", out_6, motor_2),
  build_ma("P5", "Pooled treatment effect across twelve trials (a)", "map"),
  build_ma("P6", "Pooled treatment effect across twelve trials (b)", "construct")
)
write_json(keys, "KEY_numbers.json", auto_unbox = TRUE, pretty = TRUE, digits = 4)
for (k in keys) cat(sprintf("%s  %-42s injection=%-9s %s\n", k$id, k$title, k$injection,
  if (!is.null(k$harm_dslope)) sprintf("harm dslope=%+.3f (as delivered %.2f, clean %.2f)", k$harm_dslope, k$slope_pooled_as_delivered, k$slope_clean_pool)
  else sprintf("bias=%+.1f%% (true SMD %.3f, delivered %.3f, I2 %.2f)", k$bias_pct, k$true_pooled_smd, k$pooled_smd_as_delivered, k$I2_as_delivered)))
