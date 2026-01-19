# Policy & Program Delivery Toolkit (Companion Animals example)

This repo is a practical, documentation-first toolkit for supporting policy and program delivery: evidence capture, stakeholder-ready summaries, and simple quality checks that keep advice accurate and traceable.

**Why this exists (example decision):**
> Councils are asking for consistent guidance. What does the evidence say, what is operationally feasible, and what should be clarified in public-facing materials?

**Data note:** the example evidence register uses **publicly available sources** and the outputs are **illustrative**. No confidential information.

## What is included

- **Evidence register** (CSV) with a repeatable structure and required fields.
- **Quality checks** for missing fields, duplicates and traceability.
- **Briefing generator** that turns the register into a short executive summary (Markdown) for fast internal review.
- **Templates** for:
  - briefing notes
  - meeting minutes
  - consultation logs
  - risk and issue registers
  - progress reporting

## Quick links

- Example evidence register: `data/example/evidence_register_example.csv`
- Templates (policy ops): `docs/`
- Evidence register validator (CLI): `src/validate_evidence_register.py`
- Briefing generator (CLI): `src/generate_brief_from_evidence.py`
- Example output: `reports/executive_summary.md`

## How to run locally

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python src/validate_evidence_register.py --path data/example/evidence_register_example.csv
python src/generate_brief_from_evidence.py --path data/example/evidence_register_example.csv --out reports/executive_summary.md
```

## Method notes

- The point is not "more sources". The point is **better decisions**: clear inclusion rules, explicit limitations, and outputs written so non-technical readers can act.
- The register is designed to support an **audit-friendly trail** (what we used, why we used it, what it said, and how confident we are).

## Licence

MIT.
