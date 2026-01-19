"""Generate an executive summary markdown from an evidence register.

Usage:
  python src/generate_brief_from_evidence.py \
    --path data/example/evidence_register_example.csv \
    --out reports/executive_summary.md

The goal is fast internal review. This is not a full briefing note generator.
"""

from __future__ import annotations

import argparse
from datetime import date

import pandas as pd
from tabulate import tabulate


def _normalise_priority(df: pd.DataFrame) -> pd.DataFrame:
    # Ensure consistent casing
    df = df.copy()
    for col in ["quality_rating", "relevance"]:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()
    return df


def generate_markdown(df: pd.DataFrame) -> str:
    df = _normalise_priority(df)

    n_sources = len(df)
    topics = sorted(df["topic"].dropna().unique().tolist())

    # A simple scoring approach for what to surface first
    quality_score = {"A": 3, "B": 2, "C": 1}
    relevance_score = {"High": 3, "Medium": 2, "Low": 1}

    def score_row(r):
        return quality_score.get(str(r.get("quality_rating")), 0) * 10 + relevance_score.get(str(r.get("relevance")), 0)

    df["_score"] = df.apply(score_row, axis=1)
    df_sorted = df.sort_values(["_score", "year"], ascending=[False, False]).copy()

    # Top sources to skim
    top = df_sorted.head(6)

    # Count table
    counts = (
        df.groupby(["topic", "quality_rating", "relevance"], dropna=False)
        .size()
        .reset_index(name="n")
        .sort_values(["topic", "quality_rating", "relevance"])
    )

    md = []
    md.append(f"# Executive summary (auto-generated)\n")
    md.append(f"Generated: {date.today().isoformat()}\n")

    md.append("## Snapshot")
    md.append(f"- Sources in register: **{n_sources}**")
    md.append(f"- Topics covered: **{len(topics)}**")
    md.append("- Topics: " + ", ".join(topics))

    md.append("\n## Priority items to skim")
    for _, r in top.iterrows():
        title = str(r.get("title", "")).strip()
        publisher = str(r.get("publisher", "")).strip()
        key = str(r.get("key_points", "")).strip()
        link = str(r.get("link", "")).strip()
        md.append(f"- **{title}** ({publisher})\n  - {key}\n  - {link}")

    md.append("\n## Coverage table")
    md.append(tabulate(counts, headers="keys", tablefmt="github", showindex=False))

    md.append("\n## Notes")
    md.append("- This summary is intentionally lightweight. Use it to guide drafting and stakeholder conversations.")
    md.append("- Always confirm legislative obligations and current guidance before publishing public-facing material.")

    return "\n".join(md)


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate a short executive summary from an evidence register")
    parser.add_argument("--path", required=True, help="Path to evidence register CSV")
    parser.add_argument("--out", required=True, help="Output markdown path")
    args = parser.parse_args()

    df = pd.read_csv(args.path)
    md = generate_markdown(df)

    with open(args.out, "w", encoding="utf-8") as f:
        f.write(md)

    print(f"Wrote: {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
