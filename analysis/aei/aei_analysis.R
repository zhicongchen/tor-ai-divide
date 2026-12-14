# Anthropic Economic Index (AEI) complement to the Tor bridge / WildChat analysis.
#
# Input:  analysis/aei/aei_country_cross_section.csv (from aei_processing.py)
# Output: aei_results.json, aei_regression_tables.tex,
#         aei_bridge_claude_scatter.png, aei_wildchat_coverage_scatter.png
#
# Run from the project root or from analysis/aei/:
#   Rscript analysis/aei/aei_analysis.R

suppressPackageStartupMessages({
  library(dplyr)
  library(readr)
  library(tidyr)
  library(ggplot2)
  library(jsonlite)
  library(fixest)
  library(broom)
})

ROOT <- getwd()
if (basename(ROOT) != "aei") ROOT <- file.path(ROOT, "analysis", "aei")

CS_PATH <- file.path(ROOT, "aei_country_cross_section.csv")
QUALITY_PATH <- file.path(ROOT, "aei_quality.json")
OUT_RESULTS <- file.path(ROOT, "aei_results.json")
OUT_TABLE <- file.path(ROOT, "aei_regression_tables.tex")

# Categorical slots 1-3 of the validated reference palette (blue, orange, aqua).
COL_BLUE <- "#257de0"
COL_ORANGE <- "#f47230"
COL_AQUA <- "#00b894"
INK_SECONDARY <- "#5f5f5f"

theme_set(
  theme_minimal(base_size = 12) +
    theme(
      panel.grid.minor = element_blank(),
      panel.grid.major = element_line(color = "grey90", linewidth = 0.3),
      axis.title = element_text(size = 10),
      legend.position = "bottom",
      legend.title = element_text(size = 9),
      legend.text = element_text(size = 9),
      legend.key.size = unit(0.8, "lines"),
      legend.margin = margin(0, 0, 0, 0),
      legend.box.spacing = unit(2, "pt")
    )
)

CONTROLS <- "internet_penetration + population_log"

DICT <- c(
  log_bridge_users_per_million = "Log bridge users per million",
  log_bridge_users_per_million_wc_window = "Log bridge users per million (2023-24)",
  repression_z = "Repression score (standardized)",
  internet_penetration = "Internet penetration",
  population_log = "Population (log)",
  log_aei_usage_index = "Log Claude usage index (AEI)",
  claude_unsupported = "Claude unsupported region",
  log_aei_usage_index_lab = "Log Claude usage index",
  log_wildchat_per_million = "Log WildChat conv. per million",
  aei_published = "Published in AEI",
  wildchat_observed = "Observed in WildChat",
  income_group = "Income group"
)

read_cs <- function() {
  if (!file.exists(CS_PATH)) stop("Missing ", CS_PATH, ". Run python analysis/aei/aei_processing.py first.")
  read_csv(CS_PATH, show_col_types = FALSE) |>
    mutate(
      freedom_status = factor(freedom_status, levels = c("F", "PF", "NF"),
                              labels = c("Free", "Partly free", "Not free")),
      claude_access = factor(ifelse(claude_unsupported == 1, "Claude unsupported", "Claude supported"),
                             levels = c("Claude supported", "Claude unsupported"))
    )
}

has_covariates <- function(d) {
  d |> filter(complete.cases(log_bridge_users_per_million, repression_z, internet_penetration, population_log))
}

f <- function(lhs, rhs, fe = NULL) {
  as.formula(paste(lhs, "~", rhs, if (!is.null(fe)) paste("|", fe) else ""))
}

fit_models <- function(cs) {
  base <- has_covariates(cs)

  # Sample A: Claude-supported countries published in AEI.
  claude_sample <- base |> filter(claude_unsupported == 0, aei_published == 1, !is.na(log_aei_usage_index))

  claude <- list(
    "(1) Claude" = feols(f("log_aei_usage_index", paste("log_bridge_users_per_million +", CONTROLS)),
                         data = claude_sample, vcov = "hetero"),
    "(2) Claude" = feols(f("log_aei_usage_index", paste("log_bridge_users_per_million + repression_z +", CONTROLS)),
                         data = claude_sample, vcov = "hetero"),
    "(3) Claude" = feols(f("log_aei_usage_index", paste("log_bridge_users_per_million * repression_z +", CONTROLS)),
                         data = claude_sample, vcov = "hetero"),
    "(4) Claude" = feols(f("log_aei_usage_index", paste("log_bridge_users_per_million * repression_z +", CONTROLS), "income_group"),
                         data = claude_sample |> filter(!is.na(income_group)), vcov = "hetero")
  )

  # Same specification for WildChat on the identical country sample, so the
  # bridge coefficients are directly comparable across platforms.
  wildchat_same <- list(
    "(5) WildChat" = feols(f("log_wildchat_per_million", paste("log_bridge_users_per_million * repression_z +", CONTROLS)),
                           data = claude_sample, vcov = "hetero"),
    "(6) WildChat" = feols(f("log_wildchat_per_million", paste("log_aei_usage_index + log_bridge_users_per_million * repression_z +", CONTROLS)),
                           data = claude_sample, vcov = "hetero")
  )

  # Sample B: all countries with covariates (supported + unsupported). WildChat
  # observes unsupported regions; AEI cannot.
  all_sample <- base
  wildchat_all <- feols(
    f("log_wildchat_per_million", paste("log_bridge_users_per_million * claude_unsupported + repression_z +", CONTROLS)),
    data = all_sample, vcov = "hetero"
  )

  # Robustness: period-matched bridge measure (Apr 2023-Apr 2024) for the
  # WildChat outcomes, which are observed in that window rather than in 2026.
  robustness <- list(
    "(5r) WildChat, bridge 2023-24" = feols(
      f("log_wildchat_per_million", paste("log_bridge_users_per_million_wc_window * repression_z +", CONTROLS)),
      data = claude_sample, vcov = "hetero"),
    "(6r) WildChat, bridge 2023-24" = feols(
      f("log_wildchat_per_million", paste("log_aei_usage_index + log_bridge_users_per_million_wc_window * repression_z +", CONTROLS)),
      data = claude_sample, vcov = "hetero"),
    "(7r) WildChat all, bridge 2023-24" = feols(
      f("log_wildchat_per_million", paste("log_bridge_users_per_million_wc_window * claude_unsupported + repression_z +", CONTROLS)),
      data = all_sample, vcov = "hetero")
  )

  # Coverage (linear probability) models among supported countries.
  supported <- base |> filter(claude_unsupported == 0)
  coverage <- list(
    "Published in AEI" = feols(f("aei_published", paste("log_bridge_users_per_million + repression_z +", CONTROLS)),
                               data = supported, vcov = "hetero"),
    "Observed in WildChat" = feols(f("wildchat_observed", paste("log_bridge_users_per_million + repression_z +", CONTROLS)),
                                   data = supported, vcov = "hetero")
  )

  # Usage composition among Claude-supported published countries.
  composition_outcomes <- c(
    aei_use_case_work_pct = "Work use (%)",
    aei_use_case_personal_pct = "Personal use (%)",
    aei_use_case_coursework_pct = "Coursework use (%)",
    aei_req_emotional_support_pct = "Emotional support requests (%)",
    aei_req_cybersecurity_pct = "Cybersecurity requests (%)"
  )
  composition <- lapply(names(composition_outcomes), function(y) {
    d <- claude_sample |> filter(!is.na(.data[[y]]))
    feols(f(y, paste("log_bridge_users_per_million + repression_z +", CONTROLS)), data = d, vcov = "hetero")
  })
  names(composition) <- unname(composition_outcomes)

  list(
    claude_sample = claude_sample,
    all_sample = all_sample,
    supported = supported,
    claude = claude,
    wildchat_same = wildchat_same,
    wildchat_all = wildchat_all,
    robustness = robustness,
    coverage = coverage,
    composition = composition
  )
}

tidy_list <- function(models, group) {
  bind_rows(lapply(names(models), function(nm) {
    m <- models[[nm]]
    tidy(m, conf.int = TRUE) |>
      mutate(model = nm, group = group, nobs = nobs(m), r2 = unname(r2(m, "r2")), .before = 1)
  }))
}

coverage_crosstab <- function(cs) {
  cs |>
    filter(!is.na(population)) |>
    group_by(claude_access) |>
    summarise(
      countries = n(),
      observed_in_wildchat = sum(wildchat_observed),
      published_in_aei = sum(aei_published),
      wildchat_conversations = sum(wildchat_conversations),
      bridge_users = sum(bridge_users),
      .groups = "drop"
    ) |>
    mutate(
      wildchat_share = wildchat_conversations / sum(wildchat_conversations),
      bridge_share = bridge_users / sum(bridge_users)
    )
}

plot_bridge_claude <- function(claude_sample, out_file) {
  d <- claude_sample |> filter(!is.na(freedom_status))
  label_codes <- c("us", "sg", "au", "il", "gb", "in", "br", "tr", "eg", "sa", "ae", "vn", "kz", "ua", "de", "jp", "kr", "ng", "pk", "id", "th")
  labs_d <- d |> filter(country_code %in% label_codes) |> mutate(lab = toupper(iso3))
  p <- ggplot(d, aes(log_bridge_users_per_million, aei_usage_per_capita_index)) +
    geom_smooth(method = "lm", formula = y ~ x, se = TRUE, color = "grey35", fill = "grey85", linewidth = 0.6) +
    geom_point(aes(color = freedom_status, shape = freedom_status), size = 1.8, stroke = 0.5, alpha = 0.9) +
    geom_text(data = labs_d, aes(label = lab), size = 2.4, color = INK_SECONDARY, vjust = -0.9, check_overlap = TRUE) +
    scale_y_log10(breaks = c(0.1, 0.25, 0.5, 1, 2, 4)) +
    scale_color_manual(values = c("Free" = COL_BLUE, "Partly free" = COL_ORANGE, "Not free" = COL_AQUA)) +
    scale_shape_manual(values = c("Free" = 16, "Partly free" = 17, "Not free" = 15)) +
    labs(
      x = "Tor bridge users per million, Apr-May 2026 (log(1 + x))",
      y = "Claude usage per capita index\n(AEI, log scale)",
      color = "Freedom House status", shape = "Freedom House status"
    )
  ggsave(file.path(ROOT, out_file), p, width = 5, height = 2.6, dpi = 300, bg = "white")
}

plot_wildchat_coverage <- function(cs, out_file) {
  d <- cs |> filter(!is.na(population), population >= 1e6, wildchat_observed == 1)
  labs_d <- d |> filter(claude_unsupported == 1) |> mutate(lab = toupper(iso3))
  p <- ggplot(d, aes(log_bridge_users_per_million_wc_window, log_wildchat_per_million)) +
    geom_point(aes(color = claude_access, shape = claude_access), size = 1.8, stroke = 0.5, alpha = 0.9) +
    geom_text(data = labs_d, aes(label = lab), size = 2.4, color = "grey15", vjust = -0.9, check_overlap = TRUE) +
    scale_y_continuous(expand = expansion(mult = c(0.05, 0.1))) +
    scale_color_manual(values = c("Claude supported" = COL_BLUE, "Claude unsupported" = COL_ORANGE),
                       labels = c("Claude supported", "Claude unsupported (absent from AEI)")) +
    scale_shape_manual(values = c("Claude supported" = 16, "Claude unsupported" = 17),
                       labels = c("Claude supported", "Claude unsupported (absent from AEI)")) +
    labs(
      x = "Tor bridge users per million, Apr 2023-Apr 2024 (log(1 + x))",
      y = "WildChat conversations per\nmillion (log(1 + x))",
      color = NULL, shape = NULL
    )
  ggsave(file.path(ROOT, out_file), p, width = 5, height = 2.6, dpi = 300, bg = "white")
}

write_outputs <- function(cs, models, coefficients, crosstab) {
  quality <- if (file.exists(QUALITY_PATH)) fromJSON(QUALITY_PATH) else list()
  cor_vars <- c("log_aei_usage_index", "log_wildchat_per_million", "log_bridge_users_per_million",
                "log_bridge_users_per_million_wc_window", "repression_z", "internet_penetration")
  cors <- cor(models$claude_sample[, cor_vars], use = "pairwise.complete.obs")
  summary <- list(
    data_quality = quality,
    samples = list(
      claude_supported_published = list(
        countries = nrow(models$claude_sample),
        wildchat_observed = sum(models$claude_sample$wildchat_observed)
      ),
      all_with_covariates = list(
        countries = nrow(models$all_sample),
        unsupported = sum(models$all_sample$claude_unsupported)
      ),
      supported_with_covariates = nrow(models$supported)
    ),
    coverage_crosstab = crosstab,
    correlations_claude_sample = as.data.frame(cors) |> tibble::rownames_to_column("variable"),
    coefficients = coefficients
  )
  write_json(summary, OUT_RESULTS, pretty = TRUE, auto_unbox = TRUE, digits = NA)

  tex_main <- etable(
    c(models$claude, models$wildchat_same),
    tex = TRUE, dict = DICT,
    title = "Tor bridge usage and Claude (AEI) vs. WildChat usage, Claude-supported countries",
    label = "tab:aei_main"
  )
  tex_all <- etable(
    c(list("(7) WildChat, all" = models$wildchat_all), models$coverage),
    tex = TRUE, dict = DICT,
    title = "WildChat activity in Claude-unsupported regions and coverage models",
    label = "tab:aei_coverage"
  )
  tex_comp <- etable(
    models$composition,
    tex = TRUE, dict = DICT,
    title = "Claude usage composition (AEI), Claude-supported countries",
    label = "tab:aei_composition"
  )
  tex_rob <- etable(
    models$robustness,
    tex = TRUE, dict = DICT,
    title = "Robustness: WildChat models with period-matched (Apr 2023-Apr 2024) bridge usage",
    label = "tab:aei_robustness"
  )
  writeLines(c(tex_main, "", tex_all, "", tex_comp, "", tex_rob), OUT_TABLE)
}

main <- function() {
  cs <- read_cs()
  models <- fit_models(cs)
  coefficients <- bind_rows(
    tidy_list(models$claude, "claude_main"),
    tidy_list(models$wildchat_same, "wildchat_same_sample"),
    tidy_list(list("WildChat, all countries" = models$wildchat_all), "wildchat_all"),
    tidy_list(models$robustness, "robustness_period_matched_bridge"),
    tidy_list(models$coverage, "coverage"),
    tidy_list(models$composition, "composition")
  )
  crosstab <- coverage_crosstab(cs)
  plot_bridge_claude(models$claude_sample, "aei_bridge_claude_scatter.png")
  plot_wildchat_coverage(cs, "aei_wildchat_coverage_scatter.png")
  write_outputs(cs, models, coefficients, crosstab)

  print(crosstab)
  print(etable(c(models$claude, models$wildchat_same), dict = DICT))
  print(etable(c(list("WildChat all" = models$wildchat_all), models$coverage), dict = DICT))
  print(etable(models$composition, dict = DICT))
}

main()
