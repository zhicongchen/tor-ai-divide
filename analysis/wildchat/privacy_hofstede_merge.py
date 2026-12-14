#!/usr/bin/env python3
"""Merge WildChat privacy disclosure data with Hofstede country dimensions.

The merge is a left join from the WildChat parquet file to the Hofstede CSV.
Country matching uses normalized names plus a small, conservative alias table.
"""

from __future__ import annotations

import argparse
import csv
import gzip
import io
import re
import sys
import unicodedata
from pathlib import Path
from typing import Any

PROJECT_DIR = Path(__file__).resolve().parent
ROOT_DIR = PROJECT_DIR.parents[1]  # project root; this script lives in analysis/wildchat
LOCAL_DIR = ROOT_DIR / "local"  # large inputs/outputs, git-ignored
DEFAULT_WILDCHAT = LOCAL_DIR / "wildchat_all_translated_privacy_disclosure.parquet"
DEFAULT_HOFSTEDE = ROOT_DIR / "local" / "rawdata" / "hofstede" / "6-dimensions-for-website-2015-08-16.csv"
DEFAULT_OUTPUT = LOCAL_DIR / "wildchat_all_translated_privacy_disclosure_hofstede.csv.gz"
DEFAULT_UNMATCHED = PROJECT_DIR / "wildchat_hofstede_unmatched_countries.csv"

HOFSTEDE_COLUMNS = ["ctr", "country", "pdi", "idv", "mas", "uai", "ltowvs", "ivr"]
HOFSTEDE_OUTPUT_COLUMNS = [f"hofstede_{column}" for column in HOFSTEDE_COLUMNS]

# These are intentionally conservative, one-to-one aliases between WildChat's
# country labels and labels present in the Hofstede CSV.
COUNTRY_ALIASES = {
    "bosnia and herzegovina": "Bosnia",
    "czechia": "Czech Rep",
    "dominican republic": "Dominican Rep",
    "kyrgyzstan": "Kyrgyz Rep",
    "north macedonia": "Macedonia Rep",
    "slovakia": "Slovak Rep",
    "south korea": "Korea South",
    "the netherlands": "Netherlands",
    "turkiye": "Turkey",
    "united kingdom": "Great Britain",
    "united states": "U.S.A.",
    "vietnam": "Vietnam",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Left-join WildChat privacy disclosure parquet data to Hofstede dimensions by country."
    )
    parser.add_argument("--wildchat", type=Path, default=DEFAULT_WILDCHAT, help="Input WildChat parquet path.")
    parser.add_argument("--hofstede", type=Path, default=DEFAULT_HOFSTEDE, help="Input Hofstede semicolon CSV path.")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT, help="Merged CSV or CSV.GZ output path.")
    parser.add_argument(
        "--unmatched-report",
        type=Path,
        default=DEFAULT_UNMATCHED,
        help="CSV report of WildChat countries that did not match Hofstede names.",
    )
    parser.add_argument(
        "--plain-csv-threshold-gb",
        type=float,
        default=8.0,
        help="If the estimated plain CSV is above this size, write .csv.gz unless --output forces .csv.",
    )
    parser.add_argument(
        "--sample-rows",
        type=int,
        default=5_000,
        help="Rows used to estimate plain CSV size.",
    )
    parser.add_argument("--batch-size", type=int, default=5_000, help="Parquet rows per streaming batch.")
    parser.add_argument("--limit", type=int, default=None, help="Optional maximum rows to write for testing.")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Read inputs, estimate output size, and write unmatched report without writing merged data.",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Overwrite the merged output and unmatched report if they already exist.",
    )
    return parser.parse_args()


def normalize_country(value: Any) -> str:
    if value is None:
        return ""
    text = str(value).strip()
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    text = text.casefold()
    text = re.sub(r"^the\s+", "", text)
    text = text.replace("&", " and ")
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def parse_hofstede_value(value: str) -> str | None:
    value = value.strip()
    if value == "#NULL!" or value == "":
        return None
    return value


def load_hofstede(path: Path) -> tuple[dict[str, dict[str, Any]], dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle, delimiter=";")
        if reader.fieldnames != HOFSTEDE_COLUMNS:
            raise ValueError(f"Unexpected Hofstede columns in {path}: {reader.fieldnames}")

        by_key: dict[str, dict[str, Any]] = {}
        country_by_key: dict[str, str] = {}
        for raw_row in reader:
            row = {f"hofstede_{key}": parse_hofstede_value(raw_row[key]) for key in HOFSTEDE_COLUMNS}
            key = normalize_country(raw_row["country"])
            if key in by_key:
                raise ValueError(f"Duplicate normalized Hofstede country key {key!r}.")
            by_key[key] = row
            country_by_key[key] = raw_row["country"]

    for wildchat_name, hofstede_name in COUNTRY_ALIASES.items():
        alias_key = normalize_country(wildchat_name)
        target_key = normalize_country(hofstede_name)
        if target_key not in by_key:
            raise ValueError(f"Alias target {hofstede_name!r} is not present in the Hofstede CSV.")
        by_key[alias_key] = by_key[target_key]
        country_by_key[alias_key] = hofstede_name

    return by_key, country_by_key


def get_parquet_file(path: Path) -> Any:
    try:
        import pyarrow.parquet as pq
    except ImportError as exc:
        raise SystemExit("This script requires pyarrow. Install pyarrow and rerun.") from exc
    return pq.ParquetFile(path)


def iter_merged_rows(
    parquet_file: Any,
    hofstede_by_key: dict[str, dict[str, Any]],
    batch_size: int,
    limit: int | None = None,
) -> tuple[Any, list[str]]:
    fieldnames = list(parquet_file.schema.names) + HOFSTEDE_OUTPUT_COLUMNS
    yielded = 0
    for batch in parquet_file.iter_batches(batch_size=batch_size):
        for row in batch.to_pylist():
            key = normalize_country(row.get("country"))
            hofstede_row = hofstede_by_key.get(key, {})
            for column in HOFSTEDE_OUTPUT_COLUMNS:
                row[column] = hofstede_row.get(column)
            yield row, fieldnames
            yielded += 1
            if limit is not None and yielded >= limit:
                return


def estimate_plain_csv_size(
    parquet_file: Any,
    hofstede_by_key: dict[str, dict[str, Any]],
    sample_rows: int,
    batch_size: int,
    total_rows: int,
    limit: int | None,
) -> int:
    if sample_rows <= 0:
        return 0
    sample_limit = min(sample_rows, total_rows if limit is None else limit)
    if sample_limit <= 0:
        return 0

    buffer = io.StringIO(newline="")
    writer: csv.DictWriter[str] | None = None
    count = 0
    for row, fieldnames in iter_merged_rows(parquet_file, hofstede_by_key, batch_size, sample_limit):
        if writer is None:
            writer = csv.DictWriter(buffer, fieldnames=fieldnames, lineterminator="\n")
            writer.writeheader()
        writer.writerow(row)
        count += 1

    if count == 0:
        return 0
    target_rows = total_rows if limit is None else min(limit, total_rows)
    header_size = len(",".join(writer.fieldnames or [])) + 1 if writer else 0
    sample_size = len(buffer.getvalue().encode("utf-8"))
    average_row_size = max(sample_size - header_size, 0) / count
    return int(header_size + average_row_size * target_rows)


def choose_output_path(output: Path, estimated_plain_csv_size: int, threshold_gb: float) -> Path:
    if output.suffix == ".gz" or output.suffix.lower() == ".csv":
        if output.suffix.lower() == ".csv" and estimated_plain_csv_size > threshold_gb * 1024**3:
            return output.with_suffix(output.suffix + ".gz")
        return output
    return output.with_suffix(".csv.gz" if estimated_plain_csv_size > threshold_gb * 1024**3 else ".csv")


def write_unmatched_report(
    path: Path,
    parquet_file: Any,
    hofstede_by_key: dict[str, dict[str, Any]],
    overwrite: bool,
) -> tuple[int, int]:
    import pyarrow.compute as pc

    if path.exists() and not overwrite:
        raise FileExistsError(f"Unmatched report already exists: {path}. Use --overwrite to replace it.")

    countries = parquet_file.read(columns=["country"])["country"]
    value_counts = pc.value_counts(countries).to_pylist()
    unmatched: list[dict[str, Any]] = []
    matched_rows = 0
    unmatched_rows = 0

    for item in value_counts:
        country = item["values"]
        count = item["counts"]
        key = normalize_country(country)
        if key and key in hofstede_by_key:
            matched_rows += count
            continue
        unmatched_rows += count
        unmatched.append(
            {
                "country": country,
                "row_count": count,
                "normalized_country": key,
            }
        )

    unmatched.sort(key=lambda row: row["row_count"], reverse=True)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["country", "row_count", "normalized_country"])
        writer.writeheader()
        writer.writerows(unmatched)

    return matched_rows, unmatched_rows


def open_output(path: Path) -> Any:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.name.endswith(".gz"):
        return gzip.open(path, "wt", encoding="utf-8", newline="")
    return path.open("w", encoding="utf-8", newline="")


def format_size(size: int) -> str:
    if size >= 1024**3:
        return f"{size / 1024**3:.2f} GB"
    if size >= 1024**2:
        return f"{size / 1024**2:.2f} MB"
    return f"{size / 1024:.2f} KB"


def main() -> int:
    args = parse_args()
    if args.batch_size <= 0:
        raise ValueError("--batch-size must be positive.")
    if args.sample_rows < 0:
        raise ValueError("--sample-rows cannot be negative.")
    if args.limit is not None and args.limit <= 0:
        raise ValueError("--limit must be positive when provided.")

    hofstede_by_key, _ = load_hofstede(args.hofstede)
    parquet_file = get_parquet_file(args.wildchat)
    total_rows = parquet_file.metadata.num_rows

    matched_rows, unmatched_rows = write_unmatched_report(
        args.unmatched_report,
        parquet_file,
        hofstede_by_key,
        args.overwrite,
    )

    estimated_size = estimate_plain_csv_size(
        parquet_file,
        hofstede_by_key,
        args.sample_rows,
        args.batch_size,
        total_rows,
        args.limit,
    )
    output_path = choose_output_path(args.output, estimated_size, args.plain_csv_threshold_gb)

    print(f"WildChat rows: {total_rows:,}", file=sys.stderr)
    print(f"Matched rows by country: {matched_rows:,}", file=sys.stderr)
    print(f"Unmatched rows by country: {unmatched_rows:,}", file=sys.stderr)
    print(f"Unmatched report: {args.unmatched_report}", file=sys.stderr)
    print(f"Estimated plain CSV size: {format_size(estimated_size)}", file=sys.stderr)
    print(f"Selected output: {output_path}", file=sys.stderr)

    if args.dry_run:
        print("Dry run complete; merged output was not written.", file=sys.stderr)
        return 0

    if output_path.exists() and not args.overwrite:
        raise FileExistsError(f"Output already exists: {output_path}. Use --overwrite to replace it.")

    rows_written = 0
    writer: csv.DictWriter[Any] | None = None
    with open_output(output_path) as handle:
        for row, fieldnames in iter_merged_rows(parquet_file, hofstede_by_key, args.batch_size, args.limit):
            if writer is None:
                writer = csv.DictWriter(handle, fieldnames=fieldnames, lineterminator="\n")
                writer.writeheader()
            writer.writerow(row)
            rows_written += 1
            if rows_written % 50_000 == 0:
                print(f"Wrote {rows_written:,} rows...", file=sys.stderr)

    actual_size = output_path.stat().st_size
    print(f"Rows written: {rows_written:,}", file=sys.stderr)
    print(f"Actual output size: {format_size(actual_size)}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
