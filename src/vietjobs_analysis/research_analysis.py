"""Run RQ1 prevalence, RQ2 experience tests, and RQ3 FP-Growth analysis."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import yaml

from .association_analysis import mine_associations
from .frequency_analysis import calculate_frequencies


def run_research_analysis(jobs: pd.DataFrame, pairs: pd.DataFrame, config_path: Path, root: Path) -> dict:
    config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    analysis_cfg = config.get("analysis", {})
    frequencies = calculate_frequencies(jobs, pairs)
    association = mine_associations(
        pairs,
        min_support=float(analysis_cfg.get("min_support", 0.02)),
        max_len=int(analysis_cfg.get("max_itemset_length", 3)),
        min_confidence=float(analysis_cfg.get("min_confidence", 0.5)),
        min_lift=float(analysis_cfg.get("min_lift", 1.0)),
    )
    tables = root / "outputs/tables"
    reports = root / "outputs/reports"
    tables.mkdir(parents=True, exist_ok=True)
    reports.mkdir(parents=True, exist_ok=True)
    frequencies["overall"].to_csv(tables / "skill_frequency_overall.csv", index=False, encoding="utf-8-sig")
    frequencies["by_role"].to_csv(tables / "skill_frequency_by_role_family.csv", index=False, encoding="utf-8-sig")
    frequencies["by_experience"].to_csv(tables / "skill_prevalence_by_experience.csv", index=False, encoding="utf-8-sig")
    frequencies["tests"].to_csv(tables / "statistical_tests.csv", index=False, encoding="utf-8-sig")
    frequencies["experience_denominators"].to_csv(tables / "experience_group_denominators.csv", index=False, encoding="utf-8-sig")
    association["itemsets"].to_csv(tables / "frequent_itemsets.csv", index=False, encoding="utf-8-sig")
    association["rules"].to_csv(tables / "association_rules.csv", index=False, encoding="utf-8-sig")
    association["cooccurrence_pairs"].to_csv(tables / "skill_cooccurrence_pairs.csv", index=False, encoding="utf-8-sig")
    summary = {
        "research_questions": config.get("research_questions", {}),
        "eligible_skill_jobs": frequencies["eligible_job_count"],
        "normalized_skill_count": int(len(frequencies["overall"])),
        "experience_group_denominators": frequencies["experience_denominators"].to_dict(orient="records"),
        "statistical_tests": {"skills_tested": int(len(frequencies["tests"])), "chi_square_performed": int(frequencies["tests"]["test_status"].eq("chi_square").sum()), "sparse_not_performed": int(frequencies["tests"]["test_status"].eq("not_performed_sparse").sum())},
        "association": association["config"],
    }
    (reports / "research_analysis_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    report_text = [
        "# Research analysis run", "",
        f"- Skill-analysis denominator: {summary['eligible_skill_jobs']:,} jobs with at least one parsed technical skill.",
        f"- Normalized skills: {summary['normalized_skill_count']:,}.",
        f"- Experience group denominators: `{summary['experience_group_denominators']}`.",
        f"- Chi-square tests: {summary['statistical_tests']['chi_square_performed']:,} performed; {summary['statistical_tests']['sparse_not_performed']:,} not reported because expected counts were sparse.",
        "- Multiple-test adjustment: Benjamini-Hochberg FDR across tests meeting expected-count criteria.",
        f"- FP-Growth thresholds: `{association['config']}`.",
        "", "All prevalence denominators are distinct eligible job advertisements. Each job contributes at most once per normalized skill. Association rules are descriptive co-occurrence patterns, not causal relationships.",
        "",
    ]
    (reports / "research_analysis_summary.md").write_text("\n".join(report_text), encoding="utf-8")
    return {"frequencies": frequencies, "association": association, "summary": summary}

