"""Validate that required Olist raw CSV files exist before transformation."""

from pathlib import Path
import pandas as pd

from config import RAW_DATA_DIR, REQUIRED_RAW_FILES, ensure_directories


def validate_required_files(raw_dir: Path = RAW_DATA_DIR) -> None:
    """Raise an error if required source files are missing or empty."""
    ensure_directories()
    missing_files = []
    empty_files = []

    for filename in REQUIRED_RAW_FILES:
        file_path = raw_dir / filename
        if not file_path.exists():
            missing_files.append(filename)
            continue

        if file_path.stat().st_size == 0:
            empty_files.append(filename)
            continue

        # Read a tiny sample to ensure the file is parseable.
        try:
            pd.read_csv(file_path, nrows=5)
        except Exception as exc:  # noqa: BLE001
            raise ValueError(f"File exists but cannot be read as CSV: {filename}. Error: {exc}") from exc

    if missing_files:
        raise FileNotFoundError(
            "Missing required raw files in data/raw/: " + ", ".join(missing_files)
        )

    if empty_files:
        raise ValueError("These raw files are empty: " + ", ".join(empty_files))

    print("Raw data validation passed. All required Kaggle files are available.")


if __name__ == "__main__":
    validate_required_files()
