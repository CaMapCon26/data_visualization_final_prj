import pandas as pd

from vietjobs_analysis.preprocessing import clean_and_scope, stable_job_id


def test_clean_scope_hash_and_missing_skills_are_retained(tmp_path):
    (tmp_path / "configs").mkdir()
    (tmp_path / "configs/project.yaml").write_text("experience_mapping:\n  entry_max_years: 1\n  mid_max_years: 3\n", encoding="utf-8")
    pd.DataFrame([
        {"category": "it", "job_title": "Backend Developer", "technical_skills": None, "experience_required": "1 year"},
        {"category": "it", "job_title": "Business Analyst", "technical_skills": "['SQL']", "experience_required": "2 years"},
        {"category": "other", "job_title": "Accountant", "technical_skills": None, "experience_required": "1 year"},
        {"category": "adjacent", "job_title": "Network Technician", "technical_skills": "['TCP/IP']", "experience_required": "3 years"},
        {"category": "it", "job_title": "Backend Developer", "technical_skills": None, "experience_required": "1 year"},
    ]).to_csv(tmp_path / "data.csv", index=False)
    pd.DataFrame([
        {"category": "it", "scope_status": "primary_candidate"},
        {"category": "adjacent", "scope_status": "holdout"},
        {"category": "other", "scope_status": "exclude"},
    ]).to_csv(tmp_path / "configs/it_category_mapping.csv", index=False)
    rows = pd.read_csv(tmp_path / "data.csv")
    result = clean_and_scope(rows, tmp_path)
    assert len(result["clean"]) == 4
    assert len(result["included"]) == 1
    assert len(result["review"]) == 1
    assert result["included"]["technical_skills"].isna().sum() == 1
    assert stable_job_id(rows.iloc[0]) == stable_job_id(rows.iloc[0].copy())

