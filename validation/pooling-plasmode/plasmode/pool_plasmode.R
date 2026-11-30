# Case P: plasmode pooling on the IMPACT base. Real covariates, outcomes from the
# stratified model fitted to the real data, injected differences of known kind
# and size. See ../PROTOCOL.md (Case P), written before this ran.
#
# Run: Rscript pool_plasmode.R            full grid  (writes cells.csv, summary.json)
#      Rscript pool_plasmode.R sanity     1 target, 2 repeats, all cells

suppressMessages({ library(metamisc); library(jsonlite) })
data(impact)
set.seed(20260902)
SANITY <- length(commandArgs(trailingOnly = TRUE)) > 0 && commandArgs(trailingOnly = TRUE)[1] == "sanity"

d <- impact
d$name <- droplevels(d$name)
d$age <- as.numeric(d$age); d$age10 <- d$age / 10
d$motor <- as.integer(d$motor_score)
d$pup <- c(Both = 1L, One = 2L, None = 3L)[as.character(d$pupil)]
d$ctc <- as.integer(d$ct)
studies <- levels(d$name)
covs <- c("age10", "motor", "pup", "ctc", "hypox", "hypots", "tsah", "edh")
f_main <- as.formula(paste("y ~ name +", paste(covs, collapse = " + ")))
f_int  <- y ~ name * (age10 + motor + pup + ctc) + hypox + hypots + tsah + edh
f_A    <- as.formula(paste("y ~", paste(covs, collapse = " + ")))

# ---- truth: stratified model on the real outcome ------------------------------
truth <- glm(update(f_main, mort ~ .), data = d, family = binomial)
b_age <- unname(coef(truth)["age10"])
d$lp0 <- predict(truth, type = "link")
ref_prev <- lapply(c("motor", "pup", "ctc"), function(v) prop.table(table(d[[v]])))
names(ref_prev) <- c("motor", "pup", "ctc")
codebook <- list(levels = list(motor = 1:4, pup = 1:3, ctc = 1:3), outcome = "6-month mortality")

# ---- helpers -------------------------------------------------------------------
logit <- function(p) log(p / (1 - p))
score <- function(p, y) {
  lp <- logit(pmin(pmax(p, 1e-6), 1 - 1e-6))
  slope <- tryCatch(unname(coef(glm(y ~ lp, family = binomial))[2]), error = function(e) NA)
  c(brier = mean((p - y)^2), slope = slope, citl = mean(y) - mean(p))
}
predict_strat <- function(fit, newdata, target) {
  nd <- newdata; nd$name <- factor(target, levels = levels(fit$data$name))
  predict(fit, newdata = nd, type = "response")
}
smd_max <- function(A, DD) {
  max(sapply(covs, function(v) {
    a <- A[[v]]; b <- DD[[v]]; s <- sqrt((var(a) + var(b)) / 2)
    if (!is.finite(s) || s == 0) 0 else abs(mean(a) - mean(b)) / s
  }))
}
lrt_p <- function(DD) {
  # between-donor heterogeneity of predictor effects, the IPD-MA check
  f0 <- glm(f_main, data = DD, family = binomial)
  f1 <- glm(f_int, data = DD, family = binomial)
  anova(f0, f1, test = "Chisq")[2, "Pr(>Chi)"]
}
design_check <- function(DD, meta, target_age_max) {
  reasons <- character(0)
  if (meta$outcome != codebook$outcome) reasons <- c(reasons, "outcome definition")
  if (!is.null(meta$mapping)) for (v in names(meta$mapping)) DD[[v]] <- meta$mapping[[v]](DD[[v]])
  for (s in unique(DD$name)) {                      # per donor study, as an analyst would read each codebook
    ds <- DD[DD$name == s, ]
    if (nrow(ds) > 300) for (v in c("motor", "pup", "ctc")) {
      absent <- setdiff(codebook$levels[[v]], unique(ds[[v]]))
      absent <- absent[ref_prev[[v]][as.character(absent)] > 0.05]
      if (length(absent)) reasons <- c(reasons, paste0("structural zero ", v, " in ", s))
    }
    spike <- mean(ds$age == max(ds$age))
    if (nrow(ds) > 300 && spike > 0.02 && max(ds$age) < target_age_max) reasons <- c(reasons, paste0("top-code spike age in ", s))
  }
  list(fires = length(reasons) > 0, reasons = unique(sub(" in .*$", "", reasons)))
}

# ---- injections ----------------------------------------------------------------
inject <- function(DD, kind, mag, u, target_age_range) {
  meta <- list(outcome = codebook$outcome, mapping = NULL)
  if (kind %in% c("timing", "timing_doc")) {
    deaths <- which(DD$y == 1); flip <- deaths[sample.int(length(deaths), round(mag * length(deaths)))]
    DD$y[flip] <- 0L
    if (kind == "timing_doc") meta$outcome <- "3-month mortality"
  } else if (kind == "topcode") {
    DD$age <- pmin(DD$age, mag); DD$age10 <- DD$age / 10
  } else if (kind == "motor2") {
    DD$motor <- ifelse(DD$motor <= 2, 1L, 2L)
  } else if (kind == "ct2") {
    DD$ctc <- ifelse(DD$ctc >= 2, 2L, 1L)
  } else if (kind == "agerr") {
    DD$age <- pmin(pmax(DD$age + rnorm(nrow(DD), 0, mag), target_age_range[1]), target_age_range[2]); DD$age10 <- DD$age / 10
  } else if (kind == "drift") {
    DD$y <- as.integer(u[DD$row] < plogis(DD$lp0 + (mag - 1) * b_age * DD$age10))
  } else if (kind == "casemix") {
    DD <- DD[DD$age > mag, ]
  } else if (kind == "recode") {
    DD$motor <- 5L - DD$motor
    meta$mapping <- list(motor = function(v) 5L - v)
  }
  list(DD = DD, meta = meta)
}

cells <- rbind(
  expand.grid(kind = "clean", mag = 0, share = 1, stringsAsFactors = FALSE),
  expand.grid(kind = c("timing", "timing_doc"), mag = c(0.10, 0.20, 0.30), share = c(0.5, 1), stringsAsFactors = FALSE),
  expand.grid(kind = "topcode", mag = c(70, 60, 50), share = c(0.5, 1), stringsAsFactors = FALSE),
  expand.grid(kind = c("motor2", "ct2"), mag = 1, share = c(0.5, 1), stringsAsFactors = FALSE),
  expand.grid(kind = "agerr", mag = c(5, 10, 15), share = c(0.5, 1), stringsAsFactors = FALSE),
  expand.grid(kind = "drift", mag = c(1.5, 2.0, 2.5), share = c(0.5, 1), stringsAsFactors = FALSE),
  expand.grid(kind = "casemix", mag = c(40, 50, 60), share = 1, stringsAsFactors = FALSE),
  expand.grid(kind = "recode", mag = 1, share = 1, stringsAsFactors = FALSE)
)
targets <- c("SKB", "HIT I", "NABIS", "SLIN", "TCDB")
R <- 10
if (SANITY) { targets <- "NABIS"; R <- 2 }

rows <- list()
for (target in targets) {
  dt_all <- d[d$name == target, ]
  donors <- setdiff(studies, target)
  for (rep in seq_len(R)) {
    d$row <- seq_len(nrow(d))
    u <- runif(nrow(d))
    d$y <- as.integer(u < plogis(d$lp0))
    dt <- d[d$name == target, ]
    nA <- min(120, floor(0.4 * nrow(dt)))
    idxA <- sample(nrow(dt), nA); A <- dt[idxA, ]; B <- dt[-idxA, ]
    age_range <- range(dt$age); age_max <- max(dt$age)
    DD_clean <- d[d$name %in% donors, ]
    fit_clean <- glm(f_main, data = rbind(DD_clean, A), family = binomial)
    s_clean <- score(predict_strat(fit_clean, B, target), B$y)
    smd_clean <- smd_max(A, DD_clean)
    for (ci in seq_len(nrow(cells))) {
      kind <- cells$kind[ci]; mag <- cells$mag[ci]; share <- cells$share[ci]
      inj_studies <- if (share < 1) sample(donors, 7) else donors
      DD <- DD_clean
      inj <- inject(DD[DD$name %in% inj_studies, ], kind, mag, u, age_range)
      DD <- rbind(DD[!DD$name %in% inj_studies, ], inj$DD)
      meta <- inj$meta
      # usual check
      smd <- smd_max(A, DD); lrt <- lrt_p(DD)
      # chain: design/signature function, then predictive check on A if silent
      dc <- design_check(DD, meta, age_max)
      fit_inj <- glm(f_main, data = rbind(DD, A), family = binomial)
      slopeA <- score(predict_strat(fit_inj, A, target), A$y)["slope"]
      pred_fires <- !dc$fires && (is.na(slopeA) || slopeA < 0.7 || slopeA > 1.3)
      # harm on B, naive pooling by column name
      s_inj <- score(predict_strat(fit_inj, B, target), B$y)
      harm_chain <- NA
      if (kind == "recode") {                    # the chain applies the documented mapping before pooling
        DDm <- DD; DDm$motor <- meta$mapping$motor(DDm$motor)
        fit_m <- glm(f_main, data = rbind(DDm, A), family = binomial)
        harm_chain <- score(predict_strat(fit_m, B, target), B$y) - s_clean
      }
      rows[[length(rows) + 1]] <- data.frame(
        target = target, rep = rep, kind = kind, mag = mag, share = share,
        d_citl = unname(s_inj["citl"] - s_clean["citl"]), d_slope = unname(s_inj["slope"] - s_clean["slope"]),
        d_brier = unname(s_inj["brier"] - s_clean["brier"]),
        d_citl_chain = if (kind == "recode") unname(harm_chain["citl"]) else NA,
        d_slope_chain = if (kind == "recode") unname(harm_chain["slope"]) else NA,
        smd_max = smd, smd_fires_abs = smd > 0.10, smd_inc = smd - smd_clean, smd_fires = (smd - smd_clean) > 0.10,
        lrt_p = lrt, lrt_fires = lrt < 0.05,
        design_fires = dc$fires, design_reason = paste(dc$reasons, collapse = "; "),
        slopeA = unname(slopeA), pred_fires = pred_fires, stringsAsFactors = FALSE)
    }
    cat(sprintf("target %-6s rep %2d done (%d cells)\n", target, rep, nrow(cells)))
  }
}
res <- do.call(rbind, rows)
res$material <- abs(res$d_citl) > 0.02 | abs(res$d_slope) > 0.10
res$material_chain <- ifelse(res$kind == "recode", abs(res$d_citl_chain) > 0.02 | abs(res$d_slope_chain) > 0.10, res$material)
write.csv(res, if (SANITY) "cells_sanity.csv" else "cells.csv", row.names = FALSE)

agg <- aggregate(cbind(d_citl, d_slope, d_brier, material, material_chain, smd_fires_abs, smd_fires, lrt_fires, design_fires, pred_fires) ~ kind + mag + share,
                 res, mean)
agg <- agg[order(match(agg$kind, cells$kind), agg$mag, agg$share), ]
cat("\nCatch/miss table (means over targets x repeats):\n")
print(format(agg, digits = 3), row.names = FALSE)

top <- function(k) { m <- max(res$mag[res$kind == k]); res[res$kind == k & res$mag == m, ] }
P <- list()
inv <- rbind(top("timing"), top("agerr"))
P$P1 <- list(material = mean(inv$material), smd_fires = mean(inv$smd_fires),
             met = mean(inv$material) >= 0.75 && mean(inv$smd_fires) <= 0.25)
str_ <- rbind(top("topcode"), top("motor2"), top("ct2"), top("timing_doc"))
P$P2 <- list(design_fires = mean(str_$design_fires), material = mean(str_$material),
             met = mean(str_$design_fires) == 1 && mean(str_$material) >= 0.75)
P$P3 <- list(design_fires_agerr_drift = mean(res$design_fires[res$kind %in% c("agerr", "drift")]),
             pred_fires_top_agerr = mean(top("agerr")$pred_fires), pred_fires_top_drift = mean(top("drift")$pred_fires))
P$P3$met <- P$P3$design_fires_agerr_drift == 0 && sum(c(P$P3$pred_fires_top_agerr, P$P3$pred_fires_top_drift) >= 0.5) <= 1
ben <- res[res$kind %in% c("casemix", "recode"), ]
P$P4 <- list(smd_fires = mean(ben$smd_fires), design_fires = mean(ben$design_fires), material_chain = mean(ben$material_chain),
             met = mean(ben$smd_fires) >= 0.9 && mean(ben$design_fires) <= 0.1 && mean(ben$material_chain) <= 0.1)
inj_kinds <- c("timing", "timing_doc", "topcode", "motor2", "ct2", "agerr", "drift")
h50 <- res[res$kind %in% inj_kinds & res$share == 0.5 & res$material, ]
h100 <- res[res$kind %in% inj_kinds & res$share == 1, ]
harm_by_share <- tapply(abs(res$d_citl[res$kind %in% inj_kinds]) + abs(res$d_slope[res$kind %in% inj_kinds]),
                        res$share[res$kind %in% inj_kinds], mean)
P$P5 <- list(lrt_fires_50_material = mean(h50$lrt_fires), lrt_fires_100 = mean(h100$lrt_fires),
             harm_50 = unname(harm_by_share["0.5"]), harm_100 = unname(harm_by_share["1"]))
P$P5$met <- P$P5$lrt_fires_50_material >= 0.5 && P$P5$lrt_fires_100 <= 0.1 && P$P5$harm_100 >= P$P5$harm_50
cat("\nPre-stated predictions:\n"); print(str(P))
write_json(list(protocol = "../PROTOCOL.md (Case P)", seed = 20260902, targets = targets, repeats = R,
                predictions = P, table = agg), if (SANITY) "summary_sanity.json" else "summary.json",
           auto_unbox = TRUE, digits = 5, pretty = TRUE)
cat("written\n")
