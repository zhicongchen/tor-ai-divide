from __future__ import annotations

import csv
import json
import math
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import pandas as pd


PROJECT_DIR = Path(__file__).resolve().parent  # analysis/tor
ROOT_DIR = PROJECT_DIR.parents[1]
RAW_DIR = ROOT_DIR / "local" / "rawdata"
RAW_WILDCHAT_PATH = RAW_DIR / "wildchat_all.jsonl"
RAW_BRIDGE_PATH = RAW_DIR / "userstats-bridge-country.csv"
RAW_COVARIATE_DIR = RAW_DIR / "country_covariates"

WILDCHAT_MONTHLY_PATH = PROJECT_DIR / "panel_data_wildchat_country_month_raw.csv"
BRIDGE_MONTHLY_PATH = PROJECT_DIR / "panel_data_bridge_country_month.csv"
PANEL_PATH = PROJECT_DIR / "country_month_bridge_wildchat_panel.csv"
EVENTS_PATH = PROJECT_DIR / "blocking_events.csv"
QUALITY_PATH = PROJECT_DIR / "panel_data_quality.json"


COUNTRY_OVERRIDES = {
    "Afghanistan": "af",
    "Albania": "al",
    "Algeria": "dz",
    "Argentina": "ar",
    "Armenia": "am",
    "Australia": "au",
    "Austria": "at",
    "Azerbaijan": "az",
    "Bahrain": "bh",
    "Bangladesh": "bd",
    "Belgium": "be",
    "Belarus": "by",
    "Bolivia": "bo",
    "Bosnia & Herzegovina": "ba",
    "Brazil": "br",
    "Bulgaria": "bg",
    "Canada": "ca",
    "Cambodia": "kh",
    "Cameroon": "cm",
    "Chile": "cl",
    "China": "cn",
    "Colombia": "co",
    "Costa Rica": "cr",
    "Croatia": "hr",
    "Cuba": "cu",
    "Czechia": "cz",
    "Cyprus": "cy",
    "Czech Republic": "cz",
    "Denmark": "dk",
    "Dominican Republic": "do",
    "DR Congo": "cd",
    "Ecuador": "ec",
    "Egypt": "eg",
    "Estonia": "ee",
    "Ethiopia": "et",
    "Finland": "fi",
    "France": "fr",
    "Georgia": "ge",
    "Germany": "de",
    "Ghana": "gh",
    "Gibraltar": "gi",
    "Greece": "gr",
    "Guatemala": "gt",
    "Hong Kong": "hk",
    "Hungary": "hu",
    "India": "in",
    "Indonesia": "id",
    "Iran": "ir",
    "Ireland": "ie",
    "Israel": "il",
    "Italy": "it",
    "Iraq": "iq",
    "Jamaica": "jm",
    "Japan": "jp",
    "Jordan": "jo",
    "Kazakhstan": "kz",
    "Kenya": "ke",
    "Kyrgyzstan": "kg",
    "Kuwait": "kw",
    "Lebanon": "lb",
    "Latvia": "lv",
    "Lithuania": "lt",
    "Luxembourg": "lu",
    "Macao": "mo",
    "Macau": "mo",
    "Malaysia": "my",
    "Malta": "mt",
    "Mexico": "mx",
    "Moldova": "md",
    "Morocco": "ma",
    "Mauritius": "mu",
    "Myanmar": "mm",
    "Nepal": "np",
    "Netherlands": "nl",
    "New Zealand": "nz",
    "Nigeria": "ng",
    "North Korea": "kp",
    "Norway": "no",
    "Oman": "om",
    "Pakistan": "pk",
    "Panama": "pa",
    "Palestine": "ps",
    "Peru": "pe",
    "Philippines": "ph",
    "Poland": "pl",
    "Portugal": "pt",
    "Puerto Rico": "pr",
    "Qatar": "qa",
    "Romania": "ro",
    "Rwanda": "rw",
    "Russia": "ru",
    "Saudi Arabia": "sa",
    "Serbia": "rs",
    "Singapore": "sg",
    "Slovakia": "sk",
    "Slovenia": "si",
    "South Africa": "za",
    "South Korea": "kr",
    "Spain": "es",
    "Sri Lanka": "lk",
    "Syria": "sy",
    "Sweden": "se",
    "Switzerland": "ch",
    "Taiwan": "tw",
    "Thailand": "th",
    "Tunisia": "tn",
    "Turkey": "tr",
    "Türkiye": "tr",
    "The Netherlands": "nl",
    "Ukraine": "ua",
    "United Arab Emirates": "ae",
    "United Kingdom": "gb",
    "United States": "us",
    "Uruguay": "uy",
    "Uzbekistan": "uz",
    "Venezuela": "ve",
    "Vietnam": "vn",
    "Yemen": "ye",
}

ISO3_BY_CODE = {
    "ae": "ARE", "af": "AFG", "al": "ALB", "am": "ARM", "ar": "ARG", "at": "AUT",
    "au": "AUS", "az": "AZE", "ba": "BIH", "bd": "BGD", "be": "BEL", "bg": "BGR",
    "bh": "BHR", "bo": "BOL", "br": "BRA", "by": "BLR", "ca": "CAN", "ch": "CHE",
    "cl": "CHL", "cm": "CMR", "cn": "CHN", "co": "COL", "cr": "CRI", "cu": "CUB",
    "cy": "CYP", "cz": "CZE", "de": "DEU", "dk": "DNK", "do": "DOM", "dz": "DZA",
    "ec": "ECU", "ee": "EST", "eg": "EGY", "es": "ESP", "et": "ETH", "fi": "FIN",
    "fr": "FRA", "gb": "GBR", "ge": "GEO", "gh": "GHA", "gi": "GIB", "gt": "GTM",
    "gr": "GRC", "hk": "HKG", "hr": "HRV", "hu": "HUN", "id": "IDN", "ie": "IRL",
    "il": "ISR", "in": "IND", "iq": "IRQ", "ir": "IRN", "it": "ITA", "jm": "JAM",
    "jo": "JOR", "jp": "JPN", "ke": "KEN", "kg": "KGZ", "kh": "KHM", "kp": "PRK",
    "kr": "KOR", "kw": "KWT", "kz": "KAZ", "lb": "LBN", "lk": "LKA", "lt": "LTU",
    "lu": "LUX", "lv": "LVA", "ma": "MAR", "md": "MDA", "mk": "MKD", "mm": "MMR",
    "mo": "MAC", "mt": "MLT", "mu": "MUS", "mx": "MEX", "my": "MYS", "ng": "NGA", "nl": "NLD",
    "no": "NOR", "np": "NPL", "nz": "NZL", "om": "OMN", "pa": "PAN", "pe": "PER", "ph": "PHL",
    "pk": "PAK", "pl": "POL", "pr": "PRI", "ps": "PSE", "pt": "PRT", "qa": "QAT",
    "ro": "ROU", "rs": "SRB", "ru": "RUS", "rw": "RWA", "sa": "SAU", "se": "SWE",
    "sg": "SGP", "si": "SVN", "sk": "SVK", "sy": "SYR", "th": "THA", "tn": "TUN",
    "tr": "TUR", "tw": "TWN", "ua": "UKR", "us": "USA", "uy": "URY", "uz": "UZB",
    "ve": "VEN", "vn": "VNM", "ye": "YEM", "za": "ZAF",
}

FH_NAME_BY_CODE = {
    "cn": "China",
    "hk": "Hong Kong",
    "ir": "Iran",
    "it": "Italy",
    "kp": "North Korea",
    "mo": "Macau",
    "ru": "Russia",
    "tw": "Taiwan",
    "ve": "Venezuela",
    "vn": "Vietnam",
    "tr": "Turkey",
    "sy": "Syria",
    "la": "Laos",
    "kr": "South Korea",
}


def normalize_key(value: str | None) -> str:
    return "".join(ch for ch in str(value or "").lower() if ch.isalnum())


def resolve_country_code(country: str | None) -> str | None:
    if not country:
        return None
    country = str(country).strip()
    if len(country) == 2 and country.isalpha():
        return country.lower()
    return COUNTRY_OVERRIDES.get(country)


def parse_month(timestamp: str | None) -> str | None:
    if not timestamp:
        return None
    try:
        return datetime.fromisoformat(timestamp.replace("Z", "+00:00")).strftime("%Y-%m-01")
    except ValueError:
        return None


def build_wildchat_monthly() -> tuple[pd.DataFrame, dict]:
    if not RAW_WILDCHAT_PATH.exists():
        raise FileNotFoundError(f"Missing {RAW_WILDCHAT_PATH}")

    buckets: dict[tuple[str, str], dict] = {}
    unmatched = defaultdict(int)
    rows_seen = 0
    rows_matched = 0

    with RAW_WILDCHAT_PATH.open("r", encoding="utf-8") as handle:
        for line in handle:
            rows_seen += 1
            row = json.loads(line)
            country_code = resolve_country_code(row.get("country"))
            month = parse_month(row.get("timestamp"))
            conversation_hash = row.get("conversation_hash")
            if not month or not conversation_hash:
                continue
            if not country_code:
                unmatched[row.get("country") or ""] += 1
                continue
            rows_matched += 1
            key = (country_code, month)
            bucket = buckets.setdefault(
                key,
                {
                    "conversation_hashes": set(),
                    "turn_sum": 0.0,
                    "turn_count": 0,
                    "english_count": 0,
                    "chinese_count": 0,
                    "language_count": 0,
                },
            )
            bucket["conversation_hashes"].add(conversation_hash)
            turn = row.get("turn")
            if isinstance(turn, (int, float)):
                bucket["turn_sum"] += float(turn)
                bucket["turn_count"] += 1
            language = row.get("language")
            if language:
                bucket["language_count"] += 1
                bucket["english_count"] += int(language == "English")
                bucket["chinese_count"] += int(language == "Chinese")

    records = []
    for (country_code, month), bucket in buckets.items():
        n = len(bucket["conversation_hashes"])
        language_n = bucket["language_count"]
        records.append(
            {
                "country_code": country_code,
                "month": month,
                "wildchat_conversations": n,
                "wildchat_users": n,
                "mean_turns": bucket["turn_sum"] / bucket["turn_count"] if bucket["turn_count"] else math.nan,
                "english_share": bucket["english_count"] / language_n if language_n else math.nan,
                "chinese_share": bucket["chinese_count"] / language_n if language_n else math.nan,
            }
        )

    wildchat = pd.DataFrame.from_records(records).sort_values(["country_code", "month"])
    quality = {
        "wildchat_raw_rows": rows_seen,
        "wildchat_matched_rows": rows_matched,
        "wildchat_unmatched_rows": sum(unmatched.values()),
        "wildchat_unmatched_top": sorted(unmatched.items(), key=lambda item: item[1], reverse=True)[:25],
        "wildchat_month_min": wildchat["month"].min(),
        "wildchat_month_max": wildchat["month"].max(),
        "wildchat_countries": int(wildchat["country_code"].nunique()),
        "wildchat_country_month_rows": int(len(wildchat)),
    }
    wildchat.to_csv(WILDCHAT_MONTHLY_PATH, index=False)
    return wildchat, quality


def build_bridge_monthly(month_min: str, month_max: str) -> pd.DataFrame:
    bridge_daily = pd.read_csv(RAW_BRIDGE_PATH, comment="#")
    bridge_daily = bridge_daily.loc[
        bridge_daily["country"].notna()
        & (bridge_daily["country"] != "")
        & (bridge_daily["country"] != "??")
    ].copy()
    bridge_daily["date"] = pd.to_datetime(bridge_daily["date"])
    bridge_daily["month"] = bridge_daily["date"].dt.to_period("M").dt.to_timestamp()
    bridge = (
        bridge_daily.groupby(["country", "month"], as_index=False)["users"]
        .mean()
        .rename(columns={"country": "country_code", "users": "bridge_users"})
    )
    bridge["month"] = bridge["month"].dt.strftime("%Y-%m-01")
    bridge = bridge.loc[(bridge["month"] >= month_min) & (bridge["month"] <= month_max)].copy()
    bridge.to_csv(BRIDGE_MONTHLY_PATH, index=False)
    return bridge


def read_wb_indicator(filename: str, value_name: str) -> pd.DataFrame:
    df = pd.read_csv(RAW_COVARIATE_DIR / filename, skiprows=4)
    df = df.rename(columns={"Country Name": "country_name_wb", "Country Code": "iso3"})
    df = df[["country_name_wb", "iso3", "2023", "2024"]]
    return df.melt(
        id_vars=["country_name_wb", "iso3"], var_name="year", value_name=value_name
    ).assign(year=lambda d: d["year"].astype(int), **{value_name: lambda d: pd.to_numeric(d[value_name], errors="coerce")})


def load_covariates(country_codes: list[str]) -> pd.DataFrame:
    internet = read_wb_indicator("internet_users_pct.csv", "internet_penetration")
    population = read_wb_indicator("population_total.csv", "population")
    openness = read_wb_indicator("trade_pct_gdp.csv", "openness")
    wb_cov = internet.merge(population, how="outer", on=["country_name_wb", "iso3", "year"])
    wb_cov = wb_cov.merge(openness, how="outer", on=["country_name_wb", "iso3", "year"])
    wb_cov["population_log"] = wb_cov["population"].map(lambda x: math.log(x) if pd.notna(x) and x > 0 else math.nan)

    wb_bridge = pd.DataFrame({"country_code": country_codes})
    wb_bridge["iso3"] = wb_bridge["country_code"].map(ISO3_BY_CODE)
    wb = wb_bridge.merge(wb_cov, how="left", on="iso3")[
        ["country_code", "year", "internet_penetration", "population", "population_log", "openness"]
    ]

    fh_cov = pd.read_csv(PROJECT_DIR / "panel_data_country_year_covariates.csv")
    fh_cov = fh_cov[["country_code", "year", "freedom_status", "freedom_total"]]
    out = wb.merge(fh_cov[["country_code", "year", "freedom_status", "freedom_total"]], how="outer", on=["country_code", "year"])
    out["freedom_total"] = pd.to_numeric(out["freedom_total"], errors="coerce")
    out["repression_score"] = 100 - out["freedom_total"]
    mean = out["repression_score"].mean(skipna=True)
    std = out["repression_score"].std(skipna=True)
    out["repression_z"] = (out["repression_score"] - mean) / std
    return out


def write_events() -> None:
    events = pd.DataFrame(
        [
            ("cn", "Mainland China", "2023-03-02", "Chinese government (Great Firewall)", "state_block"),
            # OpenAI has never offered ChatGPT in these regions (not on its supported-countries
            # list since launch, 2022-11-30). On 2024-07-09 it escalated to actively blocking API
            # traffic from them. The exclusion is constant over the WildChat window.
            ("cn", "Mainland China", "2022-11-30", "OpenAI", "vendor_exclusion"),
            ("hk", "Hong Kong", "2022-11-30", "OpenAI", "vendor_exclusion"),
            ("mo", "Macau", "2022-11-30", "OpenAI", "vendor_exclusion"),
            ("ru", "Russia", "2022-11-30", "OpenAI", "vendor_exclusion"),
            ("ir", "Iran", "2022-11-30", "OpenAI", "vendor_exclusion"),
            ("kp", "North Korea", "2022-11-30", "OpenAI", "vendor_exclusion"),
            ("cn", "Mainland China", "2024-07-09", "OpenAI", "vendor_enforcement"),
            ("hk", "Hong Kong", "2024-07-09", "OpenAI", "vendor_enforcement"),
            ("mo", "Macau", "2024-07-09", "OpenAI", "vendor_enforcement"),
            ("ru", "Russia", "2024-07-09", "OpenAI", "vendor_enforcement"),
            ("ir", "Iran", "2024-07-09", "OpenAI", "vendor_enforcement"),
            ("kp", "North Korea", "2024-07-09", "OpenAI", "vendor_enforcement"),
            ("it", "Italy", "2023-03-31", "Italian Data Protection Authority (Garante)", "regulatory_block"),
            ("it", "Italy", "2023-04-28", "Italian Data Protection Authority (resolved)", "regulatory_unblock"),
        ],
        columns=["country_code", "country_region", "date", "actor", "mechanism_type"],
    )
    events.to_csv(EVENTS_PATH, index=False)


def build_panel() -> None:
    wildchat, quality = build_wildchat_monthly()
    bridge = build_bridge_monthly(quality["wildchat_month_min"], quality["wildchat_month_max"])
    countries = sorted(set(wildchat["country_code"]) | set(bridge["country_code"]))
    months = pd.date_range(quality["wildchat_month_min"], quality["wildchat_month_max"], freq="MS").strftime("%Y-%m-01")
    panel = pd.MultiIndex.from_product([countries, months], names=["country_code", "month"]).to_frame(index=False)
    panel = panel.merge(wildchat, how="left", on=["country_code", "month"])
    panel = panel.merge(bridge, how="left", on=["country_code", "month"])
    panel["wildchat_conversations"] = panel["wildchat_conversations"].fillna(0)
    panel["wildchat_users"] = panel["wildchat_users"].fillna(0)
    panel["bridge_users"] = panel["bridge_users"].fillna(0)
    panel["log_wildchat_conversations"] = panel["wildchat_conversations"].map(lambda x: math.log1p(x))
    panel["log_wildchat_users"] = panel["wildchat_users"].map(lambda x: math.log1p(x))
    panel["log_bridge_users"] = panel["bridge_users"].map(lambda x: math.log1p(x))
    panel["year"] = pd.to_datetime(panel["month"]).dt.year
    covariates = load_covariates(countries)
    panel = panel.merge(covariates, how="left", on=["country_code", "year"])
    panel["bridge_users_per_million"] = panel["bridge_users"] / panel["population"] * 1_000_000
    panel["wildchat_conversations_per_million"] = panel["wildchat_conversations"] / panel["population"] * 1_000_000
    panel["log_bridge_users_per_million"] = panel["bridge_users_per_million"].map(lambda x: math.log1p(x) if pd.notna(x) and x >= 0 else math.nan)
    panel["log_wildchat_conversations_per_million"] = panel["wildchat_conversations_per_million"].map(lambda x: math.log1p(x) if pd.notna(x) and x >= 0 else math.nan)
    month_dt = pd.to_datetime(panel["month"])
    panel["chatgpt_state_blocked"] = ((panel["country_code"] == "cn") & (month_dt >= pd.Timestamp("2023-03-01"))).astype(int)
    # OpenAI never served these regions; the exclusion holds for the whole window.
    panel["openai_excluded"] = panel["country_code"].isin(["cn", "hk", "mo", "ru", "ir", "kp"]).astype(int)
    # July 2024 enforcement step (active API blocking); falls after the WildChat window.
    panel["chatgpt_vendor_restricted"] = (panel["country_code"].isin(["cn", "hk", "mo", "ru", "ir", "kp"]) & (month_dt >= pd.Timestamp("2024-07-01"))).astype(int)
    panel["chatgpt_regulatory_blocked"] = ((panel["country_code"] == "it") & (month_dt == pd.Timestamp("2023-04-01"))).astype(int)
    panel["high_repression"] = panel["repression_z"] >= 0
    panel["subgroup"] = "Low repression, not state-blocked"
    panel.loc[panel["high_repression"], "subgroup"] = "High repression, not state-blocked"
    panel.loc[panel["chatgpt_state_blocked"] == 1, "subgroup"] = "State-blocked"
    panel.to_csv(PANEL_PATH, index=False)
    write_events()
    quality.update(
        {
            "panel_rows": int(len(panel)),
            "panel_countries": int(panel["country_code"].nunique()),
            "panel_month_min": panel["month"].min(),
            "panel_month_max": panel["month"].max(),
            "rows_with_freedom_house": int(panel["freedom_total"].notna().sum()),
            "rows_with_world_bank_population": int(panel["population"].notna().sum()),
            "rows_with_world_bank_internet": int(panel["internet_penetration"].notna().sum()),
            "china_state_its_estimable": quality["wildchat_month_min"] <= "2022-09-01",
            "italy_placebo_preperiod_estimable": quality["wildchat_month_min"] <= "2023-03-01",
            "vendor_did_estimable": quality["wildchat_month_max"] >= "2024-08-01",
            "north_korea_wildchat_observed": bool(((panel["country_code"] == "kp") & (panel["wildchat_conversations"] > 0)).any()),
            "country_field_note": "WildChat country field is used as provided in the raw corpus and is likely IP-derived; post-block country attribution should be interpreted accordingly.",
        }
    )
    QUALITY_PATH.write_text(json.dumps(quality, indent=2), encoding="utf-8")
    print(json.dumps(quality, indent=2))


if __name__ == "__main__":
    build_panel()
