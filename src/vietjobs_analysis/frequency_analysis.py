"""Prevalence tables and assumption-checked experience comparisons."""

from __future__ import annotations

import math

import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency


EXPERIENCE_ORDER = ["Entry-level", "Mid-level", "Senior-level", "Unknown"]


def _bh_adjust(p_values: list[float]) -> list[float]:
    """Benjamini-Hochberg false-discovery-rate adjustment."""
    if not p_values:
        return []
    order = np.argsort(p_values)
    adjusted = np.empty(len(p_values), dtype=float)
    running = 1.0
    m = len(p_values)
    for rank_idx in range(m - 1, -1, -1):
        original_index = order[rank_idx]
        rank = rank_idx + 1
        running = min(running, float(p_values[original_index]) * m / rank)
        adjusted[original_index] = min(running, 1.0)
    return adjusted.tolist()


def calculate_frequencies(jobs: pd.DataFrame, pairs: pd.DataFrame) -> dict[str, pd.DataFrame | int]:
    if pairs.duplicated(["job_id", "normalized_skill"]).any():
        raise ValueError("Input contains duplicate job-skill pairs.")
    eligible = jobs.loc[jobs["job_id"].isin(pairs["job_id"].unique())].copy()
    denominator = int(eligible["job_id"].nunique())
    if denominator == 0:
        raise ValueError("No jobs with parsed skills are available for prevalence analysis.")

    overall = pairs.groupby("normalized_skill")["job_id"].nunique().rename("job_count").reset_index()
    overall["eligible_job_count"] = denominator
    overall["prevalence"] = overall["job_count"] / denominator
    overall["prevalence_pct"] = overall["prevalence"] * 100
    overall = overall.sort_values(["job_count", "normalized_skill"], ascending=[False, True]).reset_index(drop=True)
    overall.insert(0, "rank", np.arange(1, len(overall) + 1))

    role_denominators = eligible.groupby("role_family")["job_id"].nunique().rename("eligible_job_count").reset_index()
    by_role = pairs.groupby(["role_family", "normalized_skill"])["job_id"].nunique().rename("job_count").reset_index()
    by_role = by_role.merge(role_denominators, on="role_family", how="left")
    by_role["prevalence"] = by_role["job_count"] / by_role["eligible_job_count"]
    by_role["prevalence_pct"] = by_role["prevalence"] * 100
    by_role = by_role.sort_values(["role_family", "job_count", "normalized_skill"], ascending=[True, False, True])

    exp_denominators = eligible.groupby("experience_group")["job_id"].nunique().reindex(EXPERIENCE_ORDER, fill_value=0).rename("eligible_job_count").reset_index()
    by_exp = pairs.groupby(["experience_group", "normalized_skill"])["job_id"].nunique().rename("job_count").reset_index()
    skill_universe = sorted(pairs["normalized_skill"].unique())
    grid = pd.MultiIndex.from_product([EXPERIENCE_ORDER, skill_universe], names=["experience_group", "normalized_skill"]).to_frame(index=False)
    by_exp = grid.merge(by_exp, on=["experience_group", "normalized_skill"], how="left").fillna({"job_count": 0})
    by_exp["job_count"] = by_exp["job_count"].astype(int)
    by_exp = by_exp.merge(exp_denominators, on="experience_group", how="left")
    by_exp["prevalence"] = np.where(by_exp["eligible_job_count"].gt(0), by_exp["job_count"] / by_exp["eligible_job_count"], np.nan)
    by_exp["prevalence_pct"] = by_exp["prevalence"] * 100
    by_exp["experience_group"] = pd.Categorical(by_exp["experience_group"], EXPERIENCE_ORDER, ordered=True)
    by_exp = by_exp.sort_values(["experience_group", "job_count", "normalized_skill"], ascending=[True, False, True])

    tests = []
    inferential = [group for group in EXPERIENCE_ORDER[:-1] if int(exp_denominators.loc[exp_denominators.experience_group.eq(group), "eligible_job_count"].iloc[0]) > 0]
    eligible_n = {row.experience_group: int(row.eligible_job_count) for row in exp_denominators.itertuples(index=False)}
    for skill in skill_universe:
        counts = {group: int(((pairs["normalized_skill"].eq(skill)) & (pairs["experience_group"].eq(group))).sum()) for group in inferential}
        observed_skill = [counts[group] for group in inferential]
        observed_not = [eligible_n[group] - counts[group] for group in inferential]
        table = np.asarray([observed_skill, observed_not], dtype=int)
        row = {
            "skill": skill,
            "groups": ";".join(inferential),
            "sample_n": int(sum(eligible_n[group] for group in inferential)),
            "entry_count": counts.get("Entry-level", 0),
            "mid_count": counts.get("Mid-level", 0),
            "senior_count": counts.get("Senior-level", 0),
            "chi2": np.nan,
            "degrees_freedom": np.nan,
            "p_value": np.nan,
            "cramers_v": np.nan,
            "expected_min": np.nan,
            "expected_below_5_pct": np.nan,
            "test_status": "not_performed",
            "test_note": "No eligible non-Unknown experience groups.",
        }
        if len(inferential) >= 2 and table.sum() > 0:
            chi2, p, dof, expected = chi2_contingency(table, correction=False)
            below5 = float((expected < 5).mean() * 100)
            minimum = float(expected.min())
            row.update({"chi2": float(chi2), "degrees_freedom": int(dof), "p_value": float(p), "expected_min": minimum, "expected_below_5_pct": below5})
            row["cramers_v"] = float(math.sqrt(chi2 / (table.sum() * min(table.shape[0] - 1, table.shape[1] - 1)))) if table.sum() else np.nan
            if minimum >= 1 and below5 <= 20:
                row["test_status"] = "chi_square"
                row["test_note"] = "Expected-count criteria met: no expected cell <1 and at most 20% <5."
            else:
                row["test_status"] = "not_performed_sparse"
                row["test_note"] = "Chi-square approximation not reported because expected counts are sparse; no exact/Monte Carlo test run."
                row["p_value"] = np.nan
                row["cramers_v"] = np.nan
        tests.append(row)
    tests_df = pd.DataFrame(tests)
    tests_df["p_value_fdr_bh"] = np.nan
    valid_mask = tests_df["test_status"].eq("chi_square")
    if valid_mask.any():
        tests_df.loc[valid_mask, "p_value_fdr_bh"] = _bh_adjust(tests_df.loc[valid_mask, "p_value"].astype(float).tolist())

    return {"overall": overall, "by_role": by_role, "by_experience": by_exp, "tests": tests_df, "eligible_job_count": denominator, "experience_denominators": exp_denominators}

