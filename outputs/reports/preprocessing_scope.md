# Milestone 2 scope and preprocessing

Primary candidate category: `công_nghệ_thông_tin_kỹ_thuật_số`. The neighboring `kỹ_thuật_điện_điện_tử_viễn_thông` category is a holdout and is not included in the primary sample.

Exact full-row duplicates are removed globally, keeping the first source occurrence. Because the source has no stable job ID, `job_id` is SHA-256 over the ordered values of every original field. It is reproducible for unchanged source rows but does not link edited/reposted advertisements across versions.

Title rules are high precision: explicit technical job titles are provisionally included, clearly non-IT functions are excluded, and every other title is kept in a review queue rather than silently included. See `configs/it_title_mapping.csv` for each observed title, frequency, rule, and decision. Rule matches have not been manually adjudicated; the completed inferential analysis is conditional on this conservative title-screened sample. Ambiguous review rows remain excluded from the main sample. Exact-title manual overrides use `manual_override` and `manual_role_family`; override values are preserved between runs.

Observed after exact deduplication: 1,903 rows in the IT category; 716 provisionally included by title rules, 610 clearly excluded, and 577 held for manual review. These counts define the screening scope and do not imply manually verified IT occupations.

Jobs with missing `technical_skills` remain in the provisional IT job file. The populated raw-skill-field count is reported separately; parsing and empty-list validity are audited in Milestone 3 outputs. Experience uses an explicit operational grouping from `configs/project.yaml`: no experience required and <=1 year(s) is Entry-level; >1 to 3 years is Mid-level; >3 years is Senior-level; missing/unrecognized values are Unknown. The raw `experience_required` value is preserved alongside `experience_group`; mapping and counts are in `configs/experience_mapping.csv`.
