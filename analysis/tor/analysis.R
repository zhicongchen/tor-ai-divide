# AI Adoption and Tor Usage: WildChat Country-Panel Analysis
# Converted from the former report-style workflow to a plain R analysis script.

# ---- setup ----
knitr::opts_chunk$set(
  echo = FALSE,
  warning = FALSE,
  message = FALSE,
  fig.align = "center"
)

library(dplyr)
library(readr)
library(tidyr)
library(ggplot2)
library(stringr)
library(knitr)
library(scales)
library(fixest)
library(broom)
library(jsonlite)
library(readxl)
library(lme4)
library(broom.mixed)

read_csv <- function(file, ..., skip = 0, show_col_types = TRUE) {
  out <- utils::read.csv(file, skip = skip, check.names = FALSE, stringsAsFactors = FALSE)
  names(out) <- sub("^\ufeff", "", names(out), useBytes = TRUE)
  tibble::as_tibble(
    out,
    .name_repair = "unique"
  )
}

write_csv <- function(x, file, ...) {
  utils::write.csv(x, file, row.names = FALSE, na = "")
}

# ---- helper-functions ----
term_dict <- c(
  log_conversations = "Log WildChat conversations",
  l_log_conversations = "Lagged log WildChat conversations",
  conversations_thousands = "WildChat conversations (thousands)",
  log_tor_users = "Log Tor users",
  l_log_tor_users = "Lagged log Tor users",
  tor_related_share = "Tor-related share",
  digital_rights_related_share = "Digital-rights-related share",
  drug_markets_related_share = "Drug-markets-related share",
  mental_health_share = "Mental-health share",
  substance_use_share = "Substance-use share",
  mean_turns = "Mean turns",
  english_share = "English-share control",
  chinese_share = "Chinese-share control",
  freedom_statusPF = "Freedom status: Partly Free",
  freedom_statusNF = "Freedom status: Not Free",
  internet_users_pct = "Internet penetration",
  population_log = "Population (log)",
  openness = "Economic openness"
)

term_dict <- c(
  term_dict,
  repression_score = "Repression score",
  repression_z = "Repression score (standardized)",
  `log_conversations:repression_z` = "Log WildChat conversations x repression",
  `log_conversations:freedom_statusPF` = "Log WildChat conversations x Partly Free",
  `log_conversations:freedom_statusNF` = "Log WildChat conversations x Not Free",
  `log_tor_users:repression_z` = "Log Tor users x repression",
  `l_log_tor_users:repression_z` = "Lagged log Tor users x repression",
  `log_tor_users:freedom_statusPF` = "Log Tor users x Partly Free",
  `log_tor_users:freedom_statusNF` = "Log Tor users x Not Free"
)

# Run from the project root or from analysis/tor/.
analysis_data_dir <- if (basename(getwd()) == "tor") "." else file.path("analysis", "tor")
processed_data_dir <- analysis_data_dir
raw_covariate_dir <- NULL
figures_dir <- analysis_data_dir

dir.create(figures_dir, showWarnings = FALSE, recursive = TRUE)

normalize_key <- function(x) {
  x |>
    as.character() |>
    iconv(to = "ASCII//TRANSLIT") |>
    tolower() |>
    str_replace_all("&", "and") |>
    str_replace_all("[^a-z0-9]+", "")
}

existing_path <- function(...) {
  candidates <- c(...)
  hit <- candidates[file.exists(candidates)][1]
  if (is.na(hit)) {
    stop("None of these files exist: ", paste(candidates, collapse = ", "))
  }
  hit
}

raw_covariate_dir <- existing_path(
  file.path(analysis_data_dir, "..", "..", "local", "rawdata", "country_covariates")
)

load_tor_wildchat_panel <- function(data_dir = analysis_data_dir) {
  panel_path <- file.path(data_dir, "country_month_panel_data.csv")

  if (!file.exists(panel_path)) {
    stop("Missing country_month_panel_data.csv. Rebuild the analysis panel first.")
  }

  read_csv(panel_path, show_col_types = FALSE) |>
    mutate(
      tor_related_share = privacy_share,
      digital_rights_related_share = privacy_share,
      drug_markets_related_share = drug_market_share,
      month = as.Date(paste0(month, "-01")),
      year = as.integer(format(month, "%Y")),
      country = factor(country_code),
      month_factor = factor(month),
      conversations_thousands = n_conversations / 1000,
      across(
        c(
          tor_related_share,
          digital_rights_related_share,
          drug_markets_related_share,
          mental_health_share,
          substance_use_share
        ),
        ~ replace_na(.x, 0)
      )
    ) |>
    arrange(country_code, month) |>
    group_by(country_code) |>
    mutate(
      l_log_conversations = lag(log_conversations),
      l_log_tor_users = lag(log_tor_users)
    ) |>
    ungroup()
}

read_wb_indicator <- function(path, value_name) {
  read_csv(path, skip = 4, show_col_types = FALSE) |>
    rename(
      country_name_wb = `Country Name`,
      iso3 = `Country Code`
    ) |>
    select(country_name_wb, iso3, `2023`, `2024`) |>
    pivot_longer(
      cols = c(`2023`, `2024`),
      names_to = "year",
      values_to = value_name
    ) |>
    mutate(
      year = as.integer(year),
      !!value_name := as.numeric(.data[[value_name]])
    )
}

build_public_covariates <- function(data_dir_arg = analysis_data_dir, raw_covariate_dir_arg = raw_covariate_dir) {
  processed_covariates <- file.path(processed_data_dir, "panel_data_country_year_covariates.csv")
  if (file.exists(processed_covariates)) {
    processed_covariate_data <- read_csv(processed_covariates, show_col_types = FALSE)
    if (nrow(processed_covariate_data) >= 200) {
      return(
        processed_covariate_data |>
        mutate(
          freedom_status = factor(freedom_status, levels = c("F", "PF", "NF"))
        )
      )
    }
  }

  panel_crosswalk <- read_csv(
    existing_path(
      file.path(data_dir_arg, "panel_data_country_crosswalk.csv"),
      file.path(processed_data_dir, "panel_data_country_crosswalk.csv")
    ),
    show_col_types = FALSE
  ) |>
    mutate(name_key = normalize_key(country_name))

  freedom_raw <- read_excel(
    file.path(raw_covariate_dir_arg, "freedom_house_all_data.xlsx"),
    sheet = "FIW13-25",
    skip = 1
  ) |>
    rename(
      country_name_fh = `Country/Territory`,
      edition = Edition,
      freedom_status = Status,
      freedom_total = Total
    ) |>
    transmute(
      country_name_fh,
      fh_name_key = normalize_key(country_name_fh),
      year = as.integer(edition) - 1L,
      freedom_status,
      freedom_total
    ) |>
    filter(year %in% c(2023L, 2024L))

  fh_manual_name <- c(
    cd = "Congo (Kinshasa)",
    cg = "Congo (Brazzaville)",
    hk = "Hong Kong",
    ir = "Iran",
    kp = "North Korea",
    kr = "South Korea",
    la = "Laos",
    mo = "Macau",
    ps = "West Bank",
    ru = "Russia",
    sy = "Syria",
    tr = "Turkey",
    tw = "Taiwan",
    ve = "Venezuela",
    vn = "Vietnam",
    ye = "Yemen",
    xk = "Kosovo"
  )

  freedom_covariates <- panel_crosswalk |>
    mutate(
      fh_name = coalesce(unname(fh_manual_name[country_code]), country_name),
      fh_name_key = normalize_key(fh_name)
    ) |>
    select(country_code, fh_name_key) |>
    left_join(freedom_raw, by = "fh_name_key") |>
    transmute(
      country_code,
      year,
      freedom_status = factor(freedom_status, levels = c("F", "PF", "NF")),
      freedom_total,
      internet_users_pct = NA_real_,
      population_total = NA_real_,
      population_log = NA_real_,
      openness = NA_real_
    ) |>
    filter(!is.na(year)) |>
    distinct()

  if (nrow(freedom_covariates) > 0) {
    return(freedom_covariates)
  }

  wb_meta <- read_csv(
    file.path(raw_covariate_dir_arg, "internet_users_pct_metadata_country.csv"),
    show_col_types = FALSE
  ) |>
    transmute(
      iso3 = `Country Code`,
      country_name_wb = TableName,
      wb_name_key = normalize_key(country_name_wb)
    )

  wb_manual_iso3 <- c(
    cd = "COD",
    cg = "COG",
    ci = "CIV",
    cz = "CZE",
    eg = "EGY",
    gm = "GMB",
    hk = "HKG",
    ir = "IRN",
    kg = "KGZ",
    kp = "PRK",
    kr = "KOR",
    la = "LAO",
    md = "MDA",
    mo = "MAC",
    ps = "PSE",
    ru = "RUS",
    sk = "SVK",
    sy = "SYR",
    tr = "TUR",
    ve = "VEN",
    vn = "VNM",
    ye = "YEM",
    xk = "XKX"
  )

  wb_bridge <- panel_crosswalk |>
    left_join(wb_meta, by = c("name_key" = "wb_name_key")) |>
    mutate(iso3 = coalesce(iso3, unname(wb_manual_iso3[country_code])))

  internet_users <- read_wb_indicator(
    file.path(raw_covariate_dir_arg, "internet_users_pct.csv"),
    "internet_users_pct"
  )

  population_total <- read_wb_indicator(
    file.path(raw_covariate_dir_arg, "population_total.csv"),
    "population_total"
  )

  trade_pct_gdp <- read_wb_indicator(
    file.path(raw_covariate_dir_arg, "trade_pct_gdp.csv"),
    "openness"
  )

  wb_covariates <- internet_users |>
    full_join(population_total, by = c("country_name_wb", "iso3", "year")) |>
    full_join(trade_pct_gdp, by = c("country_name_wb", "iso3", "year")) |>
    mutate(population_log = log(population_total))

  freedom_raw <- read_excel(
    file.path(raw_covariate_dir_arg, "freedom_house_all_data.xlsx"),
    sheet = "FIW13-25",
    skip = 1
  ) |>
    rename(
      country_name_fh = `Country/Territory`,
      edition = Edition,
      freedom_status = Status,
      freedom_total = Total
    ) |>
    transmute(
      country_name_fh,
      fh_name_key = normalize_key(country_name_fh),
      year = as.integer(edition) - 1L,
      freedom_status,
      freedom_total
    ) |>
    filter(year %in% c(2023L, 2024L))

  fh_manual_name <- c(
    cd = "Congo (Kinshasa)",
    cg = "Congo (Brazzaville)",
    hk = "Hong Kong",
    ir = "Iran",
    kp = "North Korea",
    kr = "South Korea",
    la = "Laos",
    mo = "Macau",
    ps = "West Bank",
    ru = "Russia",
    sy = "Syria",
    tr = "Turkey",
    tw = "Taiwan",
    ve = "Venezuela",
    vn = "Vietnam",
    ye = "Yemen",
    xk = "Kosovo"
  )

  fh_bridge <- panel_crosswalk |>
    mutate(
      fh_name = coalesce(unname(fh_manual_name[country_code]), country_name),
      fh_name_key = normalize_key(fh_name)
    ) |>
    select(country_code, country_name, fh_name_key)

  freedom_covariates <- fh_bridge |>
    left_join(freedom_raw, by = "fh_name_key") |>
    select(country_code, year, freedom_status, freedom_total)

  public_covariates <- wb_bridge |>
    select(country_code, country_name, iso3) |>
    filter(!is.na(iso3)) |>
    distinct() |>
    left_join(wb_covariates, by = "iso3") |>
    left_join(freedom_covariates, by = c("country_code", "year")) |>
    mutate(
      freedom_status = factor(freedom_status, levels = c("F", "PF", "NF"))
    ) |>
    select(
      country_code,
      year,
      freedom_status,
      freedom_total,
      internet_users_pct,
      population_total,
      population_log,
      openness
    ) |>
    distinct()

  public_covariates
}

merge_public_covariates <- function(panel, public_covariates, data_dir_arg = analysis_data_dir) {
  merged <- panel |>
    left_join(public_covariates, by = c("country_code", "year")) |>
    mutate(
      repression_score = 100 - freedom_total,
      repression_z = as.numeric(scale(repression_score))
    )

  merge_summary <- tibble(
    rows_total = nrow(merged),
    rows_with_freedom = sum(complete.cases(merged[, c("freedom_status", "freedom_total")])),
    freedom_row_coverage = rows_with_freedom / rows_total,
    rows_complete = sum(complete.cases(merged[, c("freedom_status", "internet_users_pct", "population_log", "openness")])),
    row_coverage = rows_complete / rows_total,
    countries_total = n_distinct(merged$country_code),
    countries_with_freedom = merged |>
      filter(complete.cases(across(c(freedom_status, freedom_total)))) |>
      summarise(n = n_distinct(country_code)) |>
      pull(n),
    countries_complete = merged |>
      filter(complete.cases(across(c(freedom_status, internet_users_pct, population_log, openness)))) |>
      summarise(n = n_distinct(country_code)) |>
      pull(n)
  ) |>
    mutate(
      freedom_country_coverage = countries_with_freedom / countries_total,
      country_coverage = countries_complete / countries_total
    )

  write_csv(
    public_covariates,
    file.path(processed_data_dir, "panel_data_country_year_covariates.csv")
  )

  list(panel = merged, summary = merge_summary)
}

prepare_model_data <- function(panel, min_conversations = 25, sensitivity_threshold = 50) {
  main_panel <- panel |>
    filter(n_conversations >= min_conversations)

  lag_panel <- main_panel |>
    filter(!is.na(l_log_conversations))

  tor_lag_panel <- main_panel |>
    filter(!is.na(l_log_tor_users))

  sensitivity_panel <- main_panel |>
    filter(n_conversations >= sensitivity_threshold)

  list(
    main_panel = main_panel,
    lag_panel = lag_panel,
    tor_lag_panel = tor_lag_panel,
    sensitivity_panel = sensitivity_panel
  )
}

fit_panel_models <- function(main_panel, lag_panel, tor_lag_panel, sensitivity_panel, public_panel = NULL) {
  m_wc_base <- feols(
    log_conversations ~ log_tor_users | country + month_factor,
    cluster = ~country,
    data = main_panel
  )

  m_ai_base <- feols(
    log_tor_users ~ log_conversations | country + month_factor,
    cluster = ~country,
    data = main_panel
  )

  m_ai_controls <- feols(
    log_tor_users ~ log_conversations + mean_turns + english_share + chinese_share + mental_health_share + substance_use_share | country + month_factor,
    cluster = ~country,
    data = main_panel
  )

  m_ai_topics <- feols(
    log_tor_users ~ log_conversations + tor_related_share + digital_rights_related_share + drug_markets_related_share + mean_turns + english_share + chinese_share + mental_health_share + substance_use_share | country + month_factor,
    cluster = ~country,
    data = main_panel
  )

  m_topic_tor <- feols(
    log_tor_users ~ log_conversations + tor_related_share + mean_turns + english_share + chinese_share + mental_health_share + substance_use_share | country + month_factor,
    cluster = ~country,
    data = main_panel
  )

  m_topic_drights <- feols(
    log_tor_users ~ log_conversations + digital_rights_related_share + mean_turns + english_share + chinese_share + mental_health_share + substance_use_share | country + month_factor,
    cluster = ~country,
    data = main_panel
  )

  m_topic_dmarkets <- feols(
    log_tor_users ~ log_conversations + drug_markets_related_share + mean_turns + english_share + chinese_share + mental_health_share + substance_use_share | country + month_factor,
    cluster = ~country,
    data = main_panel
  )

  m_topic_joint <- feols(
    log_tor_users ~ log_conversations + tor_related_share + digital_rights_related_share + drug_markets_related_share + mean_turns + english_share + chinese_share + mental_health_share + substance_use_share | country + month_factor,
    cluster = ~country,
    data = main_panel
  )

  m_lagged_ai <- feols(
    log_tor_users ~ l_log_conversations + mean_turns + english_share + chinese_share + mental_health_share + substance_use_share | country + month_factor,
    cluster = ~country,
    data = lag_panel
  )

  m_sensitivity <- feols(
    log_tor_users ~ conversations_thousands + mean_turns + english_share + chinese_share + mental_health_share + substance_use_share | country + month_factor,
    cluster = ~country,
    data = sensitivity_panel
  )

  m_ai_repression <- NULL
  m_ai_repression_topics <- NULL
  m_ai_status_interaction <- NULL
  m_wc_repression <- NULL
  m_wc_lagged_tor_repression <- NULL
  m_wc_status_interaction <- NULL
  m_mixed_base <- NULL
  m_mixed_struct <- NULL

  if (!is.null(public_panel)) {
    repression_panel <- public_panel |>
      filter(
        complete.cases(
          repression_z,
          log_conversations,
          mean_turns,
          english_share,
          chinese_share,
          mental_health_share,
          substance_use_share,
          log_tor_users
        )
      )

    if (nrow(repression_panel) > 0 && n_distinct(repression_panel$country_code) > 1) {
      m_wc_repression <- feols(
        log_conversations ~ log_tor_users * repression_z | country + month_factor,
        cluster = ~country,
        data = repression_panel
      )

      m_ai_repression <- feols(
        log_tor_users ~ log_conversations * repression_z + mean_turns + english_share + chinese_share + mental_health_share + substance_use_share | country + month_factor,
        cluster = ~country,
        data = repression_panel
      )

      m_ai_repression_topics <- feols(
        log_tor_users ~ log_conversations * repression_z + tor_related_share + digital_rights_related_share + drug_markets_related_share + mean_turns + english_share + chinese_share + mental_health_share + substance_use_share | country + month_factor,
        cluster = ~country,
        data = repression_panel
      )
    }

    lagged_tor_repression_panel <- tor_lag_panel |>
      filter(
        complete.cases(
          repression_z,
          l_log_tor_users,
          log_conversations
        )
      )

    if (nrow(lagged_tor_repression_panel) > 0 && n_distinct(lagged_tor_repression_panel$country_code) > 1) {
      m_wc_lagged_tor_repression <- feols(
        log_conversations ~ l_log_tor_users * repression_z | country + month_factor,
        cluster = ~country,
        data = lagged_tor_repression_panel
      )
    }

    status_panel <- public_panel |>
      filter(
        complete.cases(
          freedom_status,
          log_conversations,
          mean_turns,
          english_share,
          chinese_share,
          mental_health_share,
          substance_use_share,
          log_tor_users
        )
      )

    if (nrow(status_panel) > 0 && n_distinct(status_panel$country_code) > 1 && n_distinct(status_panel$freedom_status) > 1) {
      m_wc_status_interaction <- feols(
        log_conversations ~ log_tor_users * freedom_status | country + month_factor,
        cluster = ~country,
        data = status_panel
      )

      m_ai_status_interaction <- feols(
        log_tor_users ~ log_conversations * freedom_status + mean_turns + english_share + chinese_share + mental_health_share + substance_use_share | country + month_factor,
        cluster = ~country,
        data = status_panel
      )
    }

    mixed_panel <- public_panel |>
      filter(
        complete.cases(
          freedom_status,
          internet_users_pct,
          population_log,
          openness,
          log_conversations,
          mean_turns,
          english_share,
          chinese_share,
          mental_health_share,
          substance_use_share,
          log_tor_users
        )
      ) |>
      mutate(country = factor(country_code))

    if (nrow(mixed_panel) > 0 && n_distinct(mixed_panel$country) > 1) {
      m_mixed_base <- lmer(
        log_tor_users ~ log_conversations + month_factor + (1 | country),
        data = mixed_panel,
        REML = FALSE
      )

      m_mixed_struct <- lmer(
        log_tor_users ~ log_conversations + freedom_status + internet_users_pct + population_log + openness + mean_turns + english_share + chinese_share + mental_health_share + substance_use_share + month_factor + (1 | country),
        data = mixed_panel,
        REML = FALSE
      )
    }
  }

  list(
    m_wc_base = m_wc_base,
    m_wc_repression = m_wc_repression,
    m_wc_lagged_tor_repression = m_wc_lagged_tor_repression,
    m_wc_status_interaction = m_wc_status_interaction,
    m_ai_base = m_ai_base,
    m_ai_controls = m_ai_controls,
    m_ai_topics = m_ai_topics,
    m_topic_tor = m_topic_tor,
    m_topic_drights = m_topic_drights,
    m_topic_dmarkets = m_topic_dmarkets,
    m_topic_joint = m_topic_joint,
    m_lagged_ai = m_lagged_ai,
    m_sensitivity = m_sensitivity,
    m_ai_repression = m_ai_repression,
    m_ai_repression_topics = m_ai_repression_topics,
    m_ai_status_interaction = m_ai_status_interaction,
    m_mixed_base = m_mixed_base,
    m_mixed_struct = m_mixed_struct
  )
}

summarise_panel <- function(main_panel) {
  tibble(
    metric = c(
      "Country-month observations",
      "Countries",
      "Months",
      "First month",
      "Last month",
      "Mean Tor users",
      "Mean WildChat conversations",
      "Mean Tor-related share",
      "Mean digital-rights-related share",
      "Mean drug-markets-related share",
      "Mean mental-health share",
      "Mean substance-use share"
    ),
    value = c(
      nrow(main_panel),
      n_distinct(main_panel$country_code),
      n_distinct(main_panel$month),
      as.character(min(main_panel$month, na.rm = TRUE)),
      as.character(max(main_panel$month, na.rm = TRUE)),
      round(mean(main_panel$tor_users, na.rm = TRUE), 2),
      round(mean(main_panel$n_conversations, na.rm = TRUE), 2),
      round(mean(main_panel$tor_related_share, na.rm = TRUE), 4),
      round(mean(main_panel$digital_rights_related_share, na.rm = TRUE), 4),
      round(mean(main_panel$drug_markets_related_share, na.rm = TRUE), 4),
      round(mean(main_panel$mental_health_share, na.rm = TRUE), 4),
      round(mean(main_panel$substance_use_share, na.rm = TRUE), 4)
    )
  )
}

collect_model_coefficients <- function(models) {
  coef_df <- bind_rows(
    tidy(models$m_wc_base, conf.int = TRUE) |> mutate(model = "m_wc_base"),
    tidy(models$m_ai_base, conf.int = TRUE) |> mutate(model = "m_ai_base"),
    tidy(models$m_ai_controls, conf.int = TRUE) |> mutate(model = "m_ai_controls"),
    tidy(models$m_ai_topics, conf.int = TRUE) |> mutate(model = "m_ai_topics"),
    tidy(models$m_topic_tor, conf.int = TRUE) |> mutate(model = "m_topic_tor"),
    tidy(models$m_topic_drights, conf.int = TRUE) |> mutate(model = "m_topic_drights"),
    tidy(models$m_topic_dmarkets, conf.int = TRUE) |> mutate(model = "m_topic_dmarkets"),
    tidy(models$m_topic_joint, conf.int = TRUE) |> mutate(model = "m_topic_joint"),
    tidy(models$m_lagged_ai, conf.int = TRUE) |> mutate(model = "m_lagged_ai"),
    tidy(models$m_sensitivity, conf.int = TRUE) |> mutate(model = "m_sensitivity")
  )

  if (!is.null(models$m_ai_repression)) {
    coef_df <- bind_rows(
      coef_df,
      tidy(models$m_wc_repression, conf.int = TRUE) |> mutate(model = "m_wc_repression"),
      tidy(models$m_ai_repression, conf.int = TRUE) |> mutate(model = "m_ai_repression"),
      tidy(models$m_ai_repression_topics, conf.int = TRUE) |> mutate(model = "m_ai_repression_topics")
    )
  }

  if (!is.null(models$m_wc_lagged_tor_repression)) {
    coef_df <- bind_rows(
      coef_df,
      tidy(models$m_wc_lagged_tor_repression, conf.int = TRUE) |> mutate(model = "m_wc_lagged_tor_repression")
    )
  }

  if (!is.null(models$m_ai_status_interaction)) {
    coef_df <- bind_rows(
      coef_df,
      tidy(models$m_wc_status_interaction, conf.int = TRUE) |> mutate(model = "m_wc_status_interaction"),
      tidy(models$m_ai_status_interaction, conf.int = TRUE) |> mutate(model = "m_ai_status_interaction")
    )
  }

  if (!is.null(models$m_mixed_base)) {
    coef_df <- bind_rows(
      coef_df,
      broom.mixed::tidy(models$m_mixed_base, effects = "fixed", conf.int = TRUE) |> mutate(model = "m_mixed_base"),
      broom.mixed::tidy(models$m_mixed_struct, effects = "fixed", conf.int = TRUE) |> mutate(model = "m_mixed_struct")
    )
  }

  coef_df |>
    mutate(term_label = recode(term, !!!term_dict, .default = term))
}

build_regression_tables <- function(models) {
  coef_df <- collect_model_coefficients(models)

  main_table <- coef_df |>
    filter(
      model %in% c("m_wc_base", "m_wc_repression", "m_wc_lagged_tor_repression"),
      term %in% c("log_tor_users", "l_log_tor_users", "repression_z", "log_tor_users:repression_z", "l_log_tor_users:repression_z")
    ) |>
    select(model, term, term_label, estimate, std.error, conf.low, conf.high, p.value)

  appendix_table <- coef_df |>
    filter(
      model %in% c("m_ai_base", "m_ai_controls", "m_ai_repression", "m_ai_repression_topics", "m_topic_tor", "m_topic_drights", "m_topic_dmarkets", "m_topic_joint", "m_lagged_ai", "m_sensitivity")
    ) |>
    select(model, term, term_label, estimate, std.error, conf.low, conf.high, p.value)

  mixed_table <- NULL
  if (!is.null(models$m_mixed_base)) {
    mixed_table <- coef_df |>
      filter(
        model %in% c("m_mixed_base", "m_mixed_struct"),
        term %in% c("log_conversations", "freedom_statusPF", "freedom_statusNF", "internet_users_pct", "population_log", "openness")
      ) |>
      select(model, term, term_label, estimate, std.error, conf.low, conf.high, p.value)
  }

  status_table <- NULL
  if (!is.null(models$m_wc_status_interaction)) {
    status_table <- coef_df |>
      filter(
        model %in% c("m_wc_status_interaction", "m_ai_status_interaction"),
        term %in% c("log_tor_users", "log_conversations", "freedom_statusPF", "freedom_statusNF", "log_tor_users:freedom_statusPF", "log_tor_users:freedom_statusNF", "log_conversations:freedom_statusPF", "log_conversations:freedom_statusNF")
      ) |>
      select(model, term, term_label, estimate, std.error, conf.low, conf.high, p.value)
  }

  list(main = main_table, appendix = appendix_table, mixed = mixed_table, status = status_table, coefficients = coef_df)
}

latex_escape <- function(x) {
  x <- as.character(x)
  x <- str_replace_all(x, fixed("\\"), "\\\\textbackslash{}")
  x <- str_replace_all(x, fixed("&"), "\\\\&")
  x <- str_replace_all(x, fixed("%"), "\\\\%")
  x <- str_replace_all(x, fixed("$"), "\\\\$")
  x <- str_replace_all(x, fixed("#"), "\\\\#")
  x <- str_replace_all(x, fixed("_"), "\\\\_")
  x <- str_replace_all(x, fixed("{"), "\\\\{")
  x <- str_replace_all(x, fixed("}"), "\\\\}")
  x
}

significance_stars <- function(p_value) {
  case_when(
    is.na(p_value) ~ "",
    p_value < 0.001 ~ "***",
    p_value < 0.01 ~ "**",
    p_value < 0.05 ~ "*",
    TRUE ~ ""
  )
}

format_latex_entry <- function(estimate, conf_low, conf_high, p_value = NA_real_) {
  if (is.na(estimate)) {
    return("")
  }

  sprintf(
    "\\begin{tabular}{@{}c@{}}%.3f%s\\\\{[}%.3f, %.3f{]}\\end{tabular}",
    estimate,
    significance_stars(p_value),
    conf_low,
    conf_high
  )
}

build_latex_table <- function(table_df, title, model_labels) {
  if (is.null(table_df) || nrow(table_df) == 0) {
    return(character())
  }

  table_df <- table_df |>
    mutate(
      p.value = if ("p.value" %in% names(table_df)) p.value else NA_real_,
      model_label = recode(model, !!!model_labels, .default = model),
      entry = mapply(
        format_latex_entry,
        estimate,
        conf.low,
        conf.high,
        p.value,
        USE.NAMES = FALSE
      )
    )

  display_df <- table_df |>
    select(term_label, model_label, entry) |>
    pivot_wider(names_from = model_label, values_from = entry) |>
    rename(Predictor = term_label)

  column_names <- names(display_df)
  col_spec <- paste0("l", str_dup("c", length(column_names) - 1))

  rows <- apply(display_df, 1, function(row) {
    escaped <- row
    escaped[is.na(escaped)] <- ""
    escaped[1] <- latex_escape(escaped[1])
    paste(escaped, collapse = " & ") |>
      paste0(" \\\\")
  })

  c(
    "\\begin{table}[!htbp]",
    "\\centering",
    "\\small",
    sprintf("\\caption{%s}", latex_escape(title)),
    sprintf("\\begin{tabular}{%s}", col_spec),
    "\\hline",
    paste(latex_escape(column_names), collapse = " & ") |> paste0(" \\\\"),
    "\\hline",
    rows,
    "\\hline",
    "\\end{tabular}",
    "\\begin{flushleft}",
    "\\footnotesize Note. Entries are coefficients with 95\\% confidence intervals in brackets. * p < .05, ** p < .01, *** p < .001.",
    "\\end{flushleft}",
    "\\end{table}"
  )
}

write_regression_tables_tex <- function(tables, path = file.path(analysis_data_dir, "regression_tables.tex")) {
  model_labels <- c(
    m_wc_base = "Tor baseline",
    m_wc_repression = "Tor x repression",
    m_wc_lagged_tor_repression = "Lagged Tor x repression",
    m_wc_status_interaction = "Tor x freedom status",
    m_ai_base = "AI adoption baseline",
    m_ai_controls = "AI adoption + controls",
    m_ai_topics = "AI adoption + topic mix",
    m_ai_repression = "AI x repression",
    m_ai_repression_topics = "AI x repression + topics",
    m_ai_status_interaction = "AI x freedom status",
    m_topic_tor = "AI + Tor-related",
    m_topic_drights = "AI + digital rights",
    m_topic_dmarkets = "AI + drug markets",
    m_topic_joint = "AI + all topics",
    m_lagged_ai = "Lagged AI adoption",
    m_sensitivity = "Sensitivity >= 50 conv.",
    m_mixed_base = "Mixed baseline",
    m_mixed_struct = "Mixed + structural covariates"
  )

  lines <- c(
    "% LaTeX regression tables for the WildChat and Tor usage analysis.",
    "% Generated by analysis.R.",
    "",
    build_latex_table(tables$main, "Main regression table: Tor usage, repression, and WildChat activity", model_labels),
    "",
    build_latex_table(tables$appendix, "Appendix Table A1: original AI-to-Tor and topic-composition models", model_labels),
    "",
    build_latex_table(tables$status, "Appendix Table A2: freedom-status interaction model", model_labels),
    "",
    build_latex_table(tables$mixed, "Appendix Table A3: mixed-effects structural models", model_labels),
    ""
  )

  writeLines(lines, path, useBytes = TRUE)
}


# ---- Overview ----

# This report estimates country-panel models linking WildChat use intensity to Tor usage. The main interpretation is that country-month WildChat volume acts as a proxy for AI adoption intensity, while topic-mix measures are treated as secondary composition variables.

# ---- load-data ----
panel <- load_tor_wildchat_panel()
public_covariates <- build_public_covariates()
public_merge <- merge_public_covariates(panel, public_covariates)
panel_public <- public_merge$panel
public_merge_summary <- public_merge$summary

public_covariates_ok <- with(
  public_merge_summary,
  row_coverage >= 0.8 & country_coverage >= 0.8
)

prepared <- prepare_model_data(panel_public)
main_panel <- prepared$main_panel
lag_panel <- prepared$lag_panel
tor_lag_panel <- prepared$tor_lag_panel
sensitivity_panel <- prepared$sensitivity_panel

models <- fit_panel_models(
  main_panel,
  lag_panel,
  tor_lag_panel,
  sensitivity_panel,
  public_panel = main_panel
)

tables <- build_regression_tables(models)
write_regression_tables_tex(tables)

write_json(
  list(
    regression_main = tables$main,
    regression_appendix = tables$appendix,
    regression_status_appendix = tables$status,
    regression_mixed_appendix = tables$mixed,
    regression_model_coefficients = tables$coefficients
  ),
  path = file.path(analysis_data_dir, "regression_outputs.json"),
  pretty = TRUE,
  auto_unbox = TRUE,
  digits = NA
)

write_json(
  list(
    rows_total = public_merge_summary$rows_total,
    rows_with_freedom = public_merge_summary$rows_with_freedom,
    freedom_row_coverage = public_merge_summary$freedom_row_coverage,
    rows_complete = public_merge_summary$rows_complete,
    row_coverage = public_merge_summary$row_coverage,
    countries_total = public_merge_summary$countries_total,
    countries_with_freedom = public_merge_summary$countries_with_freedom,
    freedom_country_coverage = public_merge_summary$freedom_country_coverage,
    countries_complete = public_merge_summary$countries_complete,
    country_coverage = public_merge_summary$country_coverage,
    public_covariates_ok = public_covariates_ok
  ),
  path = file.path(processed_data_dir, "utils_public_covariate_merge_summary.json"),
  pretty = TRUE,
  auto_unbox = TRUE,
  digits = NA
)


# ---- Descriptives ----

# ---- descriptive-summary ----
summary_df <- summarise_panel(main_panel)
kable(summary_df, col.names = c("Metric", "Value"))

# ---- public-covariate-merge-summary ----
merge_summary_display <- public_merge_summary |>
  transmute(
    `Rows in main panel` = rows_total,
    `Rows with Freedom House covariates` = rows_with_freedom,
    `Freedom House row coverage` = percent(freedom_row_coverage, accuracy = 0.1),
    `Rows with all public covariates` = rows_complete,
    `Row coverage` = percent(row_coverage, accuracy = 0.1),
    `Countries in main panel` = countries_total,
    `Countries with Freedom House covariates` = countries_with_freedom,
    `Freedom House country coverage` = percent(freedom_country_coverage, accuracy = 0.1),
    `Countries with all public covariates` = countries_complete,
    `Country coverage` = percent(country_coverage, accuracy = 0.1),
    `Appendix mixed model shown` = if_else(!is.null(models$m_mixed_base), "Yes", "No"),
    `Coverage threshold passed` = if_else(public_covariates_ok, "Yes", "No")
  )

kable(merge_summary_display)

# ---- global-trends-plot ----
country_month_trends <- main_panel |>
  transmute(
    month,
    tor_users_thousands = tor_users / 1000,
    wildchat_conversations = n_conversations,
    tor_related_share,
    digital_rights_related_share,
    drug_markets_related_share
  ) |>
  pivot_longer(
    cols = c(
      tor_users_thousands,
      wildchat_conversations,
      tor_related_share,
      digital_rights_related_share,
      drug_markets_related_share
    ),
    names_to = "series",
    values_to = "value"
  ) |>
  group_by(month, series) |>
  summarise(
    n_countries = sum(!is.na(value)),
    mean_value = mean(value, na.rm = TRUE),
    sd_value = sd(value, na.rm = TRUE),
    se_value = if_else(n_countries > 1, sd_value / sqrt(n_countries), 0),
    t_crit = if_else(n_countries > 1, qt(0.975, df = n_countries - 1), 0),
    conf_low = mean_value - t_crit * se_value,
    conf_high = mean_value + t_crit * se_value,
    .groups = "drop"
  ) |>
  mutate(
    series = recode(
      series,
      tor_users_thousands = "Tor users (thousands)",
      wildchat_conversations = "WildChat conversations",
      tor_related_share = "Tor-related share",
      digital_rights_related_share = "Digital-rights-related share",
      drug_markets_related_share = "Drug-markets-related share"
    ),
    series = factor(
      series,
      levels = c(
        "Tor users (thousands)",
        "WildChat conversations",
        "Tor-related share",
        "Digital-rights-related share",
        "Drug-markets-related share"
      )
    )
  )

trend_plot <- ggplot(country_month_trends, aes(x = month, y = mean_value)) +
  geom_ribbon(aes(ymin = conf_low, ymax = conf_high), fill = "#9ecae1", alpha = 0.4) +
  geom_line(color = "#2c7fb8", linewidth = 0.9) +
  facet_wrap(~series, scales = "free_y", ncol = 2) +
  scale_y_continuous(labels = label_number()) +
  labs(
    x = NULL,
    y = NULL,
    title = "Cross-national average monthly Tor usage, WildChat volume, and topic composition",
    subtitle = "Equal-country monthly means with 95% confidence intervals across countries"
  ) +
  theme_minimal(base_size = 12) +
  theme(strip.text = element_text(face = "bold"))

ggsave(
  filename = file.path(figures_dir, "global_monthly_trends.png"),
  plot = trend_plot,
  width = 12,
  height = 9,
  dpi = 300
)

# ---- top-country-plot ----
country_crosswalk <- read_csv(
  existing_path(
    file.path(analysis_data_dir, "panel_data_country_crosswalk.csv"),
    file.path(processed_data_dir, "panel_data_country_crosswalk.csv")
  ),
  show_col_types = FALSE
)

top_countries <- main_panel |>
  group_by(country_code) |>
  summarise(mean_tor_users = mean(tor_users, na.rm = TRUE), .groups = "drop") |>
  left_join(country_crosswalk, by = "country_code") |>
  mutate(country_name = coalesce(country_name, toupper(country_code))) |>
  slice_max(order_by = mean_tor_users, n = 20) |>
  arrange(mean_tor_users)

country_plot <- ggplot(top_countries, aes(x = mean_tor_users, y = reorder(country_name, mean_tor_users))) +
  geom_col(fill = "#2c7fb8") +
  scale_x_continuous(labels = label_number(big.mark = ",")) +
  labs(
    x = "Average monthly Tor users",
    y = NULL,
    title = "Top countries by average Tor usage in the matched panel"
  ) +
  theme_minimal(base_size = 12)

ggsave(
  filename = file.path(figures_dir, "top_countries_tor_usage.png"),
  plot = country_plot,
  width = 10,
  height = 7,
  dpi = 300
)

# ---- Main Fixed-Effects Models ----

# The main specifications test whether Tor usage and political repression predict country-month WildChat activity.

# ---- model-table-main ----
etable(
  models$m_wc_base,
  models$m_wc_repression,
  models$m_wc_lagged_tor_repression,
  digits = 3,
  fitstat = c("n", "r2"),
  keep_raw = c("log_tor_users", "l_log_tor_users", "repression_z", "log_tor_users:repression_z", "l_log_tor_users:repression_z"),
  dict = term_dict,
  headers = c(
    "Tor baseline",
    "Tor x repression",
    "Lagged Tor x repression"
  ),
  signif.code = c("***" = 0.001, "**" = 0.01, "*" = 0.05),
  notes = c("* p < .05, ** p < .01, *** p < .001"),
  title = "Main regression table: Tor usage, repression, and WildChat activity"
)

# ---- model-table-appendix-topics ----
etable(
  models$m_ai_base,
  models$m_ai_controls,
  models$m_ai_repression,
  models$m_ai_repression_topics,
  models$m_topic_tor,
  models$m_topic_drights,
  models$m_topic_dmarkets,
  models$m_topic_joint,
  digits = 3,
  fitstat = c("n", "r2"),
  dict = term_dict,
  headers = c(
    "AI baseline",
    "AI + controls",
    "AI x repression",
    "AI x repression + topics",
    "AI + Tor-related",
    "AI + digital rights",
    "AI + drug markets",
    "AI + all topics"
  ),
  signif.code = c("***" = 0.001, "**" = 0.01, "*" = 0.05),
  notes = c("* p < .05, ** p < .01, *** p < .001"),
  title = "Appendix Table A1: original AI-to-Tor and topic-composition models"
)

# ---- model-table-appendix-robustness ----
etable(
  models$m_lagged_ai,
  models$m_sensitivity,
  digits = 3,
  fitstat = c("n", "r2"),
  dict = term_dict,
  headers = c(
    "Lagged AI adoption",
    "Sensitivity >= 50 conv."
  ),
  signif.code = c("***" = 0.001, "**" = 0.01, "*" = 0.05),
  notes = c("* p < .05, ** p < .01, *** p < .001"),
  title = "Appendix Table A2: lagged and sensitivity models"
)

# ---- model-table-appendix-mixed ----
if (!is.null(models$m_mixed_base)) {
  mixed_display <- tables$mixed |>
    mutate(
      model = recode(
        model,
        m_mixed_base = "Mixed baseline",
        m_mixed_struct = "Mixed + structural covariates"
      ),
      estimate_ci = sprintf("%.3f [%.3f, %.3f]", estimate, conf.low, conf.high)
    ) |>
    select(term_label, model, estimate_ci) |>
    pivot_wider(names_from = model, values_from = estimate_ci) |>
    rename(Predictor = term_label)

  fit_rows <- tibble(
    Predictor = c("N"),
    `Mixed baseline` = c(as.character(nobs(models$m_mixed_base))),
    `Mixed + structural covariates` = c(as.character(nobs(models$m_mixed_struct)))
  )

  kable(
    bind_rows(mixed_display, fit_rows),
    caption = "Appendix Table A3: mixed-effects structural models"
  )

  cat("\n\nNote. Entries are mixed-effects fixed coefficients with 95% confidence intervals in brackets. These appendix models are exploratory because the merged public structural covariates cover 76.7% of rows and 81.1% of countries in the main panel. * p < .05, ** p < .01, *** p < .001.\n")
} else {
  cat("Public country-level covariates could not be merged into a usable mixed-effects appendix sample.")
}

# ---- coefficient-plot ----
model_labels <- c(
  "m_wc_base" = "Tor baseline",
  "m_wc_repression" = "Tor x repression",
  "m_wc_lagged_tor_repression" = "Lagged Tor x repression"
)

coef_df <- tables$coefficients |>
  filter(
    model %in% names(model_labels),
    term %in% c("log_tor_users", "l_log_tor_users", "log_tor_users:repression_z", "l_log_tor_users:repression_z")
  ) |>
  mutate(
    model = recode(model, !!!model_labels),
    term = recode(
      term,
      log_tor_users = "Log Tor users",
      l_log_tor_users = "Lagged log Tor users",
      `log_tor_users:repression_z` = "Log Tor users x repression",
      `l_log_tor_users:repression_z` = "Lagged log Tor users x repression"
    )
  )

coef_plot <- ggplot(coef_df, aes(x = estimate, y = model, xmin = conf.low, xmax = conf.high)) +
  geom_vline(xintercept = 0, linetype = "dashed", color = "grey50") +
  geom_pointrange(color = "#2c7fb8") +
  facet_wrap(~term, scales = "free_y", ncol = 1) +
  labs(
    x = "Coefficient estimate",
    y = NULL,
    title = "Tor-usage coefficients predicting WildChat activity"
  ) +
  theme_minimal(base_size = 12) +
  theme(strip.text = element_text(face = "bold"))

ggsave(
  filename = file.path(figures_dir, "model_coefficients.png"),
  plot = coef_plot,
  width = 9,
  height = 5,
  dpi = 300
)

# ---- Validation Checks ----

# ---- validation-checks ----
validation_path <- file.path(analysis_data_dir, "utils_classifier_validation_sample.csv")

if (file.exists(validation_path)) {
  validation <- read_csv(validation_path, show_col_types = FALSE)

  validation |>
    count(topic) |>
    kable(col.names = c("Topic", "Validation sample rows"))
}

# ---- overlap-check ----
overlap_df <- main_panel |>
  summarise(
    cor_ai_tor = cor(log_conversations, log_tor_users, use = "complete.obs"),
    cor_ai_tor_related = cor(log_conversations, tor_related_share, use = "complete.obs"),
    cor_ai_drights = cor(log_conversations, digital_rights_related_share, use = "complete.obs"),
    cor_ai_dmarkets = cor(log_conversations, drug_markets_related_share, use = "complete.obs")
  ) |>
  pivot_longer(everything(), names_to = "pair", values_to = "correlation")

kable(overlap_df, digits = 3)

# ---- exported-table-preview ----
exported_tables <- tibble(
  file = c(
    "regression_outputs.json",
    file.path(processed_data_dir, "utils_public_covariate_merge_summary.json")
  ),
  exists = file.exists(c(
    file.path(analysis_data_dir, "regression_outputs.json"),
    file.path(processed_data_dir, "utils_public_covariate_merge_summary.json")
  ))
)

kable(exported_tables)


# ---- Notes ----

# - The main models are panel associations, not causal effects.
# - The main outcome is `log_conversations`, interpreted as a country-month communication trace of AI-assistant activity.
# - Tor usage, repression, and their interaction are the main predictors; topic-share measures are retained only for secondary AI-to-Tor robustness checks.
# - Public country-level covariates are sourced from Freedom House and the World Bank for the appendix mixed-effects extension.
