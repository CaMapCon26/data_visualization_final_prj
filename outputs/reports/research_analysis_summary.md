# Research analysis run

- Skill-analysis denominator: 708 jobs with at least one parsed technical skill.
- Normalized skills: 1,919.
- Experience group denominators: `[{'experience_group': 'Entry-level', 'eligible_job_count': 224}, {'experience_group': 'Mid-level', 'eligible_job_count': 391}, {'experience_group': 'Senior-level', 'eligible_job_count': 93}, {'experience_group': 'Unknown', 'eligible_job_count': 0}]`.
- Chi-square tests: 46 performed; 1,873 not reported because expected counts were sparse.
- Multiple-test adjustment: Benjamini-Hochberg FDR across tests meeting expected-count criteria.
- FP-Growth thresholds: `{'eligible_transactions': 708, 'min_support': 0.02, 'min_support_count': 15, 'max_len': 3, 'min_confidence': 0.5, 'min_lift': 1.0, 'frequent_itemset_count': 204, 'association_rule_count': 150}`.

All prevalence denominators are distinct eligible job advertisements. Each job contributes at most once per normalized skill. Association rules are descriptive co-occurrence patterns, not causal relationships.
