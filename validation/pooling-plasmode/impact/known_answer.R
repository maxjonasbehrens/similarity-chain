# IMPACT: pooling studies for a small target study. Known answer = the
# target's held-out slice B. See ../PROTOCOL.md (Case I), written before this ran.
#
# Run: Rscript known_answer.R   (writes results.json, prints a summary)

suppressMessages({ library(metamisc); library(jsonlite) })
data(impact)
set.seed(20260902)

d <- impact
d$name <- droplevels(d$name)
d$age10 <- d$age / 10
d$motor <- as.integer(d$motor_score)          # 1/2, 3, 4, 5/6 -> 1..4
d$pup   <- c(Both = 1, One = 2, None = 3)[as.character(d$pupil)]
d$ctc   <- as.integer(d$ct)                    # I/II, III, IV/V -> 1..3
studies <- levels(d$name)
meta <- data.frame(name = studies,
                   type = sapply(studies, function(s) as.character(d$type[d$name == s][1])),
                   n = as.integer(table(d$name)[studies]),
                   mort = sapply(studies, function(s) mean(d$mort[d$name == s])),
                   stringsAsFactors = FALSE)

form_common <- mort ~ age10 + motor + pup + ctc + hypox + hypots + tsah + edh
form_strat  <- mort ~ name + age10 + motor + pup + ctc + hypox + hypots + tsah + edh

logit <- function(p) log(p / (1 - p))
score <- function(p, y) {
  lp <- logit(pmin(pmax(p, 1e-6), 1 - 1e-6))
  slope <- tryCatch(unname(coef(glm(y ~ lp, family = binomial))[2]), error = function(e) NA)
  cstat <- {
    r <- rank(p); n1 <- sum(y == 1); n0 <- sum(y == 0)
    (sum(r[y == 1]) - n1 * (n1 + 1) / 2) / (n1 * n0)
  }
  c(brier = mean((p - y)^2), cstat = cstat, slope = slope, citl = mean(y) - mean(p))
}
# predict with a stratified-intercept model, assigning the target's intercept
predict_strat <- function(fit, newdata, target) {
  nd <- newdata; nd$name <- factor(target, levels = levels(fit$data$name))
  predict(fit, newdata = nd, type = "response")
}
recal_intercept <- function(lp_train_fun, A) {
  # donor-only model: shift the intercept so that mean prediction on A = mean(A$mort)
  lpA <- lp_train_fun(A)
  delta <- tryCatch(coef(glm(A$mort ~ 1, offset = lpA, family = binomial)), error = function(e) 0)
  unname(delta)
}

# membership c-statistic between target and donor (case-mix distance, usual check)
membership_c <- function(t, dn) {
  x <- rbind(t, dn); x$is_t <- c(rep(1, nrow(t)), rep(0, nrow(dn)))
  f <- glm(is_t ~ age10 + motor + pup + ctc + hypox + hypots + tsah + edh, data = x, family = binomial)
  unname(score(fitted(f), x$is_t)["cstat"])
}

R <- 20
pair_rows <- list(); var_rows <- list()
for (target in studies) {
  dt <- d[d$name == target, ]
  donors <- setdiff(studies, target)
  donor_fits <- lapply(donors, function(s) glm(form_common, data = d[d$name == s, ], family = binomial))
  names(donor_fits) <- donors
  mc <- sapply(donors, function(s) membership_c(dt, d[d$name == s, ]))
  nA <- min(120, floor(0.4 * nrow(dt)))
  for (rep in seq_len(R)) {
    idxA <- sample(nrow(dt), nA); A <- dt[idxA, ]; B <- dt[-idxA, ]
    # --- pairwise: donor-only model, intercept recalibrated on A, scored on B
    passed <- character(0); pair_tmp <- list()
    for (s in donors) {
      f <- donor_fits[[s]]
      lpfun <- function(x) predict(f, newdata = x, type = "link")
      delta <- recal_intercept(lpfun, A)
      pA <- plogis(lpfun(A) + delta); pB <- plogis(lpfun(B) + delta)
      sA <- score(pA, A$mort); sB <- score(pB, B$mort)
      pass <- !is.na(sA["slope"]) && sA["slope"] >= 0.7 && sA["slope"] <= 1.3 && abs(sA["citl"]) <= 0.05
      if (pass) passed <- c(passed, s)
      pair_tmp[[s]] <- data.frame(target = target, donor = s, rep = rep,
                                  membership_c = unname(mc[s]), slopeA = unname(sA["slope"]),
                                  citlA = unname(sA["citl"]), pass = pass,
                                  brierB = unname(sB["brier"]), slopeB = unname(sB["slope"]),
                                  citlB = unname(sB["citl"]), cstatB = unname(sB["cstat"]))
    }
    # --- pooled variants
    pool_all <- rbind(d[d$name %in% donors, ], A)
    fitT <- glm(form_common, data = A, family = binomial)
    fitN <- glm(form_common, data = pool_all, family = binomial)
    fitU <- glm(form_strat, data = pool_all, family = binomial)
    same_type <- donors[meta$type[match(donors, meta$name)] == meta$type[meta$name == target]]
    fitCdoc <- glm(form_strat, data = rbind(d[d$name %in% same_type, ], A), family = binomial)
    fitC <- if (length(passed) > 0) glm(form_strat, data = rbind(d[d$name %in% passed, ], A), family = binomial) else fitT
    preds <- list(
      "T: target slice only"      = predict(fitT, newdata = B, type = "response"),
      "N: naive pool, common intercept" = predict(fitN, newdata = B, type = "response"),
      "U: usual IPD-MA, study intercepts" = predict_strat(fitU, B, target),
      "C: chain, donors passing predictive check" = if (length(passed) > 0) predict_strat(fitC, B, target) else predict(fitT, newdata = B, type = "response"),
      "C-doc: chain, same design type only" = predict_strat(fitCdoc, B, target)
    )
    uB <- score(preds[[3]], B$mort)["brier"]
    for (s in donors) pair_tmp[[s]]$harm <- pair_tmp[[s]]$brierB - unname(uB)
    pair_rows[[length(pair_rows) + 1]] <- do.call(rbind, pair_tmp)
    for (v in names(preds)) {
      sc <- score(preds[[v]], B$mort)
      var_rows[[length(var_rows) + 1]] <- data.frame(target = target, rep = rep, variant = v,
        n_donors = c(0, length(donors), length(donors), length(passed), length(same_type))[match(v, names(preds))],
        brier = sc["brier"], cstat = sc["cstat"], slope = sc["slope"], citl = sc["citl"])
    }
  }
}
pairs <- do.call(rbind, pair_rows); vars <- do.call(rbind, var_rows)

# ---- P1 / P2: pairwise correlations on split-averaged pairs ------------------
pp <- aggregate(cbind(membership_c, slopeA, harm, pass) ~ target + donor, pairs, mean)
pp$dev_slopeA <- abs(1 - pp$slopeA)
P1 <- cor(pp$membership_c, pp$harm, method = "spearman")
P2 <- cor(pp$dev_slopeA, pp$harm, method = "spearman")
stability <- mean(pmax(pp$pass, 1 - pp$pass))          # share of splits agreeing with the majority decision
# ---- P3: design-type boundary ------------------------------------------------
pp$cross <- meta$type[match(pp$target, meta$name)] != meta$type[match(pp$donor, meta$name)]
P3 <- tapply(pp$harm, pp$cross, mean)
# ---- P4: variant comparison per target ---------------------------------------
vm <- aggregate(cbind(brier, cstat, slope, citl, n_donors) ~ target + variant, vars, mean)
wide <- reshape(vm[, c("target", "variant", "brier")], idvar = "target", timevar = "variant", direction = "wide")
names(wide) <- sub("brier\\.", "", names(wide))
C_le_N <- sum(wide[["C: chain, donors passing predictive check"]] <= wide[["N: naive pool, common intercept"]])
C_near_U <- sum(wide[["C: chain, donors passing predictive check"]] <= wide[["U: usual IPD-MA, study intercepts"]] + 0.005)
small <- c("SKB", "HIT I", "NABIS", "SLIN")
T_worst <- sapply(small, function(t) { w <- wide[wide$target == t, -1]; names(w)[which.max(unlist(w))] == "T: target slice only" })

cat("\n=== P1: rho(membership c, harm) =", round(P1, 3), " (threshold < 0.30)\n")
cat("=== P2: rho(|1-slope_A|, harm)  =", round(P2, 3), " (threshold >= 0.50); check stability =", round(stability, 3), "\n")
cat("=== P3: mean harm within-type =", round(P3["FALSE"], 4), " cross-type =", round(P3["TRUE"], 4),
    " diff =", round(P3["TRUE"] - P3["FALSE"], 4), " (threshold >= 0.005)\n")
cat("=== P4: C <= N in", C_le_N, "/ 15 targets; C within 0.005 of U in", C_near_U, "/ 15; T worst in small targets:",
    paste(names(T_worst), T_worst, collapse = ", "), "\n\n")
cat("Brier on B by target and variant (mean over 20 splits):\n")
print(cbind(n = meta$n[match(wide$target, meta$name)], type = meta$type[match(wide$target, meta$name)],
            round(wide[, -1], 4)), row.names = wide$target)
cat("\nMean over targets by variant:\n")
print(aggregate(cbind(brier, cstat, slope, citl, n_donors) ~ variant, vars, mean), digits = 4)

write_json(list(protocol = "../PROTOCOL.md (Case I)", seed = 20260902, repeats = R,
                P1_rho_membership_harm = P1, P2_rho_slopeA_harm = P2, check_stability = stability,
                P3_mean_harm = as.list(P3), P4 = list(C_le_N = C_le_N, C_near_U = C_near_U, T_worst_small = as.list(T_worst)),
                pairs_split_averaged = pp, variants_by_target = vm, meta = meta),
           "results.json", auto_unbox = TRUE, digits = 6, pretty = TRUE)
write.csv(pairs, "pairs_all_splits.csv", row.names = FALSE)
cat("\nwritten results.json, pairs_all_splits.csv\n")
