"""Build editable defence slides from actual pipeline tables and figures."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
NAVY = RGBColor(22, 50, 79)
BLUE = RGBColor(40, 120, 181)
TEAL = RGBColor(42, 157, 143)
GRAY = RGBColor(90, 105, 120)


def build() -> Path:
    report = json.loads((ROOT / "outputs/reports/research_analysis_summary.json").read_text(encoding="utf-8"))
    audit = pd.read_csv(ROOT / "outputs/tables/it_filter_audit.csv").set_index("stage")["row_count"]
    skills = pd.read_csv(ROOT / "outputs/tables/skill_frequency_overall.csv")
    rules = pd.read_csv(ROOT / "outputs/tables/association_rules.csv")
    stats = pd.read_csv(ROOT / "outputs/tables/statistical_tests.csv")
    sig = stats[(stats.test_status == "chi_square") & (stats.p_value_fdr_bh < 0.05)].sort_values("p_value_fdr_bh")
    exp = pd.read_csv(ROOT / "outputs/tables/experience_group_denominators.csv")
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    def slide(title: str, kicker: str = "VIETJOBS • EXPLORATORY ANALYSIS"):
        s = prs.slides.add_slide(blank)
        bg = s.background.fill
        bg.solid(); bg.fore_color.rgb = RGBColor(250, 252, 254)
        shape = s.shapes.add_shape(1, 0, 0, prs.slide_width, Inches(.18))
        shape.fill.solid(); shape.fill.fore_color.rgb = TEAL; shape.line.fill.background()
        tb = s.shapes.add_textbox(Inches(.65), Inches(.32), Inches(12), Inches(.32))
        p = tb.text_frame.paragraphs[0]; p.text = kicker; p.font.size = Pt(10); p.font.bold = True; p.font.color.rgb = TEAL
        tb = s.shapes.add_textbox(Inches(.65), Inches(.72), Inches(12), Inches(.65))
        p = tb.text_frame.paragraphs[0]; p.text = title; p.font.size = Pt(28); p.font.bold = True; p.font.color.rgb = NAVY
        return s

    def text(s, x, y, w, h, lines, size=20, color=NAVY):
        box = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        tf = box.text_frame; tf.word_wrap = True
        tf.margin_left = Inches(.08); tf.margin_right = Inches(.08)
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        for i, line in enumerate(lines):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.text = line; p.font.size = Pt(size); p.font.color.rgb = color
            p.space_after = Pt(12)
        return box

    def image(s, name, x=.65, y=1.65, w=12.0, h=5.25):
        s.shapes.add_picture(str(ROOT / "slides/figures" / f"{name}.png"), Inches(x), Inches(y), width=Inches(w), height=Inches(h))

    s = slide("Technical skills in Vietnam’s IT job ads", "RESEARCH DEFENCE • VIETJOBS DATASET")
    text(s, .8, 2.0, 7.2, 2.2, ["Skill demand, experience levels, and co-occurrence", "Exploratory analysis • 2025 collection period • reproducible Python pipeline"], 25)
    text(s, .8, 4.55, 8.2, .38, ["Lê Bá Phong  -  11247339"], 18, NAVY)
    repo_box = text(s, .8, 5.0, 11.6, .38, ["GitHub: https://github.com/CaMapCon26/data_visualization_final_prj"], 14, BLUE)
    repo_box.text_frame.paragraphs[0].runs[0].hyperlink.address = "https://github.com/CaMapCon26/data_visualization_final_prj"
    text(s, .8, 5.72, 11.4, .7, ["Unit of analysis: one job advertisement   |   Evidence describes posted requirements"], 16, GRAY)

    s = slide("Three questions guide the analysis")
    text(s, .9, 1.75, 11.6, 4.7, ["RQ1  Which technical skills appear most often?", "RQ2  How does skill prevalence vary by required experience?", "RQ3  Which skills are requested together?", "Design principle: report counts, denominators, uncertainty, and scope."], 24)

    s = slide("Dataset and sample selection")
    image(s, "sample_flow", .8, 1.55, 11.7, 5.55)

    s = slide("A reproducible workflow")
    image(s, "research_workflow", .85, 2.0, 11.6, 3.9)
    text(s, 1.0, 6.05, 11.2, .45, ["Rule-based scope • deterministic normalization • job-level prevalence"], 17, GRAY)

    s = slide("How to read the methods")
    text(s, .85, 1.65, 11.6, 4.9, ["Prevalence = distinct ads containing skill ÷ eligible ads", "Chi-square tests compare three experience groups; Cramér’s V gives association magnitude.", "Benjamini–Hochberg adjusts p-values across tests that meet expected-count checks.", "FP-Growth finds frequent itemsets; support = joint share, confidence = conditional share, lift = relative co-occurrence.", "Association is descriptive; it does not show causality."], 19)

    s = slide("RQ1 • Programming and data tools lead")
    image(s, "top_skills", .9, 1.5, 11.6, 5.6)

    s = slide("RQ1 • Role families have different profiles")
    image(s, "role_skill_heatmap", .65, 1.55, 12.0, 5.5)

    s = slide("RQ2 • Experience groups are uneven")
    image(s, "experience_skill_heatmap", .95, 1.48, 8.2, 5.6)
    text(s, 9.3, 2.2, 3.3, 3.9, [f"Entry  n={int(exp.iloc[0].eligible_job_count)}", f"Mid  n={int(exp.iloc[1].eligible_job_count)}", f"Senior  n={int(exp.iloc[2].eligible_job_count)}", f"Eligible skill tests: {int(report['statistical_tests']['chi_square_performed'])}", f"Too sparse: {int(report['statistical_tests']['sparse_not_performed'])}"], 18, GRAY)

    s = slide("RQ2 • Only three adjusted tests pass 0.05")
    lines = [f"{r.skill}: V={r.cramers_v:.3f}, adjusted p={r.p_value_fdr_bh:.3f}" for r in sig.itertuples(index=False)]
    text(s, .95, 1.75, 11.5, 1.8, lines or ["No tests passed the adjusted threshold."], 22, BLUE)
    text(s, .95, 4.15, 11.4, 1.4, ["All three effects are modest (Cramér’s V ≈ 0.13–0.15). Most skills were too sparse for the planned chi-square approximation."], 19, GRAY)

    s = slide("RQ3 • Co-occurrence reveals small skill bundles")
    image(s, "skill_cooccurrence", .9, 1.48, 8.4, 5.55)
    if len(rules):
        r = rules.iloc[0]
        text(s, 9.5, 2.1, 3.0, 3.8, ["Example strongest rule", f"{r.antecedents} → {r.consequents}", f"Count: {int(r.support_count)}", f"Confidence: {r.confidence:.3f}", f"Lift: {r.lift:.2f}", "Minimum support count: 15"], 16, GRAY)

    s = slide("Interpretation and limitations")
    text(s, .9, 1.7, 11.7, 4.9, ["Results represent ads in this dataset, not the whole Vietnamese labor market.", "The IT sample is provisional: 577 ambiguous titles remain in a review queue.", "Role and skill labels are imbalanced; most skill-level tests are sparse.", "Experience thresholds are transparent operational bins, not a universal seniority standard.", "High lift can arise from low counts; rules are not causal or predictive."], 20)

    s = slide("Takeaways and next validation step")
    text(s, .9, 1.75, 11.7, 4.8, [f"Python, Java, and JavaScript lead the {int(report['eligible_skill_jobs'])} skill-bearing provisional IT ads.", "Docker, AWS, and Kubernetes show adjusted differences by experience, with modest effect sizes.", "Frequent combinations suggest tool bundles, but each rule needs validation on more data.", "Next: adjudicate title review rows and verify dataset-specific usage terms."], 22)
    text(s, .9, 6.65, 11.5, .35, ["Questions"], 16, TEAL)

    out = ROOT / "slides/defence_slides.pptx"
    prs.save(out)
    return out


if __name__ == "__main__":
    print(build())
