"""Research figures generated exclusively from pipeline output tables."""

from __future__ import annotations

import shutil
import textwrap
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import networkx as nx
import numpy as np
import pandas as pd
import yaml


PALETTE = {"navy": "#16324F", "blue": "#2878B5", "teal": "#2A9D8F", "orange": "#E76F51", "gray": "#64748B", "light": "#EAF0F5"}


def _save(fig, name: str, root: Path, manifest: list[dict]) -> None:
    paper = root / "outputs/figures/paper"
    slides = root / "outputs/figures/slides"
    paper.mkdir(parents=True, exist_ok=True); slides.mkdir(parents=True, exist_ok=True)
    pdf_path = paper / f"{name}.pdf"
    png_path = slides / f"{name}.png"
    fig.savefig(pdf_path, bbox_inches="tight")
    fig.savefig(png_path, dpi=220, bbox_inches="tight")
    shutil.copy2(pdf_path, root / "paper/figures" / pdf_path.name)
    shutil.copy2(png_path, root / "slides/figures" / png_path.name)
    manifest.extend([{"figure": name, "format": "pdf", "path": str(pdf_path)}, {"figure": name, "format": "png", "path": str(png_path)}])
    plt.close(fig)


def _workflow(root: Path, manifest: list[dict]) -> None:
    fig, ax = plt.subplots(figsize=(13, 3.8))
    ax.set_xlim(0, 13); ax.set_ylim(0, 3.8); ax.axis("off")
    labels = ["Acquire & profile\nsource records", "Explore schema,\nmissingness, EDA", "Deduplicate &\nscreen IT titles", "Parse & normalize\nunique skills", "RQ1/RQ2/RQ3\nanalysis", "Validate, visualize\n& report limits"]
    xs = [0.2, 2.35, 4.5, 6.65, 8.8, 10.95]
    for i, (x, label) in enumerate(zip(xs, labels)):
        box = FancyBboxPatch((x, 1.25), 1.7, 1.1, boxstyle="round,pad=0.08,rounding_size=0.12", facecolor=PALETTE["light"], edgecolor=PALETTE["blue"], linewidth=1.5)
        ax.add_patch(box); ax.text(x + 0.85, 1.8, label, ha="center", va="center", fontsize=8.2, color=PALETTE["navy"])
        if i < len(xs) - 1:
            ax.annotate("", (xs[i + 1] - 0.06, 1.8), (x + 1.76, 1.8), arrowprops={"arrowstyle": "->", "lw": 1.4, "color": PALETTE["gray"]})
    ax.text(6.5, 0.55, "One advertisement is the unit; each normalized skill contributes at most once per job.", ha="center", fontsize=10, color=PALETTE["gray"])
    ax.set_title("Reproducible research workflow", loc="left", fontweight="bold", color=PALETTE["navy"])
    _save(fig, "research_workflow", root, manifest)


def _dataset_eda(root: Path, manifest: list[dict]) -> None:
    missing = pd.read_csv(root / "outputs/tables/missing_values.csv").query("missing_count > 0").sort_values("missing_count")
    profile = __import__("json").loads((root / "outputs/reports/dataset_profile.json").read_text(encoding="utf-8"))
    cats = pd.DataFrame(profile["category_top_values"]).head(10).sort_values("count")
    exps = pd.DataFrame(profile["experience_top_values"]).head(8).sort_values("count")
    locations = pd.DataFrame(profile["location_top_values"]).head(8).sort_values("count")
    fig, axs = plt.subplots(2, 2, figsize=(13, 8.1))
    ax = axs[0, 0]
    bars = ax.barh(missing["column"], missing["missing_count"], color=PALETTE["orange"])
    ax.set_title("Missing cells by field", loc="left", fontweight="bold")
    ax.set_xlabel("Rows missing (of 48,092)")
    for bar, row in zip(bars, missing.itertuples(index=False)):
        ax.text(bar.get_width() + max(missing["missing_count"])*.008, bar.get_y()+bar.get_height()/2, f"{row.missing_pct:.1f}%", va="center", fontsize=8)
    ax.set_xlim(0, missing["missing_count"].max()*1.19)
    ax = axs[0, 1]
    bars = ax.barh([textwrap.fill(str(v), 24) for v in cats["value"]], cats["count"], color=PALETTE["blue"])
    ax.set_title("Most common occupational categories", loc="left", fontweight="bold")
    ax.set_xlabel("Advertisements")
    ax.tick_params(axis="y", labelsize=7)
    ax = axs[1, 0]
    bars = ax.barh(exps["value"].astype(str), exps["count"], color=PALETTE["teal"])
    ax.set_title("Raw experience requirement values", loc="left", fontweight="bold")
    ax.set_xlabel("Advertisements")
    ax.tick_params(axis="y", labelsize=8)
    ax = axs[1, 1]
    bars = ax.barh(locations["value"].astype(str), locations["count"], color=PALETTE["navy"])
    ax.set_title("Most common raw location strings", loc="left", fontweight="bold")
    ax.set_xlabel("Advertisements")
    ax.tick_params(axis="y", labelsize=8)
    for ax in axs.flat:
        ax.grid(axis="x", alpha=.18); ax.set_axisbelow(True)
    fig.suptitle("Dataset exploration: completeness and sample composition", x=.06, ha="left", fontweight="bold", color=PALETTE["navy"], fontsize=15)
    fig.tight_layout(rect=(0, 0, 1, .96))
    _save(fig, "dataset_eda_overview", root, manifest)


def _sample_flow(root: Path, manifest: list[dict]) -> None:
    audit = pd.read_csv(root / "outputs/tables/it_filter_audit.csv")
    counts = dict(zip(audit["stage"], audit["row_count"].astype(int)))
    eligibility = pd.read_csv(root / "outputs/tables/skill_job_eligibility.csv")
    parsed_count = int(eligibility.loc[eligibility["metric"].eq("jobs_with_one_or_more_parsed_skills"), "count"].iloc[0])
    fig, ax = plt.subplots(figsize=(10, 5.8)); ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")
    boxes = [
        (0.35, 4.25, 2.3, 0.85, "Downloaded rows", counts["source_rows"], PALETTE["navy"]),
        (3.85, 4.25, 2.3, 0.85, "After exact deduplication", counts["unique_clean_rows"], PALETTE["blue"]),
        (7.35, 4.25, 2.3, 0.85, "IT category candidates", counts["it_category_candidates_after_dedup"], PALETTE["teal"]),
        (0.7, 1.75, 2.4, 0.95, "Provisional IT sample", counts["provisional_it_jobs"], PALETTE["blue"]),
        (3.8, 1.75, 2.4, 0.95, "Clear non-IT titles", counts["clear_non_it_titles_excluded"], PALETTE["orange"]),
        (6.9, 1.75, 2.4, 0.95, "Title review queue", counts["titles_pending_manual_review"], PALETTE["gray"]),
    ]
    for x, y, w, h, title, count, color in boxes:
        box = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.06", facecolor="white", edgecolor=color, linewidth=2)
        ax.add_patch(box); ax.text(x+w/2, y+0.61, title, ha="center", fontsize=9, color=color); ax.text(x+w/2, y+0.25, f"n = {count:,}", ha="center", fontsize=13, fontweight="bold", color=PALETTE["navy"])
    for start, end in [((2.7,4.67),(3.75,4.67)), ((6.2,4.67),(7.25,4.67)), ((8.5,4.15),(1.9,2.85)), ((8.5,4.15),(5,2.85)), ((8.5,4.15),(8.1,2.85))]:
        ax.annotate("", end, start, arrowprops={"arrowstyle": "->", "lw": 1.5, "color": PALETTE["gray"]})
    ax.text(1.9, 1.15, f"Jobs with one or more parsed skills: {parsed_count:,}", ha="center", fontsize=9, color=PALETTE["navy"])
    ax.text(5, 0.65, "The 577 review rows are excluded from the provisional main sample; category-only filtering was not used as the final IT rule.", ha="center", fontsize=9, color=PALETTE["gray"])
    ax.set_title("Observed sample flow (exact duplicate policy; title-screening decisions)", loc="left", fontweight="bold", color=PALETTE["navy"])
    _save(fig, "sample_flow", root, manifest)


def _top_skills(overall: pd.DataFrame, count: int, root: Path, manifest: list[dict]) -> None:
    top = overall.head(count).sort_values("prevalence_pct")
    fig, ax = plt.subplots(figsize=(8.6, 6.5))
    bars = ax.barh(top["normalized_skill"], top["prevalence_pct"], color=PALETTE["blue"])
    for bar, row in zip(bars, top.itertuples(index=False)):
        ax.text(bar.get_width() + 0.25, bar.get_y() + bar.get_height()/2, f"{row.prevalence_pct:.1f}%  ({row.job_count}/{row.eligible_job_count})", va="center", fontsize=8)
    ax.set_xlim(0, float(top["prevalence_pct"].max()) + 5.5)
    ax.set_xlabel("Share of skill-eligible provisional IT jobs (%)")
    ax.set_title("Most requested technical skills", loc="left", fontweight="bold", color=PALETTE["navy"])
    ax.grid(axis="x", alpha=0.2); ax.set_axisbelow(True); fig.tight_layout()
    _save(fig, "top_skills", root, manifest)


def _heatmap(matrix: pd.DataFrame, title: str, colorbar_label: str, name: str, root: Path, manifest: list[dict], figsize: tuple[float, float]) -> None:
    fig, ax = plt.subplots(figsize=figsize)
    values = matrix.to_numpy(dtype=float)
    masked = np.ma.masked_invalid(values)
    image = ax.imshow(masked, aspect="auto", interpolation="nearest", cmap="YlGnBu")
    ax.set_xticks(np.arange(len(matrix.columns)), labels=[str(x) for x in matrix.columns], rotation=35, ha="right")
    ax.set_yticks(np.arange(len(matrix.index)), labels=[str(x) for x in matrix.index])
    ax.set_title(title, loc="left", fontweight="bold", color=PALETTE["navy"])
    fig.colorbar(image, ax=ax, label=colorbar_label, shrink=0.8)
    fig.tight_layout()
    _save(fig, name, root, manifest)


def _cooccurrence_network(pairs: pd.DataFrame, root: Path, manifest: list[dict]) -> None:
    selected = pairs.head(18)
    fig, ax = plt.subplots(figsize=(9, 7))
    ax.axis("off")
    ax.set_title("Frequent skill co-occurrences (edge labels show lift)", loc="left", fontweight="bold", color=PALETTE["navy"])
    if selected.empty:
        ax.text(0.5, 0.5, "No skill pairs met the configured support threshold.", ha="center", va="center", transform=ax.transAxes)
    else:
        selected = selected.head(12)
        graph = nx.Graph()
        for row in selected.itertuples(index=False):
            graph.add_edge(row.skill_a, row.skill_b, support_count=int(row.support_count), lift=float(row.lift))
        components = sorted(nx.connected_components(graph), key=lambda nodes: (-len(nodes), sorted(nodes)))
        positions = {}
        for idx, nodes in enumerate(components):
            subgraph = graph.subgraph(nodes).copy()
            center = ((idx % 2) * 2.5 - 1.25, (idx // 2) * -2.4 + 1.2)
            local = nx.spring_layout(subgraph, seed=2026, weight="support_count", k=1.25, iterations=120, scale=0.9, center=center)
            positions.update(local)
        counts = dict(graph.degree(weight="support_count"))
        sizes = [1100 + 8 * counts[node] for node in graph.nodes]
        max_count = max(int(row.support_count) for row in selected.itertuples(index=False))
        widths = [1.0 + 2.6 * graph[u][v]["support_count"] / max_count for u, v in graph.edges]
        nx.draw_networkx_edges(graph, positions, width=widths, alpha=0.6, edge_color=PALETTE["teal"], ax=ax)
        nx.draw_networkx_nodes(graph, positions, node_size=sizes, node_color="#DDEAF3", edgecolors=PALETTE["blue"], linewidths=1.3, ax=ax)
        nx.draw_networkx_labels(graph, positions, font_size=7, font_color=PALETTE["navy"], font_weight="bold", ax=ax)
        nx.draw_networkx_edge_labels(graph, positions, edge_labels={(u,v): f"{graph[u][v]['lift']:.1f}" for u,v in graph.edges}, font_size=7, font_color=PALETTE["navy"], bbox={"alpha": 0.8, "color": "white", "pad": 0.2}, ax=ax)
        ax.text(0.02, 0.02, "Top 12 frequent pairs; edge width tracks pair count, labels show lift. Minimum support is in configs/project.yaml.", transform=ax.transAxes, fontsize=8, color=PALETTE["gray"])
    fig.tight_layout()
    _save(fig, "skill_cooccurrence", root, manifest)


def generate_figures(jobs: pd.DataFrame, pairs: pd.DataFrame, analysis: dict, config_path: Path, root: Path) -> pd.DataFrame:
    config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    top_count = int(config.get("analysis", {}).get("top_skill_count", 20))
    manifest: list[dict] = []
    _workflow(root, manifest)
    _sample_flow(root, manifest)
    _dataset_eda(root, manifest)
    overall = analysis["frequencies"]["overall"]
    by_role = analysis["frequencies"]["by_role"]
    by_exp = analysis["frequencies"]["by_experience"]
    _top_skills(overall, top_count, root, manifest)
    top_skills = overall.head(min(15, top_count))["normalized_skill"].tolist()
    role_matrix = by_role.loc[by_role["normalized_skill"].isin(top_skills)].pivot(index="role_family", columns="normalized_skill", values="prevalence_pct").reindex(columns=top_skills)
    role_matrix = role_matrix.sort_index()
    _heatmap(role_matrix, "Role family × top skill prevalence", "Jobs within role family (%)", "role_skill_heatmap", root, manifest, (11, max(4.5, 0.5*len(role_matrix.index)+2.5)))
    exp_matrix = by_exp.loc[by_exp["normalized_skill"].isin(top_skills) & by_exp["experience_group"].isin(["Entry-level", "Mid-level", "Senior-level"])].pivot(index="normalized_skill", columns="experience_group", values="prevalence_pct").reindex(index=top_skills, columns=["Entry-level", "Mid-level", "Senior-level"])
    exp_denoms = analysis["frequencies"]["experience_denominators"].set_index("experience_group")["eligible_job_count"]
    exp_matrix.columns = [f"{group}\n(n={int(exp_denoms[group]):,})" for group in exp_matrix.columns]
    _heatmap(exp_matrix, "Top skills by experience group", "Jobs within experience group (%)", "experience_skill_heatmap", root, manifest, (8.5, max(5.5, 0.35*len(exp_matrix.index)+2.5)))
    _cooccurrence_network(analysis["association"]["cooccurrence_pairs"], root, manifest)
    out = pd.DataFrame(manifest)
    out.to_csv(root / "outputs/tables/figure_manifest.csv", index=False, encoding="utf-8-sig")
    return out

