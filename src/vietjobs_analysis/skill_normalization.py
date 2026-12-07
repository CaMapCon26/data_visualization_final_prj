"""Conservative case/whitespace and reviewed skill-alias normalization."""

from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

import pandas as pd

from .skill_parsing import parse_skill_field


def skill_key(label: str) -> str:
    """Normalize Unicode and whitespace for matching while preserving punctuation."""
    value = unicodedata.normalize("NFKC", label)
    return re.sub(r"\s+", " ", value).strip().casefold()


def load_aliases(path: Path) -> dict[str, tuple[str, str]]:
    table = pd.read_csv(path, keep_default_na=False)
    required = {"alias", "canonical_skill", "rule_reason"}
    if not required.issubset(table.columns):
        raise ValueError(f"Alias config must include {sorted(required)}")
    aliases: dict[str, tuple[str, str]] = {}
    for row in table.itertuples(index=False):
        key = skill_key(row.alias)
        value = (row.canonical_skill.strip(), row.rule_reason.strip())
        if key in aliases and aliases[key][0] != value[0]:
            raise ValueError(f"Conflicting canonical skill for alias {row.alias!r}")
        aliases[key] = value
    return aliases


def normalize_job_skills(jobs: pd.DataFrame, alias_path: Path) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """Parse, deduplicate per job, and normalize skill labels with audit metadata."""
    aliases = load_aliases(alias_path)
    parsed_rows: list[dict] = []
    parse_statuses: Counter = Counter()
    jobs_with_skills = 0
    for row in jobs.itertuples(index=False):
        skills, status = parse_skill_field(getattr(row, "technical_skills"))
        parse_statuses[status] += 1
        if skills:
            jobs_with_skills += 1
        seen: set[str] = set()
        for label in skills:
            key = skill_key(label)
            if not key or key in seen:
                continue
            seen.add(key)
            parsed_rows.append({
                "job_id": row.job_id,
                "category": row.category,
                "role_family": row.role_family,
                "experience_group": row.experience_group,
                "original_skill": label,
                "source_key": key,
                "parsing_status": status,
            })

    pair_frame = pd.DataFrame(parsed_rows)
    if pair_frame.empty:
        pair_frame = pd.DataFrame(columns=["job_id", "category", "role_family", "experience_group", "original_skill", "source_key", "parsing_status"])
    counts = Counter(pair_frame["original_skill"])
    display_by_key: dict[str, str] = {}
    for key, group in pair_frame.groupby("source_key"):
        variants = Counter(group["original_skill"])
        display_by_key[key] = sorted(variants, key=lambda val: (-variants[val], val.casefold(), val))[0]

    normalized: list[str] = []
    methods: list[str] = []
    sources: list[str] = []
    for row in pair_frame.itertuples(index=False):
        if row.source_key in aliases:
            canonical, reason = aliases[row.source_key]
            normalized.append(canonical)
            methods.append("curated_alias")
            sources.append(reason)
        else:
            normalized.append(display_by_key[row.source_key])
            variants = pair_frame.loc[pair_frame["source_key"].eq(row.source_key), "original_skill"].nunique()
            methods.append("case_whitespace_normalization" if variants > 1 else "identity_preserved")
            sources.append("NFKC, whitespace collapse, case-insensitive match; punctuation retained")
    pair_frame["normalized_skill"] = normalized
    pair_frame["mapping_method"] = methods
    pair_frame["mapping_source"] = sources
    pair_frame["skill_id"] = pair_frame["normalized_skill"].map(lambda label: hashlib.sha256(skill_key(label).encode("utf-8")).hexdigest()[:16])
    pair_frame = pair_frame.drop(columns="source_key")

    if pair_frame.duplicated(["job_id", "normalized_skill"]).any():
        # Distinct raw aliases can normalize to the same skill within one job; count one job-skill pair.
        pair_frame = pair_frame.drop_duplicates(["job_id", "normalized_skill"], keep="first")

    dictionary_rows = []
    for skill, group in pair_frame.groupby("normalized_skill", sort=True):
        source_labels = sorted(group["original_skill"].unique(), key=lambda value: (value.casefold(), value))
        methods_used = sorted(group["mapping_method"].unique())
        sources_used = sorted(group["mapping_source"].unique())
        dictionary_rows.append({
            "skill_id": hashlib.sha256(skill_key(skill).encode("utf-8")).hexdigest()[:16],
            "normalized_skill": skill,
            "job_count": int(group["job_id"].nunique()),
            "source_label_count": len(source_labels),
            "source_labels": " | ".join(source_labels),
            "mapping_method": ";".join(methods_used),
            "mapping_source": ";".join(sources_used),
            "esco_status": "not_mapped",
        })
    dictionary = pd.DataFrame(dictionary_rows)
    if not dictionary.empty and dictionary["skill_id"].duplicated().any():
        raise ValueError("Truncated skill_id collision detected.")
    report = {
        "jobs_total": int(len(jobs)),
        "jobs_with_one_or_more_parsed_skills": int(jobs_with_skills),
        "jobs_without_parsed_skills": int(len(jobs) - jobs_with_skills),
        "parse_status_counts": dict(parse_statuses),
        "job_skill_pairs": int(len(pair_frame)),
        "unique_normalized_skills": int(len(dictionary)),
        "curated_alias_pairs": int(pair_frame["mapping_method"].eq("curated_alias").sum()),
        "case_whitespace_pairs": int(pair_frame["mapping_method"].eq("case_whitespace_normalization").sum()),
        "identity_preserved_pairs": int(pair_frame["mapping_method"].eq("identity_preserved").sum()),
        "esco_used": False,
    }
    return pair_frame, dictionary, report


def write_skill_outputs(jobs: pd.DataFrame, pairs: pd.DataFrame, dictionary: pd.DataFrame, report: dict, root: Path) -> None:
    """Persist normalized data and parsing/coverage audits from observed records."""
    processed, tables, reports = root / "data/processed", root / "outputs/tables", root / "outputs/reports"
    for directory in (processed, tables, reports):
        directory.mkdir(parents=True, exist_ok=True)
    pairs.to_csv(processed / "job_skills.csv", index=False, encoding="utf-8-sig")
    dictionary.to_csv(processed / "skill_dictionary.csv", index=False, encoding="utf-8-sig")
    statuses = pd.DataFrame([{"parse_status": key, "job_count": value} for key, value in sorted(report["parse_status_counts"].items())])
    statuses.to_csv(tables / "skill_parse_audit.csv", index=False, encoding="utf-8-sig")
    methods = pairs.groupby("mapping_method").agg(job_skill_pairs=("job_id", "size"), distinct_skills=("normalized_skill", "nunique")).reset_index() if not pairs.empty else pd.DataFrame(columns=["mapping_method", "job_skill_pairs", "distinct_skills"])
    methods["pair_pct"] = methods["job_skill_pairs"].div(max(len(pairs), 1)).mul(100)
    methods.to_csv(tables / "skill_mapping_coverage.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame([
        {"metric": "provisional_it_jobs", "count": len(jobs)},
        {"metric": "jobs_with_one_or_more_parsed_skills", "count": report["jobs_with_one_or_more_parsed_skills"]},
        {"metric": "jobs_without_parsed_skills", "count": report["jobs_without_parsed_skills"]},
        {"metric": "unique_job_skill_pairs", "count": report["job_skill_pairs"]},
        {"metric": "unique_normalized_skills", "count": report["unique_normalized_skills"]},
    ]).to_csv(tables / "skill_job_eligibility.csv", index=False, encoding="utf-8-sig")
    report["normalization_policy"] = "NFKC Unicode normalization, whitespace collapse, case-insensitive matching; preserve punctuation. Curated aliases only from configs/skill_aliases.csv. No fuzzy matching and no ESCO mapping."
    (reports / "skill_normalization_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    lines = [
        "# Skill parsing and normalization report", "",
        f"- Provisional IT jobs: {report['jobs_total']:,}",
        f"- Jobs with at least one parsed skill: {report['jobs_with_one_or_more_parsed_skills']:,}",
        f"- Jobs without parsed skills: {report['jobs_without_parsed_skills']:,}",
        f"- Distinct job-skill pairs after within-job deduplication: {report['job_skill_pairs']:,}",
        f"- Unique normalized skill labels: {report['unique_normalized_skills']:,}",
        f"- Parse statuses: `{report['parse_status_counts']}`",
        f"- Curated alias pairs: {report['curated_alias_pairs']:,}; case/whitespace-normalized pairs: {report['case_whitespace_pairs']:,}; labels preserved as supplied: {report['identity_preserved_pairs']:,}.",
        "", "## Rules", "",
        "Serialized list values are parsed with `json.loads` or `ast.literal_eval`; arbitrary code is never evaluated. Parsed skills are deduplicated within each job. Unicode normalization is NFKC, matching ignores case and repeated whitespace, and punctuation such as `C++`, `C#`, `.NET`, `Node.js`, and `CI/CD` is preserved. Curated aliases are explicit in `configs/skill_aliases.csv`; all other labels are retained without fuzzy merging.",
        "", "ESCO was not used because a reliable, versioned mapping was not required to answer the research questions. Unmatched skill labels are retained.", "",
        "The skill-prevalence denominator is the number of provisional IT jobs with one or more parsed technical skills. Jobs with missing or empty skill fields remain in `jobs_it.csv` but are not in skill-frequency denominators. The final denominator is recorded in `outputs/tables/skill_job_eligibility.csv`.", "",
    ]
    (reports / "skill_normalization_report.md").write_text("\n".join(lines), encoding="utf-8")

