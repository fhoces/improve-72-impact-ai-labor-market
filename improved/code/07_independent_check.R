# Step 7. The two primary readings again, from the raw extract, in R with fixest. Shares no code with steps 1 to 4
# (it takes the six week values and the 11 placed codes from step 2, and nothing else).
suppressMessages({library(data.table); library(haven); library(fixest)})
out <- Sys.getenv("OUT_DIR", "out")
wk10 <- as.numeric(strsplit(gsub("\\[|\\]", "", readLines(file.path(out, "weeks2010.json"), warn = FALSE)), ",")[[1]])
d <- fread(cmd = paste("gzip -dc", shQuote(Sys.getenv("IPUMS_FILE"))), showProgress = FALSE,
           select = c("YEAR","GQ","PERWT","AGE","CLASSWKR","CLASSWKRD","OCC","IND1990","WKSWORK1","WKSWORK2","UHRSWORK","INCWAGE"))
d <- d[AGE >= 16 & AGE <= 64 & GQ != 3 & CLASSWKRD != 29 & WKSWORK2 > 0]
e <- fread(file.path(Sys.getenv("WEBB_DIR"), "exposure_by_occ1990dd_lswt2010.csv"))
o <- as.data.table(zap_labels(read_dta(file.path(Sys.getenv("WEBB_DIR"), "onet_to_occ1990dd.dta"))))
c10 <- unique(o[, .(YEAR = 2010L, OCC = as.integer(occ), occ = as.integer(occ1990dd))])
p <- fread(file.path(out, "codes_placed.tsv")); c10 <- rbind(c10, p[, .(YEAR = 2010L, OCC = census_code_2010, occ = occ1990dd)])
o80 <- as.data.table(zap_labels(read_dta(file.path(Sys.getenv("XWALK_DIR"), "occ1980_occ1990dd.dta"))))
cw <- rbind(c10, o80[, .(YEAR = 1980L, OCC = as.integer(occ), occ = as.integer(occ1990dd))])
d[YEAR == 2010, wk := wk10[WKSWORK2]]; d[YEAR == 1980, wk := as.numeric(WKSWORK1)]
d[, L := PERWT * (UHRSWORK / 35) * (wk / 50)]
d[, inc := as.numeric(INCWAGE)]; d[YEAR == 1980 & INCWAGE == 75000, inc := 112500]
d[, w := fifelse(CLASSWKR == 2 & inc > 0 & UHRSWORK > 0, inc / wk, NA_real_)]
pc <- function(x, q, v = rep(1, length(x))) { k <- order(x); x <- x[k]; s <- cumsum(v[k]) / sum(v) - q
  i <- which(s >= -1e-12)[1]; if (abs(s[i]) < 1e-12) mean(x[i:(i + 1)]) else x[i] }
for (y in c(1980L, 2010L)) { z <- d[YEAR == y & !is.na(w)]; lim <- c(pc(z$w, .01, z$PERWT), pc(z$w, .99, z$PERWT)); d[YEAR == y, w := pmin(pmax(w, lim[1]), lim[2])] }
d[!(UHRSWORK >= 35 & wk >= 40), w := NA]
d <- merge(d, cw, by = c("YEAR", "OCC"))
occ <- d[YEAR == 2010 & !is.na(w), .(wage = weighted.mean(w, L)), by = occ]
s <- merge(occ, e[!is.na(pct_ai)], by.x = "occ", by.y = "occ1990dd")
r <- function(b) { x <- s$wage * exp(-b * s$pct_ai); c(pc(x, .9) / pc(x, .1), pc(x, .99) / pc(x, .9)) }
res <- rbind(data.table(item = "fall_90_10_software_pct", value = 100 * (1 - r(.0011)[1] / r(0)[1])), data.table(item = "fall_90_10_robots_pct", value = 100 * (1 - r(.0028)[1] / r(0)[1])),
             data.table(item = "ratio_99_90_software", value = r(.0011)[2] / r(0)[2]), data.table(item = "ratio_99_90_robots", value = r(.0028)[2] / r(0)[2]))
cl <- d[IND1990 > 0 & IND1990 < 940, .(wage = weighted.mean(w[!is.na(w)], L[!is.na(w)]), L = sum(L)), by = .(YEAR, occ, IND1990)]
m <- merge(cl[YEAR == 1980 & is.finite(wage)], cl[YEAR == 2010 & is.finite(wage)], by = c("occ", "IND1990"), suffixes = c("0", "1"))
m <- merge(m, e[!is.na(pct_ai)], by.x = "occ", by.y = "occ1990dd"); m[, `:=`(y = 100 * log(wage1 / wage0), W = (L0 + L1) / 2)]
wz <- function(x) pmin(pmax(x, pc(x, .01)), pc(x, .99))
for (t in c("software", "robot")) { k <- if (t == "robot") m[IND1990 %between% c(100, 392)] else copy(m); k[, `:=`(y = wz(y), x = get(paste0("pct_", t)))]
  for (u in c("weighted", "no_weights")) { f <- if (u == "weighted") feols(y ~ x | IND1990, k, weights = ~W, cluster = ~IND1990, notes = FALSE) else feols(y ~ x | IND1990, k, cluster = ~IND1990, notes = FALSE)
    res <- rbind(res, data.table(item = paste(t, u, c("coef", "se", "adj_r2", "cells"), sep = "_"), value = c(coef(f)[["x"]], se(f)[["x"]], r2(f, "ar2"), nrow(k)))) } }
fwrite(res[, .(item, value = signif(value, 7))], file.path(out, "independent_check.tsv"), sep = "\t"); print(res)
