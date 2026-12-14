from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch


PROJECT_DIR = Path(__file__).resolve().parent
INPUT_PATH = PROJECT_DIR / "country_month_panel_data.csv"
PANEL_STRUCTURE_OUTPUT_PATH = PROJECT_DIR / "country_month_panel_balance.png"

PANEL_SPECS = [
    {"columns": ["tor_users", "log_tor_users"], "title": "Tor"},
    {
        "columns": [
            "tor_users",
            "log_tor_users",
            "n_conversations",
            "log_conversations",
        ],
        "title": "AI volume",
    },
    {
        "columns": [
            "tor_users",
            "log_tor_users",
            "n_conversations",
            "log_conversations",
            "mean_turns",
            "english_share",
            "chinese_share",
            "privacy_share",
            "mental_health_share",
            "substance_use_share",
            "drug_market_share",
        ],
        "title": "AI core controls/topics",
    },
    {
        "columns": [
            "tor_users",
            "log_tor_users",
            "n_conversations",
            "log_conversations",
            "mean_turns",
            "english_share",
            "chinese_share",
            "privacy_share",
            "mental_health_share",
            "substance_use_share",
            "drug_market_share",
            "l_privacy_share",
            "l_mental_health_share",
            "l_substance_use_share",
            "l_drug_market_share",
        ],
        "title": "AI lagged topics",
    },
]


def load_panel_structure_data():
    df = pd.read_csv(INPUT_PATH)
    df["country_code"] = df["country_code"].astype(str).str.strip()
    df["month_date"] = pd.to_datetime(df["month"], format="%Y-%m", errors="coerce")
    df["year"] = df["month_date"].dt.year
    df = df.dropna(subset=["country_code", "year"]).copy()
    df["year"] = df["year"].astype(int)

    required_columns = sorted({column for spec in PANEL_SPECS for column in spec["columns"]})
    missing_columns = sorted(set(required_columns) - set(df.columns))
    if missing_columns:
        raise ValueError(f"Missing required columns: {', '.join(missing_columns)}")

    for column in required_columns:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    all_countries = sorted(df["country_code"].drop_duplicates().tolist())
    all_years = np.sort(df["year"].unique())

    full_index = pd.MultiIndex.from_product(
        [all_countries, all_years], names=["country_code", "year"]
    ).to_frame(index=False)

    panel_flags = full_index.copy()
    for spec in PANEL_SPECS:
        spec_key = spec["title"]
        observed_by_month = (
            df[["country_code", "year", *spec["columns"]]]
            .assign(observed_flag=lambda data: data[spec["columns"]].notna().all(axis=1))
            .groupby(["country_code", "year"], as_index=False)["observed_flag"]
            .any()
        )
        panel_flags = panel_flags.merge(
            observed_by_month.rename(columns={"observed_flag": spec_key}),
            on=["country_code", "year"],
            how="left",
            sort=False,
        )
        panel_flags[spec_key] = panel_flags[spec_key].where(panel_flags[spec_key].notna(), False).astype(bool).astype(int)

    return panel_flags, all_countries, all_years


def plot_country_year_panel_structure():
    panel_data, all_countries, all_years = load_panel_structure_data()
    cmap = ListedColormap(["#F2F2F2", "#1f77b4"])

    fig, axes = plt.subplots(1, len(PANEL_SPECS), figsize=(20, 15), dpi=150)
    axes = np.atleast_1d(axes).flatten()

    for i, spec in enumerate(PANEL_SPECS):
        ax = axes[i]
        observed_matrix = (
            panel_data.pivot(index="country_code", columns="year", values=spec["title"])
            .reindex(index=all_countries, columns=all_years)
            .fillna(0)
            .astype(int)
        )

        ax.imshow(
            observed_matrix.to_numpy(),
            cmap=cmap,
            aspect="auto",
            interpolation="nearest",
            vmin=0,
            vmax=1,
            origin="upper",
        )

        year_tick_positions = np.linspace(0, len(all_years) - 1, num=min(8, len(all_years)), dtype=int)
        year_tick_positions = np.unique(year_tick_positions)
        ax.set_xticks(year_tick_positions)
        ax.set_xticklabels(all_years[year_tick_positions], rotation=0)
        ax.set_yticks(np.arange(len(all_countries)))
        ax.set_yticklabels(all_countries, fontsize=8)
        ax.set_xlabel("Year")
        ax.set_title(spec["title"], fontsize=12)

        ax.legend(
            handles=[
                Patch(facecolor="#1f77b4", edgecolor="none", label="Observed"),
                Patch(facecolor="#F2F2F2", edgecolor="none", label="Missing"),
            ],
            loc="upper right",
            frameon=True,
            facecolor="white",
        )

    fig.tight_layout()
    fig.savefig(PANEL_STRUCTURE_OUTPUT_PATH, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    plot_country_year_panel_structure()
