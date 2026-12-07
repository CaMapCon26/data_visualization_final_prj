# Abstract

Online vacancy text offers a record of skills employers choose to state, while remaining an imperfect proxy for work actually performed. This study uses VietJobs to describe technical-skill demand in Vietnamese IT job advertisements, compare skill prevalence across required-experience groups, and identify skills requested together. The downloaded CSV contains 48,092 advertisements and 18 fields. After exact-row deduplication and conservative title screening, 716 advertisements form a provisional IT sample; 708 with at least one parsed technical skill enter skill analyses. The workflow combines exploratory data analysis, deterministic list parsing and normalization, distinct-ad prevalence, expected-count-screened Pearson chi-square tests with Cramer's V and Benjamini-Hochberg adjustment, and FP-Growth association mining. Python (123/708; 17.37%), Java (118/708; 16.67%), and JavaScript (106/708; 14.97%) lead overall. Docker, AWS, and Kubernetes retain adjusted p-values below .05 among only 46 admissible tests, with modest effect sizes. Mining finds 150 rules at a 15-ad support floor. Results describe this release and provisional scope, not the whole national labour market or hiring outcomes.

## Index Terms

Job advertisements, technical skills, Vietnam, labour-market analytics, FP-Growth, statistical analysis.

# I. Introduction

Recruitment advertisements record requirements employers choose to state. They support comparisons of skills and roles, but do not prove that a skill is used by every employee, that a vacancy was filled, or that a requirement caused an outcome. Prior vacancy research documents skill variation across firms and labour markets @@deming@@. Ads describe stated demand when source and coverage are explicit.

This study uses VietJobs, a published corpus of 48,092 advertisements collected on TopCV during July--October 2025 and described as covering 34 provinces and municipalities @@vietjobs@@ @@vietjobsgithub@@. The research problem is narrower than labour-market measurement: an explicit technical-skills field is available, but the IT category contains titles that are not clearly IT occupations. A reproducible screen is needed. Experience is also text and requires a declared mapping rather than an assumed standardized seniority label.

The study documents the data-to-evidence path and asks: **RQ1**, which technical skills are most frequently requested across selected IT roles? **RQ2**, how does prevalence vary across entry-, mid-, and senior-level advertisements? **RQ3**, which skills co-occur within an advertisement? One deduplicated ad is the unit; each normalized skill counts once per ad. The methods are prevalence analysis, assumption-screened categorical tests, and association mining, not prediction.

Experience comparisons distinguish skills common across postings from those concentrated in ads with higher stated thresholds. They may inform curriculum review, but do not trace worker progression. Role profiles and co-occurrence add context to overall rankings.

The contribution is an auditable snapshot with explicit scope rules, denominators, and diagnostics. It describes this release, not all Vietnamese vacancies, hires, or trends; count agreement does not establish completeness.

# II. Related Work

Job-ad research spans employer-level comparisons and automated skill identification. Deming and Kahn categorized phrases in professional vacancies and showed that stated skills vary across firms and markets @@deming@@. Their U.S. professional postings and employer/outcome measures differ from the Vietnamese, skill-list-based descriptive design here.

Khaouja, Kassou, and Ghogho reviewed 108 studies, grouping approaches by skill bases, extraction methods, granularity, and application @@survey@@. Results depend on whether skills are extracted from free text, a lexicon, or supplied annotations. VietJobs already provides `technical_skills` as serialized lists. This project parses those labels and uses explicit aliases; it neither extracts implicit skills from descriptions nor benchmarks an NLP recognizer.

Liu et al. used 65 million UK postings to build skill co-occurrence networks; their data-driven clusters did not necessarily match expert taxonomies @@cooccurrence@@. This motivates examining job-level bundles separately from marginal frequency. The current study uses thresholded frequent itemsets, not their network-community or temporal methods, and its smaller sample cannot support comparable scale claims.

The VietJobs paper introduces the corpus and evaluates category classification and salary estimation @@vietjobs@@. This study instead examines structured skills and experience in a provisional IT subset. It claims no novelty for the data or algorithms; its contribution is the auditable screening and reproducible descriptive analysis.

Because these studies use different regions, platforms, occupations, periods, and taxonomies, their rankings are not direct benchmarks. They motivate this study's focus on category noise and VietJobs' supplied skill lists.

# III. Dataset and Exploratory Data Analysis

## A. Source and unit of analysis

The source is Hugging Face repository `dinhieufam/VietJobs`; `VietJobs.csv` was retrieved on 2026-12-07. The 103,110,903-byte file's SHA-256 is recorded in the profile. The paper/repository describe 48,092 records collected July--October 2025; the local file also loaded as 48,092 rows. This agreement is a consistency check, not proof of completeness. Each row is one ad. With no source ID, a hash of ordered source fields identifies unchanged rows but not edited reposts.

## B. Structure and analysis fields

The 18-field schema has 16 object columns and two `int64` columns, `salary_min` and `salary_max`; `salary_avg` is object typed. Table I lists all fields with their observed types and role in this study. Title and category define scope; skills and experience support RQ1--RQ3; location supports coverage EDA. Other source fields are retained and audited but are not used to infer technical-skill demand.

Loaded types do not guarantee consistent semantics: object fields include serialized lists and prose. Skill representation is profiled before parsing. Unused source fields remain in cleaned records for later questions.

[[TABLE:schema|Table I. Complete observed 18-field VietJobs schema and each field's role in this study.]]

## C. Completeness, distributions, and data-quality decisions

There are 50,274 null cells. Table II lists the seven fields with nulls; the other 11 have no pandas nulls. Missingness is field-specific, not a reason for complete-case deletion. Eight of 716 selected IT ads lack `technical_skills`; they remain in the job sample but not skill denominators. No values are imputed. Language, soft-skill, qualifications, and working-hours fields are retained but outside the RQs. Across the full dataset, non-null skill fields contain 41,534 Python-literal containers and 121 JSON containers; all were parseable during profiling.

[[TABLE:missing|Table II. Every field with one or more null values in the downloaded 48,092-row table.]]

Fig. 1 combines missingness with category, raw-experience, and raw-location distributions. All rows have a category, with 16 observed values; the IT-labelled category contributes 1,906 raw ads (about 4.0%) but is not a clean occupational label. Nineteen experience strings occur; the most common are `1 năm` (15,372), `Không yêu cầu` (12,345), `2 năm` (9,781), and `3 năm` (5,595). The 984 raw location strings are led by `hà nội` (18,139) and `hồ chí minh` (15,311); combined locations and administrative labels mean these are not normalized province totals.

[[FIG:dataset_eda_overview|Fig. 1. Dataset exploration: field-level missing cells, most frequent source categories, raw experience values, and raw location strings. Missing labels are nulls, not zero or blank strings.|wide]]

Salary is not analyzed: `salary_avg` mixes values such as `Thoả thuận` and currency strings, while `salary_min` and `salary_max` contain zero in about 28.6% of rows without formal nulls. The local schema does not establish units or zero semantics, so a histogram would require unsupported assumptions.

# IV. Methodology

## A. Workflow and preprocessing

Fig. 2 summarizes acquisition, EDA, deduplication, title screening, analysis, and reporting. Before transformation the pipeline records file digest, software versions, schema, nulls, duplicates, and raw-value frequencies. It removes 385 exact full-row duplicates, keeping the first and leaving 47,707 rows; no complete-case deletion is used. Source fields are retained with a deterministic hash key and audit columns.

[[FIG:research_workflow|Fig. 2. Study workflow from source acquisition and EDA through title screening, skill analysis, validation, and reporting.]]

The dedicated IT category defines the candidate pool (1,903 deduplicated ads). Ordered title rules provisionally include explicit software, data/AI, QA, operations/support, embedded/game, and enterprise-software roles; clear sales, design, and other non-IT titles are excluded. Ambiguous and unmatched titles go to review. The result is 716 included, 610 excluded, and 577 for review. The adjacent telecom/electronics category (1,236 rows) is held out because its titles mix telecom and general engineering. These are heuristics, not human-verified labels.

[[TABLE:filtering|Table III. Reproducible data filtering audit; IT screen branches are not additive filtering steps.]]

[[FIG:sample_flow|Fig. 3. Observed row counts through exact deduplication and title-based IT screening. The candidate-category branches separate provisional inclusion, clear exclusion, and manual review.]]

Eight of 716 provisional ads lack a skill field; the other 708 have at least one parsed skill. Table IV gives all-job role counts, while role prevalence uses only skill-bearing ads within each family.

[[TABLE:roles|Table IV. Title-derived role-family counts in the 716-row provisional sample.]]

## B. Experience and skill normalization

Experience strings were mapped from observed values: `Không yêu cầu` to zero years, months to fractional years, and years to their numeric value. Entry is no requirement or at most one year; Mid is more than one through three; Senior is above three. The raw string remains available. Selected ads yield 224, 391, and 93 skill-bearing jobs in these groups; no selected value is Unknown. These operational cutoffs do not define universal seniority.

The parser uses `json.loads` or safe `ast.literal_eval`, never arbitrary code execution, to flatten observed list/dictionary containers. Labels receive Unicode NFKC normalization, whitespace collapse, and case-insensitive matching; punctuation in `C++`, `C#`, `.NET`, `Node.js`, and `CI/CD` is preserved. Only configured aliases are merged; other labels keep their frequent spelling. Duplicate normalized skills count once per job.

Of 5,269 job--skill pairs, 582 (11.05%) use curated aliases, 1,206 (22.89%) case/whitespace normalization, and 3,481 (66.07%) preserve the source label. They yield 1,919 distinct labels. These shares measure processing paths, not accuracy. ESCO is not applied because no validated versioned crosswalk was established; unmatched labels remain. Parsing audits and the full dictionary are saved.

## C. Frequency and prevalence (RQ1)

For each skill, prevalence is its share among 708 eligible ads. A label counts once per ad, not once per mention. Table V reports the leaders.

## D. FP-Growth and association rules (RQ3)

Each eligible ad becomes a transaction of unique labels. FP-Growth mines conditional pattern bases from a prefix tree without Apriori's level-wise candidate generation @@fpgrowth@@. The implementation uses `mlxtend` @@mlxtend@@; runtime was not benchmarked, so no speed advantage is claimed.

Support is the share of ads containing an itemset. For a rule A to B, confidence is the share of A-ads that also contain B; lift divides that confidence by B's prevalence. Lift above one indicates co-occurrence beyond the baseline, not causation.

Thresholds are support .02, maximum length three, confidence .50, and lift 1.0. At this sample size, support .02 requires at least 15 ads. Thresholds were not outcome-tuned, and no sensitivity analysis was run.

## E. Experience comparisons, tests, and validation (RQ2)

Each skill has a 2-by-3 presence/absence table across Entry, Mid, and Senior. The null is independence of skill presence and experience; the alternative is that at least one group differs. Pearson's statistic is:

[[EQN:chi_square|\chi^2 = \sum_{i,j}\frac{(O_{ij}-E_{ij})^2}{E_{ij}}]]

Here, O and E are observed and expected counts. The approximation uses a two-sided .05 threshold and requires adequate expected counts.

Following Cochran, retain tests only when no expected cell is below one and at most 20% are below five @@cochran@@. Cramer's V summarizes association magnitude @@cramer@@:

[[EQN:cramers_v|V = \sqrt{\frac{\chi^2}{n\min(r-1,c-1)}}]]

BH adjusts the 46 admissible p-values @@bh@@; the 1,873 sparse skills receive no asymptotic or replacement test. SciPy calculates chi-square values @@scipy@@.

Validation is computational, not predictive: checks cover schema uniqueness, parsing, job-skill uniqueness, filters, denominators, assumptions, and support. Six test modules cover loading, parsing, normalization, scope, preprocessing, and metrics; all 11 tests pass. No classifier is specified, so no split or prediction metrics are appropriate. Rules lack an independent holdout, and title rules have no human-labeled reference set.

# V. Results and Validation Evidence

## A. RQ1: Overall skills and role profiles

The 708 eligible ads yield 5,269 job--skill pairs and 1,919 labels. Python ranks first (123 ads, 17.37%), followed by Java (118, 16.67%), JavaScript (106, 14.97%), and Git (105, 14.83%). Docker and MySQL each occur in 91 ads (12.85%). Fig. 4 uses the shared denominator; Table V gives the leading five. Rates are ad prevalence, not mention counts.

[[FIG:top_skills|Fig. 4. Twenty most requested normalized skills among 708 eligible advertisements; labels show prevalence and count/denominator.]]

[[TABLE:top_skills|Table V. Five leading technical skills by distinct-ad count and prevalence.]]

The sample contains 366 software-development, 194 IT-operations, 76 data/AI, 68 QA/testing, eight enterprise-software, and four embedded/game ads. Among 74 eligible data/AI ads, Python appears in 39 (52.70%) and SQL in 31 (41.89%). Fig. 5 uses within-role denominators; small families remain descriptive.

Java leads software development (94/366, 25.68%), followed by Git (93/366, 25.41%) and JavaScript (92/366, 25.14%). Kubernetes leads IT operations (32/188, 17.02%); SQL leads QA (15/68, 22.06%). Tiny families expose vocabulary noise: embedded/game has separate `C/C++` labels, and enterprise software includes spreadsheet functions. These are not standardized concepts.

[[FIG:role_skill_heatmap|Fig. 5. Leading-skill prevalence by title-derived IT role family, using skill-bearing ads within each family.]]

## B. RQ2: Experience patterns and statistical results

Table VI gives denominators. JavaScript leads Entry (35/224, 15.63%), Python Mid (82/391, 20.97%), and Java Senior (18/93, 19.35%). Table VII lists each group's top three; rankings alone do not establish differences.

[[TABLE:experience|Table VI. Eligible skill-bearing advertisements by mapped experience group.]]

[[TABLE:top_experience|Table VII. Three leading skills within each experience group, with count and group prevalence.]]

[[FIG:experience_skill_heatmap|Fig. 6. Overall top-skill prevalence across mapped experience groups; column labels give group denominators.]]

Only 46 of 1,919 comparisons pass the expected-count screen; 1,873 are too sparse for asymptotic inference. Docker, AWS, and Kubernetes have BH-adjusted p-values below .05 (Table VIII). Chi-square, raw p, adjusted p, and V are respectively: Docker, 14.654, .000658, .0151, .144; AWS, 14.910, .000579, .0151, .145; Kubernetes, 12.733, .001718, .0263, .134. Effects are modest and conditional on title and count screens.

Docker rates are 5.80%, 16.37%, and 15.05% across Entry, Mid, and Senior; AWS rates are 1.34%, 8.95%, and 9.68%; Kubernetes rates are 4.02%, 12.53%, and 7.53%. These are different ads, not worker trajectories; significance does not imply a large effect.

[[TABLE:tests|Table VIII. Skill-by-experience tests passing expected-count criteria and BH-adjusted p < .05. Group counts are presence/total.]]

## C. RQ3: Co-occurrence

At support .02 (15 ads), maximum length three, confidence .50, and lift 1.0, FP-Growth returns 204 itemsets and 150 rules. Table IX shows three high-lift examples. Docker and Grafana lead to Prometheus in 15/708 ads (support .0212, confidence .9375, lift 41.48); the antecedent occurs in 16 ads. RabbitMQ leads to Kafka in 17 ads (confidence .773, lift 18.24). Azure leads to AWS and Docker in 16 ads (confidence .640, lift 16.78). Fig. 7 displays undirected pairs; the table contains directed rules. Neither proves causality.

Confidence .9375 means 15 of 16 Docker-and-Grafana ads also list Prometheus. Lift compares this with Prometheus' low baseline rate, so the small count matters. The network shows selected pairs, not all 1,919 labels.

[[TABLE:rules|Table IX. Selected high-lift rules with supporting counts and configured measures. Rules are descriptive, not causal.]]

[[FIG:skill_cooccurrence|Fig. 7. Selected frequent skill co-occurrences; edge width reflects job count and edge labels show lift.]]

## D. Cross-checks

Pipeline audit counts reconcile across filtering, experience groups, prevalence tables, tests, and rules. Figures are generated from those same tables. A final cross-check found no discrepancy in the reported headline results.

# VI. Discussion

Programming languages and development tools lead overall, while role-specific profiles show that one ranking is incomplete. Docker, AWS, and Kubernetes vary across mapped experience groups after BH adjustment, but Cramer's V near .13--.15 indicates modest association. Experience is the employer's stated minimum, not a validated employee level.

Association rules reveal bundles hidden by marginal counts. Prior work also treats co-requirement as a demand signal, while showing that co-occurrence groups may differ from expert taxonomies @@cooccurrence@@. Here, high lift rests on 15--17 ads, so absolute counts temper the ratios.

These patterns can prompt curriculum or skill-bundle review, not direct recommendations. One platform and period is not a probability sample; ads may be aspirational, templated, repetitive, or omit implicit skills. The 577 ambiguous titles remain unadjudicated, aliases lack human evaluation, sparse tests lack an exact substitute, and rules lack an external holdout. Data-use terms remain unverified; raw data are not redistributed.

Cross-study comparison is conceptual, not a ranking benchmark. Future work should adjudicate titles and skills, test alternate thresholds, and use multiple platforms and periods before making national or temporal claims.

# VII. Conclusion

This analysis describes skill prevalence, experience differences, and co-occurrence in VietJobs. Of 48,092 records, 716 entered the provisional IT screen and 708 skill-bearing ads formed analysis denominators. Python, Java, and JavaScript lead; Docker, AWS, and Kubernetes differ across experience groups with modest effects. FP-Growth finds low-support bundles. The workflow is an auditable snapshot, not a national estimate or prediction. Broader claims require title review, verified data terms, and independent multi-source validation.

