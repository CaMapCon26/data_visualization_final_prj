# Skill Demand and Experience-Level Differences in Vietnam's IT Job Market

**Completed reproducible research project — Data Visualization / Individual Research Project**

## Current implementation status

Milestones 1–5 are implemented: acquisition and profile, cleaning and IT-scope audit, skill parsing/normalization, RQ1–RQ3 analyses, figures, IEEE-style paper, and defence slides. The Hugging Face CLI downloaded `VietJobs.csv` to `data/raw/vietjobs/`. The raw file is intentionally excluded from Git; use the commands below to reproduce it. The generated profile and quality tables are under `outputs/reports/` and `outputs/tables/`.

The analysis uses exact duplicate removal, deterministic row hashes, a conservative title-based IT screen, a manual title-review queue, and separate counts for jobs with usable skill lists. Experience mapping uses the observed source values and the configured cutoffs: no requirement or ≤1 year is Entry-level, >1–3 years Mid-level, and >3 years Senior-level. Raw values remain in the processed data.

The latest full run retained 47,707 unique rows, held out the 1,236-row engineering/telecommunications category, and screened 1,903 deduplicated IT-category rows into 716 provisional inclusions, 610 clear exclusions, and 577 title-review rows. Eight of the included jobs have a missing skill field; 708 jobs have at least one parsed skill and form the main skill-analysis denominator. These yielded 5,269 job–skill pairs and 1,919 normalized skill labels.

The downloaded file contains 48,092 rows and 18 fields, with 385 exact duplicate rows and 50,274 missing cells overall. Python (123/708; 17.37%), Java (118/708; 16.67%), and JavaScript (106/708; 14.97%) are the most frequent skills. Of 1,919 experience-group skill tests, 46 passed expected-count criteria; 1,873 were left untested as sparse. Docker, AWS, and Kubernetes had BH-adjusted p-values below 0.05, with modest Cramér’s V (0.134–0.145). These results describe advertisements in this release and do not establish causal effects or represent the entire labor market.

The project repository states an MIT license for its code, while a separate data-specific license/usage grant has not been verified. Do not infer that the data are MIT-licensed; the redistribution decision remains open until the provider's terms are confirmed.

The course assignment PDF has been inspected. It requires an IEEE conference paper with at most 3,000 main-text words, visual-first defence slides, and reproducible work. Its assessment rubric weights research/methodology (25%), technique understanding (25%), data visualization (30%), and academic writing/presentation/defence (20%).

### Reproduce the full project

Python 3.10 or newer is required. From PowerShell at the project root:

```powershell
python -m pip install -r requirements.txt
$env:PYTHONPATH = "src"
python -m vietjobs_analysis.pipeline --root . --download
python -m pytest -q
python paper/check_word_count.py
python paper/build_paper.py
python slides/generate_slides.py
python slides/export_pdf.py
```

Omit `--download` when the original file is already under `data/raw/vietjobs/`. The loader detects CSV, Parquet, JSON, and JSONL files and excludes hidden Hugging Face cache/metadata files. `--milestone 1` through `5` run individual stages; `all` runs the pipeline end to end. `paper/manuscript.md` is the single manuscript source. `paper/build_paper.py` creates modular IEEEtran LaTeX (`paper/main.tex`, `paper/sections/`, `paper/tables/`, and `paper/references.bib`) from the live analysis tables. The builder first tries `latexmk`, then compiles directly with XeLaTeX and BibTeX if `latexmk` is unavailable (for example, when Perl is missing). It creates the two-column ReportLab companion only when no working TeX compiler is available. XeLaTeX supports the Vietnamese author and dataset text. From the project root, run `python paper/build_paper.py`; the final report is `paper/ieee_paper.pdf`. For manual compilation from `paper/`, run `xelatex main.tex`, `bibtex main`, then `xelatex main.tex` twice. Outputs include source profiles, scope and normalization audits, skill tables, statistical tests, frequent itemsets/rules, and vector/PDF plus PNG figures. The word-count script documents its counting scope in `paper/word_count.txt`.

For title adjudication, review `configs/it_title_mapping.csv`. Edit `manual_override` to `include`, `exclude`, or `review`; if you include a title manually, also set `manual_role_family` (for example `software_development`, `it_operations`, `data_ai`, or `qa_testing`). Rerun the pipeline; overrides are matched by exact title and preserved. The main analysis currently excludes 577 ambiguous rows pending this review. `configs/experience_mapping.csv` records the observed raw values and resulting groups.

## 1. Project overview

This project studies the technical skills requested in Vietnamese IT job advertisements and examines how skill requirements differ across experience levels. It also investigates which technical skills tend to appear together in the same job advertisement.

The project is designed as an empirical data-analysis study. It does **not** aim to build a predictive hiring system or claim causal relationships. Its contribution should be a transparent, reproducible analysis of skill demand in the available dataset.

### Research title

**Skill Demand and Experience-Level Differences in Vietnam's IT Job Market: An Empirical Analysis of Job Advertisements**

### Research questions

- **RQ1.** What are the most frequently requested technical skills across different IT job roles in Vietnam?
- **RQ2.** How do technical skill requirements differ between entry-level, mid-level, and senior-level positions?
- **RQ3.** Which technical skills frequently co-occur in job advertisements, and what skill combinations characterize different IT occupations?

### Research technique family

Natural Language Processing (NLP), Data Mining, and Statistical Analysis.

### Planned methods

1. Data inspection, cleaning, filtering, missing-value analysis, and duplicate handling.
2. Skill parsing, normalization, alias resolution, and optional mapping to the ESCO taxonomy where a defensible match exists.
3. Skill frequency and prevalence analysis.
4. Comparison of skill prevalence across experience levels and IT job categories.
5. Association rule mining using FP-Growth (Apriori may be used as a baseline or alternative).
6. Statistical testing using Chi-square tests, effect sizes such as Cramér's V, and multiple-testing correction where appropriate.
7. Research-quality visualizations, tables, and a concise IEEE-style paper.

> **Important:** The dataset schema, actual number of records, category labels, experience values, and skill-field format must be inspected from the downloaded files. Do not assume that every advertised field is present or encoded in a particular format.

---

## 2. Required deliverables

The course project specification identifies three required deliverables:

1. **Research paper:** IEEE conference-style format, maximum 3,000 words for the main text. References and appendices are excluded from the stated word limit. Figures and tables should be integrated into the argument, and sources must be cited consistently.
2. **Defence slides:** PDF, LaTeX Beamer, or PPTX. The presentation should be visual-first and explain the problem, research questions, technique, key findings, conclusion, and limitations.
3. **Reproducible work:** Data files or accessible data-source links, code/notebooks and analysis files, dependencies, key references, and a README with instructions that allow another person to inspect and reproduce the analysis.

**A Power BI `.pbix` file is not part of the required deliverables described above.** This project therefore prioritizes Python analysis, IEEE LaTeX paper, defence slides, and reproducibility materials. A dashboard may be added only if the student later decides it is useful; it is not a core requirement.

### Assessment implications

The project should demonstrate:

- Clear, meaningful, feasible research questions.
- Appropriate data and methods, with sound procedures and checks.
- Correct understanding and explanation of the selected techniques.
- Accurate, readable visualizations that reveal patterns, comparisons, and relationships.
- Visual storytelling that connects evidence to the research questions.
- Academic writing, presentation quality, and the ability to defend limitations.

---

## 3. Dataset

### Primary dataset

**VietJobs: A Vietnamese Job Advertisement Dataset (LREC 2026)**

- Hugging Face: <https://huggingface.co/datasets/dinhieufam/VietJobs>
- GitHub repository: <https://github.com/VinNLP/VietJobs>
- Research paper: <https://lrec.elra.info/lrec2026-main-501>

The published description reports approximately 48,092 Vietnamese job postings collected from July to October 2025, covering 34 provinces/municipalities and 16 occupational domains. These are dataset-level published figures; the actual downloaded version must be checked and reported.

Potentially relevant fields include:

- `job_title`
- `technical_skills`
- `soft_skills`
- `experience_required`
- `salary_min`
- `salary_max`
- `category`
- `location`

The exact field names and data types must be confirmed after download.

### Download options

#### Option A — Hugging Face CLI

Install or update the Hugging Face client:

```bash
python -m pip install -U huggingface_hub
```

Download the dataset repository:

```bash
hf download dinhieufam/VietJobs --repo-type dataset --local-dir data/raw/vietjobs
```

If the `hf` command is unavailable, try:

```bash
huggingface-cli download dinhieufam/VietJobs --repo-type dataset --local-dir data/raw/vietjobs
```

The command may download multiple files. Inspect the downloaded directory and identify the actual data files (CSV, Parquet, JSON, or other supported formats).

#### Option B — Hugging Face website

1. Open <https://huggingface.co/datasets/dinhieufam/VietJobs>.
2. Open the dataset's **Files and versions** tab.
3. Identify the data file(s) and download them.
4. Put the downloaded files under `data/raw/vietjobs/`.
5. Keep the original filenames and do not edit raw files.

#### Option C — Python `datasets` library

The Codex implementation may test the dataset loading interface:

```python
from datasets import load_dataset

dataset = load_dataset("dinhieufam/VietJobs")
print(dataset)
```

This is an alternative, not a guaranteed interface. If it fails because of repository format, configuration, or version changes, use the files exposed by the Hugging Face repository and document the successful method.

### Dataset and license caution

The GitHub repository's software license must not automatically be assumed to cover the dataset itself. Check the Hugging Face dataset card, repository files, and any data-specific terms. Record the license/usage status in the paper and README. Do not redistribute the raw dataset unless its terms permit it. The repository URL and download instructions can be shared even when raw data redistribution is not appropriate.

---

## 4. Research scope and operational definitions

### 4.1 Target population

The target subset is IT-related job advertisements in VietJobs. The project must define the IT inclusion rule after inspecting the actual category values and job titles.

Do not simply filter rows containing the substring `IT`. Build a documented inclusion/exclusion rule using the dataset's occupational categories and, if necessary, a reviewed list of relevant job-title terms.

Potential IT role families to investigate (only include those supported by the data):

- Software development / engineering
- Data science / analytics / data engineering
- IT support / systems / networking
- Cybersecurity
- Quality assurance / software testing
- Other clearly IT-related roles

Report the number of records at every filtering stage. If the IT subset is too small or unbalanced, revise the scope transparently rather than silently broadening it.

### 4.2 Unit of analysis

The primary unit is one job advertisement (`job_id`). A skill should count at most once per job advertisement for prevalence calculations, even if it is repeated in the source text or list.

### 4.3 Experience groups

Map the raw `experience_required` values into:

- `Entry-level`
- `Mid-level`
- `Senior-level`
- `Unknown`

Create and document a mapping table based on the actual values. Do not invent year thresholds or infer seniority from job title unless a clear, pre-specified rule is documented. Preserve the original value alongside the mapped group. Report how many records remain `Unknown`.

If the raw data does not support reliable three-level grouping, report that limitation and use a defensible alternative grouping.

### 4.4 Skill normalization

Retain at least:

- Original skill string / original skill label
- Parsed skill label
- Normalized skill label
- Mapping source or rule
- Mapping confidence/status where applicable

Use deterministic alias rules for clear variants (e.g., `js` → `JavaScript` only when context makes the meaning unambiguous). Avoid aggressive fuzzy matching that merges unrelated concepts.

ESCO may be used as a reference taxonomy, but do not force every technical skill into ESCO. Preserve unmatched skills and report mapping coverage. Record the ESCO version/date and source if ESCO is used.

---

## 5. Analysis plan

### RQ1 — Most frequently requested skills

Calculate for each normalized skill:

- Number of distinct job advertisements containing the skill.
- Prevalence: percentage of eligible IT job advertisements containing the skill.
- Rank overall and, where sample size permits, by IT job category.

\[
\text{Skill prevalence} =
\frac{\text{Distinct IT jobs containing the skill}}
{\text{Eligible IT jobs}} \times 100
\]

Recommended outputs:

- Overall top-skill horizontal bar chart.
- Top skills by IT role/category.
- A table with counts, denominators, and prevalence percentages.

### RQ2 — Differences by experience level

Compare skill prevalence across Entry-level, Mid-level, and Senior-level groups.

Recommended outputs:

- Top skills per experience group.
- A role/experience-by-skill heatmap.
- A comparison table containing group denominators and prevalence.
- Chi-square test of independence for suitable skill-by-experience contingency tables.
- Cramér's V as an effect-size measure.
- Multiple-testing correction (e.g., Benjamini–Hochberg false discovery rate) when testing many skills.

Check assumptions. If expected cell counts are too small, combine categories only when substantively justified or use an appropriate exact/alternative test. Do not report p-values without sample sizes and effect sizes.

### RQ3 — Co-occurring skills

Treat each job advertisement as a transaction containing a set of unique normalized skills. Use FP-Growth to identify frequent itemsets and generate association rules.

Report:

- Support
- Confidence
- Lift
- Minimum thresholds and why they were selected
- Number of jobs supporting each rule

Do not interpret association rules as causal relationships. Consider analysing rules overall and within sufficiently large IT role groups. Avoid overinterpreting rules based on very few records.

Recommended outputs:

- Top frequent skill pairs/itemsets.
- Association-rule table sorted by a transparent criterion.
- Skill co-occurrence network for a carefully selected subset of high-support/high-lift relationships.

### Statistical and methodological safeguards

- Define the eligible-job denominator for every prevalence result.
- Deduplicate skills within each job.
- Handle missing skill lists explicitly.
- Keep `Unknown` experience records visible in descriptive statistics, but do not include them in a three-group comparison unless the analysis explicitly models them.
- Report the number of observations used by every test.
- Report effect sizes, not only statistical significance.
- Apply multiple-testing correction when testing many skills.
- Avoid causal language: job advertisements describe employer requests, not necessarily actual employee capabilities or hiring outcomes.
- Avoid long-term trend claims because the dataset covers only July–October 2025.
- Discuss geographic, occupational, platform, language, and collection-period biases.

---

## 6. Suggested project structure

The implementation may refine this structure, but it should keep raw data separate from processed data and generated outputs.

```text
vietjobs-skill-analysis/
│
├── README.md
├── CODEX_PROMPT.md
├── requirements.txt
├── pyproject.toml                 # optional
├── .gitignore
│
├── data/
│   ├── raw/
│   │   └── vietjobs/              # downloaded source files; do not edit
│   ├── interim/
│   ├── processed/
│   └── external/
│       └── esco/                  # optional, if ESCO is used
│
├── configs/
│   ├── project.yaml
│   ├── it_category_mapping.csv
│   ├── experience_mapping.csv
│   └── skill_aliases.csv
│
├── notebooks/
│   ├── 01_data_exploration.ipynb
│   ├── 02_preprocessing_and_scope.ipynb
│   ├── 03_skill_normalization.ipynb
│   └── 04_research_analysis.ipynb
│
├── src/
│   └── vietjobs_analysis/
│       ├── __init__.py
│       ├── data_loading.py
│       ├── validation.py
│       ├── preprocessing.py
│       ├── it_filtering.py
│       ├── experience_mapping.py
│       ├── skill_parsing.py
│       ├── skill_normalization.py
│       ├── frequency_analysis.py
│       ├── association_analysis.py
│       ├── statistical_tests.py
│       ├── visualization.py
│       └── pipeline.py
│
├── tests/
│   ├── test_data_loading.py
│   ├── test_skill_parsing.py
│   ├── test_normalization.py
│   └── test_metrics.py
│
├── outputs/
│   ├── figures/
│   │   ├── paper/
│   │   └── slides/
│   ├── tables/
│   ├── reports/
│   └── logs/
│
├── paper/
│   ├── main.tex
│   ├── references.bib
│   ├── sections/
│   └── figures/                   # generated/copy of paper figures
│
└── slides/
    ├── defence_slides.tex         # or a PPTX-generation script
    └── figures/
```

Do not commit large raw data files, credentials, virtual environments, cache folders, or generated temporary files to Git. Include the dataset download instructions and data citation instead.

---

## 7. Environment setup

Recommended: Python 3.11 or 3.12, with a virtual environment.

### Windows PowerShell

```powershell
cd "P:\private\ki1_nam3\Data visualization\final_prj"

py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
pip install -r requirements.txt
```

If Python 3.12 is unavailable, use an installed supported Python version and record it in the reproducibility report.

### Run the project

The exact commands should be updated by the implementation. The intended interface is:

```powershell
python -m vietjobs_analysis.pipeline --config configs/project.yaml
```

or, if the project uses scripts:

```powershell
python src/run_pipeline.py --config configs/project.yaml
```

The README must document the actual working command after implementation. It should also explain how to run tests and compile the paper/slides.

---

## 8. Expected output files

At minimum, generate the following from the real dataset:

### Processed data

- `jobs_clean.parquet` or CSV
- `jobs_it.parquet` or CSV
- `job_skills.parquet` or CSV (one row per job-skill pair)
- `skill_dictionary.csv`
- `experience_mapping.csv`
- `it_filter_audit.csv`

### Tables

- `dataset_profile.csv`
- `skill_frequency_overall.csv`
- `skill_frequency_by_category.csv`
- `skill_prevalence_by_experience.csv`
- `association_rules.csv`
- `statistical_tests.csv`

### Figures

- Research workflow diagram.
- Dataset filtering / sample-flow diagram.
- Top technical skills.
- Skill prevalence by experience level.
- IT category × skill heatmap.
- Skill co-occurrence network or association-rule visualization.

Every figure should have readable labels, units/denominators where relevant, a clear caption, and an export suitable for both the IEEE paper (PDF/SVG) and slides (PNG). Use real computed data only.

---

## 9. IEEE paper requirements

Use the official IEEE conference LaTeX template or the `IEEEtran` conference class. Do not approximate IEEE formatting manually.

Suggested paper structure:

1. Abstract and Index Terms.
2. Introduction, literature review, and research questions.
3. Methodology: dataset, filtering, preprocessing, skill normalization, analysis methods, and statistical tests.
4. Results and visual evidence.
5. Discussion and conclusion.
6. References.

The project brief specifies a maximum of **3,000 words for the main text**; references and appendices are excluded. Confirm the exact word-count convention with the instructor if uncertain.

Writing principles:

- Present claims with evidence: claim → figure/table → interpretation.
- Cite the dataset, prior research, taxonomy, and software/tools where appropriate.
- Clearly separate Results (what was found) from Discussion (what the findings mean).
- State data source, license status, inclusion/exclusion rules, sample counts, transformations, thresholds, software versions, and random seeds where relevant.
- Do not fabricate results, citations, sample counts, or references.
- Do not claim novelty beyond what the literature review and actual analysis support.
- State limitations and avoid causal claims.

---

## 10. Defence slide requirements

Prepare a concise, visual-first presentation. A suggested 10–12 slide structure:

1. Title and research overview.
2. Background and motivation.
3. Research problem, gap, and research questions.
4. Dataset and sample selection.
5. Research workflow / methodology.
6. Skill extraction and normalization.
7. RQ1 results: most requested skills.
8. RQ2 results: experience-level comparison.
9. RQ3 results: skill co-occurrence.
10. Discussion and practical implications.
11. Limitations.
12. Conclusion and Q&A.

Adapt the number of slides to the actual presentation time and instructor's directions. Explain the selected technique visually so an examiner unfamiliar with it can understand its purpose, logic, process, and outputs. Use actual result figures; do not put placeholder or invented numbers in the final deck.

---

## 11. Reproducibility checklist

Before submission, verify:

- [ ] A new user can create the environment using the README.
- [ ] Dataset source and download method are stated.
- [ ] Dataset license/terms have been checked and recorded.
- [ ] Raw data are not silently modified.
- [ ] Filtering rules and record counts are saved.
- [ ] Skill parsing and normalization rules are documented.
- [ ] Each job-skill pair is unique for prevalence and transaction analysis.
- [ ] Experience-level mapping is documented.
- [ ] Statistical tests report sample sizes, effect sizes, and adjusted p-values where appropriate.
- [ ] Figures and tables are generated by code from the processed data.
- [ ] Paper and slides use the same final results.
- [ ] The paper meets the 3,000-word main-text limit.
- [ ] All citations and references are verifiable.
- [ ] Limitations and data biases are discussed.
- [ ] No fabricated or manually invented research results are present.

## 12. Research integrity and AI-use disclosure

Generative AI may assist with coding, debugging, language editing, and slide drafting, but the student remains responsible for every method, result, citation, and claim. Follow the course/institution policy for disclosing AI assistance. Never fabricate data, alter results to obtain significance, cherry-pick examples, or cite sources that have not been checked.

## 13. Key references and resources

- VietJobs dataset: <https://huggingface.co/datasets/dinhieufam/VietJobs>
- VietJobs repository: <https://github.com/VinNLP/VietJobs>
- VietJobs paper: <https://lrec.elra.info/lrec2026-main-501>
- ESCO classification and downloads: <https://esco.ec.europa.eu/en/use-esco>
- ESCO API: <https://esco.ec.europa.eu/en/use-esco/use-esco-services-api>
- IEEE Author Center: <https://journals.ieeeauthorcenter.ieee.org/>
- IEEEtran LaTeX class: <https://ctan.org/pkg/ieeetran>
- Hugging Face Datasets documentation: <https://huggingface.co/docs/datasets>

---

## 14. Project status

This repository starts as an empty project. All data counts, findings, tables, and figures must be produced by running the analysis on the downloaded dataset. The first implementation milestone is dataset acquisition and schema exploration; do not write the final Results section or final result slides before that milestone is complete.
