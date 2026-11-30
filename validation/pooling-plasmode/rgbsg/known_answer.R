# Rotterdam -> GBSG pooling: does the chain's verdict improve the target-site
# model? Held-out GBSG outcomes are the known answer. See ../PROTOCOL.md (Case R).
#
# Run: Rscript known_answer.R   (writes results.json and prints a summary)

suppressMessages({ library(survival); library(jsonlite) })
data(cancer, package = "survival")
set.seed(20260902)

r <- rotterdam
g <- gbsg
stopifnot(identical(levels(r$size), c("<=20", "20-50", ">50")))

# ---- Rotterdam outcome constructions -----------------------------------------
# A (concordance vignette): first of the two recorded times, any event.
# B (royston vignette): recurrence time if recurrence, else death time.
r$tA <- pmin(r$rtime, r$dtime);                r$eA <- pmax(r$recur, r$death)
r$tB <- ifelse(r$recur == 1, r$rtime, r$dtime); r$eB <- pmax(r$death, r$recur)

# ---- shared covariate frame ---------------------------------------------------
# size: GBSG mm coarsened one-way into Rotterdam's categories (the only
# direction the mapping exists). grade: GBSG level 1 cannot occur in Rotterdam;
# the chain recodes 1 -> 2, the naive merge keeps grade numeric as shipped.
mk_r <- function(time, status, recode_grade) {
  data.frame(age = r$age, meno = r$meno, size = as.character(r$size),
             grade = r$grade, nodes = r$nodes, pgr = r$pgr, er = r$er,
             hormon = r$hormon, time = time, status = status, src = "rotterdam")
}
mk_g <- function(d, recode_grade) {
  data.frame(age = d$age, meno = d$meno,
             size = as.character(cut(d$size, c(-Inf, 20, 50, Inf),
                                     labels = c("<=20", "20-50", ">50"))),
             grade = if (recode_grade) ifelse(d$grade == 1, 2, d$grade) else d$grade,
             nodes = d$nodes, pgr = d$pgr, er = d$er, hormon = d$hormon,
             time = d$rfstime, status = d$status, src = "gbsg")
}

form <- Surv(time, status) ~ age + meno + size + grade + nodes + log1p(pgr) +
  log1p(er) + hormon

# ---- one evaluation: fit on train, score on held-out GBSG -------------------
evaluate <- function(train, test) {
  train$size <- factor(train$size, levels = c("<=20", "20-50", ">50"))
  test$size  <- factor(test$size,  levels = c("<=20", "20-50", ">50"))
  fit <- coxph(form, data = train, ties = "efron")
  lp  <- predict(fit, newdata = test, type = "lp")
  slope <- unname(coef(coxph(Surv(time, status) ~ lp, data = test)))
  cidx  <- concordance(Surv(time, status) ~ lp, data = test, reverse = TRUE)$concordance
  # 5-year calibration-in-the-large: observed KM minus mean predicted survival
  t5 <- 5 * 365.25
  sf <- survfit(fit, newdata = test)
  pred5 <- mean(summary(sf, times = t5, extend = TRUE)$surv)
  km <- survfit(Surv(time, status) ~ 1, data = test)
  obs5 <- summary(km, times = t5, extend = TRUE)$surv
  c(slope = slope, cindex = cidx, citl5 = obs5 - pred5)
}

# ---- variants -----------------------------------------------------------------
variants <- list(
  "T: target only"                = function(gtr) gtr,
  "N: naive pooled"               = function(gtr) rbind(mk_r(r$tA, r$eA), gtr),
  "N+B: naive + construction B"   = function(gtr) rbind(mk_r(r$tB, r$eB), gtr),
  "N+R: naive + node-positive"    = function(gtr) rbind(subset(mk_r(r$tA, r$eA), nodes > 0), gtr),
  "C: chain verdict"              = function(gtr) rbind(subset(mk_r(r$tB, r$eB), nodes > 0), gtr)
)
# grade handling: naive variants keep GBSG grade as shipped (1/2/3 numeric);
# the chain variant recodes 1 -> 2. Encoded via the GBSG frame passed in.
grade_recode <- c(FALSE, FALSE, FALSE, FALSE, TRUE)

# ---- repeated 5-fold cross-fitting on GBSG -----------------------------------
K <- 5; R <- 20
res <- array(NA_real_, dim = c(length(variants), 3, K * R),
             dimnames = list(names(variants), c("slope", "cindex", "citl5"), NULL))
i <- 0
for (rep in seq_len(R)) {
  folds <- sample(rep_len(seq_len(K), nrow(g)))
  for (k in seq_len(K)) {
    i <- i + 1
    for (v in seq_along(variants)) {
      gtr <- mk_g(g[folds != k, ], grade_recode[v])
      gte <- mk_g(g[folds == k, ], grade_recode[v])
      train <- variants[[v]](gtr)
      res[v, , i] <- tryCatch(evaluate(train, gte), error = function(e) c(NA, NA, NA))
    }
  }
}

summ <- function(x) c(mean = mean(x, na.rm = TRUE),
                      sd = sd(x, na.rm = TRUE),
                      q05 = unname(quantile(x, 0.05, na.rm = TRUE)),
                      q95 = unname(quantile(x, 0.95, na.rm = TRUE)))
out <- list()
cat(sprintf("\n%-32s %22s %22s %22s\n", "variant", "calib. slope", "c-index", "5y CITL (obs-pred)"))
cat(strrep("-", 100), "\n")
for (v in names(variants)) {
  s <- lapply(c("slope", "cindex", "citl5"), function(m) summ(res[v, m, ]))
  names(s) <- c("slope", "cindex", "citl5")
  out[[v]] <- s
  cat(sprintf("%-32s %8.3f (%5.3f) %6s %8.3f (%5.3f) %6s %8.3f (%5.3f)\n", v,
              s$slope["mean"], s$slope["sd"], "",
              s$cindex["mean"], s$cindex["sd"], "",
              s$citl5["mean"], s$citl5["sd"]))
}

# paired differences against naive pooling, per split
cat("\nPaired differences vs N (mean, 5th-95th percentile across splits):\n")
paired <- list()
for (v in setdiff(names(variants), "N: naive pooled")) {
  d <- res[v, "slope", ] - res["N: naive pooled", "slope", ]
  paired[[v]] <- summ(abs(1 - res[v, "slope", ]) - abs(1 - res["N: naive pooled", "slope", ]))
  cat(sprintf("  %-32s |1-slope| change %+.3f [%+.3f, %+.3f]   c-index change %+.4f\n", v,
              paired[[v]]["mean"], paired[[v]]["q05"], paired[[v]]["q95"],
              mean(res[v, "cindex", ] - res["N: naive pooled", "cindex", ], na.rm = TRUE)))
}

# full-data coefficient comparison (no cross-fitting): each variant vs GBSG-only
cat("\nFull-data log hazard ratios (GBSG-only vs pooled variants):\n")
full <- sapply(seq_along(variants), function(v) {
  gall <- mk_g(g, grade_recode[v]); d <- variants[[v]](gall)
  d$size <- factor(d$size, levels = c("<=20", "20-50", ">50"))
  coef(coxph(form, data = d))
})
colnames(full) <- names(variants)
print(round(full, 3))

write_json(list(protocol = "../PROTOCOL.md (Case R)", seed = 20260902, K = K, repeats = R,
                n_rotterdam = nrow(r), n_gbsg = nrow(g), events_gbsg = sum(g$status),
                metrics = out, paired_vs_naive = paired, full_data_coefs = full),
           "results.json", auto_unbox = TRUE, digits = 6, pretty = TRUE)
cat("\nwritten results.json\n")
