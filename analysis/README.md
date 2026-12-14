# Tor Bridges, AI Blocking, and Conversational AI Activity

This project asks whether Tor bridge usage predicts observed use of conversational AI, and whether that link reflects service-specific censorship (state blocks, vendor geofencing, regulatory suspensions) or a general circumvention-capacity confound. It combines three data threads:

- **Tor × WildChat panel**: country-month Tor Metrics bridge (and earlier relay) users linked to WildChat conversation volume, Freedom House repression, World Bank controls, and a hand-coded table of ChatGPT blocking events (April 2023 to April 2024).
- **Anthropic Economic Index (AEI)**: a 2026 country cross-section of Claude usage per capita. It provides an unblocked baseline for supported countries and a vendor-restricted contrast for the regions where Anthropic does not offer Claude.
- **WildChat privacy disclosure**: conversation-level privacy and self-disclosure scoring of WildChat, merged with Hofstede cultural dimensions.

Manuscripts live in `paper/`. The WebSci'27 submission (ACM `acmart`, double-blind) is `paper/websci2027/` (`main.tex`, `references.bib`, `figures/`; compile with `latexmk -pdf main.tex` or upload the folder to Overleaf), with a markdown snapshot in `paper/paper_draft 20261214.md`. Panel robustness checks: `Rscript analysis/tor/bridge_blocking_robustness.R`; WildChat language composition by Claude access: `python analysis/tor/wildchat_access_group_composition.py`. Earlier dated drafts and the presentation are kept there as snapshots.

## Layout

```
local/                         git-ignored: raw inputs and multi-GB intermediates
  *.parquet, *.csv.gz          WildChat privacy-disclosure outputs, Hofstede merge, candidate turns
  rawdata/                     raw inputs only (never written by scripts)
    wildchat_all.jsonl           WildChat-1M full export
    wildchat_all_translated.jsonl
    userstats-bridge-country.csv Tor Metrics bridge users by country
    userstats-bridge-combined.csv
    userstats-relay-country.csv  Tor Metrics relay users by country
    country_covariates/          Freedom House, World Bank (internet, population, trade)
    hofstede/                    Hofstede 6-dimension country scores
    anthropic_economic_index/    AEI release 2026-06-26 (zip + extracted CSVs)

analysis/
  tor/                         Tor × WildChat country-month analysis
  aei/                         Anthropic Economic Index cross-platform analysis
  wildchat/                    WildChat privacy-disclosure analysis

paper/                         dated manuscript drafts and presentation
  websci2027/                  WebSci'27 LaTeX submission (acmart)
```

Each analysis folder holds its scripts and the outputs they write; outputs too large for git (multi-GB WildChat files) go to `local/` instead, which `.gitignore` excludes along with the raw inputs in `local/rawdata/`. Scripts resolve paths relative to their own location, so they can be run from the project root.

## Running the analyses

All commands run from the project root. Python is the Anaconda interpreter; R needs `dplyr`, `readr`, `tidyr`, `ggplot2`, `lubridate`, `jsonlite`, `fixest`, and `broom`.

### `analysis/tor/` — Tor × WildChat country-month analysis

Current bridge-blocking design (used in the manuscript):

```
python analysis/tor/bridge_blocking_processing.py   # streams local/rawdata/wildchat_all.jsonl (~13 GB)
Rscript analysis/tor/bridge_blocking_analysis.R
```

- Inputs: `local/rawdata/wildchat_all.jsonl`, `local/rawdata/userstats-bridge-country.csv`, `local/rawdata/country_covariates/`, and `analysis/tor/panel_data_country_year_covariates.csv` (Freedom House country-years).
- Outputs: `panel_data_wildchat_country_month_raw.csv`, `panel_data_bridge_country_month.csv`, `country_month_bridge_wildchat_panel.csv`, `blocking_events.csv`, `panel_data_quality.json`, `bridge_blocking_results.json`, `bridge_blocking_regression_tables.tex`, `bridge_subgroup_coefficients.png`, `china_bridge_wildchat_event.png`, `italy_bridge_wildchat_placebo.png`.

Earlier relay-user design (legacy; see `analysis/tor/README.md` for its write-up):

```
python analysis/tor/processing.py     # relay users + translated WildChat -> country_month_panel_data.csv
python analysis/tor/analysis.py       # panel balance figure
Rscript analysis/tor/analysis.R       # fixed-effects models, regression_outputs.json, regression_tables.tex, figures
```

`analysis/tor/panel_data_country_crosswalk.csv` (country name to ISO2 code) and `analysis/tor/panel_data_wildchat_country_month_raw.csv` are also read by the AEI analysis.

### `analysis/aei/` — Anthropic Economic Index

Run after the bridge-blocking ETL, which produces the WildChat country-month file:

```
python analysis/aei/aei_processing.py
Rscript analysis/aei/aei_analysis.R
```

- Inputs: `local/rawdata/anthropic_economic_index/release-2026-06-26.zip`, `local/rawdata/userstats-bridge-country.csv`, `local/rawdata/country_covariates/`, `analysis/tor/panel_data_country_crosswalk.csv`, `analysis/tor/panel_data_wildchat_country_month_raw.csv`.
- Outputs: `aei_country_month_overall.csv`, `aei_country_cross_section.csv`, `aei_quality.json`, `aei_results.json`, `aei_regression_tables.tex`, `aei_bridge_claude_scatter.png`, `aei_wildchat_coverage_scatter.png`.
- Claude access coding uses Anthropic's Supported Regions Policy (accessed 2026-12-05); the unsupported list is hard-coded in `aei_processing.py`.

### `analysis/wildchat/` — WildChat privacy disclosure

```
python analysis/wildchat/privacy_processing.py        # local/rawdata/wildchat_all_translated.jsonl -> local/wildchat_all_translated_privacy_disclosure.parquet
python analysis/wildchat/privacy_hofstede_merge.py    # + local/rawdata/hofstede/ -> local/wildchat_all_translated_privacy_disclosure_hofstede.csv.gz
```

- `privacy_disclosure_word_dict.json` is the hand-built disclosure lexicon used by `privacy_processing.py`.
- The candidate, scored, and summary files (`candidate_*`, of which the large `candidate_turns_*.csv.gz` now sit in `local/`; `scored_conversations.csv.gz`, `category_prevalence.csv`, `severity_*`, `glm_high_severity.csv`, and others) came from the AI Divide project's privacy pipeline (`processing.py --steps privacy`, `analysis.R --section privacy`). That pipeline is not part of this repository; its documentation is kept in `analysis/wildchat/README_ai_divide_source_pipeline.md`.
