"""Load the team's survey export or the synthetic development fixture."""

from pathlib import Path

import pandas as pd

FIXTURE_PATH = Path(__file__).resolve().parents[1] / "data/fixtures/synthetic_survey.csv"
SUPPORTED_YEARS = (2023, 2024, 2025)
WORK_ARRANGEMENTS = ("Remote", "Hybrid/Flexible", "In Person")
COMPENSATION_COLUMN = "annual_compensation_2025_usd"
COLUMNS = (
    "year", "response_id", "country", "region", "role", "experience_band",
    "work_arrangement", COMPENSATION_COLUMN, "ai_adoption",
)


def load_survey(path: Path) -> pd.DataFrame:
    """Read the provisional export, preserving missing chart-specific responses."""
    rows = pd.read_csv(path, dtype={"response_id": "string"})
    missing = set(COLUMNS).difference(rows.columns)
    if missing:
        raise ValueError(f"Missing CSV columns: {', '.join(sorted(missing))}")
    rows["year"] = pd.to_numeric(rows["year"], errors="coerce")
    return rows.loc[rows["year"].isin(SUPPORTED_YEARS)].copy()
