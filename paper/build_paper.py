"""Build modular IEEEtran LaTeX and a PDF companion from manuscript plus pipeline tables."""
from __future__ import annotations

import csv
from io import BytesIO
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import pandas as pd
from matplotlib.mathtext import math_to_image
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Frame, FrameBreak, Image, KeepTogether,
                                NextPageTemplate, PageBreak, PageTemplate, Paragraph,
                                Spacer, Table, TableStyle)

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "paper"
MANUSCRIPT = PAPER / "manuscript.md"
OUT_PDF = PAPER / "ieee_paper.pdf"
REF_ORDER = ["deming", "vietjobs", "vietjobsgithub", "survey", "cooccurrence", "fpgrowth", "mlxtend", "cochran", "cramer", "bh", "scipy"]
REF_NO = {key: i + 1 for i, key in enumerate(REF_ORDER)}
TABLE_CAPTIONS = {
    "schema": "Complete observed 18-field VietJobs schema and each field's role in this study.",
    "missing": "Every field with one or more null values in the downloaded 48,092-row table.",
    "filtering": "Reproducible data filtering audit; IT screen branches are not additive filtering steps.",
    "roles": "Title-derived role-family counts in the 716-row provisional sample.",
    "experience": "Eligible skill-bearing advertisements by mapped experience group.",
    "top_skills": "Five leading technical skills by distinct-ad count and prevalence.",
    "top_experience": "Three leading skills within each experience group, with count and group prevalence.",
    "tests": "Skill-by-experience tests passing expected-count criteria and BH-adjusted p < .05; group counts are presence/total.",
    "rules": "Selected high-lift rules with supporting counts and configured measures. Rules are descriptive, not causal.",
}

FIELD_USE = {
    "job_title": "Title-based inclusion and provisional role family",
    "category": "Candidate pool and source-category EDA",
    "technical_skills": "Parsed skill labels for RQ1-RQ3",
    "experience_required": "Raw input for experience grouping and RQ2",
    "location": "Descriptive source-coverage EDA",
    "salary_min": "Quality check only; zero semantics unresolved",
    "salary_max": "Quality check only; zero semantics unresolved",
    "salary_avg": "Quality check only; mixed display strings",
    "country": "Retained source field; not used in primary analysis",
    "qualifications": "Profiled but outside the primary research questions",
    "soft_skills": "Profiled but outside the primary research questions",
    "languages_required": "Profiled but outside the primary research questions",
    "salary": "Quality check only; mixed salary representation",
    "contract_type": "Retained source field; not used in primary analysis",
    "working_hours": "Profiled but outside the primary research questions",
    "benefits": "Profiled but outside the primary research questions",
    "description": "Retained source field; not mined for implicit skills",
    "requirements_text": "Profiled but outside the primary research questions",
}

REF_BIB = r"""@inproceedings{vietjobs,
  author = {Pham Dinh, Hieu and Nguyen Huy, Hung and El-Haj, Mo},
  title = {VietJobs: A Vietnamese Job Advertisement Dataset},
  booktitle = {Proceedings of the Fifteenth Language Resources and Evaluation Conference},
  pages = {6322--6331}, year = {2026}, doi = {10.63317/2nkvn5bc8dou}
}
@misc{vietjobsgithub,
  author = {{VinNLP}}, title = {{VietJobs} dataset repository}, year = {2026},
  howpublished = {\url{https://github.com/VinNLP/VietJobs}},
  note = {Time period and collection description; accessed 2026-12-07}
}
@article{deming,
  author = {Deming, David and Kahn, Lisa B.},
  title = {Skill Requirements across Firms and Labor Markets: Evidence from Job Postings for Professionals},
  journal = {Journal of Labor Economics}, volume = {36}, number = {S1}, pages = {S337--S369},
  year = {2018}, doi = {10.1086/694106}
}
@article{survey,
  author = {Khaouja, Imane and Kassou, Ismail and Ghogho, Mounir},
  title = {A Survey on Skill Identification From Online Job Ads},
  journal = {IEEE Access}, volume = {9}, pages = {118134--118153}, year = {2021},
  doi = {10.1109/ACCESS.2021.3106120}
}
@article{cooccurrence,
  author = {Liu, Zhaolu and Clarke, Jonathan M. and Rohenkohl, Bertha and Barahona, Mauricio},
  title = {Patterns of Co-occurrent Skills in UK Job Adverts},
  journal = {PLOS Complex Systems}, volume = {2}, number = {2}, pages = {e0000028},
  year = {2025}, doi = {10.1371/journal.pcsy.0000028}
}
@inproceedings{fpgrowth,
  author = {Han, Jiawei and Pei, Jian and Yin, Yiwen},
  title = {Mining Frequent Patterns without Candidate Generation},
  booktitle = {Proceedings of the 2000 ACM SIGMOD International Conference on Management of Data},
  pages = {1--12}, year = {2000}, doi = {10.1145/342009.335372}
}
@article{cochran,
  author = {Cochran, William G.}, title = {Some Methods for Strengthening the Common Chi-Square Tests},
  journal = {Biometrics}, volume = {10}, number = {4}, pages = {417--451}, year = {1954}, doi = {10.2307/3001616}
}
@book{cramer,
  author = {Cramer, Harald}, title = {Mathematical Methods of Statistics},
  publisher = {Princeton University Press}, year = {1946}, doi = {10.1515/9781400883868}
}
@article{bh,
  author = {Benjamini, Yoav and Hochberg, Yosef},
  title = {Controlling the False Discovery Rate: A Practical and Powerful Approach to Multiple Testing},
  journal = {Journal of the Royal Statistical Society: Series B}, volume = {57}, number = {1}, pages = {289--300},
  year = {1995}, doi = {10.1111/j.2517-6161.1995.tb02031.x}
}
@article{mlxtend,
  author = {Raschka, Sebastian}, title = {MLxtend: Providing Machine Learning and Data Science Utilities and Extensions to Python's Scientific Computing Stack},
  journal = {The Journal of Open Source Software}, volume = {3}, number = {24}, pages = {638},
  year = {2018}, doi = {10.21105/joss.00638}
}
@article{scipy,
  author = {Virtanen, Pauli and others}, title = {SciPy 1.0: Fundamental Algorithms for Scientific Computing in Python},
  journal = {Nature Methods}, volume = {17}, pages = {261--272}, year = {2020}, doi = {10.1038/s41592-019-0686-2}
}
"""

REF_TEXT = [
    "D. Deming and L. B. Kahn, \"Skill requirements across firms and labor markets: Evidence from job postings for professionals,\" <i>J. Labor Econ.</i>, vol. 36, no. S1, pp. S337-S369, 2018, doi: 10.1086/694106.",
    "H. Pham Dinh, H. Nguyen Huy, and M. El-Haj, \"VietJobs: A Vietnamese Job Advertisement Dataset,\" in <i>Proc. LREC</i>, 2026, pp. 6322-6331, doi: 10.63317/2nkvn5bc8dou.",
    "VinNLP, \"VietJobs dataset repository,\" 2026. [Online]. Available: https://github.com/VinNLP/VietJobs. Accessed: Dec. 7, 2026.",
    "I. Khaouja, I. Kassou, and M. Ghogho, \"A survey on skill identification from online job ads,\" <i>IEEE Access</i>, vol. 9, pp. 118134-118153, 2021, doi: 10.1109/ACCESS.2021.3106120.",
    "Z. Liu, J. M. Clarke, B. Rohenkohl, and M. Barahona, \"Patterns of co-occurrent skills in UK job adverts,\" <i>PLOS Complex Syst.</i>, vol. 2, no. 2, e0000028, 2025, doi: 10.1371/journal.pcsy.0000028.",
    "J. Han, J. Pei, and Y. Yin, \"Mining frequent patterns without candidate generation,\" in <i>Proc. ACM SIGMOD</i>, 2000, pp. 1-12, doi: 10.1145/342009.335372.",
    "S. Raschka, \"MLxtend: Providing machine learning and data science utilities and extensions to Python's scientific computing stack,\" <i>J. Open Source Softw.</i>, vol. 3, no. 24, p. 638, 2018, doi: 10.21105/joss.00638.",
    "W. G. Cochran, \"Some methods for strengthening the common chi-square tests,\" <i>Biometrics</i>, vol. 10, no. 4, pp. 417-451, 1954, doi: 10.2307/3001616.",
    "H. Cramer, <i>Mathematical Methods of Statistics</i>. Princeton, NJ, USA: Princeton Univ. Press, 1946, doi: 10.1515/9781400883868.",
    "Y. Benjamini and Y. Hochberg, \"Controlling the false discovery rate: A practical and powerful approach to multiple testing,\" <i>J. R. Stat. Soc. B</i>, vol. 57, no. 1, pp. 289-300, 1995, doi: 10.1111/j.2517-6161.1995.tb02031.x.",
    "P. Virtanen <i>et al.</i>, \"SciPy 1.0: Fundamental algorithms for scientific computing in Python,\" <i>Nat. Methods</i>, vol. 17, pp. 261-272, 2020, doi: 10.1038/s41592-019-0686-2.",
]


def read_evidence() -> dict:
    tables = ROOT / "outputs/tables"
    reports = ROOT / "outputs/reports"
    profile = json.loads((reports / "dataset_profile.json").read_text(encoding="utf-8"))
    read = lambda name: pd.read_csv(tables / name)
    return {"profile": profile, "missing": read("missing_values.csv"),
            "filter": read("it_filter_audit.csv"), "roles": read("it_category_counts.csv"),
            "experience": read("experience_group_denominators.csv"),
            "skills": read("skill_frequency_overall.csv"),
            "by_experience": read("skill_prevalence_by_experience.csv"),
            "tests": read("statistical_tests.csv"), "rules": read("association_rules.csv"),
            "mapping": read("skill_mapping_coverage.csv"),
            "summary": json.loads((reports / "research_analysis_summary.json").read_text(encoding="utf-8"))}


def evidence_tables(e: dict) -> dict[str, tuple[list[list[str]], list[float] | None, bool]]:
    p = e["profile"]
    columns = {x["name"]: x for x in p["columns"]}
    missing = {x["column"]: x for x in e["missing"].to_dict("records")}
    schema = [["Field (type)", "Observed use in this study"]]
    for field, col in columns.items():
        d = col["dtype"]
        use = FIELD_USE.get(field, "Retained source field; not used in primary analysis")
        schema.append([f"{field} ({d})", use])
    missing_rows = [["Field", "Missing", "Percent"]]
    for row in e["missing"].query("missing_count > 0").sort_values("missing_count", ascending=False).itertuples(index=False):
        missing_rows.append([row.column, f"{int(row.missing_count):,}", f"{row.missing_pct:.2f}%"])
    filt = e["filter"].set_index("stage")["row_count"].to_dict()
    filter_rows = [["Audit stage", "n", "Interpretation"],
        ["Downloaded source", f"{int(filt['source_rows']):,}", "All source rows"],
        ["After exact deduplication", f"{int(filt['unique_clean_rows']):,}", f"Removed {int(filt['exact_duplicate_rows_removed']):,} exact copies"],
        ["Adjacent category holdout", f"{int(filt['adjacent_telecommunications_engineering_holdout']):,}", "Excluded from primary IT scope"],
        ["IT candidates after deduplication", f"{int(filt['it_category_candidates_after_dedup']):,}", "Dedicated IT category"],
        ["Provisional title include", f"{int(filt['provisional_it_jobs']):,}", "Retained, title-based"],
        ["Clear title exclusion", f"{int(filt['clear_non_it_titles_excluded']):,}", "Screening branch"],
        ["Title review queue", f"{int(filt['titles_pending_manual_review']):,}", "Excluded pending review"],
        ["Skill-eligible IT ads", "708", "At least one parsed skill"]]
    roles = [["Provisional role family", "Ads"]] + [[str(r.role_family).replace("_", " "), f"{int(r.job_count):,}"] for r in e["roles"].itertuples(index=False)]
    exp = [["Experience group", "Eligible ads"]] + [[str(r.experience_group), f"{int(r.eligible_job_count):,}"] for r in e["experience"].itertuples(index=False)]
    top = e["skills"].head(5)
    skills = [["Rank", "Skill", "Ads", "Prevalence"]] + [[str(int(r.rank)), str(r.normalized_skill), f"{int(r.job_count)}/{int(r.eligible_job_count)}", f"{r.prevalence_pct:.2f}%"] for r in top.itertuples(index=False)]
    order = ["Entry-level", "Mid-level", "Senior-level"]
    by_exp_rows = [["Entry-level (n=224)", "Mid-level (n=391)", "Senior-level (n=93)"]]
    group_maps = {}
    for group in order:
        sub = e["by_experience"].query("experience_group == @group").sort_values(["job_count", "normalized_skill"], ascending=[False, True]).head(3)
        group_maps[group] = [f"{r.normalized_skill}: {int(r.job_count)}/{int(r.eligible_job_count)} ({r.prevalence_pct:.2f}%)" for r in sub.itertuples(index=False)]
    for i in range(3):
        by_exp_rows.append([group_maps[g][i] for g in order])
    tested = e["tests"].query("test_status == 'chi_square' and p_value_fdr_bh < 0.05").sort_values("p_value_fdr_bh")
    stat_rows = [["Skill: Entry/Mid/Senior", "Chi-square (df)", "p; BH p", "Cramer's V"]]
    for r in tested.itertuples(index=False):
        stat_rows.append([f"{r.skill}: {int(r.entry_count)}/{int(r.mid_count)}/{int(r.senior_count)}",
                          f"{r.chi2:.3f} (2)", f"{r.p_value:.4g}; {r.p_value_fdr_bh:.4f}", f"{r.cramers_v:.3f}"])
    rules = e["rules"].copy()
    wanted_rules = [
        (("Docker", "Grafana"), ("Prometheus",)),
        (("RabbitMQ",), ("Kafka",)),
        (("Azure",), ("AWS", "Docker")),
    ]
    chosen = []
    for antecedent, consequent in wanted_rules:
        match = rules[
            rules["antecedents"].map(lambda x: tuple(sorted(str(x).split(" | "))) == tuple(sorted(antecedent)))
            & rules["consequents"].map(lambda x: tuple(sorted(str(x).split(" | "))) == tuple(sorted(consequent)))
        ]
        if match.empty:
            raise ValueError(f"Reported association rule not found in computed output: {antecedent} -> {consequent}")
        chosen.append(next(match.itertuples(index=False)))
    rule_rows = [["Rule (antecedent -> consequent)", "Count", "Support", "Confidence", "Lift"]]
    for r in chosen:
        rule_rows.append([f"{r.antecedents} -> {r.consequents}", str(int(r.support_count)), f"{r.support:.4f}", f"{r.confidence:.3f}", f"{r.lift:.2f}"])
    return {
        "schema": (schema, [1.7*inch, 4.9*inch], True),
        "missing": (missing_rows, [2.2*inch, 1.1*inch, .9*inch], False),
        "filtering": (filter_rows, [1.8*inch, .8*inch, 2.7*inch], True),
        "roles": (roles, [2.7*inch, 1.0*inch], False),
        "experience": (exp, [2.5*inch, 1.2*inch], False),
        "top_skills": (skills, [.45*inch, 1.55*inch, .85*inch, .85*inch], False),
        "top_experience": (by_exp_rows, [2.2*inch, 2.2*inch, 2.2*inch], True),
        "tests": (stat_rows, [1.75*inch, 1.1*inch, 1.45*inch, .85*inch], False),
        "rules": (rule_rows, [2.15*inch, .65*inch, .7*inch, 1.0*inch, .65*inch], False),
    }


def latex_escape(text: str) -> str:
    text = text.replace("\\", r"\textbackslash{}").replace("&", r"\&").replace("%", r"\%").replace("$", r"\$").replace("#", r"\#").replace("_", r"\_").replace("{", r"\{").replace("}", r"\}")
    return text.replace("~", r"\textasciitilde{}").replace("^", r"\textasciicircum{}")


def inline_latex(text: str) -> str:
    parts = re.split(r"(@@[a-z]+@@|https?://[^\s]+|\$[^$]+\$|`[^`]+`|\*\*[^*]+\*\*)", text)
    out = []
    for part in parts:
        if part.startswith("@@") and part.endswith("@@"):
            key = part[2:-2]
            out.append(r"\cite{" + key + "}" if key in REF_NO else latex_escape(part))
        elif part.startswith("https://") or part.startswith("http://"):
            clean_url = part.rstrip(".,;)")
            out.append(r"\url{" + clean_url + "}" + part[len(clean_url):])
        elif part.startswith("$") and part.endswith("$"):
            out.append(r"\(" + part[1:-1] + r"\)")
        elif part.startswith("`") and part.endswith("`"):
            code = part[1:-1]
            command = r"\path{" if len(code) > 28 else r"\texttt{"
            out.append(command + latex_escape(code) + "}")
        elif part.startswith("**") and part.endswith("**"):
            out.append(r"\textbf{" + latex_escape(part[2:-2]) + "}")
        else:
            out.append(latex_escape(part))
    return "".join(out)


def render_table_tex(name: str, rows: list[list[str]], widths: list[float], wide: bool) -> str:
    target = PAPER / "tables" / f"{name}.tex"
    target.parent.mkdir(parents=True, exist_ok=True)
    n = len(rows[0])
    if n == 2:
        spec = "lX"
    elif n == 3:
        spec = "l" + "r" + "X"
    elif n == 4:
        spec = "lrrr"
    else:
        spec = "X" + "r" * (n - 1)
    placement = "[!tp]" if wide else "[!htbp]"
    body = [r"\begin{table*}" + placement if wide else r"\begin{table}" + placement, r"\centering", r"\caption{" + inline_latex(TABLE_CAPTIONS[name]) + "}", r"\label{tab:" + name + "}", r"\scriptsize", r"\begin{tabularx}{\textwidth}{" + spec + "}" if wide else r"\begin{tabularx}{\columnwidth}{" + spec + "}", r"\toprule"]
    for i, row in enumerate(rows):
        body.append(" & ".join(inline_latex(str(v)) for v in row) + r" \\")
        if i == 0:
            body.append(r"\midrule")
    body += [r"\bottomrule", r"\end{tabularx}", r"\end{table*}" if wide else r"\end{table}"]
    target.write_text("\n".join(body) + "\n", encoding="utf-8")
    return str(target.relative_to(PAPER)).replace("\\", "/")


def parse_markdown(e: dict, tables: dict) -> tuple[list[dict], str, str]:
    raw = MANUSCRIPT.read_text(encoding="utf-8")
    blocks = [b.strip() for b in re.split(r"\n\s*\n", raw) if b.strip()]
    sections: list[dict] = []
    abstract = ""
    keywords = ""
    current: dict | None = None
    for block in blocks:
        if block.startswith("# "):
            title = block[2:].strip()
            if title.lower() == "abstract":
                current = {"title": "Abstract", "items": [], "special": "abstract"}
                sections.append(current)
            elif title.lower().startswith("reproducibility and ai-use statement"):
                current = {"title": title, "items": [], "star": True}
                sections.append(current)
            else:
                current = {"title": title, "items": []}
                sections.append(current)
        elif block.startswith("## "):
            title = block[3:].strip()
            if title.lower() == "index terms":
                current = {"title": "Index Terms", "items": [], "special": "keywords"}
                sections.append(current)
            elif current is not None:
                current["items"].append({"type": "subhead", "text": title})
        elif block.startswith("[[FIG:"):
            match = re.fullmatch(r"\[\[FIG:(.+)\]\]", block)
            if not match or "|" not in match.group(1):
                raise ValueError(f"Malformed figure marker: {block}")
            bits = match.group(1).split("|")
            name, wide = bits[0], bits[-1] == "wide"
            caption = "|".join(bits[1:-1] if wide else bits[1:])
            caption = re.sub(r"^Fig\.\s*\d+\.\s*", "", caption)
            current["items"].append({"type": "figure", "name": name, "caption": caption, "wide": wide})
        elif block.startswith("[[TABLE:"):
            match = re.fullmatch(r"\[\[TABLE:([^|]+)\|(.+)\]\]", block)
            if not match:
                raise ValueError(f"Malformed table marker: {block}")
            current["items"].append({"type": "table", "name": match.group(1), "caption": match.group(2)})
        elif block.startswith("[[EQN:"):
            match = re.fullmatch(r"\[\[EQN:([^|]+)\|(.+)\]\]", block)
            if not match:
                raise ValueError(f"Malformed equation marker: {block}")
            current["items"].append({"type": "equation", "name": match.group(1), "math": match.group(2)})
        elif current is not None:
            current["items"].append({"type": "paragraph", "text": block.replace("\n", " ")})
    return sections, abstract, keywords


def make_pdf(sections: list[dict], tables: dict) -> None:
    page_w, page_h = letter
    margin, gap = .58*inch, .22*inch
    col_w = (page_w - 2*margin-gap)/2
    font_file, bold_file = Path("C:/Windows/Fonts/times.ttf"), Path("C:/Windows/Fonts/timesbd.ttf")
    italic_file, bold_italic_file = Path("C:/Windows/Fonts/timesi.ttf"), Path("C:/Windows/Fonts/timesbi.ttf")
    if font_file.exists():
        pdfmetrics.registerFont(TTFont("Paper", str(font_file)))
        pdfmetrics.registerFont(TTFont("PaperBold", str(bold_file if bold_file.exists() else font_file)))
        if italic_file.exists(): pdfmetrics.registerFont(TTFont("PaperItalic", str(italic_file)))
        if bold_italic_file.exists(): pdfmetrics.registerFont(TTFont("PaperBoldItalic", str(bold_italic_file)))
        font, fontbold = "Paper", "PaperBold"
    else:
        font, fontbold = "Times-Roman", "Times-Bold"
    title_top = page_h-.45*inch
    title_height = 2.2*inch
    title_bottom = title_top-title_height
    first_body_top = title_bottom-.2*inch
    title_frame = Frame(margin, title_bottom, page_w-2*margin, title_height, id="title", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    first_col_height = first_body_top-.48*inch
    col1 = Frame(margin, .48*inch, col_w, first_col_height, id="c1", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    col2 = Frame(margin+col_w+gap, .48*inch, col_w, first_col_height, id="c2", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    full_col1 = Frame(margin, .48*inch, col_w, page_h-.93*inch, id="c1full", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    full_col2 = Frame(margin+col_w+gap, .48*inch, col_w, page_h-.93*inch, id="c2full", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    wide_frame = Frame(margin, .48*inch, page_w-2*margin, page_h-.93*inch, id="wide", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc = BaseDocTemplate(str(OUT_PDF), pagesize=letter, title="Skill Demand and Experience-Level Differences in Vietnam's IT Job Market", leftMargin=margin, rightMargin=margin, topMargin=.45*inch, bottomMargin=.45*inch)
    doc.addPageTemplates([PageTemplate(id="First",frames=[title_frame,col1,col2]),PageTemplate(id="TwoCol",frames=[full_col1,full_col2]),PageTemplate(id="Wide",frames=[wide_frame])])
    ss=getSampleStyleSheet()
    title_style=ParagraphStyle("paperTitle",parent=ss["Title"],fontName=font,fontSize=20,leading=23,alignment=TA_CENTER,textColor=colors.black,spaceAfter=5)
    author_style=ParagraphStyle("author",parent=ss["Normal"],fontName=font,fontSize=9.5,leading=11.5,alignment=TA_CENTER,spaceAfter=3)
    abstract_style=ParagraphStyle("abstract",parent=ss["BodyText"],fontName=font,fontSize=8.7,leading=10.1,alignment=TA_JUSTIFY,spaceAfter=4)
    h_style=ParagraphStyle("h",parent=ss["Heading2"],fontName=fontbold,fontSize=10,leading=12,alignment=TA_CENTER,spaceBefore=7,spaceAfter=4,keepWithNext=True)
    sh_style=ParagraphStyle("sh",parent=ss["Heading3"],fontName="PaperItalic" if italic_file.exists() else "Times-Italic",fontSize=9.2,leading=11,alignment=TA_LEFT,spaceBefore=5,spaceAfter=2,keepWithNext=True)
    body_style=ParagraphStyle("b",parent=ss["BodyText"],fontName=font,fontSize=9,leading=11,alignment=TA_JUSTIFY,spaceAfter=4)
    cap_style=ParagraphStyle("cap",parent=body_style,fontSize=8,leading=9,alignment=TA_CENTER,spaceBefore=2,spaceAfter=4)
    table_cap_style=ParagraphStyle("tablecap",parent=cap_style,fontSize=8,leading=9,spaceBefore=3,spaceAfter=3)
    ref_style=ParagraphStyle("ref",parent=body_style,fontSize=7.7,leading=9,leftIndent=10,firstLineIndent=-10,alignment=TA_LEFT,spaceAfter=3)
    table_cell_style=ParagraphStyle("tableCell",parent=body_style,fontSize=7.1,leading=8.1,alignment=TA_LEFT,spaceAfter=0)
    table_head_style=ParagraphStyle("tableHead",parent=table_cell_style,fontName=fontbold,textColor=colors.HexColor("#16324F"))
    def plain(s: str) -> str:
        for key, n in REF_NO.items():
            s=s.replace(f"@@{key}@@",f"[{n}]")
        s=s.replace("**","<b>",1) if False else s
        s=re.sub(r"\*\*(.+?)\*\*",r"<b>\1</b>",s)
        s=re.sub(r"`([^`]+)`",r"<font name='Paper'>\1</font>",s)
        # Convert TeX-style doubled hyphens to one mark in the ReportLab fallback.
        s=s.replace("--","-")
        def math_text(match):
            expr = match.group(1)
            expr = expr.replace(r"\sum", "Σ").replace(r"\rightarrow", "→").replace(r"\chi^2", "χ²")
            expr = expr.replace(r"\sqrt", "sqrt").replace(r"\min", "min")
            expr = re.sub(r"\\frac\{([^{}]+)\}\{([^{}]+)\}", r"(\1)/(\2)", expr)
            expr = re.sub(r"_\{([^{}]+)\}", r"_(\1)", expr)
            expr = re.sub(r"\^\{([^{}]+)\}", r"^(\1)", expr)
            expr = expr.replace("{", "(").replace("}", ")")
            expr = re.sub(r"\\([A-Za-z]+)", r"\1", expr)
            return expr
        s=re.sub(r"\$([^$]+)\$", math_text, s)
        s=s.replace("\\$","$")
        return s
    equation_number = 0
    def equation_flowable(expression: str):
        nonlocal equation_number
        equation_number += 1
        buffer = BytesIO()
        math_to_image(f"${expression}$", buffer, dpi=300, format="png", color="black")
        buffer.seek(0)
        from PIL import Image as PILImage
        with PILImage.open(buffer) as im:
            px_w, px_h = im.size
        display_w = min(px_w / 300 * 72, col_w - .45*inch)
        display_h = px_h / 300 * 72 * display_w / (px_w / 300 * 72)
        buffer.seek(0)
        equation_image = Image(buffer, width=display_w, height=display_h, hAlign="CENTER")
        number_style=ParagraphStyle("eqnum",parent=body_style,fontSize=9,leading=10,alignment=TA_RIGHT)
        row=Table([[equation_image,Paragraph(f"({equation_number})",number_style)]],colWidths=[col_w-.38*inch,.38*inch],hAlign="CENTER")
        row.setStyle(TableStyle([("VALIGN",(0,0),(-1,-1),"MIDDLE"),("LEFTPADDING",(0,0),(-1,-1),0),("RIGHTPADDING",(0,0),(-1,-1),0),("TOPPADDING",(0,0),(-1,-1),3),("BOTTOMPADDING",(0,0),(-1,-1),3)]))
        return KeepTogether([row,Spacer(1,3)])
    story=[]
    story += [Paragraph("Skill Demand and Experience-Level Differences in Vietnam's IT Job Market: An Empirical Analysis of Job Advertisements",title_style),Paragraph("Lê Bá Phong -- 11247339<br/>Faculty of Data Science and Artificial Intelligence<br/>National Economics University<br/>Lecturer: Ngô Thái Hòa",author_style),FrameBreak(),NextPageTemplate("TwoCol")]
    abs_item=next(s for s in sections if s.get("special")=="abstract")
    abs_text=" ".join(i["text"] for i in abs_item["items"] if i["type"]=="paragraph")
    story.append(Paragraph("<b>Abstract-</b> "+plain(abs_text),abstract_style))
    kw=next(s for s in sections if s.get("special")=="keywords")
    story.append(Paragraph("<b>Index Terms-</b> "+plain(" ".join(i["text"] for i in kw["items"] if i["type"]=="paragraph")),abstract_style))
    for sec in sections:
        if sec.get("special"): continue
        title=sec["title"]
        if title.startswith("Reproducibility and AI-Use Statement"):
            story.append(Paragraph("Appendix A<br/>Reproducibility and AI-Use Statement",h_style))
        else:
            story.append(Paragraph(plain(title.upper()),h_style))
        for item in sec["items"]:
            if item["type"]=="paragraph":
                story.append(Paragraph(plain(item["text"]),body_style))
            elif item["type"]=="subhead":
                story.append(Paragraph(plain(item["text"]),sh_style))
            elif item["type"]=="equation":
                story.append(equation_flowable(item["math"]))
            elif item["type"]=="figure":
                img_path=ROOT/"slides/figures"/(item["name"]+".png")
                from PIL import Image as PILImage
                with PILImage.open(img_path) as im:
                    iw,ih=im.size
                if item["wide"]:
                    story.extend([NextPageTemplate("Wide"), PageBreak()])
                    w=page_w-2*margin; h=min(w*ih/iw,5.5*inch)
                    story.append(KeepTogether([Image(str(img_path),width=w,height=h),Paragraph(plain(item["caption"]),cap_style)]))
                    story.extend([NextPageTemplate("TwoCol"), PageBreak()])
                else:
                    w=col_w; h=min(col_w*ih/iw,2.85*inch)
                    story.append(KeepTogether([Image(str(img_path),width=w,height=h),Paragraph(plain(item["caption"]),cap_style)]))
            elif item["type"]=="table":
                rows,widths,wide=tables[item["name"]]
                data=[[Paragraph(plain(str(c)),table_head_style if ri==0 else table_cell_style) for c in row] for ri,row in enumerate(rows)]
                scale=col_w/sum(widths)
                scaled_widths=[w*scale for w in widths]
                tbl=Table(data,colWidths=scaled_widths,repeatRows=1,hAlign="CENTER")
                tbl.setStyle(TableStyle([
                    ("FONTNAME",(0,0),(-1,-1),font),("FONTSIZE",(0,0),(-1,-1),7.1),
                    ("LEADING",(0,0),(-1,-1),8.1),("FONTNAME",(0,0),(-1,0),fontbold),
                    ("LINEABOVE",(0,0),(-1,0),.65,colors.black),
                    ("LINEBELOW",(0,0),(-1,0),.45,colors.black),
                    ("LINEBELOW",(0,-1),(-1,-1),.65,colors.black),
                    ("VALIGN",(0,0),(-1,-1),"TOP"),("LEFTPADDING",(0,0),(-1,-1),2),
                    ("RIGHTPADDING",(0,0),(-1,-1),2),("TOPPADDING",(0,0),(-1,-1),2),
                    ("BOTTOMPADDING",(0,0),(-1,-1),2)]))
                story.append(KeepTogether([Paragraph(plain(item["caption"]).upper(),table_cap_style),tbl]))
    story.append(Paragraph("REFERENCES",h_style))
    for i, ref in enumerate(REF_TEXT,1):
        story.append(Paragraph(f"[{i}] {ref}",ref_style))
    doc.build(story)


def compile_with_latexmk() -> bool:
    candidates = [shutil.which("latexmk")]
    if os.name == "nt":
        candidates.append(r"C:\Users\admin\AppData\Local\Programs\MiKTeX\miktex\bin\x64\latexmk.exe")
    latexmk = next((Path(x) for x in candidates if x and Path(x).is_file()), None)
    if latexmk is None:
        return False
    try:
        result = subprocess.run([str(latexmk), "-xelatex", "-interaction=nonstopmode", "-halt-on-error", "main.tex"], cwd=PAPER, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
    except (OSError, subprocess.TimeoutExpired):
        return False
    generated = PAPER/"main.pdf"
    if result.returncode != 0 or not generated.is_file():
        return False
    shutil.copy2(generated, OUT_PDF)
    return True


def compile_with_xelatex() -> bool:
    """Compile directly when latexmk is missing or unavailable (e.g. no Perl)."""
    xelatex_candidates = [shutil.which("xelatex")]
    bibtex_candidates = [shutil.which("bibtex")]
    if os.name == "nt":
        tex_bin = Path(r"C:\Users\admin\AppData\Local\Programs\MiKTeX\miktex\bin\x64")
        xelatex_candidates.append(str(tex_bin/"xelatex.exe"))
        bibtex_candidates.append(str(tex_bin/"bibtex.exe"))
    xelatex = next((Path(p) for p in xelatex_candidates if p and Path(p).is_file()), None)
    bibtex = next((Path(p) for p in bibtex_candidates if p and Path(p).is_file()), None)
    if xelatex is None or bibtex is None:
        return False
    commands = [
        [str(xelatex), "-interaction=nonstopmode", "-halt-on-error", "main.tex"],
        [str(bibtex), "main"],
        [str(xelatex), "-interaction=nonstopmode", "-halt-on-error", "main.tex"],
        [str(xelatex), "-interaction=nonstopmode", "-halt-on-error", "main.tex"],
    ]
    try:
        for command in commands:
            result = subprocess.run(command, cwd=PAPER, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
            if result.returncode != 0:
                return False
    except (OSError, subprocess.TimeoutExpired):
        return False
    generated = PAPER/"main.pdf"
    if not generated.is_file():
        return False
    shutil.copy2(generated, OUT_PDF)
    return True


def clean_tex_build_artifacts() -> None:
    """Remove temporary TeX products, retaining sources and the deliverable."""
    for suffix in (".aux", ".bbl", ".blg", ".fdb_latexmk", ".fls", ".log", ".out", ".pdf"):
        path = PAPER/f"main{suffix}"
        if path.exists():
            path.unlink()
    for name in ("main.synctex.gz", "latexmk_build.log"):
        path = PAPER/name
        if path.exists():
            path.unlink()


def build() -> None:
    e=read_evidence()
    tables=evidence_tables(e)
    sections,_,_=parse_markdown(e,tables)
    (PAPER/"sections").mkdir(parents=True,exist_ok=True)
    for old in (PAPER/"sections").glob("*.tex"):
        old.unlink()
    for name,(rows,widths,wide) in tables.items():
        render_table_tex(name,rows,widths,wide)
    file_names=[]
    for sec in sections:
        if sec.get("special")=="abstract":
            fname="abstract"; lines=[]
        elif sec.get("special")=="keywords":
            continue
        else:
            fname=re.sub(r"[^a-z]+","_",sec["title"].lower()).strip("_")
            lines=[]
            title=sec["title"]
            if title.startswith("Reproducibility and AI-Use Statement"):
                lines.append(r"\section*{Appendix A\\Reproducibility and AI-Use Statement}")
            else:
                title=re.sub(r"^[IVX]+\.\s*","",title)
                lines.append(r"\section{"+inline_latex(title)+"}")
        for item in sec["items"]:
            if item["type"]=="paragraph":
                lines.append(inline_latex(item["text"]) )
            elif item["type"]=="subhead":
                st=re.sub(r"^[A-Z]\.\s*","",item["text"])
                lines.append(r"\subsection{"+inline_latex(st)+"}")
            elif item["type"]=="equation":
                # Keep display math in one block: blank paragraph lines inside
                # an equation environment are interpreted as paragraph breaks.
                lines.append("\n".join([r"\begin{equation}",item["math"],r"\label{eq:"+item["name"]+"}",r"\end{equation}"]))
            elif item["type"]=="figure":
                env="figure*" if item["wide"] else "figure"
                width=r"\textwidth" if item["wide"] else r"\columnwidth"
                lines.extend([r"\begin{"+env+r"}[!htbp]",r"\centering",r"\includegraphics[width="+width+r"]{figures/"+item["name"]+".pdf}",r"\caption{"+inline_latex(item["caption"])+"}",r"\label{fig:"+item["name"]+"}",r"\end{"+env+"}"])
            elif item["type"]=="table":
                lines.append(r"\input{tables/"+item["name"]+".tex}")
        dest=PAPER/"sections"/(fname+".tex")
        dest.write_text("\n\n".join(lines)+"\n",encoding="utf-8")
        file_names.append(fname)
    # Find the separate index terms block for the IEEE front matter.
    kw=next(s for s in sections if s.get("special")=="keywords")
    keyword_text=" ".join(i["text"] for i in kw["items"] if i["type"]=="paragraph")
    author=r"\author{\IEEEauthorblockN{Lê Bá Phong -- 11247339}\IEEEauthorblockA{Faculty of Data Science and Artificial Intelligence\\National Economics University\\Lecturer: Ngô Thái Hòa}}"
    title="Skill Demand and Experience-Level Differences in Vietnam's IT Job Market: An Empirical Analysis of Job Advertisements"
    main=[r"\documentclass[conference]{IEEEtran}",r"\usepackage{fontspec}",r"\setmainfont{Times New Roman}",r"\setmonofont{Consolas}",r"\usepackage{cite}",r"\usepackage{graphicx}",r"\usepackage{booktabs}",r"\usepackage{tabularx}",r"\usepackage{url}",r"\usepackage{amsmath}",r"\usepackage{dblfloatfix}",r"\title{"+latex_escape(title)+"}",author,r"\begin{document}",r"\maketitle",r"\begin{abstract}",r"\input{sections/abstract}",r"\end{abstract}",r"\begin{IEEEkeywords}",inline_latex(keyword_text),r"\end{IEEEkeywords}"]
    for fname in file_names:
        if fname!="abstract": main.append(r"\input{sections/"+fname+"}")
    main += [r"\bibliographystyle{IEEEtran}",r"\bibliography{references}",r"\end{document}"]
    (PAPER/"main.tex").write_text("\n".join(main)+"\n",encoding="utf-8")
    (PAPER/"references.bib").write_text(REF_BIB,encoding="utf-8")
    compiled = compile_with_latexmk() or compile_with_xelatex()
    if not compiled:
        make_pdf(sections,tables)
    clean_tex_build_artifacts()
    print(OUT_PDF)


if __name__=="__main__":
    build()
