"""Explicit year-based mapping for the observed experience requirement values."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import pandas as pd
import yaml


ENTRY_MAX_YEARS = 1.0
MID_MAX_YEARS = 3.0


@dataclass(frozen=True)
class ExperienceMapping:
    group: str
    rule: str
    years: float | None


def load_experience_thresholds(config_path: Path) -> tuple[float, float]:
    config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    mapping = config.get("experience_mapping", {})
    entry = float(mapping.get("entry_max_years", ENTRY_MAX_YEARS))
    mid = float(mapping.get("mid_max_years", MID_MAX_YEARS))
    if entry < 0 or mid <= entry:
        raise ValueError("Experience thresholds must satisfy 0 <= entry_max_years < mid_max_years.")
    return entry, mid


def map_experience(value: object, entry_max_years: float = ENTRY_MAX_YEARS, mid_max_years: float = MID_MAX_YEARS) -> ExperienceMapping:
    """Map exact source expressions using Entry <=1y, Mid >1-3y, Senior >3y."""
    if pd.isna(value):
        return ExperienceMapping("Unknown", "missing_raw_value", None)
    raw = str(value).strip().casefold()
    if raw in {"không yêu cầu", "no experience required", "không cần kinh nghiệm"}:
        return ExperienceMapping("Entry-level", "no_experience_required", 0.0)
    match = re.fullmatch(r"(\d+)\s*(tháng|năm)", raw)
    if not match:
        return ExperienceMapping("Unknown", "unrecognized_source_value", None)
    amount = int(match.group(1))
    years = amount / 12 if match.group(2) == "tháng" else float(amount)
    if years <= entry_max_years:
        return ExperienceMapping("Entry-level", "<=1_year", years)
    if years <= mid_max_years:
        return ExperienceMapping("Mid-level", ">1_to_3_years", years)
    return ExperienceMapping("Senior-level", ">3_years", years)


def mapping_table(raw_counts: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for row in raw_counts.itertuples(index=False):
        result = map_experience(row.experience_raw)
        rows.append({"experience_raw": row.experience_raw, "job_count": int(row.job_count), "experience_group": result.group, "years_equivalent": result.years, "mapping_rule": result.rule})
    return pd.DataFrame(rows)

