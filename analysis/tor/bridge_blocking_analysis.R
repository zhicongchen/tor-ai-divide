library(dplyr)
library(readr)
library(tidyr)
library(jsonlite)
library(fixest)
library(broom)

# Run from the project root or from analysis/tor/.
ROOT <- getwd()
if (basename(ROOT) != "tor") {
  ROOT <- file.path(ROOT, "analysis", "tor")
}

PANEL_PATH <- file.path(ROOT, "country_month_bridge_wildchat_panel.csv")
QUALITY_PATH <- file.path(ROOT, "panel_data_quality.json")
OUT_RESULTS <- file.path(ROOT, "bridge_blocking_results.json")
OUT_TABLE <- file.path(ROOT, "bridge_blocking_regression_tables.tex")

read_panel <- function() {
  if (!file.exists(PANEL_PATH)) {
    stop("Missing ", PANEL_PATH, ". Run python analysis/tor/bridge_blocking_processing.py first.")
  }
  read_csv(PANEL_PATH, show_col_types = FALSE) |>
    mutate(
      month = as.Date(month),
      country = factor(country_code),
      month_factor = factor(month),
      subgroup = factor(
        subgroup,
        levels = c(
          "State-blocked",
          "High repression, not state-blocked",
          "Low repression, not state-blocked"
        )
      )
    )
}

tidy_model <- function(model, model_name) {
  tidy(model, conf.int = TRUE) |>
    mutate(model = model_name, .before = 1)
}

fit_models <- function(panel) {
  model_panel <- panel |>
    filter(
      complete.cases(
        log_wildchat_conversations,
        log_bridge_users,
        repression_z,
        internet_penetration,
        population_log
      )
    )

  baseline <- feols(
    log_wildchat_conversations ~ log_bridge_users + repression_z +
      internet_penetration + population_log | country + month_factor,
    cluster = ~country,
    data = model_panel
  )

  interaction <- feols(
    log_wildchat_conversations ~ log_bridge_users * repression_z +
      internet_penetration + population_log | country + month_factor,
    cluster = ~country,
    data = model_panel
  )

  state_interaction <- tryCatch(
    feols(
      log_wildchat_conversations ~ log_bridge_users * repression_z * chatgpt_state_blocked +
        internet_penetration + population_log | country + month_factor,
      cluster = ~country,
      data = model_panel
    ),
    error = function(e) {
      message("State-block interaction skipped: ", conditionMessage(e))
      NULL
    }
  )

  subgroup_models <- list()
  for (sg in levels(model_panel$subgroup)) {
    sg_data <- filter(model_panel, subgroup == sg)
    if (nrow(sg_data) >= 10 && n_distinct(sg_data$country_code) >= 1) {
      subgroup_models[[sg]] <- tryCatch(
        feols(
          log_wildchat_conversations ~ log_bridge_users + internet_penetration + population_log |
            country + month_factor,
          cluster = ~country,
          data = sg_data
        ),
        error = function(e) {
          message("Subgroup skipped (", sg, "): ", conditionMessage(e))
          NULL
        }
      )
    }
  }

  list(
    model_panel = model_panel,
    baseline = baseline,
    interaction = interaction,
    state_interaction = state_interaction,
    subgroup_models = subgroup_models
  )
}

collect_coefficients <- function(models) {
  bind_rows(
    tidy_model(models$baseline, "baseline"),
    tidy_model(models$interaction, "bridge_x_repression"),
    if (!is.null(models$state_interaction)) {
      tidy_model(models$state_interaction, "state_block_interaction")
    }
  )
}

collect_subgroup_coefficients <- function(models) {
  bind_rows(lapply(names(models$subgroup_models), function(sg) {
    model <- models$subgroup_models[[sg]]
    if (is.null(model)) return(NULL)
    tidy_model(model, sg) |> mutate(subgroup = sg)
  }))
}

write_outputs <- function(panel, models, coefficients, subgroup_coefficients) {
  quality <- if (file.exists(QUALITY_PATH)) fromJSON(QUALITY_PATH) else list()
  summary <- list(
    data_quality = quality,
    analysis_sample = list(
      rows = nrow(models$model_panel),
      countries = n_distinct(models$model_panel$country_code),
      month_min = as.character(min(models$model_panel$month)),
      month_max = as.character(max(models$model_panel$month))
    ),
    coefficients = coefficients,
    subgroup_coefficients = subgroup_coefficients
  )
  write_json(summary, OUT_RESULTS, pretty = TRUE, auto_unbox = TRUE, digits = NA)

  model_list <- list(
    "Baseline" = models$baseline,
    "Bridge x repression" = models$interaction
  )
  if (!is.null(models$state_interaction)) {
    model_list[["State-block interaction"]] <- models$state_interaction
  }

  tex <- etable(
    model_list,
    tex = TRUE,
    dict = c(
      log_bridge_users = "Log bridge users",
      repression_z = "Repression score (standardized)",
      chatgpt_state_blocked = "ChatGPT state-blocked",
      internet_penetration = "Internet penetration",
      population_log = "Population (log)"
    )
  )
  writeLines(tex, OUT_TABLE)
}

main <- function() {
  panel <- read_panel()
  models <- fit_models(panel)
  coefficients <- collect_coefficients(models)
  subgroup_coefficients <- collect_subgroup_coefficients(models)
  write_outputs(panel, models, coefficients, subgroup_coefficients)
  print(list(
    panel_rows = nrow(panel),
    panel_countries = n_distinct(panel$country_code),
    model_rows = nrow(models$model_panel),
    model_countries = n_distinct(models$model_panel$country_code)
  ))
}

main()
