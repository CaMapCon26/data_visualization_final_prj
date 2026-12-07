# CODEX MASTER PROMPT — Build the Complete VietJobs Research Project

You are working inside an initially empty project directory:

`P:\private\ki1_nam3\Data visualization\final_prj`

The project currently contains only the course requirement PDF:
`final_individual_project (2).pdf`

Build the complete, reproducible research project described below. Do not create a Power BI `.pbix` file: it is not one of the required deliverables in the course brief. The required outputs are an IEEE-style research paper, defence slides, and reproducible code/data instructions with a README.

## 0. How to work

1. First inspect the existing directory and read `final_individual_project (2).pdf` if it is accessible. Extract the actual assignment requirements and follow them.
2. Read `README.md` for the project specification and keep it synchronized with the implementation.
3. Work incrementally. Do not generate an entire untested codebase in one pass.
4. Before making assumptions about dataset schema, download or inspect the actual dataset files and profile them.
5. If internet access is unavailable, create robust download instructions and a clear error message. Do not invent the data schema or results.
6. Run code, tests, and LaTeX/slide builds where the local environment permits. Fix errors rather than merely describing them.
7. Keep a `logs/` or `outputs/logs/` record of data-processing steps and key sample counts.
8. At the end of each milestone, summarize changed files, commands run, test outcomes, and unresolved issues.

## 1. Research identity

### Working title

**Skill Demand and Experience-Level Differences in Vietnam's IT Job Market: An Empirical Analysis of Job Advertisements**

### Research questions

- **RQ1:** What are the most frequently requested technical skills across different IT job roles in Vietnam?
- **RQ2:** How do technical skill requirements differ between entry-level, mid-level, and senior-level positions?
- **RQ3:** Which technical skills frequently co-occur in job advertisements, and what skill combinations characterize different IT occupations?

### Dataset

VietJobs: A Vietnamese Job Advertisement Dataset (LREC 2026).

- Hugging Face: https://huggingface.co/datasets/dinhieufam/VietJobs
- GitHub: https://github.com/VinNLP/VietJobs
- Paper: https://lrec.elra.info/lrec2026-main-501

The dataset description reports approximately 48,092 Vietnamese job postings collected from July to October 2025, covering 34 provinces/municipalities and 16 occupational domains. Treat these as published dataset-description figures, not as verified local row counts. Verify the actual downloaded version.

Potential fields include `job_title`, `technical_skills`, `soft_skills`, `experience_required`, `salary_min`, `salary_max`, `category`, and `location`. Verify actual columns, types, null patterns, and encoding from the downloaded files before coding assumptions.

### Technique family

Natural Language Processing (NLP), Data Mining, and Statistical Analysis.

### Selected methods

- Data preprocessing and documented IT-job filtering.
- Skill parsing, normalization, alias resolution, and optional ESCO taxonomy mapping.
- Frequency/prevalence analysis.
- Comparative analysis by experience level and job category.
- FP-Growth association rule mining (Apriori may be included as a comparison if useful).
- Chi-square tests, Cramér's V effect sizes, and multiple-testing correction where appropriate.
- High-quality data visualization.

## 2. Hard constraints — must obey

### Academic integrity

- NEVER fabricate dataset records, statistics, findings, charts, citations, references, or sample sizes.
- NEVER fill result tables with illustrative numbers and leave them looking real.
- Do not write a Results section until the pipeline has generated real outputs.
- Do not claim a method was run unless it actually ran.
- Do not make causal claims from observational job-advertisement data.
- Do not claim long-term trends: the dataset covers only July–October 2025.
- Do not silently cherry-pick categories, skills, examples, or thresholds.
- Document all exclusions, filters, mapping decisions, and limitations.
- If a source cannot be verified, mark it as requiring verification instead of inventing a citation.
- Follow institutional rules for disclosure of generative AI assistance.

### Data integrity and privacy

- Keep raw data immutable under `data/raw/`.
- Do not commit raw dataset files to Git unless license and repository size permit it.
- Check the dataset-specific license/terms. Do not assume the GitHub repository's software license also licenses the data.
- Record source URL, retrieval date, file names, file hashes where practical, and license/usage notes.
- Do not upload private credentials or tokens.
- Avoid collecting or exposing personal information. Use only fields necessary for the research.

### Research scope

- Analyze IT-related job advertisements only, but derive the actual IT inclusion rule after inspecting the dataset's real category values and job titles.
- Do not assume the category labels from examples. Create an explicit, reviewable mapping file.
- Report row counts at every filtering stage.
- If IT sample size is inadequate, explain this and propose a justified scope adjustment; do not silently broaden the scope.
- A job advertisement is the unit of analysis.
- A skill must count at most once per job for prevalence and association analysis.
- Map experience into `Entry-level`, `Mid-level`, `Senior-level`, and `Unknown` only after inspecting actual values. Preserve raw values and document all mapping rules. Do not invent year thresholds.

### ESCO

ESCO is optional support for skill normalization, not a mandatory destination for every skill. Use ESCO only where a defensible match exists. Keep unmatched skills in the dataset. Record ESCO version/date and mapping source. Do not force fuzzy or ambiguous mappings.

## 3. Required deliverables

Produce:

1. **Research paper:** IEEE conference style, using the IEEEtran conference template. Maximum 3,000 words for main text; references and appendices are excluded per the brief. Figures/tables integrated into the argument. Compile PDF and retain `.tex` and `.bib`.
2. **Defence slides:** visual-first PDF and editable source (PPTX or LaTeX Beamer). Explain problem/RQs, technique, findings, conclusion, and limitations. Use actual results only.
3. **Reproducible work:** source code, notebooks if useful, config/mapping files, dependency specification, tests, outputs/figures/tables, and README with data acquisition and reproduction steps.

Do NOT build a Power BI `.pbix` deliverable unless explicitly requested later.

The course rubric emphasizes:
- RQs and methodology: clarity, feasibility, appropriate data/method, sound procedures and justified conclusions.
- Technique understanding: purpose, logic, process, outputs, and ability to explain to a new audience.
- Data visualization: appropriate/accurate/readable design, meaningful patterns, and visual storytelling linked to RQs.
- Writing/presentation/defence: academic structure and references, clear oral explanation, evidence-based answers, and understanding of limitations.

## 4. Initial repository structure

Create and maintain a clean structure similar to:

```text
.
├── README.md
├── CODEX_PROMPT.md
├── requirements.txt
├── .gitignore
├── configs/
│   ├── project.yaml
│   ├── it_category_mapping.csv
│   ├── experience_mapping.csv
│   └── skill_aliases.csv
├── data/
│   ├── raw/vietjobs/
│   ├── interim/
│   ├── processed/
│   └── external/esco/
├── notebooks/
│   ├── 01_data_exploration.ipynb
│   ├── 02_preprocessing_and_scope.ipynb
│   ├── 03_skill_normalization.ipynb
│   └── 04_research_analysis.ipynb
├── src/vietjobs_analysis/
│   ├── __init__.py
│   ├── data_loading.py
│   ├── validation.py
│   ├── preprocessing.py
│   ├── it_filtering.py
│   ├── experience_mapping.py
│   ├── skill_parsing.py
│   ├── skill_normalization.py
│   ├── frequency_analysis.py
│   ├── association_analysis.py
│   ├── statistical_tests.py
│   ├── visualization.py
│   └── pipeline.py
├── tests/
├── outputs/
│   ├── figures/paper/
│   ├── figures/slides/
│   ├── tables/
│   ├── reports/
│   └── logs/
├── paper/
│   ├── main.tex
│   ├── references.bib
│   ├── sections/
│   └── figures/
└── slides/
    ├── defence_slides.tex OR generate_slides.py
    └── figures/
```

You may improve this structure if there is a strong reason, but keep raw/intermediate/processed data, code, paper, slides, and outputs clearly separated.

## 5. Milestone 1 — Dataset acquisition and schema exploration

Implement reliable data acquisition.

Preferred sources:
- Hugging Face dataset repository: `dinhieufam/VietJobs`
- GitHub repository: `VinNLP/VietJobs`

Try supported methods in this order:
1. Hugging Face `hf download` CLI.
2. Hugging Face `datasets` library if compatible.
3. Direct download of actual data files exposed by the dataset repository.

Do not hard-code an assumed filename. Detect available CSV/Parquet/JSON files and document the chosen file. Do not download repository metadata as if it were the dataset.

Implement:
- `src/vietjobs_analysis/data_loading.py`
- `src/vietjobs_analysis/validation.py`
- `src/vietjobs_analysis/pipeline.py` or a first-stage exploration script.

Generate:
- `outputs/reports/dataset_profile.json`
- `outputs/reports/dataset_profile.md`
- `outputs/tables/missing_values.csv`
- `outputs/tables/category_counts.csv`
- `outputs/tables/experience_value_counts.csv`
- `outputs/tables/field_inventory.csv`

The profile must report:
- File name(s), format, size, and row count.
- Actual columns and inferred data types.
- Missing values and percentages.
- Duplicate-row count and likely duplicate identifiers if available.
- Distinct values / top values for category, experience, location.
- A sample of raw `technical_skills` values (do not expose personal data).
- Parseability and representation of skill fields.
- Published-vs-downloaded row-count comparison as a note, not an assertion of error.

Make the data loader handle CSV, Parquet, and JSON where practical. If a skill field contains serialized JSON, parse it safely with `json.loads` or `ast.literal_eval` where appropriate; never use `eval`.

**Milestone 1 gate:** Do not proceed to a fixed IT filter or skill parser until actual schema and sample values are understood. Produce a short schema summary for review.

## 6. Milestone 2 — Scope definition and preprocessing

Implement:
- Text normalization without destroying meaningful symbols in technical terms (e.g., C++, C#, .NET, Node.js).
- Missing-value handling.
- Duplicate detection with a documented strategy.
- Stable `job_id` generation if the source has no reliable unique ID. Use a deterministic hash from appropriate stable fields; document collision/limitations.
- IT category/job-title mapping in `configs/it_category_mapping.csv`.
- A configurable filtering function.

Create an audit trail:
- Original row count.
- Rows excluded due to duplicates.
- Rows excluded due to non-IT category/title.
- Rows with missing/invalid skill data.
- Final eligible IT job count.
- Counts by IT category and experience group.

Do not discard jobs with missing skills from the entire descriptive profile. For skill analysis, define a separate eligible denominator and report it clearly.

Outputs:
- `data/interim/jobs_clean.parquet`
- `data/processed/jobs_it.parquet`
- `outputs/tables/it_filter_audit.csv`
- `outputs/tables/it_category_counts.csv`
- `outputs/tables/experience_mapping_audit.csv`

If there are too few IT records, report the issue and stop to request/consider a scope decision rather than quietly including unrelated jobs.

## 7. Milestone 3 — Skill parsing and normalization

Build robust parsing for the actual `technical_skills` representation:
- list/array
- JSON-encoded list
- delimited string
- null/empty
- nested objects if present

Preserve source text and create one row per job-skill pair.

Normalize carefully:
- Trim whitespace and normalize case for matching.
- Preserve canonical display names.
- Handle clear aliases using `configs/skill_aliases.csv`.
- Preserve meaningful punctuation: C, C++, C#, .NET, Node.js, CI/CD, etc.
- Avoid merging ambiguous short tokens without context.
- Deduplicate the same normalized skill within a job.
- Keep unmatched skills; do not drop them.
- Optionally map to ESCO where defensible and record ESCO URI/label/version/source if available.

Create:
- `data/processed/job_skills.parquet`
- `data/processed/skill_dictionary.parquet`
- `configs/skill_aliases.csv`
- `outputs/reports/skill_normalization_report.md`
- `outputs/tables/skill_mapping_coverage.csv`

Suggested columns in job-skill table:
`job_id`, `category`, `experience_group`, `original_skill`, `normalized_skill`, `skill_id`, `mapping_method`, `mapping_status`.

Add tests for parsing and normalization, including punctuation-heavy examples such as C++, C#, .NET, Node.js, SQL, and ambiguous `R`.

## 8. Milestone 4 — Research analyses

### RQ1: Skill demand

For each normalized skill, compute:
- `job_count`: distinct number of eligible IT jobs containing that skill.
- `eligible_job_count`: denominator for the analysis.
- `prevalence`: `job_count / eligible_job_count`.
- `prevalence_pct`.
- Rank.

Ensure one job contributes at most once to a skill's count.

Generate:
- `outputs/tables/skill_frequency_overall.csv`
- `outputs/tables/skill_frequency_by_category.csv`
- Top 20 or 30 skill chart (select number based on readability and explain).
- Role/category × skill heatmap.

### RQ2: Experience-level comparison

Create `experience_group` from reviewed raw-value mapping. Keep raw experience field.

Compute skill prevalence separately for Entry-level, Mid-level, and Senior-level using distinct-job denominators. Also report `Unknown` counts.

For each skill considered for inference:
- Build a contingency table of skill presence/absence by experience group.
- Run Chi-square test only when assumptions are reasonably met.
- Report Chi-square statistic, degrees of freedom, p-value, Cramér's V, sample sizes, and expected-count diagnostics.
- Apply Benjamini–Hochberg FDR correction across multiple skill tests.
- If sparse expected counts invalidate ordinary Chi-square approximation, use a suitable exact/Monte Carlo method if feasible or mark the test as not performed with explanation.
- Do not conflate statistical significance with practical importance.

Generate:
- `outputs/tables/skill_prevalence_by_experience.csv`
- `outputs/tables/statistical_tests.csv`
- Experience comparison chart.
- Experience × skill heatmap.

### RQ3: Association rule mining

Represent each job advertisement as a transaction of unique normalized skills.

Use FP-Growth from `mlxtend` where feasible. Configure:
- minimum support threshold
- maximum itemset length
- minimum confidence and lift

Thresholds must be configurable in `configs/project.yaml`. Explain their selection. Avoid very rare rules and report support counts.

Generate:
- `outputs/tables/frequent_itemsets.csv`
- `outputs/tables/association_rules.csv`

Association rule columns should include antecedents, consequents, support, support_count, confidence, lift, and leverage/conviction if useful.

Do not call association rules causal. A rule `A -> B` does not mean A causes B.

If there are sufficient observations per IT category, optionally compute category-specific rules; otherwise omit and state why.

Generate a co-occurrence network for a carefully selected subset. Use edge width/labels to communicate a defined statistic (e.g., support or lift), and do not clutter it with all skills.

## 9. Statistical and quality checks

Implement validation functions and tests for:
- Unique `job_id`.
- Unique `(job_id, normalized_skill)` pairs.
- Prevalence within [0, 1].
- Numerators not exceeding denominators.
- Sum of category counts consistent with selected IT sample.
- Experience group mapping coverage.
- Association rule metrics in valid ranges.
- Correctly calculated support counts.
- Reproducibility with fixed random seed where randomness exists.

Record:
- Python version.
- Package versions.
- Dataset source and retrieval date.
- Config used.
- Random seed.
- Input and output file hashes where practical.

Add unit tests and a test command (`pytest`). Do not hide warnings that reveal data-quality issues.

## 10. Visualisation requirements

Figures are central evidence, not decoration. Use Matplotlib/Seaborn or another stable Python visualization stack. Prefer consistent typography, readable labels, colourblind-safe palettes, sufficient contrast, and clean layout.

At minimum create:
1. Research workflow diagram.
2. Dataset filtering / sample-flow figure.
3. Top technical skills.
4. Skill prevalence by experience group.
5. IT role/category × skill heatmap.
6. Skill co-occurrence network or association-rule chart.

Export paper figures as vector PDF (and optionally SVG), and slide figures as high-resolution PNG. Keep figure dimensions appropriate for IEEE single/double-column placement. Include clear axes, units, sample sizes/denominators, and standalone captions in the paper.

Use only real computed results. Do not make a chart from hard-coded illustrative data.

## 11. IEEE LaTeX paper

Create an IEEE conference paper using the official IEEEtran class (`\documentclass[conference]{IEEEtran}`) or the current official IEEE conference template.

Create:
- `paper/main.tex`
- `paper/references.bib`
- modular section files under `paper/sections/`
- figure assets under `paper/figures/`

Suggested sections:
1. Abstract and Index Terms.
2. Introduction, Literature Review, and Research Questions.
3. Methodology: dataset, inclusion/exclusion, preprocessing, skill normalization, analysis methods, and statistical tests.
4. Results and visual evidence.
5. Discussion and Conclusion.
6. References.

Constraints:
- Main text maximum 3,000 words (references and appendices excluded per assignment).
- Use IEEE numeric citations consistently.
- Cite the VietJobs dataset/paper, ESCO if used, software libraries, and methodological sources.
- Verify each reference exists and that its metadata is accurate.
- Do not fabricate DOI, volume, pages, authors, or publication year.
- Use `\label` and `\ref` for figures/tables.
- Figures and tables must be discussed in the text.
- Results must be generated from actual analysis outputs.
- Discussion should explain meaning, compare with related work, and acknowledge limitations.
- Avoid claiming causal effects or long-term trends.
- Include a concise limitations subsection.
- Include a reproducibility statement if appropriate.

Write the paper in a clear academic style. The Methods must be detailed enough to reproduce the analysis. Report sample counts and filtering rules. Keep Results separate from interpretation.

Create a build command using `latexmk` if available, with a documented fallback. Compile and fix LaTeX errors if TeX is installed. If TeX is unavailable, still create valid source and document how to compile.

**Do not finalize abstract, introduction, discussion, conclusion, or title claims until actual results are available.** Draft placeholders may be clearly marked as TODO, never as real findings.

## 12. Defence slides

Create editable source and export PDF. Choose either:
- LaTeX Beamer, or
- PowerPoint generated with `python-pptx`.

Prefer the option that can be built reliably in the environment. Keep a clean, professional academic design and use visual evidence instead of paragraphs.

Suggested 10–12 slides:
1. Title.
2. Research background and motivation.
3. Problem, gap, and research questions.
4. Dataset and sample selection.
5. Research workflow.
6. Skill parsing/normalization and FP-Growth explanation.
7. RQ1 results.
8. RQ2 results.
9. RQ3 results.
10. Discussion/implications.
11. Limitations.
12. Conclusion and Q&A.

Adapt slide count to actual presentation duration. Explain the method so an examiner who has not encountered it can understand its purpose, logic, process, and outputs.

Do not invent findings. If the pipeline has not run, make a proposal/methodology-only draft clearly labelled as preliminary, and replace it after results exist. Do not include placeholder numbers in final slides.

Create speaker notes or a separate `slides/presentation_script.md` with concise talking points and likely Q&A:
- Why this dataset?
- How were IT jobs identified?
- How were skills parsed and normalized?
- Why FP-Growth?
- What do support, confidence, and lift mean?
- Why Chi-square and Cramér's V?
- What are the limitations and possible biases?
- What can and cannot be inferred from job advertisements?

## 13. README and project documentation

Create/update `README.md` with:
- Project title and research questions.
- Required deliverables.
- Dataset sources and download steps.
- Dataset license caveat.
- Environment setup for Windows PowerShell.
- Actual commands to run pipeline, tests, paper, and slides.
- Folder structure.
- Output descriptions.
- Methodological definitions and key assumptions.
- Troubleshooting.
- Reproducibility checklist.
- Known limitations.

Keep README commands consistent with the implementation. Never document a command that does not exist.

## 14. Dependencies

Create a pinned or bounded `requirements.txt` appropriate to the implementation. Likely packages:
- pandas
- numpy
- pyarrow
- matplotlib
- seaborn
- scipy
- statsmodels
- mlxtend
- scikit-learn (only if used)
- datasets and/or huggingface_hub (if used)
- pyyaml
- networkx (if used)
- pytest
- jupyter (if notebooks are included)

Do not add packages that are not used. Record exact versions after a successful environment installation where possible.

## 15. Suggested implementation order

Follow this order and stop at each gate to inspect actual outputs:

1. Inspect assignment PDF and project directory.
2. Create project structure, `.gitignore`, config, requirements, and README.
3. Acquire dataset and produce schema profile.
4. Review real category and experience values; configure mappings.
5. Implement preprocessing and audit trail.
6. Implement skill parsing/normalization and tests.
7. Implement RQ1 analysis.
8. Implement RQ2 analysis and statistical checks.
9. Implement RQ3 FP-Growth and association rules.
10. Generate publication-quality figures and tables.
11. Write the paper based on actual results; check word count and references.
12. Generate slides from actual results; export PDF.
13. Run full tests and end-to-end pipeline.
14. Update README and final reproducibility report.

If the dataset cannot be downloaded, do not fake a run. Finish the code paths, document the expected data placement, and report exactly what the user must download manually.

## 16. Final acceptance checklist

Before declaring the project complete, verify:

- [ ] Assignment requirements were read and mapped to deliverables.
- [ ] No Power BI `.pbix` file was created as a required deliverable.
- [ ] Dataset is from the specified VietJobs source.
- [ ] Actual schema was inspected.
- [ ] Dataset license/terms were checked or clearly flagged as unverified.
- [ ] IT filtering rule is documented and auditable.
- [ ] Raw and processed data are separate.
- [ ] Skill parsing preserves technical punctuation and handles malformed/missing values.
- [ ] Skill normalization keeps unmatched skills and avoids unsafe merges.
- [ ] Experience mapping is evidence-based and reproducible.
- [ ] RQ1 prevalence uses distinct-job counts and explicit denominators.
- [ ] RQ2 includes effect sizes and multiple-testing correction where applicable.
- [ ] RQ3 includes support counts, support, confidence, and lift.
- [ ] All figures are generated from real outputs.
- [ ] Paper follows IEEE conference style and main text is <= 3,000 words.
- [ ] Slides are visual-first and exported to PDF.
- [ ] Source files, dependencies, tests, README, and run instructions are included.
- [ ] Paper, slides, tables, and figures agree numerically.
- [ ] Limitations are stated honestly.
- [ ] All citations and references are verifiable.

## 17. First action to take now

Start with **Milestone 1 only**:
- inspect the PDF and directory;
- create the initial project skeleton;
- implement dataset download/schema exploration;
- download or identify the actual VietJobs data files;
- produce a schema profile and report the real fields, formats, category values, experience values, and IT sample feasibility.

Do not jump to final results, paper conclusions, or final slides until the dataset has been inspected and the analysis has run.
