"""Safe parsing of VietJobs technical-skill values."""

from __future__ import annotations

import re
from collections.abc import Iterable
from typing import Any

import pandas as pd

from .validation import safe_parse_serialized


_SKILL_KEYS = {"skill", "name", "label", "technical_skill", "technical_skills", "value"}


def _flatten_skill_items(value: Any) -> list[str]:
    if isinstance(value, str):
        label = re.sub(r"\s+", " ", value).strip()
        return [label] if label else []
    if isinstance(value, dict):
        selected = [v for key, v in value.items() if str(key).casefold() in _SKILL_KEYS]
        values: Iterable[Any] = selected if selected else value.values()
        return [label for item in values for label in _flatten_skill_items(item)]
    if isinstance(value, (list, tuple, set)):
        return [label for item in value for label in _flatten_skill_items(item)]
    return []


def parse_skill_field(value: Any) -> tuple[list[str], str]:
    """Return skill labels and a representation status, without using eval."""
    if not isinstance(value, (list, tuple, dict, set)):
        try:
            if pd.isna(value):
                return [], "missing"
        except (TypeError, ValueError):
            pass
    parsed, method = safe_parse_serialized(value)
    if isinstance(parsed, (list, tuple, dict, set)):
        skills = _flatten_skill_items(parsed)
        if not skills:
            return [], "empty_container"
        return skills, f"{method}_container"
    if isinstance(parsed, str):
        pieces = [part.strip() for part in re.split(r"[\n;|•]+", parsed) if part.strip()]
        if len(pieces) == 1 and "," in pieces[0]:
            pieces = [part.strip() for part in pieces[0].split(",") if part.strip()]
        return pieces, "plain_text_delimited" if len(pieces) > 1 else "plain_text_single"
    return [], "unsupported_value"

