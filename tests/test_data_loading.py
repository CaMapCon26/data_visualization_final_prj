import json

import pandas as pd

from vietjobs_analysis.data_loading import discover_data_files, load_table
from vietjobs_analysis.validation import safe_parse_serialized


def test_load_csv_and_discover_ignores_metadata(tmp_path):
    (tmp_path / ".cache").mkdir()
    (tmp_path / ".cache" / "hidden.csv").write_text("x\n1\n")
    target = tmp_path / "jobs.csv"
    target.write_text("job_title\nDeveloper\n")
    assert discover_data_files(tmp_path) == [target]
    assert load_table(target).iloc[0, 0] == "Developer"


def test_load_json_array_and_jsonl(tmp_path):
    array = tmp_path / "array.json"
    array.write_text(json.dumps([{"x": 1}, {"x": 2}]))
    lines = tmp_path / "lines.jsonl"
    lines.write_text('{"x":1}\n{"x":2}\n')
    assert load_table(array)["x"].tolist() == [1, 2]
    assert load_table(lines)["x"].tolist() == [1, 2]


def test_safe_container_parsing_never_executes_code():
    parsed, method = safe_parse_serialized("['C++', 'Node.js']")
    assert parsed == ["C++", "Node.js"]
    assert method == "python_literal"
    value, method = safe_parse_serialized("__import__('pathlib').Path('bad').touch()")
    assert isinstance(value, str)
    assert method == "plain_text"

