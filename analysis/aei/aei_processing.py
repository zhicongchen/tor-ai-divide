"""Build a country-level cross-section linking the Anthropic Economic Index (AEI)
to Tor bridge usage, Freedom House repression, World Bank controls, and WildChat
volume.

The AEI release (2026-06-26) reports Claude.ai usage for April and May 2026 by
country. It complements the WildChat/Tor country-month panel in two ways:

1. Claude is geofenced by the vendor (Anthropic) in a set of unsupported regions,
   including mainland China, Hong Kong, Macau, Russia, Iran, and North Korea. AEI
   therefore offers a second, independent AI-usage trace in which the access
   regime is vendor restriction rather than state censorship.
2. Within supported countries, Claude is not state-blocked, so a bridge-usage
   association with Claude usage would indicate a general circumvention-capacity
   (or digital-sophistication) channel rather than a service-specific one.

Run from the project root or from analysis/:

    python analysis/aei/aei_processing.py
"""
from __future__ import annotations

import json
import math
import zipfile
from pathlib import Path

import pandas as pd


ANALYSIS_DIR = Path(__file__).resolve().parent  # analysis/aei
PROJECT_DIR = ANALYSIS_DIR.parents[1]
TOR_DIR = PROJECT_DIR / "analysis" / "tor"
RAW_DIR = PROJECT_DIR / "local" / "rawdata"
AEI_ZIP = RAW_DIR / "anthropic_economic_index" / "release-2026-06-26.zip"
AEI_CLAUDE_AI_MEMBER = "aei_claude_ai_2026-06-26.csv"
BRIDGE_PATH = RAW_DIR / "userstats-bridge-country.csv"
COV_DIR = RAW_DIR / "country_covariates"
FH_PATH = COV_DIR / "freedom_house_all_data.xlsx"
CROSSWALK_PATH = TOR_DIR / "panel_data_country_crosswalk.csv"
WILDCHAT_MONTHLY_PATH = TOR_DIR / "panel_data_wildchat_country_month_raw.csv"  # from bridge_blocking_processing.py

OUT_CROSS_SECTION = ANALYSIS_DIR / "aei_country_cross_section.csv"
OUT_AEI_LONG = ANALYSIS_DIR / "aei_country_month_overall.csv"
OUT_QUALITY = ANALYSIS_DIR / "aei_quality.json"

AEI_MONTHS = ["2026-04-01", "2026-05-01"]
WILDCHAT_WINDOW = ("2023-04-01", "2024-04-01")
FH_EDITION = 2025  # Freedom in the World 2025 edition (covers calendar year 2024)

OVERALL_METRICS = [
    "usage_per_capita_index",
    "usage_pct",
    "use_case_work_pct",
    "use_case_personal_pct",
    "use_case_coursework_pct",
    "collaboration_learning_pct",
    "collaboration_directive_pct",
    "collaboration_bucket_automation_pct",
    "collaboration_bucket_augmentation_pct",
    "human_education_years_mean",
    "ai_autonomy_mean",
]

REQUEST_MAJOR_TOPICS = {
    "Cybersecurity & Threat Detection": "req_cybersecurity_pct",
    "Existential, Relational, and Emotional Support": "req_emotional_support_pct",
    "Software Development": "req_software_dev_pct",
    "Education & Learning": "req_education_pct",
    "Companionship & General Conversation": "req_companionship_pct",
}

# Anthropic Supported Regions Policy, https://www.anthropic.com/supported-countries
# (accessed 2026-12-05; page shows "Effective Nov 12, 2026"). Countries with Tor
# bridge observations that are NOT on the supported list. Ukraine is supported
# except for occupied regions and is treated as supported at the country level.
CLAUDE_UNSUPPORTED_ISO2 = {
    "cn": "China",
    "hk": "Hong Kong",
    "mo": "Macau",
    "ru": "Russia",
    "ir": "Iran",
    "kp": "North Korea",
    "by": "Belarus",
    "cu": "Cuba",
    "sy": "Syria",
    "ve": "Venezuela",
    "af": "Afghanistan",
    "mm": "Myanmar",
    "ye": "Yemen",
}

# ISO 3166-1 alpha-2 -> alpha-3 for sovereign states and the territories used here.
ISO2_TO_ISO3 = {
    "ad": "AND", "ae": "ARE", "af": "AFG", "ag": "ATG", "al": "ALB", "am": "ARM",
    "ao": "AGO", "ar": "ARG", "at": "AUT", "au": "AUS", "az": "AZE", "ba": "BIH",
    "bb": "BRB", "bd": "BGD", "be": "BEL", "bf": "BFA", "bg": "BGR", "bh": "BHR",
    "bi": "BDI", "bj": "BEN", "bn": "BRN", "bo": "BOL", "br": "BRA", "bs": "BHS",
    "bt": "BTN", "bw": "BWA", "by": "BLR", "bz": "BLZ", "ca": "CAN", "cd": "COD",
    "cf": "CAF", "cg": "COG", "ch": "CHE", "ci": "CIV", "cl": "CHL", "cm": "CMR",
    "cn": "CHN", "co": "COL", "cr": "CRI", "cu": "CUB", "cv": "CPV", "cy": "CYP",
    "cz": "CZE", "de": "DEU", "dj": "DJI", "dk": "DNK", "dm": "DMA", "do": "DOM",
    "dz": "DZA", "ec": "ECU", "ee": "EST", "eg": "EGY", "er": "ERI", "es": "ESP",
    "et": "ETH", "fi": "FIN", "fj": "FJI", "fm": "FSM", "fr": "FRA", "ga": "GAB",
    "gb": "GBR", "gd": "GRD", "ge": "GEO", "gh": "GHA", "gm": "GMB", "gn": "GIN",
    "gq": "GNQ", "gr": "GRC", "gt": "GTM", "gw": "GNB", "gy": "GUY", "hk": "HKG",
    "hn": "HND", "hr": "HRV", "ht": "HTI", "hu": "HUN", "id": "IDN", "ie": "IRL",
    "il": "ISR", "in": "IND", "iq": "IRQ", "ir": "IRN", "is": "ISL", "it": "ITA",
    "jm": "JAM", "jo": "JOR", "jp": "JPN", "ke": "KEN", "kg": "KGZ", "kh": "KHM",
    "ki": "KIR", "km": "COM", "kn": "KNA", "kp": "PRK", "kr": "KOR", "kw": "KWT",
    "kz": "KAZ", "la": "LAO", "lb": "LBN", "lc": "LCA", "li": "LIE", "lk": "LKA",
    "lr": "LBR", "ls": "LSO", "lt": "LTU", "lu": "LUX", "lv": "LVA", "ly": "LBY",
    "ma": "MAR", "mc": "MCO", "md": "MDA", "me": "MNE", "mg": "MDG", "mh": "MHL",
    "mk": "MKD", "ml": "MLI", "mm": "MMR", "mn": "MNG", "mo": "MAC", "mr": "MRT",
    "mt": "MLT", "mu": "MUS", "mv": "MDV", "mw": "MWI", "mx": "MEX", "my": "MYS",
    "mz": "MOZ", "na": "NAM", "ne": "NER", "ng": "NGA", "ni": "NIC", "nl": "NLD",
    "no": "NOR", "np": "NPL", "nr": "NRU", "nz": "NZL", "om": "OMN", "pa": "PAN",
    "pe": "PER", "pg": "PNG", "ph": "PHL", "pk": "PAK", "pl": "POL", "pr": "PRI",
    "ps": "PSE", "pt": "PRT", "pw": "PLW", "py": "PRY", "qa": "QAT", "ro": "ROU",
    "rs": "SRB", "ru": "RUS", "rw": "RWA", "sa": "SAU", "sb": "SLB", "sc": "SYC",
    "sd": "SDN", "se": "SWE", "sg": "SGP", "si": "SVN", "sk": "SVK", "sl": "SLE",
    "sm": "SMR", "sn": "SEN", "so": "SOM", "sr": "SUR", "ss": "SSD", "st": "STP",
    "sv": "SLV", "sy": "SYR", "sz": "SWZ", "td": "TCD", "tg": "TGO", "th": "THA",
    "tj": "TJK", "tl": "TLS", "tm": "TKM", "tn": "TUN", "to": "TON", "tr": "TUR",
    "tt": "TTO", "tv": "TUV", "tw": "TWN", "tz": "TZA", "ua": "UKR", "ug": "UGA",
    "us": "USA", "uy": "URY", "uz": "UZB", "va": "VAT", "vc": "VCT", "ve": "VEN",
    "vn": "VNM", "vu": "VUT", "ws": "WSM", "xk": "XKX", "ye": "YEM", "za": "ZAF",
    "zm": "ZMB", "zw": "ZWE",
}
ISO3_TO_ISO2 = {v: k for k, v in ISO2_TO_ISO3.items()}

# Freedom House names that differ from the project crosswalk.
FH_NAME_OVERRIDES = {
    "Bosnia and Herzegovina": "ba",
    "Congo (Brazzaville)": "cg",
    "Congo (Kinshasa)": "cd",
    "Cote d'Ivoire": "ci",
    "Côte d'Ivoire": "ci",
    "Eswatini": "sz",
    "The Gambia": "gm",
    "Gambia": "gm",
    "North Macedonia": "mk",
    "Timor-Leste": "tl",
    "Türkiye": "tr",
    "Turkey": "tr",
    "Hong Kong": "hk",
    "Macau": "mo",
    "Taiwan": "tw",
    "Kosovo": "xk",
    "Palestine": "ps",
    "St. Kitts and Nevis": "kn",
    "St. Lucia": "lc",
    "St. Vincent and the Grenadines": "vc",
    "Sao Tome and Principe": "st",
    "Micronesia": "fm",
    "Czech Republic": "cz",
    "Netherlands": "nl",
    "North Korea": "kp",
    "South Korea": "kr",
    "Central African Republic": "cf",
    "Chad": "td",
    "Equatorial Guinea": "gq",
    "Guinea": "gn",
    "Guinea-Bissau": "gw",
    "Lesotho": "ls",
    "Papua New Guinea": "pg",
}


def read_aei_country() -> pd.DataFrame:
    """Read the claude_ai file and keep country-level rows of interest."""
    usecols = ["date_start", "geo_id", "geo_level", "category_name", "hierarchy_level", "metric_id", "value", "node_name"]
    with zipfile.ZipFile(AEI_ZIP) as zf, zf.open(AEI_CLAUDE_AI_MEMBER) as handle:
        chunks = []
        for chunk in pd.read_csv(handle, usecols=usecols, keep_default_na=False, chunksize=500_000):
            chunk = chunk[chunk["geo_level"] == "country"]
            keep = (chunk["category_name"] == "overall") | (
                (chunk["category_name"] == "request")
                & (chunk["hierarchy_level"] == 2)
                & (chunk["metric_id"] == "pct")
                & chunk["node_name"].isin(REQUEST_MAJOR_TOPICS)
            )
            chunks.append(chunk[keep])
    aei = pd.concat(chunks, ignore_index=True)
    aei["value"] = pd.to_numeric(aei["value"], errors="coerce")
    return aei


def build_aei_wide(aei: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    overall = aei[(aei["category_name"] == "overall") & aei["metric_id"].isin(OVERALL_METRICS)]
    overall_month = overall.pivot_table(
        index=["geo_id", "date_start"], columns="metric_id", values="value", aggfunc="first"
    ).reset_index()

    request = aei[aei["category_name"] == "request"].copy()
    request["metric_id"] = request["node_name"].map(REQUEST_MAJOR_TOPICS)
    request_month = request.pivot_table(
        index=["geo_id", "date_start"], columns="metric_id", values="value", aggfunc="first"
    ).reset_index()

    month = overall_month.merge(request_month, how="left", on=["geo_id", "date_start"])
    month = month.rename(columns={"geo_id": "iso3", "date_start": "month"})
    month["country_code"] = month["iso3"].map(ISO3_TO_ISO2)

    value_cols = [c for c in month.columns if c not in {"iso3", "month", "country_code"}]
    wide = month.groupby(["iso3", "country_code"], dropna=False)[value_cols].mean().reset_index()
    months_published = month.groupby("iso3")["month"].nunique().rename("aei_months_published")
    wide = wide.merge(months_published, how="left", on="iso3")
    wide = wide.rename(columns={c: f"aei_{c}" for c in value_cols})
    return wide, month


def build_bridge() -> pd.DataFrame:
    """Mean daily bridge users in the AEI window (Apr-May 2026) and, for
    period-matched WildChat comparisons, in the WildChat window (Apr 2023-Apr 2024)."""
    bridge = pd.read_csv(BRIDGE_PATH, comment="#")
    bridge = bridge[bridge["country"].notna() & ~bridge["country"].isin(["", "??"])].copy()
    bridge["month"] = pd.to_datetime(bridge["date"]).dt.to_period("M").dt.to_timestamp().dt.strftime("%Y-%m-01")
    monthly = bridge.groupby(["country", "month"], as_index=False)["users"].mean()

    aei_window = monthly[monthly["month"].isin(AEI_MONTHS)]
    out = aei_window.groupby("country", as_index=False)["users"].mean().rename(columns={"users": "bridge_users"})
    wc_window = monthly[(monthly["month"] >= WILDCHAT_WINDOW[0]) & (monthly["month"] <= WILDCHAT_WINDOW[1])]
    wc = wc_window.groupby("country", as_index=False)["users"].mean().rename(columns={"users": "bridge_users_wc_window"})
    out = out.merge(wc, how="outer", on="country")
    return out.rename(columns={"country": "country_code"})


def latest_wb(filename: str, value_name: str) -> pd.DataFrame:
    df = pd.read_csv(COV_DIR / filename, skiprows=4)
    years = [c for c in df.columns if c.isdigit() and 2018 <= int(c) <= 2025]
    long = df.melt(id_vars=["Country Code"], value_vars=years, var_name="year", value_name=value_name)
    long[value_name] = pd.to_numeric(long[value_name], errors="coerce")
    long = long.dropna(subset=[value_name]).sort_values("year")
    latest = long.groupby("Country Code").tail(1)
    return latest.rename(columns={"Country Code": "iso3", "year": f"{value_name}_year"})


def load_wb() -> pd.DataFrame:
    internet = latest_wb("internet_users_pct.csv", "internet_penetration")
    population = latest_wb("population_total.csv", "population")
    trade = latest_wb("trade_pct_gdp.csv", "openness")
    meta = pd.read_csv(COV_DIR / "internet_users_pct_metadata_country.csv")
    meta = meta.rename(columns={"Country Code": "iso3", "IncomeGroup": "income_group"})[["iso3", "income_group"]]
    out = internet.merge(population, how="outer", on="iso3").merge(trade, how="outer", on="iso3").merge(meta, how="left", on="iso3")
    return out


def load_freedom_house() -> pd.DataFrame:
    fh = pd.read_excel(FH_PATH, sheet_name="FIW13-25", header=1)
    fh = fh[fh["Edition"] == FH_EDITION][["Country/Territory", "Status", "Total"]]
    crosswalk = pd.read_csv(CROSSWALK_PATH)
    name_map = dict(zip(crosswalk["country_name"], crosswalk["country_code"]))
    name_map.update(FH_NAME_OVERRIDES)
    fh["country_code"] = fh["Country/Territory"].map(name_map)
    fh = fh.dropna(subset=["country_code"]).rename(columns={"Status": "freedom_status", "Total": "freedom_total"})
    fh["freedom_total"] = pd.to_numeric(fh["freedom_total"], errors="coerce")
    return fh[["country_code", "freedom_status", "freedom_total"]].drop_duplicates("country_code")


def load_wildchat_totals() -> pd.DataFrame:
    wc = pd.read_csv(WILDCHAT_MONTHLY_PATH)
    out = wc.groupby("country_code", as_index=False).agg(
        wildchat_conversations=("wildchat_conversations", "sum"),
        wildchat_months_observed=("month", "nunique"),
    )
    return out


def log1p_safe(x: float) -> float:
    return math.log1p(x) if pd.notna(x) and x >= 0 else math.nan


def build() -> None:
    aei = read_aei_country()
    aei_wide, aei_month = build_aei_wide(aei)
    aei_month.to_csv(OUT_AEI_LONG, index=False)

    bridge = build_bridge()
    wb = load_wb()
    fh = load_freedom_house()
    wildchat = load_wildchat_totals()

    # Universe: every sovereign/territory code observed in bridge, AEI, or WildChat.
    codes = set(bridge["country_code"]) | set(aei_wide["country_code"].dropna()) | set(wildchat["country_code"])
    codes = sorted(c for c in codes if c in ISO2_TO_ISO3)
    cs = pd.DataFrame({"country_code": codes})
    cs["iso3"] = cs["country_code"].map(ISO2_TO_ISO3)
    cs = cs.merge(aei_wide.drop(columns=["country_code"]), how="left", on="iso3")
    cs = cs.merge(bridge, how="left", on="country_code")
    cs = cs.merge(wb, how="left", on="iso3")
    cs = cs.merge(fh, how="left", on="country_code")
    cs = cs.merge(wildchat, how="left", on="country_code")

    cs["aei_published"] = cs["aei_usage_per_capita_index"].notna().astype(int)
    cs["claude_unsupported"] = cs["country_code"].isin(CLAUDE_UNSUPPORTED_ISO2).astype(int)
    cs["wildchat_conversations"] = cs["wildchat_conversations"].fillna(0)
    cs["wildchat_observed"] = (cs["wildchat_conversations"] > 0).astype(int)
    cs["bridge_users"] = cs["bridge_users"].fillna(0)

    cs["population_log"] = cs["population"].map(lambda x: math.log(x) if pd.notna(x) and x > 0 else math.nan)
    cs["bridge_users_per_million"] = cs["bridge_users"] / cs["population"] * 1_000_000
    cs["log_bridge_users_per_million"] = cs["bridge_users_per_million"].map(log1p_safe)
    cs["log_bridge_users"] = cs["bridge_users"].map(log1p_safe)
    cs["bridge_users_wc_window"] = cs["bridge_users_wc_window"].fillna(0)
    cs["log_bridge_users_per_million_wc_window"] = (
        cs["bridge_users_wc_window"] / cs["population"] * 1_000_000
    ).map(log1p_safe)
    cs["wildchat_per_million"] = cs["wildchat_conversations"] / cs["population"] * 1_000_000
    cs["log_wildchat_per_million"] = cs["wildchat_per_million"].map(log1p_safe)
    cs["log_aei_usage_index"] = cs["aei_usage_per_capita_index"].map(
        lambda x: math.log(x) if pd.notna(x) and x > 0 else math.nan
    )
    cs["repression_score"] = 100 - cs["freedom_total"]
    mu = cs["repression_score"].mean(skipna=True)
    sd = cs["repression_score"].std(skipna=True)
    cs["repression_z"] = (cs["repression_score"] - mu) / sd
    cs.to_csv(OUT_CROSS_SECTION, index=False)

    unsupported = cs[cs["claude_unsupported"] == 1]
    quality = {
        "aei_release": "2026-06-26",
        "aei_months": AEI_MONTHS,
        "aei_countries_published_any_month": int(cs["aei_published"].sum()),
        "aei_countries_published_by_month": aei_month.groupby("month")["iso3"].nunique().to_dict(),
        "aei_iso3_unmapped": sorted(set(aei_wide.loc[aei_wide["country_code"].isna(), "iso3"])),
        "cross_section_rows": int(len(cs)),
        "rows_with_bridge_users_positive": int((cs["bridge_users"] > 0).sum()),
        "rows_with_freedom_house": int(cs["freedom_total"].notna().sum()),
        "rows_with_population": int(cs["population"].notna().sum()),
        "rows_with_internet": int(cs["internet_penetration"].notna().sum()),
        "freedom_house_edition": FH_EDITION,
        "claude_unsupported_countries": sorted(CLAUDE_UNSUPPORTED_ISO2.values()),
        "claude_unsupported_published_in_aei": unsupported.loc[unsupported["aei_published"] == 1, "country_code"].tolist(),
        "claude_unsupported_observed_in_wildchat": unsupported.loc[
            unsupported["wildchat_observed"] == 1, ["country_code", "wildchat_conversations"]
        ].to_dict(orient="records"),
        "supported_policy_source": "https://www.anthropic.com/supported-countries (accessed 2026-12-05; effective Nov 12, 2026)",
        "note": (
            "AEI publishes a country only if it meets Anthropic's aggregation thresholds and geography sample floor; "
            "a missing country means not published, not necessarily zero usage. AEI geography is assigned by Anthropic "
            "and, like WildChat, is likely network-location based."
        ),
    }
    OUT_QUALITY.write_text(json.dumps(quality, indent=2, default=str), encoding="utf-8")
    print(json.dumps(quality, indent=2, default=str))


if __name__ == "__main__":
    build()
