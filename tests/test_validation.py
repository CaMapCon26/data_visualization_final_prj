import pandas as pd
import pytest

from vietjobs_analysis.validation import profile_dataset, validate_unique_columns


def test_profile_counts_missing_and_duplicates(tmp_path):
    data = pd.DataFrame({"category": ["it", "it", None], "technical_skills": ["['SQL']", None, "[]"]})
    result = profile_dataset(data, [])
    assert result["row_count"] == 3
    assert result["duplicate_full_rows"] == 0
    assert result["missing_value_total"] == 2
    assert result["technical_skills"]["representation_counts"]["python_literal"] == 1


def test_duplicate_columns_rejected():
    data = pd.DataFrame([[1, 2]])
    data.columns = ["same", "same"]
    with pytest.raises(ValueError, match="Duplicate column"):
        validate_unique_columns(data)

