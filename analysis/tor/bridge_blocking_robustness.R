# Robustness checks for the within-country bridge-WildChat panel models.
# Re-estimates the baseline and state-block models from bridge_blocking_analysis.R
# under alternative outcomes, samples, and timing.
# Run from the project root: Rscript analysis/tor/bridge_blocking_robustness.R

library(dplyr)
library(readr)
library(fixest)
library(broom)
library(jsonlite)

ROOT <- getwd()
if (basename(ROOT) != "tor") {
  ROOT <- file.path(ROOT, "analysis", "tor")
}
PANEL_PATH <- file.path(ROOT, "country_month_bridge_wildchat_panel.csv")
OUT_CSV <- file.path(ROOT, "bridge_blocking_robustness.csv")
OUT_JSON <- file.path(ROOT, "bridge_blocking_robustness.json")

panel <- read_csv(PANEL_PATH, show_col_types = FALSE) |>
  mutate(
    month = as.Date(month),
    country = factor(country_code),
    month_factor = factor(month)
  ) |>
  arrange(country_code, month) |>
  group_by(country_code) |>
  mutate(log_bridge_users_lag1 = lag(log_bridge_users)) |>
  ungroup()

CONTROLS <- "internet_penetration + population_log"

fit_pair <- function(data, outcome = "log_wildchat_conversations", bridge = "log_bridge_users",
                     label) {
  needed <- c(outcome, bridge, "repression_z", "internet_penetration", "population_log")
  d <- data[complete.cases(data[, needed]), ]
  f_base <- as.formula(paste(outcome, "~", bridge, "+ repression_z +", CONTROLS,
                             "| country + month_factor"))
  f_state <- as.formula(paste(outcome, "~", bridge, "* repression_z * chatgpt_state_blocked +",
                              CONTROLS, "| country + month_factor"))
  base <- feols(f_base, cluster = ~country, data = d)
  out <- tidy(base, conf.int = TRUE) |>
    filter(term == bridge) |>
    mutate(model = "baseline", term = "bridge")
  if (any(d$chatgpt_state_blocked == 1)) {
    state <- feols(f_state, cluster = ~country, data = d)
    st <- tidy(state, conf.int = TRUE) |>
      filter(term == paste0(bridge, ":chatgpt_state_blocked")) |>
      mutate(model = "state_block", term = "bridge_x_state_blocked")
    out <- bind_rows(out, st)
  }
  out |>
    mutate(
      check = label,
      n_obs = nobs(base),
      n_countries = n_distinct(d$country_code)
    ) |>
    select(check, model, term, estimate, std.error, conf.low, conf.high, p.value, n_obs, n_countries)
}

results <- bind_rows(
  fit_pair(panel, label = "Main specification"),
  fit_pair(panel, outcome = "log_wildchat_conversations_per_million",
           bridge = "log_bridge_users_per_million", label = "Per-capita outcome and bridge"),
  fit_pair(filter(panel, month > as.Date("2023-04-01")), label = "Drop April 2023 (partial month)"),
  fit_pair(panel, bridge = "log_bridge_users_lag1", label = "Bridge lagged one month"),
  fit_pair(filter(panel, !country_code %in% c("ru", "hk")), label = "Exclude Russia and Hong Kong"),
  fit_pair(filter(panel, country_code != "cn"), label = "Exclude China")
)

write_csv(results, OUT_CSV)
write_json(results, OUT_JSON, pretty = TRUE, digits = 6)

# --- Full coefficient tables for the paper's robustness table ---------------
# Same models as fit_pair(), but keeping every term and the fit statistics.
fit_full <- function(data, outcome = "log_wildchat_conversations", bridge = "log_bridge_users",
                     label) {
  needed <- c(outcome, bridge, "repression_z", "internet_penetration", "population_log")
  d <- data[complete.cases(data[, needed]), ]
  d$bridge_var <- d[[bridge]]
  f_base <- as.formula(paste(outcome, "~ bridge_var + repression_z +", CONTROLS,
                             "| country + month_factor"))
  f_state <- as.formula(paste(outcome, "~ bridge_var * repression_z * chatgpt_state_blocked +",
                              CONTROLS, "| country + month_factor"))
  f_rep <- as.formula(paste(outcome, "~ bridge_var * repression_z +", CONTROLS,
                            "| country + month_factor"))
  mods <- list(baseline = feols(f_base, cluster = ~country, data = d),
               repression = feols(f_rep, cluster = ~country, data = d))
  if (any(d$chatgpt_state_blocked == 1)) {
    mods$state_block <- feols(f_state, cluster = ~country, data = d)
  }
  bind_rows(lapply(names(mods), function(m) {
    tidy(mods[[m]], conf.int = TRUE) |>
      mutate(
        check = label, model = m,
        n_obs = nobs(mods[[m]]),
        n_countries = n_distinct(d$country_code),
        r2_within = unname(fitstat(mods[[m]], "wr2")[[1]])
      )
  })) |>
    select(check, model, term, estimate, std.error, conf.low, conf.high, p.value,
           n_obs, n_countries, r2_within)
}

full_results <- bind_rows(
  fit_full(panel, label = "Main specification"),
  fit_full(panel, outcome = "log_wildchat_conversations_per_million",
           bridge = "log_bridge_users_per_million", label = "Per-capita outcome and bridge"),
  fit_full(filter(panel, month > as.Date("2023-04-01")), label = "Drop April 2023 (partial month)"),
  fit_full(panel, bridge = "log_bridge_users_lag1", label = "Bridge lagged one month"),
  fit_full(filter(panel, !country_code %in% c("ru", "hk")), label = "Exclude Russia and Hong Kong"),
  fit_full(filter(panel, country_code != "cn"), label = "Exclude China")
)
write_csv(full_results, file.path(ROOT, "bridge_blocking_robustness_full.csv"))
print(results |> mutate(across(where(is.numeric), ~ round(.x, 3))), width = 200)

# --- Separating state blocking from OpenAI vendor exclusion -----------------
# OpenAI has never served these regions; the exclusion is constant over the
# WildChat window, so only its interaction with bridge usage is identified.
# Regions absent from OpenAI's supported countries and territories list
# (https://developers.openai.com/api/docs/supported-countries, read 2026-12-14):
# China Mainland, Hong Kong SAR, Macao SAR, Russia, Iran, North Korea, Belarus,
# Cuba, Syria, Venezuela. Afghanistan, Myanmar and Yemen are on the list.
OPENAI_EXCLUDED <- c("cn", "hk", "mo", "ru", "ir", "kp", "by", "cu", "sy", "ve")
vendor_panel <- panel |>
  mutate(openai_excluded = as.integer(country_code %in% OPENAI_EXCLUDED)) |>
  filter(complete.cases(log_wildchat_conversations, log_bridge_users, repression_z,
                        internet_penetration, population_log))
vendor_model <- feols(
  log_wildchat_conversations ~ log_bridge_users + log_bridge_users:repression_z +
    log_bridge_users:chatgpt_state_blocked + log_bridge_users:openai_excluded +
    repression_z + internet_penetration + population_log | country + month_factor,
  cluster = ~country,
  data = vendor_panel
)
vendor_terms <- tidy(vendor_model, conf.int = TRUE) |>
  mutate(
    check = "State block vs. OpenAI exclusion",
    model = "vendor_split",
    n_obs = nobs(vendor_model),
    n_countries = n_distinct(vendor_panel$country_code),
    r2_within = unname(fitstat(vendor_model, "wr2")[[1]]),
    excluded_countries_in_sample = paste(sort(unique(vendor_panel$country_code[vendor_panel$openai_excluded == 1])), collapse = ",")
  )
write_csv(vendor_terms, file.path(ROOT, "bridge_blocking_vendor_split.csv"))
print(vendor_terms |> mutate(across(where(is.numeric), ~ round(.x, 3))), width = 200)

# --- Single-country placebo (permutation) check ------------------------------
# The state-block slope shift is identified by one country, so country-clustered
# standard errors are unreliable (one treated cluster). Instead, assign the
# slope-shift dummy to each country in turn, re-estimate the state-block model
# (column 9 of the main table), and locate China Mainland among the 102
# single-country slope shifts.
placebo <- bind_rows(lapply(sort(unique(vendor_panel$country_code)), function(cc) {
  d <- vendor_panel |> mutate(placebo_unit = as.integer(country_code == cc))
  m <- feols(
    log_wildchat_conversations ~ log_bridge_users + log_bridge_users:repression_z +
      log_bridge_users:placebo_unit + repression_z + internet_penetration +
      population_log | country + month_factor,
    cluster = ~country, data = d
  )
  tt <- tidy(m) |> filter(term == "log_bridge_users:placebo_unit")
  if (nrow(tt) == 0) return(NULL)
  tibble(country_code = cc, estimate = tt$estimate, std.error = tt$std.error,
         statistic = tt$statistic,
         bridge_sd_within = sd(d$log_bridge_users[d$country_code == cc]),
         n_months = sum(d$country_code == cc))
}))
cn_row <- placebo |> filter(country_code == "cn")
placebo_summary <- list(
  n_countries = nrow(placebo),
  cn_estimate = cn_row$estimate,
  cn_rank_estimate = sum(placebo$estimate >= cn_row$estimate),
  cn_rank_abs_estimate = sum(abs(placebo$estimate) >= abs(cn_row$estimate)),
  cn_rank_t = sum(placebo$statistic >= cn_row$statistic),
  p_one_sided_estimate = mean(placebo$estimate >= cn_row$estimate),
  p_two_sided_abs_estimate = mean(abs(placebo$estimate) >= abs(cn_row$estimate)),
  p_one_sided_t = mean(placebo$statistic >= cn_row$statistic)
)
write_csv(placebo |> arrange(desc(estimate)), file.path(ROOT, "bridge_state_block_placebo.csv"))
write_json(placebo_summary, file.path(ROOT, "bridge_state_block_placebo.json"), pretty = TRUE,
           auto_unbox = TRUE, digits = 6)
print(placebo |> arrange(desc(estimate)) |> head(10))
print(placebo_summary)
