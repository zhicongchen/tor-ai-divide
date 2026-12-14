"""Language and length composition of WildChat by Claude access status.

Aggregates the country-month panel to conversation-weighted English share,
Chinese share and mean turns for Claude-supported vs. Claude-unsupported
regions (and selected countries), plus the monthly share of WildChat
conversations from unsupported regions. Restricted to countries with World
Bank population data (the AEI cross-section sample), so that totals match the
coverage crosstab in analysis/aei/aei_analysis.R (drops Taiwan and Gibraltar).

Run from the project root:
    python analysis/tor/wildchat_access_group_composition.py
"""

from pathlib import Path

import pandas as pd

TOR_DIR = Path(__file__).resolve().parent
PANEL = TOR_DIR / "country_month_bridge_wildchat_panel.csv"
CROSS_SECTION = TOR_DIR.parent / "aei" / "aei_country_cross_section.csv"
OUT_GROUPS = TOR_DIR / "wildchat_access_group_composition.csv"
OUT_MONTHLY = TOR_DIR / "wildchat_unsupported_monthly_share.csv"

# Regions absent from Anthropic's Supported Regions Policy (accessed 2026-12-05);
# same list as analysis/aei/aei_processing.py.
CLAUDE_UNSUPPORTED = {"af", "by", "cn", "cu", "hk", "ir", "kp", "mm", "mo", "ru", "sy", "ve", "ye"}
SELECTED = ["us", "ru", "cn", "hk", "ir", "by"]


def weighted(group: pd.DataFrame) -> pd.Series:
    n = group["wildchat_conversations"].sum()
    w = group["wildchat_conversations"]
    return pd.Series(
        {
            "conversations": n,
            "english_share": (group["english_share"] * w).sum() / n,
            "chinese_share": (group["chinese_share"] * w).sum() / n,
            "mean_turns": (group["mean_turns"] * w).sum() / n,
        }
    )


def main() -> None:
    panel = pd.read_csv(PANEL)
    cs = pd.read_csv(CROSS_SECTION)
    with_population = set(cs.loc[cs["population"].notna(), "country_code"])
    panel = panel[(panel["wildchat_conversations"] > 0) & panel["country_code"].isin(with_population)].copy()
    panel["claude_access"] = panel["country_code"].map(
        lambda c: "Claude unsupported" if c in CLAUDE_UNSUPPORTED else "Claude supported"
    )

    groups = panel.groupby("claude_access").apply(weighted, include_groups=False)
    countries = (
        panel[panel["country_code"].isin(SELECTED)]
        .groupby("country_code")
        .apply(weighted, include_groups=False)
    )
    out = pd.concat([groups, countries]).rename_axis("group").reset_index()
    out.to_csv(OUT_GROUPS, index=False)

    monthly = panel.groupby(["month", "claude_access"])["wildchat_conversations"].sum().unstack()
    monthly["unsupported_share"] = monthly["Claude unsupported"] / monthly.sum(axis=1)
    monthly.reset_index().to_csv(OUT_MONTHLY, index=False)

    print(out.round(3).to_string(index=False))
    print(monthly.round(3).to_string())


if __name__ == "__main__":
    main()
