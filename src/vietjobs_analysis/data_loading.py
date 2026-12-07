"""Dataset acquisition and tabular file loading."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Iterable

import pandas as pd

SUPPORTED_SUFFIXES = {".csv", ".parquet", ".json", ".jsonl", ".ndjson"}
DATASET_REPO = "dinhieufam/VietJobs"


def discover_data_files(directory: Path) -> list[Path]:
    """Find supported dataset files, excluding metadata and cache directories."""
    return sorted(
        p for p in directory.rglob("*")
        if p.is_file()
        and p.suffix.lower() in SUPPORTED_SUFFIXES
        and not any(part.startswith(".") or part.lower() in {".cache", "cache"} for part in p.parts)
    )


def download_dataset(destination: Path) -> list[Path]:
    """Download the dataset using the Hugging Face CLI, then the Python API."""
    destination.mkdir(parents=True, exist_ok=True)
    cli = subprocess.run(
        ["hf", "download", DATASET_REPO, "--repo-type", "dataset", "--local-dir", str(destination)],
        check=False, capture_output=True, text=True,
    )
    files = discover_data_files(destination)
    if cli.returncode == 0 and files:
        return files

    try:
        from datasets import load_dataset  # optional fallback
        dataset = load_dataset(DATASET_REPO)
        saved: list[Path] = []
        for split_name, split in dataset.items():
            target = destination / f"{split_name}.parquet"
            split.to_parquet(str(target))
            saved.append(target)
        if saved:
            return saved
    except ImportError as exc:
        fallback_error = exc
    except Exception as exc:
        fallback_error = exc
    else:
        fallback_error = None

    details = cli.stderr.strip() or cli.stdout.strip() or "Hugging Face CLI returned no diagnostic."
    if "fallback_error" in locals() and fallback_error:
        details += f"; datasets fallback failed: {fallback_error}"

    try:
        from huggingface_hub import HfApi, hf_hub_download
        api = HfApi()
        remote_files = api.list_repo_files(repo_id=DATASET_REPO, repo_type="dataset")
        downloaded: list[Path] = []
        for name in remote_files:
            if Path(name).suffix.lower() in SUPPORTED_SUFFIXES:
                local = hf_hub_download(repo_id=DATASET_REPO, repo_type="dataset", filename=name, local_dir=str(destination))
                downloaded.append(Path(local))
        if downloaded:
            return downloaded
    except Exception as exc:
        details += f"; direct dataset-file fallback failed: {exc}"
    raise RuntimeError(
        "Could not acquire VietJobs via the Hugging Face CLI or datasets fallback. "
        f"Check network access, or manually place a CSV/Parquet/JSON data file in {destination}. Details: {details}"
    )


def load_table(path: Path) -> pd.DataFrame:
    """Load CSV, Parquet, JSON, JSON Lines, or newline-delimited JSON files."""
    suffix = path.suffix.lower()
    if suffix == ".csv":
        return pd.read_csv(path, low_memory=False)
    if suffix == ".parquet":
        return pd.read_parquet(path)
    if suffix in {".jsonl", ".ndjson"}:
        return pd.read_json(path, lines=True)
    if suffix == ".json":
        with path.open(encoding="utf-8") as stream:
            payload = json.load(stream)
        if isinstance(payload, list):
            return pd.DataFrame(payload)
        if isinstance(payload, dict):
            for key in ("data", "records", "rows"):
                if isinstance(payload.get(key), list):
                    return pd.DataFrame(payload[key])
            return pd.DataFrame(payload)
        raise ValueError(f"Expected a JSON object or array in {path}")
    raise ValueError(f"Unsupported data format: {path.suffix}")


def combine_tables(paths: Iterable[Path]) -> pd.DataFrame:
    """Read available source files and concatenate compatible splits."""
    frames = [load_table(path) for path in paths]
    if not frames:
        raise FileNotFoundError("No CSV, Parquet, or JSON dataset files were found.")
    return pd.concat(frames, ignore_index=True, sort=False) if len(frames) > 1 else frames[0]

