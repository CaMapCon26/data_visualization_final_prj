import pandas as pd

from vietjobs_analysis.skill_normalization import normalize_job_skills
from vietjobs_analysis.skill_parsing import parse_skill_field


def test_skill_parser_supported_representations():
    assert parse_skill_field("['C++', 'C#', '.NET']")[0] == ["C++", "C#", ".NET"]
    assert parse_skill_field('{"skills": ["SQL", "Node.js"]}')[0] == ["SQL", "Node.js"]
    assert parse_skill_field("SQL; Python | Docker")[0] == ["SQL", "Python", "Docker"]
    assert parse_skill_field(None) == ([], "missing")


def test_normalization_preserves_punctuation_and_deduplicates_alias(tmp_path):
    aliases = tmp_path / "aliases.csv"
    aliases.write_text("alias,canonical_skill,rule_reason\nNodeJS,Node.js,clear variant\n", encoding="utf-8")
    jobs = pd.DataFrame([{
        "job_id": "j1", "category": "IT", "role_family": "software_development",
        "experience_group": "Entry-level",
        "technical_skills": "['C++', 'C#', '.NET', 'Node.js', 'NodeJS', 'SQL', 'R']",
    }])
    pairs, dictionary, report = normalize_job_skills(jobs, aliases)
    assert pairs.normalized_skill.nunique() == 6
    assert {"C++", "C#", ".NET", "Node.js", "SQL", "R"}.issubset(set(pairs.normalized_skill))
    assert not pairs.duplicated(["job_id", "normalized_skill"]).any()
    assert report["jobs_with_one_or_more_parsed_skills"] == 1
    assert dictionary.skill_id.is_unique

