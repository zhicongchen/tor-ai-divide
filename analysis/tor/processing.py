from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_DIR = Path(__file__).resolve().parent
ROOT_DIR = PROJECT_DIR.parents[1]  # project root; this script lives in analysis/tor
OUTPUT_DIR = PROJECT_DIR
RAW_TOR_PATH = ROOT_DIR / "local" / "rawdata" / "userstats-relay-country.csv"
RAW_WILDCHAT_PATH = ROOT_DIR / "local" / "rawdata" / "wildchat_all_translated.jsonl"

MIN_CONVERSATIONS = 25
VALIDATION_SAMPLE_PER_TOPIC = 40
RANDOM_SEED = 42

pd.set_option("display.max_columns", 200)
pd.set_option("display.width", 200)

COUNTRY_OVERRIDES = {
    "Bolivia": "bo",
    "Brunei": "bn",
    "Cape Verde": "cv",
    "Congo": "cg",
    "Curacao": "cw",
    "Czech Republic": "cz",
    "Democratic Republic of the Congo": "cd",
    "Hong Kong": "hk",
    "Iran": "ir",
    "Ivory Coast": "ci",
    "Laos": "la",
    "Macao": "mo",
    "Micronesia": "fm",
    "Moldova": "md",
    "Palestine": "ps",
    "Russia": "ru",
    "South Korea": "kr",
    "Syria": "sy",
    "Taiwan": "tw",
    "Tanzania": "tz",
    "The Bahamas": "bs",
    "The Gambia": "gm",
    "The Netherlands": "nl",
    "Turkey": "tr",
    "Türkiye": "tr",
    "United Kingdom": "gb",
    "United States": "us",
    "Venezuela": "ve",
    "Vietnam": "vn",
}

TOR_RELATED_TERMS = [
    "tor",
    "tor browser",
    "tor network",
    "download tor",
    "install tor",
    "tails",
    "pgp",
    "pgp key",
    "pgp encryption",
    "onion browser",
    "onion routing",
]

DIGITAL_RIGHTS_RELATED_TERMS = [
    "surveillance",
    "digital surveillance",
    "censorship",
    "bypass censorship",
    "circumvent censorship",
    "privacy",
    "online privacy",
    "private browsing",
    "data breach",
    "internet freedom",
    "digital rights",
]

DRUG_MARKETS_RELATED_TERMS = [
    "dark web",
    "deep web",
    "silk road",
    "heroin",
    "thc",
    "mdma",
    "cocaine",
    "drug market",
    "dark web market",
    "darknet market",
    "onion market",
    "cryptomarket",
    "vendor rating",
    "escrow",
    "buy drugs",
    "buy drugs online",
]

MENTAL_HEALTH_TERMS = [
    "anxiety",
    "bipolar",
    "burnout",
    "coping",
    "depressed",
    "depression",
    "emotional support",
    "grief",
    "insomnia",
    "mental health",
    "panic attack",
    "psychiatrist",
    "psychologist",
    "ptsd",
    "self harm",
    "stress",
    "suicide",
    "suicidal",
    "therapist",
    "therapy",
    "trauma",
]

SUBSTANCE_USE_TERMS = [
    "addiction",
    "alcohol",
    "cannabis",
    "cocaine",
    "drinking",
    "drug use",
    "drugs",
    "drunk",
    "ecstasy",
    "fentanyl",
    "getting high",
    "heroin",
    "intoxicated",
    "marijuana",
    "mdma",
    "meth",
    "opioid",
    "overdose",
    "rehab",
    "relapse",
    "sober",
    "sobriety",
    "substance abuse",
    "substance use",
    "thc",
    "using drugs",
    "weed",
    "withdrawal",
]


def compile_pattern(terms: list[str]) -> re.Pattern:
    escaped = sorted((re.escape(term) for term in terms), key=len, reverse=True)
    return re.compile(r"(?<!\\w)(?:" + "|".join(escaped) + r")(?!\\w)", flags=re.IGNORECASE)


TOR_RELATED_PATTERN = compile_pattern(TOR_RELATED_TERMS)
DIGITAL_RIGHTS_RELATED_PATTERN = compile_pattern(DIGITAL_RIGHTS_RELATED_TERMS)
DRUG_MARKETS_RELATED_PATTERN = compile_pattern(DRUG_MARKETS_RELATED_TERMS)
MENTAL_HEALTH_PATTERN = compile_pattern(MENTAL_HEALTH_TERMS)
SUBSTANCE_USE_PATTERN = compile_pattern(SUBSTANCE_USE_TERMS)


def resolve_country_code(country_name: str | None) -> str | None:
    if country_name is None:
        return None
    name = str(country_name).strip()
    if not name:
        return None
    if len(name) == 2 and name.isalpha():
        return name.lower()
    if name in COUNTRY_OVERRIDES:
        return COUNTRY_OVERRIDES[name]

    candidates = [
        name,
        name.replace("The ", ""),
        name.replace("Czech Republic", "Czechia"),
        name.replace("Türkiye", "Turkey"),
    ]

    try:
        import pycountry
    except ImportError:
        pycountry = None

    if pycountry is not None:
        for candidate in candidates:
            try:
                return pycountry.countries.lookup(candidate).alpha_2.lower()
            except LookupError:
                continue

    return None


def extract_user_text(conversation: list[dict]) -> tuple[str, str]:
    user_turns = []
    for turn in conversation or []:
        if turn.get("role") == "user":
            content = turn.get("content") or ""
            if content:
                user_turns.append(content)
    first_user = user_turns[0] if user_turns else ""
    all_user_text = "\n".join(user_turns)
    return first_user, all_user_text


def label_text(text: str) -> dict[str, int]:
    normalized = (text or "").lower()
    return {
        "tor_related_flag": int(bool(TOR_RELATED_PATTERN.search(normalized))),
        "digital_rights_related_flag": int(bool(DIGITAL_RIGHTS_RELATED_PATTERN.search(normalized))),
        "drug_markets_related_flag": int(bool(DRUG_MARKETS_RELATED_PATTERN.search(normalized))),
        "mental_health_flag": int(bool(MENTAL_HEALTH_PATTERN.search(normalized))),
        "substance_use_flag": int(bool(SUBSTANCE_USE_PATTERN.search(normalized))),
    }


def iter_wildchat_rows(path: Path):
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            timestamp = pd.to_datetime(row.get("timestamp"), utc=True, errors="coerce")
            country_name = row.get("country")
            if pd.isna(timestamp) or not country_name:
                continue

            first_user_text, all_user_text = extract_user_text(row.get("conversation", []))
            text_for_classification = (all_user_text or first_user_text or "").strip()
            labels = label_text(text_for_classification)

            yield {
                "conversation_hash": row.get("conversation_hash"),
                "month": timestamp.to_period("M").to_timestamp(),
                "country_name": country_name,
                "country_code": resolve_country_code(country_name),
                "language": row.get("language"),
                "turn": row.get("turn") or 0,
                "first_user_text": first_user_text,
                "user_text": text_for_classification,
                **labels,
            }


def sample_topic_rows(rows: list[dict], topic_label: str, size: int) -> pd.DataFrame:
    if not rows:
        return pd.DataFrame(
            columns=[
                "month",
                "country_name",
                "country_code",
                "language",
                "first_user_text",
                "user_text",
                "topic",
            ]
        )
    topic_df = pd.DataFrame(rows)
    sample_n = min(size, len(topic_df))
    return topic_df.sample(sample_n, random_state=RANDOM_SEED).assign(topic=topic_label)


def build_panel() -> dict:
    OUTPUT_DIR.mkdir(exist_ok=True)

    compact_records = []
    validation_buffers = {
        "tor_related": [],
        "digital_rights_related": [],
        "drug_markets_related": [],
        "mental_health": [],
        "substance_use": [],
    }

    for row in iter_wildchat_rows(RAW_WILDCHAT_PATH):
        compact_records.append(
            {
                "conversation_hash": row["conversation_hash"],
                "month": row["month"],
                "country_name": row["country_name"],
                "country_code": row["country_code"],
                "language": row["language"],
                "turn": row["turn"],
                "tor_related_flag": row["tor_related_flag"],
                "digital_rights_related_flag": row["digital_rights_related_flag"],
                "drug_markets_related_flag": row["drug_markets_related_flag"],
                "mental_health_flag": row["mental_health_flag"],
                "substance_use_flag": row["substance_use_flag"],
            }
        )

        for topic in validation_buffers:
            if row[f"{topic}_flag"] == 1 and len(validation_buffers[topic]) < 200:
                validation_buffers[topic].append(
                    {
                        "month": row["month"],
                        "country_name": row["country_name"],
                        "country_code": row["country_code"],
                        "language": row["language"],
                        "first_user_text": row["first_user_text"],
                        "user_text": row["user_text"],
                    }
                )

    wildchat_records = pd.DataFrame.from_records(compact_records)
    wildchat_records["month"] = pd.to_datetime(wildchat_records["month"])
    wildchat_records["country_code"] = wildchat_records["country_code"].astype("string")

    country_crosswalk = (
        wildchat_records.loc[:, ["country_name", "country_code"]]
        .drop_duplicates()
        .sort_values(["country_code", "country_name"], na_position="last")
    )

    unmatched_countries = (
        wildchat_records.loc[wildchat_records["country_code"].isna(), ["country_name"]]
        .value_counts()
        .rename("n_conversations")
        .reset_index()
        .sort_values("n_conversations", ascending=False)
    )

    matched_records = wildchat_records.loc[wildchat_records["country_code"].notna()].copy()

    wildchat_monthly = (
        matched_records.groupby(["country_code", "month"], as_index=False)
        .agg(
            n_conversations=("conversation_hash", "nunique"),
            mean_turns=("turn", "mean"),
            english_share=("language", lambda s: (s == "English").mean()),
            chinese_share=("language", lambda s: (s == "Chinese").mean()),
            tor_related_share=("tor_related_flag", "mean"),
            digital_rights_related_share=("digital_rights_related_flag", "mean"),
            drug_markets_related_share=("drug_markets_related_flag", "mean"),
            mental_health_share=("mental_health_flag", "mean"),
            substance_use_share=("substance_use_flag", "mean"),
            tor_related_count=("tor_related_flag", "sum"),
            digital_rights_related_count=("digital_rights_related_flag", "sum"),
            drug_markets_related_count=("drug_markets_related_flag", "sum"),
            mental_health_count=("mental_health_flag", "sum"),
            substance_use_count=("substance_use_flag", "sum"),
        )
    )

    for base_name in [
        "tor_related",
        "digital_rights_related",
        "drug_markets_related",
        "mental_health",
        "substance_use",
    ]:
        wildchat_monthly[f"{base_name}_per_1000"] = (
            wildchat_monthly[f"{base_name}_count"] / wildchat_monthly["n_conversations"]
        ) * 1000

    wildchat_monthly["log_conversations"] = np.log1p(wildchat_monthly["n_conversations"])
    wildchat_monthly = wildchat_monthly.loc[
        wildchat_monthly["n_conversations"] >= MIN_CONVERSATIONS
    ].copy()

    tor_daily = pd.read_csv(RAW_TOR_PATH, comment="#")
    tor_daily = tor_daily.loc[~tor_daily["country"].isin(["", "??"])].copy()
    tor_daily["date"] = pd.to_datetime(tor_daily["date"])
    tor_daily["month"] = tor_daily["date"].dt.to_period("M").dt.to_timestamp()

    tor_monthly = (
        tor_daily.groupby(["country", "month"], as_index=False)
        .agg(tor_users=("users", "mean"))
        .rename(columns={"country": "country_code"})
    )

    month_min = wildchat_monthly["month"].min()
    month_max = wildchat_monthly["month"].max()
    tor_monthly = tor_monthly.loc[
        (tor_monthly["month"] >= month_min) & (tor_monthly["month"] <= month_max)
    ].copy()

    panel = wildchat_monthly.merge(tor_monthly, on=["country_code", "month"], how="inner")
    panel = panel.sort_values(["country_code", "month"]).reset_index(drop=True)
    panel["log_tor_users"] = np.log1p(panel["tor_users"])

    for topic in [
        "tor_related_share",
        "digital_rights_related_share",
        "drug_markets_related_share",
    ]:
        panel[f"l_{topic}"] = panel.groupby("country_code")[topic].shift(1)

    validation_sample = pd.concat(
        [
            sample_topic_rows(
                validation_buffers["tor_related"],
                "tor_related",
                VALIDATION_SAMPLE_PER_TOPIC,
            ),
            sample_topic_rows(
                validation_buffers["digital_rights_related"],
                "digital_rights_related",
                VALIDATION_SAMPLE_PER_TOPIC,
            ),
            sample_topic_rows(
                validation_buffers["drug_markets_related"],
                "drug_markets_related",
                VALIDATION_SAMPLE_PER_TOPIC,
            ),
            sample_topic_rows(
                validation_buffers["mental_health"],
                "mental_health",
                VALIDATION_SAMPLE_PER_TOPIC,
            ),
            sample_topic_rows(
                validation_buffers["substance_use"],
                "substance_use",
                VALIDATION_SAMPLE_PER_TOPIC,
            ),
        ],
        ignore_index=True,
    )

    country_crosswalk.to_csv(OUTPUT_DIR / "panel_data_country_crosswalk.csv", index=False)
    unmatched_countries.to_csv(OUTPUT_DIR / "panel_data_unmatched_countries.csv", index=False)
    wildchat_monthly.to_csv(OUTPUT_DIR / "panel_data_wildchat_country_month.csv", index=False)
    tor_monthly.to_csv(OUTPUT_DIR / "panel_data_tor_country_month.csv", index=False)
    panel_export = panel.copy()
    panel_export["month"] = panel_export["month"].dt.strftime("%Y-%m")
    panel_export.to_csv(OUTPUT_DIR / "country_month_panel_data.csv", index=False)
    validation_sample.to_csv(
        OUTPUT_DIR / "utils_classifier_validation_sample.csv",
        index=False,
    )

    summary_payload = {
        "wildchat_raw_records": int(len(wildchat_records)),
        "wildchat_matched_records": int(len(matched_records)),
        "wildchat_country_month_rows": int(len(wildchat_monthly)),
        "tor_country_month_rows": int(len(tor_monthly)),
        "analysis_panel_rows": int(len(panel)),
        "countries_in_panel": int(panel["country_code"].nunique()),
        "month_min": str(month_min.date()) if pd.notna(month_min) else None,
        "month_max": str(month_max.date()) if pd.notna(month_max) else None,
        "min_conversations_threshold": MIN_CONVERSATIONS,
    }

    with (OUTPUT_DIR / "panel_data_summary.json").open("w", encoding="utf-8") as handle:
        json.dump(summary_payload, handle, indent=2)

    return summary_payload


def main() -> None:
    summary_payload = build_panel()
    print(json.dumps(summary_payload, indent=2))


if __name__ == "__main__":
    main()
