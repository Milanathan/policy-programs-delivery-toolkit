"""Validate an evidence register CSV.

This script checks for:
- required columns
- missing values in key fields
- duplicate source IDs

It is intentionally simple: the point is to support reliable, repeatable policy delivery.

Usage:
  python src/validate_evidence_register.py --path data/example/evidence_register_example.csv
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass

import pandas as pd


REQUIRED_COLUMNS = [
    "source_id",
    "source_type",
    "year",
    "title",
    "publisher",
    "jurisdiction",
    "topic",
    "key_points",
    "quality_rating",
    "relevance",
    "link",
    "notes",
]

KEY_FIELDS = ["source_id", "title", "publisher", "topic", "key_points", "quality_rating", "relevance", "link"]


@dataclass
class ValidationResult:
    ok: bool
    errors: list[str]
    warnings: list[str]


def validate_register(df: pd.DataFrame) -> ValidationResult:
    errors: list[str] = []
    warnings: list[str] = []

    missing_cols = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing_cols:
        errors.append(f"Missing required columns: {missing_cols}")
        return ValidationResult(ok=False, errors=errors, warnings=warnings)

    # Empty strings -> NaN for consistency
    df = df.copy()
    for c in REQUIRED_COLUMNS:
        if df[c].dtype == object:
            df[c] = df[c].replace({"": pd.NA})

    # Missing key fields
    for c in KEY_FIELDS:
        n_missing = int(df[c].isna().sum())
        if n_missing:
            errors.append(f"{c}: {n_missing} missing values")

    # Duplicate IDs
    dupes = df[df["source_id"].duplicated(keep=False)]["source_id"].tolist()
    if dupes:
        errors.append(f"Duplicate source_id values: {sorted(set(dupes))}")

    # Simple sanity checks
    if "year" in df.columns:
        bad_years = df.loc[~df["year"].astype(str).str.match(r"^\d{4}$"), "year"].unique().tolist()
        if bad_years:
            warnings.append(f"Non-4-digit year values detected: {bad_years}")

    # Quality rating values
    allowed_quality = {"A", "B", "C"}
    bad_quality = df.loc[~df["quality_rating"].astype(str).isin(allowed_quality), "quality_rating"].unique().tolist()
    if bad_quality:
        warnings.append(f"Unexpected quality_rating values: {bad_quality} (expected A/B/C)")

    ok = len(errors) == 0
    return ValidationResult(ok=ok, errors=errors, warnings=warnings)


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate an evidence register CSV")
    parser.add_argument("--path", required=True, help="Path to evidence register CSV")
    args = parser.parse_args()

    try:
        df = pd.read_csv(args.path)
    except Exception as e:
        print(f"ERROR: could not read CSV: {e}")
        return 2

    result = validate_register(df)

    print(f"Rows: {len(df)}")
    print(f"Columns: {len(df.columns)}")

    if result.warnings:
        print("\nWarnings:")
        for w in result.warnings:
            print(f"- {w}")

    if result.errors:
        print("\nErrors:")
        for e in result.errors:
            print(f"- {e}")

    if result.ok:
        print("\nStatus: OK")
        return 0

    print("\nStatus: FAIL")
    return 1


if __name__ == "__main__":
    sys.exit(main())
