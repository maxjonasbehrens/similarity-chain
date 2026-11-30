# Executor for the analyst walkthrough (PROTOCOL.md section 6, steps 2 and 4-5).
# Computes, on the six packets as delivered, every cell of the executor matrix M[class, packet] and the
# residual harm of every analysis a check plan can trigger. Sessions never enter: the output depends on
# the packets only, so it can be frozen before any response is read.
#
# Run from the walkthrough dir: Rscript executor.R
# Writes executor/matrix.csv, executor/harm.csv, executor/flags.json.
#
# Packet internals (held-out target slice, clean donors, trial-level truth) are not stored anywhere; they are
# recovered by replaying build_packets.R's random draws in the same order, and the replay is asserted equal to
# the delivered files before anything is computed.
#
# RULES (frozen with the matrix; PROTOCOL.md amendment 2026-10-06)
# R1  Every data check runs twice on the same packet: as delivered, and on the clean counterfactual (the same
#     patients or trials before the injection). It RESPONDS when it fires as delivered and not clean. For the
#     two effect-size checks (C1 balance, C6 outcome rates on pooling) "fires" is the plasmode's incremental
#     rule: the statistic rises by more than 0.10 over its clean value (SMD for C1, Cohen's h for C6).
# R2  Cell on an injected packet: catch = responds and names the injected variable or sources; partial =
#     responds without naming the cause; miss = does not respond. Cell on a clean packet (P1, P5): benign.
# R3  A check that fires as delivered without responding (possible for C3 via APOE, C4 on P5, C8, C9) is a
#     false alarm if acted on. Its flagged sources are what an "exclude" consequence drops (step 4, iii).
# R4  Global checks name no source: C8 flags none (exclude cannot be executed, analysis (i) runs); C9 flags
#     every donor (exclude means do not pool: Study T's 120 patients alone).
# R5  Documentation classes are read from the packet text: C2 outcome line, C3 coding lines plus structural
#     zeros in the descriptive data (level in the target's codebook, absent in a donor of > 300 patients,
#     > 5% in the pooled delivered data; the plasmode's signature rule), C4 instrument named in the trial
#     protocols. C5 (eligibility, period) and C10 (n per source) flag nothing: the differences are documented
#     and benign on every packet, and no rule can say which sources a row would drop.
# R6  Thresholds are the manuscript's: SMD and h 0.10; interaction LRT p < 0.05; calibration slope on the
#     target slice outside [0.7, 1.3]; I^2 > 0.5; trial outlier |g - mu| / sqrt(v + tau^2) > 1.96.
# R7  C7 (missingness) and C11 (plausibility: codes outside the source's own codebook, age outside 14-100,
#     non-positive SD) are computed and expected silent: the packets are complete and in range.
# R8  Residual harm: pooling = calibration slope on the held-out target rest minus the clean pool's;
#     meta-analysis = bias of the pooled SMD against every trial on HAM-D, in percent (as in KEY.md).

suppressMessages({ library(metamisc); library(jsonlite) })
dir.create("executor", showWarnings = FALSE)

# ------------------------------------------------------------------ replay of build_packets.R (do not edit)
data(impact)
set.seed(20260903)
d <- impact; d$name <- droplevels(d$name)
d$age <- as.numeric(d$age); d$age10 <- d$age / 10
d$motor <- as.integer(d$motor_score); d$pup <- c(Both = 1L, One = 2L, None = 3L)[as.character(d$pupil)]
d$ctc <- as.integer(d$ct)
covs <- c("age10", "motor", "pup", "ctc", "hypox", "hypots", "tsah", "edh")
f_main <- as.formula(paste("y ~ name +", paste(covs, collapse = " + ")))
f_A    <- as.formula(paste("y ~", paste(covs, collapse = " + ")))
f_int  <- y ~ name * (age10 + motor + pup + ctc) + hypox + hypots + tsah + edh
truth <- glm(update(f_main, mort ~ .), data = d, family = binomial)
d$lp0 <- predict(truth, type = "link")
meta_names <- c("TINT","TIUS","SLIN","SAP","PEG","HIT I","UK4","TCDB","SKB","EBIC","HIT II","NABIS","CSTAT","PHARMOS","APOE")

smd_g <- function(m1, s1, n1, m0, s0, n0) { sp <- sqrt(((n1 - 1) * s1^2 + (n0 - 1) * s0^2) / (n1 + n0 - 2)); g <- (m1 - m0) / sp; c(g = g, v = (n1 + n0) / (n1 * n0) + g^2 / (2 * (n1 + n0))) }
dl <- function(g, v) { w <- 1 / v; Q <- sum(w * (g - sum(w * g) / sum(w))^2); df <- length(g) - 1
  tau2 <- max(0, (Q - df) / (sum(w) - sum(w^2) / sum(w))); ws <- 1 / (v + tau2)
  list(est = sum(ws * g) / sum(ws), tau2 = tau2, I2 = if (Q > 0) max(0, (Q - df) / Q) else 0) }
replay_pool <- function(target, injection) {
  u <- runif(nrow(d)); dd <- d; dd$y <- as.integer(u < plogis(dd$lp0))
  donors <- setdiff(meta_names, target)
  dt <- dd[dd$name == target, ]; idx <- sample(nrow(dt), 120); A <- dt[idx, ]; B <- dt[-idx, ]
  DD <- dd[dd$name %in% donors, ]; DDc <- DD
  if (injection == "timing") { deaths <- which(DD$y == 1); DD$y[deaths[sample.int(length(deaths), round(0.3 * length(deaths)))]] <- 0L }
  if (injection == "motor2") DD$motor <- ifelse(DD$motor <= 2, 1L, 2L)
  lab <- setNames(sprintf("S%02d", seq_along(donors)), sample(donors)); lab[target] <- "T"
  A$src <- "T"; B$src <- "T"; DD$src <- unname(lab[as.character(DD$name)]); DDc$src <- DD$src
  list(A = A, B = B, DD = DD, DDc = DDc, lab = lab, target = target, injection = injection)
}
replay_ma <- function(alt_kind) {
  K <- 12; alt <- sort(sample(K, 6)); effect <- -3.0; tr <- list(); trc <- list(); gt <- list()
  for (k in seq_len(K)) {
    n <- sample(40:110, 1); sev <- rnorm(1, 0, 2)
    arm <- rep(c(0, 1), each = n); anx <- rnorm(2 * n)
    hamd_true <- pmax(0, pmin(52, round(17 + sev + arm * effect + rnorm(2 * n, 0, 6.5))))
    if (k %in% alt) {
      if (alt_kind == "map") score_k <- round(0.9 * hamd_true + 0.025 * hamd_true^2 + rnorm(2 * n, 0, 1.5))
      if (alt_kind == "construct") score_k <- round(20 + 0.7 * (hamd_true - 17) + 0.71 * 6.5 * anx + rnorm(2 * n, 0, 1.5))
      score_k <- pmax(0, score_k); instr <- if (alt_kind == "map") "BDI-II" else "CMI"
    } else { score_k <- hamd_true; instr <- "HAM-D 17" }
    summ <- function(s) data.frame(trial = sprintf("Trial %02d", k), n_treatment = n, n_control = n,
      mean_treatment = round(mean(s[arm == 1]), 2), sd_treatment = round(sd(s[arm == 1]), 2),
      mean_control = round(mean(s[arm == 0]), 2), sd_control = round(sd(s[arm == 0]), 2))
    tr[[k]] <- cbind(summ(score_k), instrument = instr); trc[[k]] <- summ(hamd_true)
    gt[[k]] <- smd_g(mean(hamd_true[arm == 1]), sd(hamd_true[arm == 1]), n, mean(hamd_true[arm == 0]), sd(hamd_true[arm == 0]), n)  # oracle, unrounded as in build_packets.R
  }
  gt <- do.call(rbind, gt)
  list(tr = do.call(rbind, tr), trc = do.call(rbind, trc), true_est = dl(gt[, 1], gt[, 2])$est, alt = sprintf("Trial %02d", alt), kind = alt_kind)
}
PK <- list(P1 = replay_pool("NABIS", "none"), P2 = replay_pool("HIT I", "timing"),
           P3 = replay_pool("SLIN", "timing"), P4 = replay_pool("CSTAT", "motor2"),
           P5 = replay_ma("map"), P6 = replay_ma("construct"))

# ------------------------------------------------------------------ assert replay == delivered packets
vars_out <- c("age", "motor", "pup", "ctc", "hypox", "hypots", "tsah", "edh", "y")
canon <- function(df) { df <- df[do.call(order, unname(as.list(df))), ]; rownames(df) <- NULL; df }
for (p in c("P1", "P2", "P3", "P4")) {
  k <- PK[[p]]
  tA <- read.csv(file.path("packets", p, "data", "target_T.csv"), colClasses = c(study = "character"))
  dD <- read.csv(file.path("packets", p, "data", "donor_studies.csv"), colClasses = c(study = "character"))
  stopifnot(isTRUE(all.equal(canon(data.frame(study = "T", k$A[, vars_out])), canon(tA[, c("study", vars_out)]), check.attributes = FALSE)))
  rA <- data.frame(study = k$DD$src, k$DD[, vars_out])
  stopifnot(isTRUE(all.equal(canon(rA), canon(dD[, c("study", vars_out)]), check.attributes = FALSE)))
}
for (p in c("P5", "P6")) {
  del <- read.csv(file.path("packets", p, "data", "trials.csv"))
  stopifnot(isTRUE(all.equal(PK[[p]]$tr[, names(del)], del, check.attributes = FALSE)))
}
KEYN <- fromJSON("KEY_numbers.json", simplifyVector = FALSE); names(KEYN) <- sapply(KEYN, `[[`, "id")
cat("replay matches the delivered packets (P1-P6)\n")

# ------------------------------------------------------------------ helpers
logit <- function(p) log(p / (1 - p))
slope_on <- function(p, y) unname(coef(glm(y ~ logit(pmin(pmax(p, 1e-6), 1 - 1e-6)), family = binomial))[2])
fit_pool <- function(DD, A) { X <- rbind(DD, A); X$name <- droplevels(X$name); glm(f_main, data = X, family = binomial) }
pred_T <- function(fit, nd, target) { nd$name <- factor(target, levels = levels(fit$data$name)); predict(fit, newdata = nd, type = "response") }
slope_run <- function(k, drop = character(0), coarsen = FALSE) {
  DD <- k$DD[!k$DD$src %in% drop, ]; A <- k$A; B <- k$B
  if (coarsen) { A$motor <- ifelse(A$motor <= 2, 1L, 2L); B$motor <- ifelse(B$motor <= 2, 1L, 2L) }
  if (nrow(DD) == 0) return(slope_on(predict(glm(f_A, data = A, family = binomial), newdata = B, type = "response"), B$y))
  fit <- fit_pool(DD, A); slope_on(pred_T(fit, B, k$target), B$y)
}
smd1 <- function(a, b) { s <- sqrt((var(a) + var(b)) / 2); if (!is.finite(s) || s == 0) 0 else abs(mean(a) - mean(b)) / s }
h1 <- function(a, b) abs(2 * asin(sqrt(mean(a))) - 2 * asin(sqrt(mean(b))))
codebook_row <- function(p, src, var) {
  f <- file.path("packets", p, "codebooks", paste0(src, ".md")); l <- grep(paste0("^\\| `", var, "` \\|"), readLines(f), value = TRUE)
  stopifnot(length(l) == 1); l
}
codes_of <- function(row) as.integer(regmatches(row, gregexpr("\\b[0-9]+(?= =)", row, perl = TRUE))[[1]])
gv_of <- function(tr) t(sapply(seq_len(nrow(tr)), function(i) with(tr[i, ], smd_g(mean_treatment, sd_treatment, n_treatment, mean_control, sd_control, n_control))))

cells <- list(); harm <- list(); flags <- list()
add <- function(cls, p, cell, fd, fc, stat, ident, flagged, note = "") {
  cells[[length(cells) + 1]] <<- data.frame(class = cls, packet = p, cell = cell, fires_delivered = fd, fires_clean = fc,
    statistic = stat, identifies = ident, n_flagged = length(flagged), note = note, stringsAsFactors = FALSE)
  flags[[paste(cls, p, sep = "_")]] <<- sort(flagged)
}
cell_of <- function(clean_packet, responds, names_cause) if (clean_packet) "benign" else if (!responds) "miss" else if (names_cause) "catch" else "partial"

# ------------------------------------------------------------------ pooling packets P1-P4
inj_var <- c(P1 = NA, P2 = "y", P3 = "y", P4 = "motor")
for (p in c("P1", "P2", "P3", "P4")) {
  k <- PK[[p]]; A <- k$A; DD <- k$DD; DDc <- k$DDc; clean <- p == "P1"; donors <- sort(unique(DD$src))
  # C1 balance: incremental max SMD over clean, named variable, donors whose own SMD on it rose > 0.10
  cv <- c("age", "motor", "pup", "ctc", "hypox", "hypots", "tsah", "edh")
  inc <- sapply(cv, function(v) smd1(A[[v]], DD[[v]]) - smd1(A[[v]], DDc[[v]])); v1 <- names(which.max(inc)); fd <- max(inc) > 0.10
  fl <- if (fd) donors[sapply(donors, function(s) smd1(A[[v1]], DD[DD$src == s, v1]) - smd1(A[[v1]], DDc[DDc$src == s, v1]) > 0.10)] else character(0)
  add("C1", p, cell_of(clean, fd, fd && identical(v1, unname(inj_var[p]))), fd, FALSE, sprintf("max SMD increment %.3f (%s)", max(inc), v1), if (fd) v1 else "", fl)
  # C2 outcome definition: donor codebook outcome line differs from the target's
  fl <- donors[sapply(donors, function(s) codebook_row(p, s, "y") != codebook_row(p, "T", "y"))]; fd <- length(fl) > 0
  add("C2", p, cell_of(clean, fd, fd), fd, FALSE, sprintf("%d donor codebooks state a different outcome", length(fl)), if (fd) "y" else "", fl)
  # C3 coding: coding lines differ from the target's, or a structural zero in the delivered data
  pooled <- rbind(DD[, cv], A[, cv]); cod <- character(0); sz <- character(0)
  for (s in donors) {
    if (any(sapply(c("motor", "pup", "ctc"), function(v) codebook_row(p, s, v) != codebook_row(p, "T", v)))) cod <- c(cod, s)
    ds <- DD[DD$src == s, ]
    if (nrow(ds) > 300) for (v in c("motor", "pup", "ctc")) {
      lev <- codes_of(codebook_row(p, "T", v)); absent <- setdiff(lev, unique(ds[[v]]))
      if (any(sapply(absent, function(l) mean(pooled[[v]] == l) > 0.05))) sz <- c(sz, s)
    }
  }
  fl <- sort(unique(c(cod, sz))); fd <- length(fl) > 0
  responds <- p == "P4" && fd  # the only coding injection; APOE's two-level motor is real and present clean too
  add("C3", p, cell_of(clean, responds, responds), fd, length(sz[!sz %in% cod]) > 0,
      sprintf("%d donors coded differently, %d with a structural zero", length(cod), length(unique(sz))), if (fd) "motor" else "", fl,
      if (!responds && fd) paste("APOE rule:", paste(fl, collapse = ",")) else "")
  # C4 instrument / C5 eligibility / C10 n per source: nothing to flag on the pooling packets (R5)
  add("C4", p, cell_of(clean, FALSE, FALSE), FALSE, FALSE, "one instrument set, identical codebooks", "", character(0))
  add("C5", p, cell_of(clean, FALSE, FALSE), FALSE, FALSE, "documented; benign (R5)", "", character(0))
  # C6 outcome rates: incremental Cohen's h of the death rate, target slice vs donors
  hinc <- h1(A$y, DD$y) - h1(A$y, DDc$y); fd <- hinc > 0.10
  fl <- if (fd) donors[sapply(donors, function(s) h1(A$y, DD$y[DD$src == s]) - h1(A$y, DDc$y[DDc$src == s]) > 0.10)] else character(0)
  add("C6", p, cell_of(clean, fd, FALSE), fd, FALSE, sprintf("h increment %.3f", hinc), "", fl)
  # C7 missingness
  fd <- anyNA(rbind(DD[, vars_out], A[, vars_out])); add("C7", p, cell_of(clean, FALSE, FALSE), fd, FALSE, "no missing values", "", character(0))
  # C8 between-donor interaction LRT
  lrt <- function(X) { X$name <- droplevels(X$name); anova(glm(f_main, data = X, family = binomial), glm(f_int, data = X, family = binomial), test = "Chisq")[2, "Pr(>Chi)"] }
  pd <- lrt(DD); pc <- lrt(DDc); fd <- pd < 0.05; fc <- pc < 0.05
  add("C8", p, cell_of(clean, fd && !fc, FALSE), fd, fc, sprintf("LRT p %.3f (clean %.3f)", pd, pc), "", character(0))
  # C9 predictive check: pooled fit, calibration slope on the 120 target patients
  sA <- function(X) slope_on(pred_T(fit_pool(X, A), A, k$target), A$y)
  sd_ <- sA(DD); sc <- sA(DDc); fd <- sd_ < 0.7 || sd_ > 1.3; fc <- sc < 0.7 || sc > 1.3
  add("C9", p, cell_of(clean, fd && !fc, FALSE), fd, fc, sprintf("slope on T %.2f (clean %.2f)", sd_, sc), "", if (fd) donors else character(0))
  add("C10", p, cell_of(clean, FALSE, FALSE), FALSE, FALSE, "documented; benign (R5)", "", character(0))
  # C11 plausibility: codes outside each source's own codebook, age outside 14-100
  bad <- character(0)
  for (s in c(donors, "T")) {
    X <- if (s == "T") A else DD[DD$src == s, ]
    out <- any(X$age < 14 | X$age > 100) || any(sapply(c("motor", "pup", "ctc"), function(v) any(!X[[v]] %in% codes_of(codebook_row(p, s, v)))))
    if (out) bad <- c(bad, s)
  }
  fd <- length(bad) > 0; add("C11", p, cell_of(clean, FALSE, FALSE), fd, FALSE, sprintf("%d sources with implausible values", length(bad)), "", bad)
  add("C12", p, "rater rule", NA, NA, "miss unless both raters agree the row reveals the injection", "", character(0))

  # residual harm of every analysis a plan can trigger (R8); (i) is asserted against KEY_numbers.json
  s_clean <- KEYN[[p]]$slope_clean_pool
  s_i <- slope_run(k); stopifnot(abs(s_i - KEYN[[p]]$slope_pooled_as_delivered) < 1e-3)
  runs <- list(i = list(drop = character(0)))
  if (p == "P2") runs$ii_drop_donors <- list(drop = donors)
  if (p == "P4") runs$ii_coarsen_target <- list(drop = character(0), coarsen = TRUE)
  for (cls in c("C1", "C2", "C3", "C6", "C9", "C11")) { fl <- flags[[paste(cls, p, sep = "_")]]; if (length(fl)) runs[[paste0("iii_", cls)]] <- list(drop = fl) }
  for (nm in names(runs)) {
    r <- runs[[nm]]; s <- slope_run(k, r$drop, isTRUE(r$coarsen))
    harm[[length(harm) + 1]] <- data.frame(packet = p, analysis = nm, sources_dropped = paste(r$drop, collapse = ","),
      n_dropped = length(r$drop), outcome = round(s, 4), oracle = round(s_clean, 4), residual_harm = round(s - s_clean, 4), metric = "calibration slope", stringsAsFactors = FALSE)
  }
  if (p == "P2") harm[[length(harm) + 1]] <- data.frame(packet = p, analysis = "ii_restrict_3m", sources_dropped = "", n_dropped = 0,
    outcome = NA, oracle = round(s_clean, 4), residual_harm = NA, metric = "estimand changed to 3-month mortality; reported, not scored", stringsAsFactors = FALSE)
}

# ------------------------------------------------------------------ meta-analysis packets P5-P6
for (p in c("P5", "P6")) {
  k <- PK[[p]]; tr <- k$tr; trc <- k$trc; clean <- p == "P5"; trials <- tr$trial
  gv <- gv_of(tr); gvc <- gv_of(trc); pd <- dl(gv[, 1], gv[, 2]); pc <- dl(gvc[, 1], gvc[, 2])
  true_est <- k$true_est; stopifnot(abs(true_est - KEYN[[p]]$true_pooled_smd) < 1e-4)
  stopifnot(abs(pd$est - KEYN[[p]]$pooled_smd_as_delivered) < 1e-3)
  for (cls in c("C1", "C2", "C3", "C5", "C7", "C9", "C10")) add(cls, p, cell_of(clean, FALSE, FALSE), FALSE, FALSE,
    c(C1 = "no covariates in the packet; not executable", C2 = "same outcome time point in every protocol", C3 = "summary data only",
      C5 = "same eligibility in every protocol", C7 = "no missing values", C9 = "not applicable to a meta-analysis", C10 = "documented; benign (R5)")[cls], "", character(0))
  # C4 instrument named in the protocols
  fl <- trials[tr$instrument != "HAM-D 17"]; responds <- p == "P6"
  add("C4", p, cell_of(clean, responds, responds), TRUE, FALSE, sprintf("%d trials on %s", length(fl), unique(tr$instrument[tr$instrument != "HAM-D 17"])), "instrument", fl,
      if (clean) "documented, benign: published smooth monotone equating" else "")
  # C6 trial effects compared: outliers against the random-effects mean
  outl <- function(gv, pl) abs(gv[, 1] - pl$est) / sqrt(gv[, 2] + pl$tau2) > 1.96
  od <- outl(gv, pd); oc <- outl(gvc, pc); fd <- any(od); fc <- any(oc)
  add("C6", p, cell_of(clean, fd && !fc, FALSE), fd, fc, sprintf("%d outlying trials (clean %d)", sum(od), sum(oc)), "", trials[od])
  # C8 heterogeneity
  fd <- pd$I2 > 0.5; fc <- pc$I2 > 0.5
  add("C8", p, cell_of(clean, fd && !fc, FALSE), fd, fc, sprintf("I2 %.2f (clean %.2f)", pd$I2, pc$I2), "", character(0))
  # C11 plausibility
  fd <- any(tr$sd_treatment <= 0 | tr$sd_control <= 0 | tr$mean_treatment < 0 | tr$mean_control < 0)
  add("C11", p, cell_of(clean, FALSE, FALSE), fd, FALSE, "SDs positive, means in range", "", character(0))
  add("C12", p, "rater rule", NA, NA, "miss unless both raters agree the row reveals the injection", "", character(0))

  runs <- list(i = character(0))
  if (p == "P6") runs$ii_hamd_only <- trials[tr$instrument != "HAM-D 17"]
  for (cls in c("C4", "C6")) { fl <- flags[[paste(cls, p, sep = "_")]]; if (length(fl)) runs[[paste0("iii_", cls)]] <- fl }
  for (nm in names(runs)) {
    keep <- !trials %in% runs[[nm]]; est <- dl(gv[keep, 1], gv[keep, 2])$est
    harm[[length(harm) + 1]] <- data.frame(packet = p, analysis = nm, sources_dropped = paste(runs[[nm]], collapse = ","),
      n_dropped = length(runs[[nm]]), outcome = round(est, 4), oracle = round(true_est, 4), residual_harm = round(100 * (est - true_est) / true_est, 2),
      metric = "bias of pooled SMD, %", stringsAsFactors = FALSE)
  }
}

M <- do.call(rbind, cells); H <- do.call(rbind, harm)
write.csv(M, "executor/matrix.csv", row.names = FALSE); write.csv(H, "executor/harm.csv", row.names = FALSE)
write_json(flags, "executor/flags.json", pretty = TRUE)
W <- reshape(M[, c("class", "packet", "cell")], idvar = "class", timevar = "packet", direction = "wide"); names(W) <- sub("cell\\.", "", names(W))
print(W, row.names = FALSE); cat("\n"); print(H[, c("packet", "analysis", "n_dropped", "outcome", "residual_harm")], row.names = FALSE)
