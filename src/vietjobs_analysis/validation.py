"""Schema profiling and quality checks for the raw dataset."""

from __future__ import annotations

import ast
import json
import hashlib
import platform
from pathlib import Path
from typing import Any

import pandas as pd


def safe_parse_serialized(value: Any) -> tuple[Any, str]:
    """Parse JSON/Python-literal containers without executing arbitrary code."""
    if not isinstance(value, str):
        try:
            if pd.isna(value):
                return None, "missing"
        except (TypeError, ValueError):
            pass
        return value, "native"
    text = value.strip()
    if not text:
        return None, "empty"
    for parser_name, parser in (("json", json.loads), ("python_literal", ast.literal_eval)):
        try:
            result = parser(text)
            if isinstance(result, (list, tuple, dict)):
                return result, parser_name
        except (ValueError, SyntaxError, TypeError, json.JSONDecodeError):
            continue
    return value, "plain_text"


def _counts(frame: pd.DataFrame, column: str, limit: int = 100) -> list[dict[str, Any]]:
    if column not in frame.columns:
        return []
    values = frame[column].value_counts(dropna=False).head(limit)
    return [{"value": None if pd.isna(value) else str(value), "count": int(count)} for value, count in values.items()]


def profile_dataset(frame: pd.DataFrame, files: list[Path]) -> dict[str, Any]:
    """Create a data profile using only observed source rows and values."""
    missing = frame.isna().sum()
    id_columns = [c for c in frame.columns if c.lower() in {"id", "job_id", "jobid", "listing_id", "advertisement_id"} or c.lower().endswith("_id")]
    likely_ids = {c: {"distinct_non_null": int(frame[c].nunique(dropna=True)), "duplicate_non_null_rows": int(frame[c].duplicated(keep=False).sum() - frame[c].isna().sum())} for c in id_columns}
    skill_column = next((c for c in frame.columns if c.lower() == "technical_skills"), None)
    skill_parseability: dict[str, Any] | None = None
    skill_samples: list[str] = []
    if skill_column:
        parsed = frame[skill_column].map(safe_parse_serialized)
        representation = parsed.map(lambda item: item[1]).value_counts().to_dict()
        nonmissing = int(frame[skill_column].notna().sum())
        skill_parseability = {
            "column": skill_column,
            "non_missing_values": nonmissing,
            "representation_counts": {str(k): int(v) for k, v in representation.items()},
            "parseable_container_count": int(sum(v for k, v in representation.items() if k in {"json", "python_literal", "native"})),
        }
        skill_samples = [str(v)[:500] for v in frame[skill_column].dropna().head(5).tolist()]
    it_category = "công_nghệ_thông_tin_kỹ_thuật_số"
    it_rows = frame.loc[frame.get("category", pd.Series(index=frame.index, dtype=object)).eq(it_category)] if "category" in frame else frame.iloc[0:0]
    adjacent_category = "kỹ_thuật_điện_điện_tử_viễn_thông"
    adjacent_rows = frame.loc[frame.get("category", pd.Series(index=frame.index, dtype=object)).eq(adjacent_category)] if "category" in frame else frame.iloc[0:0]
    file_records = []
    for path in files:
        hasher = hashlib.sha256()
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                hasher.update(chunk)
        digest = hasher.hexdigest()
        file_records.append({"name": path.name, "relative_path": str(path), "format": path.suffix.lower().lstrip("."), "size_bytes": path.stat().st_size, "sha256": digest})
    return {
        "source": "https://huggingface.co/datasets/dinhieufam/VietJobs",
        "dataset_license_status": "No separate dataset-specific license/usage terms were verified in the dataset listing; the GitHub repository describes its code repository as MIT, which is not assumed to license the dataset.",
        "retrieval_date": pd.Timestamp.now(tz="UTC").date().isoformat(),
        "published_approximate_row_count": 48092,
        "difference_from_published_approximate_row_count": int(len(frame) - 48092),
        "published_description": f"The published dataset description reports approximately 48,092 postings. The downloaded version has {len(frame):,} rows (difference from that approximate figure: {len(frame) - 48092:+,}); this is a comparison note, not a validation target.",
        "files": file_records,
        "python_version": platform.python_version(),
        "pandas_version": pd.__version__,
        "row_count": int(len(frame)),
        "column_count": int(frame.shape[1]),
        "columns": [{"name": c, "dtype": str(frame[c].dtype)} for c in frame.columns],
        "missing_value_total": int(missing.sum()),
        "missing_values": [{"column": c, "missing_count": int(n), "missing_pct": float(n / len(frame) * 100 if len(frame) else 0)} for c, n in missing.items()],
        "duplicate_full_rows": int(frame.duplicated().sum()),
        "duplicate_full_rows_in_it_category": int(it_rows.duplicated().sum()),
        "it_category_candidate_rows": int(len(it_rows)),
        "it_category_candidate_rows_after_exact_duplicate_removal": int(len(it_rows.drop_duplicates())),
        "it_category_missing_technical_skills": int(it_rows[skill_column].isna().sum()) if skill_column else None,
        "it_category_missing_technical_skills_after_exact_dedup": int(it_rows.drop_duplicates()[skill_column].isna().sum()) if skill_column else None,
        "it_category_top_titles": _counts(it_rows, "job_title", 25),
        "adjacent_category": adjacent_category,
        "adjacent_category_candidate_rows": int(len(adjacent_rows)),
        "adjacent_category_top_titles": _counts(adjacent_rows, "job_title", 15),
        "likely_identifier_columns": likely_ids,
        "category_top_values": _counts(frame, "category"),
        "experience_top_values": _counts(frame, "experience_required"),
        "location_top_values": _counts(frame, "location"),
        "technical_skills": skill_parseability,
        "technical_skills_samples": skill_samples,
    }


def validate_unique_columns(frame: pd.DataFrame) -> None:
    if not frame.columns.is_unique:
        repeated = frame.columns[frame.columns.duplicated()].tolist()
        raise ValueError(f"Duplicate column names: {repeated}")

