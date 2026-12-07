"""Milestone 2 cleaning, stable IDs, IT scope audit, and experience audit."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pandas as pd

from .it_filtering import build_title_mapping
from .experience_mapping import map_experience, load_experience_thresholds

IT_CATEGORY = "công_nghệ_thông_tin_kỹ_thuật_số"
ADJACENT_CATEGORY = "kỹ_thuật_điện_điện_tử_viễn_thông"


def stable_job_id(row: pd.Series) -> str:
    """Deterministic SHA-256 of all original fields; not a source-system identifier."""
    payload = json.dumps([None if pd.isna(value) else str(value) for value in row.tolist()], ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def clean_and_scope(frame: pd.DataFrame, root: Path) -> dict[str, pd.DataFrame]:
    """Deduplicate exact source rows and create candidate IT, title-review, and audit tables."""
    source = frame.copy()
    entry_max, mid_max = load_experience_thresholds(root / "configs/project.yaml")
    original_columns = list(source.columns)
    original_count = len(source)
    duplicate_mask = source.duplicated(keep="first")
    duplicate_count = int(duplicate_mask.sum())
    clean = source.loc[~duplicate_mask].copy().reset_index(drop=True)
    clean.insert(0, "job_id", clean.apply(lambda row: stable_job_id(row[original_columns]), axis=1))
    if clean["job_id"].duplicated().any():
        raise ValueError("Stable job_id hash collision or remaining duplicate source rows detected.")

    category_config = pd.read_csv(root / "configs/it_category_mapping.csv", keep_default_na=False)
    if not category_config["category"].is_unique:
        raise ValueError("Category names must be unique in configs/it_category_mapping.csv")
    missing_categories = set(clean["category"].dropna()) - set(category_config["category"])
    if missing_categories:
        raise ValueError(f"Unmapped dataset categories: {sorted(missing_categories)}")
    if not set(category_config["scope_status"]).issubset({"primary_candidate", "holdout", "exclude"}):
        raise ValueError("scope_status must be primary_candidate, holdout, or exclude")
    primary_categories = category_config.loc[category_config["scope_status"].eq("primary_candidate"), "category"].tolist()
    holdout_categories = category_config.loc[category_config["scope_status"].eq("holdout"), "category"].tolist()
    if len(primary_categories) != 1:
        raise ValueError("Expected exactly one primary candidate category in configs/it_category_mapping.csv")
    it_category = primary_categories[0]
    config_title_path = root / "configs/it_title_mapping.csv"
    manual_overrides: dict[str, str] = {}
    manual_role_families: dict[str, str] = {}
    if config_title_path.exists():
        prior = pd.read_csv(config_title_path, keep_default_na=False)
        if {"job_title", "manual_override"}.issubset(prior.columns):
            manual_overrides = dict(zip(prior["job_title"], prior["manual_override"]))
        if {"job_title", "manual_role_family"}.issubset(prior.columns):
            manual_role_families = dict(zip(prior["job_title"], prior["manual_role_family"]))
    title_mapping = build_title_mapping(clean.loc[clean["category"].eq(it_category)], manual_overrides, manual_role_families)
    title_mapping.to_csv(config_title_path, index=False, encoding="utf-8-sig")
    mapping_lookup = title_mapping.set_index("job_title")[["job_count", "decision", "role_family", "rule_id", "reason"]]
    candidates = clean.loc[clean["category"].eq(it_category)].copy()
    candidates = candidates.join(mapping_lookup, on="job_title")
    included = candidates.loc[candidates["decision"].eq("include")].copy()
    excluded = candidates.loc[candidates["decision"].eq("exclude")].copy()
    review = candidates.loc[candidates["decision"].eq("review")].copy()
    adjacent = clean.loc[clean["category"].isin(holdout_categories)]
    for subset in (included, review):
        subset["experience_group"] = subset["experience_required"].map(lambda value: map_experience(value, entry_max, mid_max).group)

    interim = root / "data/interim"
    processed = root / "data/processed"
    tables = root / "outputs/tables"
    reports = root / "outputs/reports"
    for directory in (interim, processed, tables, reports, root / "outputs/logs"):
        directory.mkdir(parents=True, exist_ok=True)
    clean.to_csv(interim / "jobs_clean.csv", index=False, encoding="utf-8-sig")
    included.to_csv(processed / "jobs_it.csv", index=False, encoding="utf-8-sig")
    review.to_csv(processed / "jobs_it_title_review.csv", index=False, encoding="utf-8-sig")

    audit_rows = [
        ("source_rows", original_count, "All downloaded rows before transformations"),
        ("exact_duplicate_rows_removed", duplicate_count, "Exact full-row duplicates removed globally; first occurrence retained"),
        ("unique_clean_rows", len(clean), "Rows remaining after exact full-row deduplication"),
        ("adjacent_telecommunications_engineering_holdout", len(adjacent), "Not included in the primary IT scope"),
        ("it_category_candidates_after_dedup", len(candidates), "Rows in the dedicated IT category after deduplication"),
        ("clear_non_it_titles_excluded", len(excluded), "High-confidence exclusion rules from job_title"),
        ("titles_pending_manual_review", len(review), "Not included in the provisional IT subset until reviewed"),
        ("provisional_it_jobs", len(included), "High-confidence IT titles; includes rows with missing skills"),
        ("provisional_it_missing_technical_skills", int(included["technical_skills"].isna().sum()), "Subset with technical_skills missing; retained in job-level descriptive data"),
        ("provisional_it_nonmissing_technical_skills", int(included["technical_skills"].notna().sum()), "Raw field is populated; parsing and empty-list validity remain for Milestone 3"),
    ]
    pd.DataFrame(audit_rows, columns=["stage", "row_count", "definition"]).to_csv(tables / "it_filter_audit.csv", index=False, encoding="utf-8-sig")
    included.groupby(["category", "role_family"], dropna=False).size().rename("job_count").reset_index().to_csv(tables / "it_category_counts.csv", index=False, encoding="utf-8-sig")
    title_mapping.groupby(["decision", "role_family"], dropna=False).agg(title_count=("job_title", "size"), job_count=("job_count", "sum")).reset_index().to_csv(tables / "it_title_decision_counts.csv", index=False, encoding="utf-8-sig")
    review[["job_title", "job_count", "rule_id", "reason"]].to_csv(reports / "it_title_review_queue.csv", index=False, encoding="utf-8-sig")

    exp_counts = clean["experience_required"].value_counts(dropna=False).rename_axis("experience_raw").reset_index(name="job_count")
    exp_counts = exp_counts.rename(columns={"job_count": "all_dataset_count"})
    candidate_exp = candidates["experience_required"].value_counts(dropna=False).rename_axis("experience_raw").reset_index(name="it_candidate_count")
    exp_counts = exp_counts.merge(candidate_exp, on="experience_raw", how="left")
    experience_config_path = root / "configs/experience_mapping.csv"
    provisional_exp = included["experience_required"].value_counts(dropna=False).rename_axis("experience_raw").reset_index(name="provisional_it_count")
    exp_counts = exp_counts.merge(provisional_exp, on="experience_raw", how="left").fillna({"it_candidate_count": 0, "provisional_it_count": 0})
    exp_counts["it_candidate_count"] = exp_counts["it_candidate_count"].astype(int)
    exp_counts["provisional_it_count"] = exp_counts["provisional_it_count"].astype(int)
    mapped = exp_counts["experience_raw"].map(lambda value: map_experience(value, entry_max, mid_max))
    exp_counts["experience_group"] = mapped.map(lambda item: item.group)
    exp_counts["years_equivalent"] = mapped.map(lambda item: item.years)
    exp_counts["mapping_rule"] = mapped.map(lambda item: item.rule)
    exp_counts.to_csv(tables / "experience_mapping_audit.csv", index=False, encoding="utf-8-sig")
    exp_config = exp_counts[["experience_raw", "experience_group", "years_equivalent", "mapping_rule", "all_dataset_count", "it_candidate_count", "provisional_it_count"]]
    exp_config.to_csv(experience_config_path, index=False, encoding="utf-8-sig")

    method = (
        "# Milestone 2 scope and preprocessing\n\n"
        "Primary candidate category: `" + IT_CATEGORY + "`. The neighboring `" + ADJACENT_CATEGORY + "` category is a holdout and is not included in the primary sample.\n\n"
        "Exact full-row duplicates are removed globally, keeping the first source occurrence. Because the source has no stable job ID, `job_id` is SHA-256 over the ordered values of every original field. It is reproducible for unchanged source rows but does not link edited/reposted advertisements across versions.\n\n"
        "Title rules are high precision: explicit technical job titles are provisionally included, clearly non-IT functions are excluded, and every other title is kept in a review queue rather than silently included. See `configs/it_title_mapping.csv` for each observed title, frequency, rule, and decision. Rule matches have not been manually adjudicated; the completed inferential analysis is conditional on this conservative title-screened sample. Ambiguous review rows remain excluded from the main sample. Exact-title manual overrides use `manual_override` and `manual_role_family`; override values are preserved between runs.\n\n"
        f"Observed after exact deduplication: {len(candidates):,} rows in the IT category; {len(included):,} provisionally included by title rules, {len(excluded):,} clearly excluded, and {len(review):,} held for manual review. These counts define the screening scope and do not imply manually verified IT occupations.\n\n"
        f"Jobs with missing `technical_skills` remain in the provisional IT job file. The populated raw-skill-field count is reported separately; parsing and empty-list validity are audited in Milestone 3 outputs. Experience uses an explicit operational grouping from `configs/project.yaml`: no experience required and <={entry_max:g} year(s) is Entry-level; >{entry_max:g} to {mid_max:g} years is Mid-level; >{mid_max:g} years is Senior-level; missing/unrecognized values are Unknown. The raw `experience_required` value is preserved alongside `experience_group`; mapping and counts are in `configs/experience_mapping.csv`.\n"
    )
    (reports / "preprocessing_scope.md").write_text(method, encoding="utf-8")
    (root / "outputs/logs/milestone_2_run.log").write_text(
        f"Source rows: {original_count}\nExact duplicates removed: {duplicate_count}\nUnique rows: {len(clean)}\n"
        f"IT category candidates after deduplication: {len(candidates)}\nProvisional IT jobs: {len(included)}\n"
        f"Titles pending review: {len(review)}\nClear non-IT title exclusions: {len(excluded)}\n"
        f"Provisional IT rows with missing raw skills: {int(included['technical_skills'].isna().sum())}\n",
        encoding="utf-8",
    )
    return {"clean": clean, "candidates": candidates, "included": included, "excluded": excluded, "review": review, "title_mapping": title_mapping}

