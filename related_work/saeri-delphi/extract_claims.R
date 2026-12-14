# Saeri et al. (2026), Delphi study: the panel's severity distributions as claims.
#
# Reads the OSF snapshot (sources/saeri-2026-delphi-ai-risks-data/data-and-code.zip, element
# `severity_aggregate` of safe_for_osf/delphi_snapshot.rds) and writes one claim per MIT subdomain
# x scenario x severity level: 24 x 2 x 5 = 240 files, claims/saeri-delphi/saeri-delphi-101.yaml
# to -340.yaml. IDs follow from the data: 100 + (risk_number - 1) * 10 + scenario (0 bau, 5 pm)
# + level (1 negligible ... 5 catastrophic), so a rerun rewrites the same files.
#
# Only the rds is unpacked, into a temporary folder; none of the archive's R code or .Rprofile
# runs. Run from the repository root through `datalad run` (decided 2026-12-14):
#
#   datalad run -m "Extract Saeri et al.'s severity distributions as claims" \
#     --input sources/saeri-2026-delphi-ai-risks-data/data-and-code.zip \
#     --output claims/saeri-delphi \
#     "Rscript --vanilla related_work/saeri-delphi/extract_claims.R"
#
# The two claims from the paper itself (001, 002: what the levels mean) are written by hand.

zip <- "sources/saeri-2026-delphi-ai-risks-data/data-and-code.zip"
member <- "safe_for_osf/delphi_snapshot.rds"
out <- "claims/saeri-delphi"

tmp <- tempfile("saeri")
dir.create(tmp)
utils::unzip(zip, files = member, exdir = tmp)
x <- readRDS(file.path(tmp, member))
unlink(tmp, recursive = TRUE)

risks <- as.data.frame(x$meta$risks)
sev <- as.data.frame(x$severity_aggregate)
levels <- c("negligible", "minor", "substantial", "severe", "catastrophic")
scenarios <- c(bau = "business as usual (no additional AI-specific risk mitigations)",
               pm = "pragmatic mitigations")
stopifnot(nrow(sev) == nrow(risks) * length(scenarios) * length(levels),
          setequal(sev$level, levels), setequal(sev$scenario, names(scenarios)))

q <- function(s) paste0("'", gsub("'", "''", s), "'")  # YAML single-quoted string

dir.create(out, showWarnings = FALSE)
n <- 0
for (i in seq_len(nrow(sev))) {
  r <- sev[i, ]
  k <- risks[risks$risk_number == r$risk_number, ]
  id <- sprintf("saeri-delphi-%03d", 100 + (r$risk_number - 1) * 10 +
                  (if (r$scenario == "pm") 5 else 0) + match(r$level, levels))
  tax <- k$taxonomy_id
  lines <- c(
    paste0("id: ", id),
    "risk: saeri-delphi",
    "claim_type: estimate",
    "source: saeri-2026-delphi-ai-risks-data",
    "locator:",
    paste0("  table: ", q(sprintf(
      "%s, element severity_aggregate: risk_number %d (subdomain %s), scenario %s, level %s; columns pct, pct_ci_lower, pct_ci_upper",
      member, r$risk_number, tax, r$scenario, r$level))),
    paste0("quote: ", r$level),
    "quantity: severity_level_probability",
    paste0("description: ", q(sprintf(
      "The expert panel's mean probability that harm from MIT subdomain %s (%s) reaches the '%s' severity level between late 2025 and late 2030, under %s.",
      tax, k$name, r$level, scenarios[[r$scenario]]))),
    "value:",
    "  interval:",
    sprintf("    low: %s", format(r$pct_ci_lower)),
    sprintf("    mid: %s", format(r$pct)),
    sprintf("    high: %s", format(r$pct_ci_upper)),
    "    kind: ci95",
    "units: percent (mean across experts of their probability for this level)",
    "geography: global",
    "time_window:",
    "  start: 2025",
    "  end: 2030",
    "  per: period",
    "counterfactual: unspecified",
    paste0("conditions: ", q(paste0(
      "Scenario: ", scenarios[[r$scenario]], ". Interval: bootstrap 95% CI of the panel mean. ",
      "Each severity level spans several areas of harm at once, so it is not a death toll ",
      "(claims saeri-delphi-001, -002)."))),
    "evidence_type: expert-forecast",
    "evidence_basis: expert-judgement",
    "tags:",
    paste0("- subdomain/", gsub(".", "-", tax, fixed = TRUE)),
    paste0("- scenario/", r$scenario),
    paste0("- level/", r$level),
    paste0("notes: ", q(paste0(
      "Level name quoted (a data file has no prose). Value read by ",
      "related_work/saeri-delphi/extract_claims.R, not by hand."))),
    "extracted_by: Script related_work/saeri-delphi/extract_claims.R (written by Claude Code, Opus 5.5), for review",
    "extracted_on: '2026-12-14'"
  )
  writeLines(lines, file.path(out, paste0(id, ".yaml")))
  n <- n + 1
}
cat(sprintf("wrote %d claims to %s\n", n, out))
