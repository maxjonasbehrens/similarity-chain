# Precision cost (PROTOCOL.md section 6, step 5, secondary outcome) for every analysis in executor/harm.csv.
# Run from the walkthrough dir: Rscript precision.R   -> executor/precision.csv
#
# precision cost = RMSE of the analysis run around the oracle value - the oracle analysis's own RMSE around it,
# over S = 10 re-draws, with the frozen flagged sets (executor/flags.json) dropped as frozen. The oracle value is
# the oracle analysis's mean over the re-draws, so its own RMSE is pure re-draw noise. (Calibration slope 1 is not
# the reference: Study T's outcomes are fixed across splits, and the clean pool's mean slope is 0.86-1.28 by target.)
#   pooling  re-draw = a new split of Study T into 120 available patients and the held-out rest; donors and all
#            outcomes stay as in the packet. Oracle = clean donors + the split's 120.
#   meta     re-draw = new patients inside the twelve trials; sizes, severity offsets and instruments stay as in
#            the packet. Oracle = every trial on HAM-D, unrounded, as in build_packets.R.
# systematic = mean run - mean oracle: the part of the RMSE that is shift rather than noise (on injected packets it
# overlaps with residual harm, which is the same quantity on the packet's own split).
# Sources executor.R (unchanged, frozen) for the replay and helpers; its outputs are rewritten identically.

source("executor.R")
S <- 10

# meta replay again, now keeping each trial's size and severity offset (asserted equal to the frozen replay)
set.seed(20260903)
invisible(lapply(list(c("NABIS", "none"), c("HIT I", "timing"), c("SLIN", "timing"), c("CSTAT", "motor2")), function(a) replay_pool(a[1], a[2])))
design_ma <- function(alt_kind) {
  K <- 12; alt <- sort(sample(K, 6)); effect <- -3.0; n <- sev <- numeric(K)
  for (k in seq_len(K)) {
    n[k] <- sample(40:110, 1); sev[k] <- rnorm(1, 0, 2)
    rnorm(2 * n[k]); rnorm(2 * n[k], 0, 6.5); if (k %in% alt) rnorm(2 * n[k], 0, 1.5)
  }
  list(n = n, sev = sev, alt = alt, kind = alt_kind)
}
DM <- list(P5 = design_ma("map"), P6 = design_ma("construct"))
for (p in c("P5", "P6")) stopifnot(all(DM[[p]]$n == PK[[p]]$tr$n_treatment), identical(sprintf("Trial %02d", DM[[p]]$alt), PK[[p]]$alt))

draw_trials <- function(dm) {
  tr <- list(); gt <- list()
  for (k in seq_along(dm$n)) {
    n <- dm$n[k]; arm <- rep(c(0, 1), each = n); anx <- rnorm(2 * n)
    hamd_true <- pmax(0, pmin(52, round(17 + dm$sev[k] + arm * -3.0 + rnorm(2 * n, 0, 6.5))))
    if (k %in% dm$alt) {
      s <- if (dm$kind == "map") round(0.9 * hamd_true + 0.025 * hamd_true^2 + rnorm(2 * n, 0, 1.5)) else round(20 + 0.7 * (hamd_true - 17) + 0.71 * 6.5 * anx + rnorm(2 * n, 0, 1.5))
      s <- pmax(0, s)
    } else s <- hamd_true
    tr[[k]] <- smd_g(round(mean(s[arm == 1]), 2), round(sd(s[arm == 1]), 2), n, round(mean(s[arm == 0]), 2), round(sd(s[arm == 0]), 2), n)
    gt[[k]] <- smd_g(mean(hamd_true[arm == 1]), sd(hamd_true[arm == 1]), n, mean(hamd_true[arm == 0]), sd(hamd_true[arm == 0]), n)
  }
  list(gv = do.call(rbind, tr), gt = do.call(rbind, gt))
}

rmse <- function(x, theta) sqrt(mean((x - theta)^2))
out <- list()
set.seed(20261006)
for (p in c("P1", "P2", "P3", "P4")) {
  k <- PK[[p]]; Tall <- rbind(k$A, k$B); runs <- H[H$packet == p & !is.na(H$residual_harm), ]
  est <- matrix(NA, S, nrow(runs), dimnames = list(NULL, runs$analysis)); orc <- numeric(S)
  for (s in seq_len(S)) {
    idx <- sample(nrow(Tall), 120); ks <- k; ks$A <- Tall[idx, ]; ks$B <- Tall[-idx, ]
    orc[s] <- slope_on(pred_T(fit_pool(k$DDc, ks$A), ks$B, k$target), ks$B$y)
    for (j in seq_len(nrow(runs))) {
      dr <- if (runs$sources_dropped[j] == "") character(0) else strsplit(runs$sources_dropped[j], ",")[[1]]
      est[s, j] <- slope_run(ks, dr, runs$analysis[j] == "ii_coarsen_target")
    }
  }
  for (j in seq_len(nrow(runs))) out[[length(out) + 1]] <- data.frame(packet = p, analysis = runs$analysis[j], S = S,
    mean_run = mean(est[, j]), mean_oracle = mean(orc), rmse_run = rmse(est[, j], mean(orc)), rmse_oracle = rmse(orc, mean(orc)), metric = "calibration slope")
}
for (p in c("P5", "P6")) {
  dm <- DM[[p]]; runs <- H[H$packet == p, ]; trials <- sprintf("Trial %02d", seq_along(dm$n))
  est <- matrix(NA, S, nrow(runs), dimnames = list(NULL, runs$analysis)); orc <- numeric(S)
  for (s in seq_len(S)) {
    dr <- draw_trials(dm); orc[s] <- dl(dr$gt[, 1], dr$gt[, 2])$est
    for (j in seq_len(nrow(runs))) {
      keep <- !trials %in% strsplit(runs$sources_dropped[j], ",")[[1]]
      est[s, j] <- dl(dr$gv[keep, 1], dr$gv[keep, 2])$est
    }
  }
  for (j in seq_len(nrow(runs))) out[[length(out) + 1]] <- data.frame(packet = p, analysis = runs$analysis[j], S = S,
    mean_run = mean(est[, j]), mean_oracle = mean(orc), rmse_run = rmse(est[, j], mean(orc)), rmse_oracle = rmse(orc, mean(orc)), metric = "pooled SMD")
}
P <- do.call(rbind, out); P$systematic <- P$mean_run - P$mean_oracle; P$precision_cost <- P$rmse_run - P$rmse_oracle
num <- sapply(P, is.numeric); P[num] <- lapply(P[num], round, 4)
write.csv(P, "executor/precision.csv", row.names = FALSE)
print(P[, c("packet", "analysis", "systematic", "rmse_run", "rmse_oracle", "precision_cost")], row.names = FALSE)
