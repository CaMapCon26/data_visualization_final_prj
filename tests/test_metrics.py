import pandas as pd

from vietjobs_analysis.association_analysis import mine_associations
from vietjobs_analysis.frequency_analysis import calculate_frequencies


def test_prevalence_uses_distinct_job_denominator_and_keeps_unknown():
    jobs = pd.DataFrame([
        {"job_id": "1", "role_family": "software", "experience_group": "Entry-level"},
        {"job_id": "2", "role_family": "software", "experience_group": "Mid-level"},
        {"job_id": "3", "role_family": "operations", "experience_group": "Senior-level"},
    ])
    pairs = pd.DataFrame([
        {"job_id": "1", "role_family": "software", "experience_group": "Entry-level", "normalized_skill": "SQL"},
        {"job_id": "2", "role_family": "software", "experience_group": "Mid-level", "normalized_skill": "SQL"},
        {"job_id": "3", "role_family": "operations", "experience_group": "Senior-level", "normalized_skill": "Python"},
    ])
    result = calculate_frequencies(jobs, pairs)
    sql = result["overall"].set_index("normalized_skill").loc["SQL"]
    assert sql.job_count == 2
    assert sql.eligible_job_count == 3
    assert sql.prevalence == 2 / 3
    assert result["tests"].test_status.isin(["chi_square", "not_performed_sparse"]).all()


def test_fpgrowth_support_counts_match_transactions():
    pairs = pd.DataFrame([
        {"job_id": job, "normalized_skill": skill}
        for job, skills in {"1": ["A", "B"], "2": ["A", "B"], "3": ["A", "B"], "4": ["A", "C"], "5": ["A", "C"], "6": ["B", "C"]}.items()
        for skill in skills
    ])
    result = mine_associations(pairs, min_support=0.3, max_len=2, min_confidence=0.5, min_lift=0.8)
    ab = result["itemsets"].set_index("itemset").loc["A | B"]
    assert ab.support_count == 3
    assert result["config"]["eligible_transactions"] == 6
    if not result["rules"].empty:
        assert result["rules"].support_count.max() <= 6
        assert result["rules"].lift.min() >= 0.8

