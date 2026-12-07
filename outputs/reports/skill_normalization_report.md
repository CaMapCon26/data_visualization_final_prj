# Skill parsing and normalization report

- Provisional IT jobs: 716
- Jobs with at least one parsed skill: 708
- Jobs without parsed skills: 8
- Distinct job-skill pairs after within-job deduplication: 5,269
- Unique normalized skill labels: 1,919
- Parse statuses: `{'python_literal_container': 708, 'missing': 8}`
- Curated alias pairs: 582; case/whitespace-normalized pairs: 1,206; labels preserved as supplied: 3,481.

## Rules

Serialized list values are parsed with `json.loads` or `ast.literal_eval`; arbitrary code is never evaluated. Parsed skills are deduplicated within each job. Unicode normalization is NFKC, matching ignores case and repeated whitespace, and punctuation such as `C++`, `C#`, `.NET`, `Node.js`, and `CI/CD` is preserved. Curated aliases are explicit in `configs/skill_aliases.csv`; all other labels are retained without fuzzy merging.

ESCO was not used because a reliable, versioned mapping was not required to answer the research questions. Unmatched skill labels are retained.

The skill-prevalence denominator is the number of provisional IT jobs with one or more parsed technical skills. Jobs with missing or empty skill fields remain in `jobs_it.csv` but are not in skill-frequency denominators. The final denominator is recorded in `outputs/tables/skill_job_eligibility.csv`.
