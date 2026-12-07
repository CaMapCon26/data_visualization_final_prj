"""Milestone 1 command line: acquire and profile the VietJobs dataset."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from .data_loading import combine_tables, discover_data_files, download_dataset
from .preprocessing import clean_and_scope
from .skill_normalization import normalize_job_skills, write_skill_outputs
from .research_analysis import run_research_analysis
from .visualization import generate_figures
from .validation import profile_dataset, safe_parse_serialized, validate_unique_columns


def write_outputs(frame: pd.DataFrame, files: list[Path], root: Path) -> dict:
    validate_unique_columns(frame)
    profile = profile_dataset(frame, files)
    reports, tables = root / "outputs/reports", root / "outputs/tables"
    reports.mkdir(parents=True, exist_ok=True); tables.mkdir(parents=True, exist_ok=True)
    (reports / "dataset_profile.json").write_text(json.dumps(profile, ensure_ascii=False, indent=2), encoding="utf-8")
    missing = pd.DataFrame(profile["missing_values"])
    missing.to_csv(tables / "missing_values.csv", index=False, encoding="utf-8-sig")
    inventory = pd.DataFrame(profile["columns"])
    inventory.to_csv(tables / "field_inventory.csv", index=False, encoding="utf-8-sig")
    for source_key, filename in (("category_top_values", "category_counts.csv"), ("experience_top_values", "experience_value_counts.csv")):
        pd.DataFrame(profile[source_key]).to_csv(tables / filename, index=False, encoding="utf-8-sig")
    pd.DataFrame(profile["it_category_top_titles"]).to_csv(tables / "it_candidate_title_counts.csv", index=False, encoding="utf-8-sig")
    (reports / "dataset_profile.md").write_text(render_markdown(profile), encoding="utf-8")
    log = reports / "milestone_1_run.log"
    log.write_text(f"Rows: {len(frame)}\nColumns: {len(frame.columns)}\nFull-row duplicates: {int(frame.duplicated().sum())}\nInputs: {', '.join(p.name for p in files)}\n", encoding="utf-8")
    return profile


def render_markdown(profile: dict) -> str:
    lines = ["# VietJobs dataset profile", "", f"Retrieved: {profile['retrieval_date']} (UTC)", "", f"- Rows: **{profile['row_count']:,}**", f"- Fields: **{profile['column_count']}**", f"- Duplicate full rows: **{profile['duplicate_full_rows']:,}**", f"- Missing cells: **{profile['missing_value_total']:,}**", f"- Files: {', '.join(f['name'] for f in profile['files'])}", f"- Python: {profile['python_version']}; pandas: {profile['pandas_version']}", "- Dataset-specific license/usage terms: **not verified yet**; the repository software license is not assumed to cover the data.", "", "## Fields", "", "| Field | Inferred dtype | Missing | Missing % |", "|---|---:|---:|---:|"]
    missing = {item["column"]: item for item in profile["missing_values"]}
    for col in profile["columns"]:
        item = missing[col["name"]]
        lines.append(f"| `{col['name']}` | {col['dtype']} | {item['missing_count']:,} | {item['missing_pct']:.2f}% |")
    lines += ["", "## Category values", "", "| Value | Rows |", "|---|---:|"]
    lines += [f"| {v['value']} | {v['count']:,} |" for v in profile["category_top_values"]]
    lines += ["", "## Experience values", "", "| Value | Rows |", "|---|---:|"]
    lines += [f"| {v['value']} | {v['count']:,} |" for v in profile["experience_top_values"]]
    lines += ["", "## Technical-skills representation", "", f"- Parse representations: `{json.dumps(profile['technical_skills'], ensure_ascii=False)}`", "- Sample values below are raw field examples; they are not parsed or normalized.", ""]
    lines += [f"- `{sample.replace('`', chr(39))}`" for sample in profile["technical_skills_samples"]]
    lines += ["", "## Scope context", "", f"The category labelled `công_nghệ_thông_tin_kỹ_thuật_số` contains {profile['it_category_candidate_rows']:,} raw rows; {profile['it_category_candidate_rows_after_exact_duplicate_removal']:,} remain after exact-row deduplication. It is treated as the candidate pool only: title screening is documented in `outputs/reports/preprocessing_scope.md` and audit tables. The raw category includes non-IT titles, so category-only filtering is not the study's inclusion rule. Of the deduplicated candidate rows, {profile['it_category_missing_technical_skills_after_exact_dedup']:,} have missing `technical_skills`.", "", f"An adjacent engineering/telecommunications category contains {profile['adjacent_category_candidate_rows']:,} rows and is held out from the primary IT sample because its titles mix telecom and general engineering roles. See the title review queue and scope audit for the applied decisions.", "", f"No obvious job identifier field was detected: `{', '.join(profile['likely_identifier_columns']) or 'none'}`. Stable row hashes and exact-row deduplication are used for reproducibility.", "", f"Dataset-specific usage terms: {profile['dataset_license_status']}", "", profile["published_description"], ""]
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="Project root (defaults to current directory).")
    parser.add_argument("--input", type=Path, help="Optional explicit CSV/Parquet/JSON input file.")
    parser.add_argument("--download", action="store_true", help="Download VietJobs if no local data files are found.")
    parser.add_argument("--milestone", choices=("1", "2", "3", "4", "5", "all"), default="all", help="Run one milestone or all implemented milestones (default: all).")
    args = parser.parse_args()
    raw_dir = args.root / "data/raw/vietjobs"
    files = [args.input.resolve()] if args.input else discover_data_files(raw_dir)
    if not files and args.download:
        files = download_dataset(raw_dir)
    if not files:
        raise SystemExit(f"No dataset file found under {raw_dir}. Run with --download or place the original file there.")
    frame = combine_tables(files)
    if args.milestone in {"1", "all"}:
        profile = write_outputs(frame, files, args.root)
        print(f"Profiled {profile['row_count']:,} rows and {profile['column_count']} fields from {len(files)} file(s).")
        print(f"Wrote outputs/reports/dataset_profile.md and dataset_profile.json under {args.root}")
    result = None
    if args.milestone in {"2", "all"}:
        result = clean_and_scope(frame, args.root)
        print(f"Milestone 2: {len(result['clean']):,} unique source rows; {len(result['included']):,} provisional IT jobs; {len(result['review']):,} title-review rows.")
        print("Wrote data/interim/jobs_clean.csv, data/processed/jobs_it.csv, and scope audit tables.")
    if args.milestone == "3":
        jobs_path = args.root / "data/processed/jobs_it.csv"
        if not jobs_path.exists():
            raise SystemExit("Milestone 3 needs data/processed/jobs_it.csv. Run --milestone 2 or all first.")
        jobs_it = pd.read_csv(jobs_path, low_memory=False)
    elif args.milestone == "all":
        jobs_it = result["included"]
    else:
        jobs_it = None
    pairs = None
    if args.milestone in {"3", "all"}:
        pairs, dictionary, skill_report = normalize_job_skills(jobs_it, args.root / "configs/skill_aliases.csv")
        write_skill_outputs(jobs_it, pairs, dictionary, skill_report, args.root)
        print(f"Milestone 3: {skill_report['jobs_with_one_or_more_parsed_skills']:,} jobs with skills; {skill_report['job_skill_pairs']:,} job-skill pairs; {skill_report['unique_normalized_skills']:,} normalized skills.")
    if args.milestone in {"4", "5"}:
        jobs_it = pd.read_csv(args.root / "data/processed/jobs_it.csv", low_memory=False)
        pairs = pd.read_csv(args.root / "data/processed/job_skills.csv", low_memory=False)
    if args.milestone in {"4", "5", "all"}:
        analysis = run_research_analysis(jobs_it, pairs, args.root / "configs/project.yaml", args.root)
        print(f"Milestone 4: RQ1/RQ2/RQ3 tables written; {analysis['summary']['statistical_tests']['chi_square_performed']:,} chi-square tests performed; {analysis['summary']['association']['association_rule_count']:,} rules retained.")
    if args.milestone in {"5", "all"}:
        figures = generate_figures(jobs_it, pairs, analysis, args.root / "configs/project.yaml", args.root)
        print(f"Milestone 5: generated {figures['figure'].nunique():,} figure types in PDF and PNG formats.")


if __name__ == "__main__":
    main()

