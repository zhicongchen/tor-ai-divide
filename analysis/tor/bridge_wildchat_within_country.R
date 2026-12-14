# Within-country monthly dynamics behind the diverging bridge slopes:
# WildChat conversations and Tor bridge users for China Mainland, Hong Kong SAR,
# Russia and Iran, each series log-transformed and standardized within country
# so that both share one axis (z-scores; no dual axis).
# Run from the project root: Rscript analysis/tor/bridge_wildchat_within_country.R

suppressPackageStartupMessages({
  library(dplyr); library(readr); library(tidyr); library(ggplot2)
})

ROOT <- getwd()
if (basename(ROOT) != "tor") ROOT <- file.path(ROOT, "analysis", "tor")
OUT <- file.path(ROOT, "bridge_wildchat_within_country.png")

COL_BLUE <- "#257de0"    # WildChat
COL_ORANGE <- "#f47230"  # bridge users
LABELS <- c(cn = "China Mainland", hk = "Hong Kong SAR", ru = "Russia", ir = "Iran")

d <- read_csv(file.path(ROOT, "country_month_bridge_wildchat_panel.csv"), show_col_types = FALSE) |>
  filter(country_code %in% names(LABELS)) |>
  mutate(month = as.Date(month)) |>
  select(country_code, month, wildchat = log_wildchat_conversations, bridge = log_bridge_users) |>
  group_by(country_code) |>
  mutate(across(c(wildchat, bridge), ~ (.x - mean(.x, na.rm = TRUE)) / sd(.x, na.rm = TRUE))) |>
  ungroup() |>
  pivot_longer(c(wildchat, bridge), names_to = "series", values_to = "z") |>
  mutate(
    country = factor(LABELS[country_code], levels = LABELS),
    series = factor(series, levels = c("wildchat", "bridge"),
                    labels = c("WildChat conversations", "Tor bridge users"))
  )

cors <- d |>
  pivot_wider(names_from = series, values_from = z) |>
  group_by(country) |>
  summarise(r = cor(`WildChat conversations`, `Tor bridge users`, use = "complete.obs"), .groups = "drop") |>
  mutate(lab = sprintf("r = %.2f", r))
print(cors)

p <- ggplot(d, aes(month, z, color = series)) +
  geom_hline(yintercept = 0, color = "grey80", linewidth = 0.3) +
  geom_line(linewidth = 0.6) +
  geom_point(size = 0.9) +
  geom_text(data = cors, aes(x = as.Date("2023-04-01"), y = 2.55, label = lab),
            inherit.aes = FALSE, hjust = 0, size = 2.3, color = "grey25") +
  facet_wrap(~country, nrow = 1) +
  scale_color_manual(values = c(COL_BLUE, COL_ORANGE), name = NULL) +
  scale_x_date(breaks = as.Date(c("2023-06-01", "2024-01-01")),
               date_labels = "%b %y", expand = expansion(mult = 0.04)) +
  scale_y_continuous(limits = c(-2.8, 2.8), breaks = c(-2, 0, 2)) +
  labs(x = NULL, y = "z (log, within country)") +
  theme_minimal(base_size = 7) +
  theme(
    panel.grid.minor = element_blank(),
    panel.grid.major.x = element_blank(),
    panel.grid.major.y = element_line(color = "grey92", linewidth = 0.25),
    strip.text = element_text(size = 6.3, color = "grey15"),
    axis.text = element_text(size = 5.6, color = "grey35"),
    axis.title.y = element_text(size = 6, color = "grey25"),
    legend.position = "bottom", legend.text = element_text(size = 6.3),
    legend.key.height = unit(0.5, "lines"), legend.margin = margin(0, 0, 0, 0),
    legend.box.spacing = unit(1, "pt"), panel.spacing = unit(4, "pt"),
    plot.margin = margin(1, 3, 1, 1)
  )
ggsave(OUT, p, width = 3.45, height = 1.45, dpi = 400, bg = "white")
