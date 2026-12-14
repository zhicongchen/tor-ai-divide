#!/usr/bin/env python3
"""Score WildChat conversations for personal privacy disclosure.

The script streams the translated WildChat JSONL export, keeps one output row
per input conversation, and adds dictionary-based privacy disclosure measures.
"""

from __future__ import annotations

import argparse
import gzip
import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any, Iterable


PROJECT_DIR = Path(__file__).resolve().parent
ROOT_DIR = PROJECT_DIR.parents[1]  # project root; this script lives in analysis/wildchat
LOCAL_DIR = ROOT_DIR / "local"  # large outputs, git-ignored
DEFAULT_INPUT = ROOT_DIR / "local" / "rawdata" / "wildchat_all_translated.jsonl"
DEFAULT_DICTIONARY = PROJECT_DIR / "privacy_disclosure_word_dict.json"
DEFAULT_OUTPUT = LOCAL_DIR / "wildchat_all_translated_privacy_disclosure.parquet"

WORD_RE = re.compile(r"\b\w+\b", flags=re.UNICODE)
NESTED_TOP_LEVEL_FIELDS = {
    "conversation",
    "openai_moderation",
    "detoxify_moderation",
    "header",
    "privacy_disclosure_category_counts",
}
PRIVACY_OUTPUT_FIELDS = [
    "privacy_disclosure",
    "privacy_disclosure_categories",
    "privacy_disclosure_category_counts",
    "privacy_disclosure_unique_terms",
    "privacy_disclosure_user_word_count",
    "privacy_disclosure_per_1k_words",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Measure dictionary-based personal privacy disclosure for each "
            "conversation in the translated WildChat JSONL export."
        )
    )
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT, help="Input WildChat JSONL path.")
    parser.add_argument(
        "--dictionary",
        type=Path,
        default=DEFAULT_DICTIONARY,
        help="Privacy disclosure dictionary JSON path.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help=(
            "Output path. Supported suffixes are .parquet, .jsonl, .jsonl.gz, "
            ".csv, and .csv.gz."
        ),
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Optional maximum number of conversations to process for testing.",
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=10_000,
        help="Rows per output batch.",
    )
    parser.add_argument(
        "--progress-every",
        type=int,
        default=100_000,
        help="Fallback: print progress every N processed conversations when tqdm is unavailable.",
    )
    parser.add_argument(
        "--no-progress-bar",
        action="store_true",
        help="Disable the tqdm progress bar and use periodic text progress instead.",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Overwrite the output file if it already exists.",
    )
    return parser.parse_args()


def slugify_category(category: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "_", category.casefold()).strip("_")
    return slug or "category"


def load_dictionary(path: Path) -> tuple[dict[str, set[str]], list[str]]:
    with path.open("r", encoding="utf-8") as f:
        raw_dictionary = json.load(f)

    term_to_categories: dict[str, set[str]] = defaultdict(set)
    categories: list[str] = []
    for category, terms in raw_dictionary.items():
        if not isinstance(terms, list):
            raise ValueError(f"Dictionary category {category!r} is not a list.")
        categories.append(str(category))
        for term in terms:
            normalized = str(term).casefold().strip()
            if normalized:
                term_to_categories[normalized].add(str(category))

    if not term_to_categories:
        raise ValueError(f"No terms found in dictionary: {path}")

    return term_to_categories, categories


def iter_user_texts(conversation: Any) -> Iterable[str]:
    if not isinstance(conversation, list):
        return

    for message in conversation:
        if not isinstance(message, dict):
            continue
        if message.get("role") != "user":
            continue
        content = message.get("content")
        if isinstance(content, str) and content:
            yield content


def score_conversation(
    row: dict[str, Any],
    term_to_categories: dict[str, set[str]],
    categories: list[str],
    input_fields: list[str],
) -> dict[str, Any]:
    user_text = "\n".join(iter_user_texts(row.get("conversation")))
    matched_terms: set[str] = set()
    category_counts = dict.fromkeys(categories, 0)
    tokens = WORD_RE.findall(user_text)

    for token in tokens:
        term = token.casefold()
        if term not in term_to_categories:
            continue
        matched_terms.add(term)
        for category in term_to_categories[term]:
            category_counts[category] += 1

    hit_count = sum(category_counts.values())
    matched_categories = {category for category, count in category_counts.items() if count}

    user_word_count = len(tokens)
    scored_row = {field: row.get(field) for field in input_fields}
    scored_row["privacy_disclosure"] = hit_count
    scored_row["privacy_disclosure_categories"] = ";".join(sorted(matched_categories))
    scored_row["privacy_disclosure_category_counts"] = category_counts
    scored_row["privacy_disclosure_unique_terms"] = len(matched_terms)
    scored_row["privacy_disclosure_user_word_count"] = user_word_count
    scored_row["privacy_disclosure_per_1k_words"] = (
        round((hit_count / user_word_count) * 1000, 6) if user_word_count else 0.0
    )
    for category in categories:
        scored_row[f"privacy_disclosure_{slugify_category(category)}"] = category_counts[category]
    return scored_row


class JsonlWriter:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.handle: Any | None = None

    def __enter__(self) -> "JsonlWriter":
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if self.path.name.endswith(".gz"):
            self.handle = gzip.open(self.path, "wt", encoding="utf-8", newline="\n")
        else:
            self.handle = self.path.open("w", encoding="utf-8", newline="\n")
        return self

    def write_batch(self, rows: list[dict[str, Any]]) -> None:
        assert self.handle is not None
        for row in rows:
            self.handle.write(json.dumps(row, ensure_ascii=False) + "\n")

    def __exit__(self, *args: object) -> None:
        if self.handle is not None:
            self.handle.close()


class CsvWriter:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.handle: Any | None = None
        self.writer: Any | None = None
        self.fieldnames: list[str] | None = None

    def __enter__(self) -> "CsvWriter":
        import csv

        self.csv = csv
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if self.path.name.endswith(".gz"):
            self.handle = gzip.open(self.path, "wt", encoding="utf-8", newline="")
        else:
            self.handle = self.path.open("w", encoding="utf-8", newline="")
        return self

    def write_batch(self, rows: list[dict[str, Any]]) -> None:
        assert self.handle is not None
        if self.writer is None:
            self.fieldnames = list(rows[0].keys())
            self.writer = self.csv.DictWriter(self.handle, fieldnames=self.fieldnames)
            self.writer.writeheader()

        assert self.fieldnames is not None
        for row in rows:
            flat_row = {
                field: (
                    json.dumps(row.get(field), ensure_ascii=False)
                    if isinstance(row.get(field), (dict, list))
                    else row.get(field)
                )
                for field in self.fieldnames
            }
            self.writer.writerow(flat_row)

    def __exit__(self, *args: object) -> None:
        if self.handle is not None:
            self.handle.close()


class ParquetWriter:
    def __init__(
        self,
        path: Path,
        columns: list[str] | None = None,
        column_types: dict[str, str] | None = None,
    ) -> None:
        self.path = path
        self.columns = columns
        self.column_types = column_types or {}
        self.writer: Any | None = None
        self.pa: Any | None = None
        self.pq: Any | None = None
        self.schema: Any | None = None
        self.pd: Any | None = None
        self.engine: str | None = None
        self.has_written = False
        self.write_path = path.with_name(f"{path.name}.tmp")

    def __enter__(self) -> "ParquetWriter":
        try:
            import pyarrow as pa
            import pyarrow.parquet as pq
        except ImportError:
            try:
                import pandas as pd
                import fastparquet  # noqa: F401
            except ImportError as exc:
                raise RuntimeError(
                    "Parquet output requires either pyarrow or fastparquet. "
                    "Use --output with .jsonl.gz or .csv.gz if no Parquet engine is available."
                ) from exc

            self.pd = pd
            self.engine = "fastparquet"
            print(
                "pyarrow is unavailable; falling back to fastparquet for Parquet output.",
                file=sys.stderr,
            )
        else:
            self.pa = pa
            self.pq = pq
            self.engine = "pyarrow"
            if self.columns is not None:
                type_lookup = {
                    "bool": pa.bool_(),
                    "int": pa.int64(),
                    "float": pa.float64(),
                    "string": pa.string(),
                }
                self.schema = pa.schema(
                    [
                        pa.field(column, type_lookup.get(self.column_types.get(column, "string"), pa.string()))
                        for column in self.columns
                    ]
                )

        self.path.parent.mkdir(parents=True, exist_ok=True)
        if self.write_path.exists():
            self.write_path.unlink()
        return self

    def _rows_for_parquet(self, rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
        converted_rows: list[dict[str, Any]] = []
        for row in rows:
            converted = dict(row)
            for field in NESTED_TOP_LEVEL_FIELDS:
                if isinstance(converted.get(field), (dict, list)):
                    converted[field] = json.dumps(converted[field], ensure_ascii=False)
            converted_rows.append(converted)
        return converted_rows

    def write_batch(self, rows: list[dict[str, Any]]) -> None:
        rows = self._rows_for_parquet(rows)
        if self.columns is not None:
            rows = [{column: row.get(column) for column in self.columns} for row in rows]
        if self.engine == "pyarrow":
            table = self.pa.Table.from_pylist(rows, schema=self.schema)
            if self.writer is None:
                self.writer = self.pq.ParquetWriter(self.write_path, table.schema)
            self.writer.write_table(table)
            return

        if self.engine == "fastparquet":
            frame = self.pd.DataFrame(rows)
            frame.to_parquet(
                self.write_path,
                engine="fastparquet",
                compression="snappy",
                append=self.has_written,
            )
            self.has_written = True
            return

        raise RuntimeError("Parquet writer was not initialized.")

    def __exit__(self, *args: object) -> None:
        if self.writer is not None:
            self.writer.close()
        if args[0] is None and self.write_path.exists():
            if self.path.exists():
                self.path.unlink()
            self.write_path.replace(self.path)


def make_writer(
    path: Path,
    columns: list[str] | None = None,
    column_types: dict[str, str] | None = None,
) -> JsonlWriter | CsvWriter | ParquetWriter:
    name = path.name.lower()
    if name.endswith(".parquet"):
        return ParquetWriter(path, columns, column_types)
    if name.endswith(".jsonl") or name.endswith(".jsonl.gz"):
        return JsonlWriter(path)
    if name.endswith(".csv") or name.endswith(".csv.gz"):
        return CsvWriter(path)
    raise ValueError(f"Unsupported output suffix for {path}")


def flush_batch(writer: JsonlWriter | CsvWriter | ParquetWriter, batch: list[dict[str, Any]]) -> None:
    if batch:
        writer.write_batch(batch)
        batch.clear()


def make_progress_bar(input_path: Path, disabled: bool) -> Any | None:
    if disabled:
        return None

    try:
        from tqdm import tqdm
    except ImportError:
        return None

    total_bytes = input_path.stat().st_size
    return tqdm(
        total=total_bytes,
        unit="B",
        unit_scale=True,
        unit_divisor=1024,
        desc="Processing conversations",
        dynamic_ncols=True,
    )


def value_type(value: Any) -> str:
    if isinstance(value, bool):
        return "bool"
    if isinstance(value, int):
        return "int"
    if isinstance(value, float):
        return "float"
    return "string"


def merge_type(current: str | None, new: str) -> str:
    if current is None:
        return new
    if current == new:
        return current
    if {current, new} <= {"int", "float"}:
        return "float"
    return "string"


def collect_input_fields(input_path: Path, limit: int | None = None) -> tuple[list[str], dict[str, str]]:
    fields: list[str] = []
    seen: set[str] = set()
    field_types: dict[str, str] = {}
    processed = 0

    print("Scanning input columns before writing Parquet...", file=sys.stderr)
    with input_path.open("r", encoding="utf-8") as input_file:
        for line_number, line in enumerate(input_file, start=1):
            if limit is not None and processed >= limit:
                break
            if not line.strip():
                continue

            try:
                row = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSON during column scan on line {line_number}: {exc}") from exc

            for field in row:
                if field not in seen:
                    seen.add(field)
                    fields.append(field)
                if row[field] is not None:
                    field_types[field] = merge_type(field_types.get(field), value_type(row[field]))
            processed += 1

    print(f"Found {len(fields):,} input columns across {processed:,} conversations.", file=sys.stderr)
    return fields, field_types


def main() -> int:
    args = parse_args()
    if args.batch_size <= 0:
        raise ValueError("--batch-size must be positive.")
    if args.progress_every <= 0:
        raise ValueError("--progress-every must be positive.")
    if args.output.exists():
        if not args.overwrite:
            raise FileExistsError(
                f"Output already exists: {args.output}. "
                "Use --overwrite or choose a different --output path."
            )
        args.output.unlink()

    term_to_categories, categories = load_dictionary(args.dictionary)
    input_fields, input_field_types = collect_input_fields(args.input, args.limit)
    category_fields = [f"privacy_disclosure_{slugify_category(category)}" for category in categories]
    output_fields = input_fields + PRIVACY_OUTPUT_FIELDS + category_fields
    output_field_types = dict(input_field_types)
    for field in NESTED_TOP_LEVEL_FIELDS:
        if field in output_fields:
            output_field_types[field] = "string"
    output_field_types.update(
        {
            "privacy_disclosure": "int",
            "privacy_disclosure_categories": "string",
            "privacy_disclosure_category_counts": "string",
            "privacy_disclosure_unique_terms": "int",
            "privacy_disclosure_user_word_count": "int",
            "privacy_disclosure_per_1k_words": "float",
        }
    )
    for field in category_fields:
        output_field_types[field] = "int"

    processed = 0
    batch: list[dict[str, Any]] = []
    progress_bar = make_progress_bar(args.input, args.no_progress_bar or args.limit is not None)
    try:
        with args.input.open("r", encoding="utf-8") as input_file, make_writer(
            args.output, output_fields, output_field_types
        ) as writer:
            for line_number, line in enumerate(input_file, start=1):
                if args.limit is not None and processed >= args.limit:
                    break

                if progress_bar is not None:
                    progress_bar.update(len(line.encode("utf-8")))

                if not line.strip():
                    continue

                try:
                    row = json.loads(line)
                except json.JSONDecodeError as exc:
                    raise ValueError(f"Invalid JSON on line {line_number}: {exc}") from exc

                batch.append(score_conversation(row, term_to_categories, categories, input_fields))
                processed += 1

                if progress_bar is not None:
                    progress_bar.set_postfix(rows=f"{processed:,}", refresh=False)

                if len(batch) >= args.batch_size:
                    flush_batch(writer, batch)

                if progress_bar is None and processed % args.progress_every == 0:
                    print(f"Processed {processed:,} conversations...", file=sys.stderr)

            flush_batch(writer, batch)
    finally:
        if progress_bar is not None:
            progress_bar.close()

    print(f"Processed {processed:,} conversations.", file=sys.stderr)
    print(f"Wrote output to {args.output}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
