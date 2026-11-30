# Writes the Rotterdam breast-cancer cohort from the R package 'survival' to
# rotterdam.csv, the input of plasmode_meta.py. The file holds individual
# records and is not part of this repository (see .gitignore).
#
# Run: Rscript export_rotterdam.R
suppressMessages(library(survival))
write.csv(survival::rotterdam, "rotterdam.csv", row.names = FALSE)
