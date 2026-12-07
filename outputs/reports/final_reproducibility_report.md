# Final reproducibility and deliverables report

## Reproduction commands

From the project root in PowerShell, after installing `requirements.txt`:

```powershell
$env:PYTHONPATH = "src"
python -m vietjobs_analysis.pipeline --root . --milestone all
python -m pytest -q
python paper/check_word_count.py
python paper/build_paper.py
Push-Location paper
xelatex main.tex
bibtex main
xelatex main.tex
xelatex main.tex
Pop-Location
```

The raw VietJobs CSV stays under `data/raw/vietjobs/` and is excluded from Git. Add `--download` only when a fresh source copy is needed and network access is available. The IEEEtran source is `paper/main.tex`. The final PDF was compiled with XeLaTeX and BibTeX; `latexmk` is installed but cannot run here because MiKTeX cannot find Perl. The builder provides a ReportLab companion when automated TeX compilation is unavailable.

## Verified outputs

- Input snapshot: 48,092 rows × 18 fields; SHA-256, schema, and missingness profile are in `outputs/reports/dataset_profile.json`.
- Quality: 385 exact duplicate rows; 50,274 null cells across seven fields. No complete-case deletion was applied.
- IT scope: 1,903 dedicated-category candidates after deduplication; 716 provisional includes, 610 clear title exclusions, and 577 review rows. The adjacent 1,236-row telecom/electronics category is held out.
- Analysis: 708 ads with at least one parsed skill; 5,269 unique job-skill pairs; 1,919 normalized skill labels.
- Experience denominators: Entry 224; Mid 391; Senior 93.
- Inference: 46 chi-square tests passed the expected-count screen; 1,873 sparse comparisons were not tested asymptotically. Docker, AWS, and Kubernetes had BH-adjusted p-values below .05, with modest Cramér's V.
- FP-Growth: minimum support .02 (15 advertisements), maximum itemset length 3, minimum confidence .50, and minimum lift 1.0; 204 itemsets and 150 rules.
- Automated validation: 11 tests passed. The full pipeline generated seven figure types in PDF and PNG.
- Main-text count: 2,620 words, down from 2,876, below the 3,000-word assignment limit. The count scope is in `paper/word_count.txt`.
- `paper/manuscript.md` is the canonical manuscript. `paper/build_paper.py` generates modular IEEEtran source (`paper/main.tex`, `paper/sections/`, `paper/tables/`, and `paper/references.bib`) from live analysis tables.
- `paper/ieee_paper.pdf` is the compiled IEEEtran two-column PDF. The chi-square and Cramér's V equations are typeset and numbered. XeLaTeX and BibTeX compilation completed; latexmk specifically requires Perl, which is unavailable in this environment.
- Slide outputs remain `slides/defence_slides.pptx` and `slides/defence_slides.pdf`.

## Limitations and remaining decisions

The analysis is conditional on provisional title screening; the 577 review rows remain unadjudicated. Sparse skill labels constrain RQ2 inference. Association rules are descriptive. Salary is excluded because units and zero-value meaning are unresolved. Dataset-specific data-use terms remain unverified, so raw data are not redistributed. The IEEE author block uses the student and lecturer details supplied for submission.
