# Defence notes and likely questions

**Presenter:** Lê Bá Phong — 11247339  
**Project repository:** https://github.com/CaMapCon26/data_visualization_final_prj

## Suggested 8–10 minute delivery

1. **Title (30 s).** This is a snapshot of advertised IT skill requirements in the VietJobs release. The unit is one advertisement; the study says nothing directly about hires or actual worker skills.
2. **Research questions (40 s).** Ask what skills are common, how prevalence varies with experience requirements, and what skills appear together in the same ad.
3. **Dataset and scope (60 s).** The source has 48,092 rows. After exact-row deduplication, 47,707 remain. From the IT-labelled candidate category, conservative title rules kept 716, excluded 610 clear non-IT titles, and set aside 577 ambiguous titles. Eight retained rows lack usable skills; the skill analysis uses 708.
4. **Workflow and methods (60 s).** Explain parse/normalize and deduplicate skills per ad. Prevalence is job count divided by eligible jobs. Chi-square is reported only where expected-count checks pass; Cramér’s V gives magnitude; BH adjusts for multiple tests. FP-Growth finds frequent sets and rules.
5. **RQ1 (60 s).** Python occurs in 123/708 ads (17.37%), Java in 118/708, and JavaScript in 106/708. The plots report denominators. Role-family patterns are exploratory and some groups are small.
6. **RQ2 (75 s).** Group sizes are Entry 224, Mid 391, Senior 93. Only 46 of 1,919 tests met the expected-count criteria; 1,873 were not tested with the asymptotic approximation. Docker, AWS, and Kubernetes remained below adjusted p=.05, but V is only about .13–.15.
7. **RQ3 (60 s).** There are 204 itemsets and 150 rules at support ≥.02 (15 ads), confidence ≥.5, and lift ≥1. Explain support as joint prevalence, confidence as conditional frequency, lift as ratio over independence. A large lift with support count 15 still reflects a small group.
8. **Limitations and close (60 s).** The title sample is provisional, 577 ambiguous titles remain for review, labels are sparse, experience bins are pragmatic, and data-specific terms have not been verified. Ask for title adjudication and validation data as next steps.

## Likely questions

**Why use this dataset?** It is a published Vietnamese job-ad collection with a documented dataset paper and a directly relevant technical-skills field. The analysis still treats its coverage and period as limited.

**How were IT advertisements identified?** The dedicated IT category defined the candidate pool, then deterministic, high-confidence title rules separated inclusion, exclusion, and review. The 577 ambiguous rows were excluded from the primary sample and are available in the audit queue.

**How were skills parsed and normalized?** The source field was observed to contain Python-literal lists and some JSON arrays. Parsing is deterministic, original labels are retained, explicit aliases are applied, and each normalized skill is counted once per job.

**Why FP-Growth?** It mines frequent itemsets without enumerating a large candidate set at every level. Here, the support floor maps to at least 15 ads, which reduces but does not remove instability.

**What do support, confidence, and lift mean?** Support is the share of all eligible ads containing the itemset; confidence is the share of antecedent ads also containing the consequent; lift compares the observed conditional share with the consequent's baseline prevalence.

**Why chi-square and Cramér’s V?** Chi-square is a conventional independence test for categorical presence across the three groups. Cramér’s V describes association magnitude. Expected counts were checked and sparse tests were not reported as valid asymptotic results; no exact or Monte Carlo tests were run.

**What are the limitations?** Provisional title scope, an unresolved review queue, source coverage and collection-period bias, imbalanced role families, sparse skill labels, coarse experience bins, and unverified dataset-specific use terms.

**What can be inferred from job ads?** Only what these advertisements state. They are not evidence that employers hired for those requirements, that workers possess the skills, or that skills cause salary/hiring outcomes.
