"""Build data/cleaned/survey_2023_2025.csv from the raw Stack Overflow downloads.

Owner: Wankyu.

    python -m developer_pay_shift.cleaning.build_export

Reads data/raw/<year>/results.csv for 2023-2025, keeps professional developers,
maps every field to the README's CSV contract, and prints a per-year summary
(rows kept, valid answers per column, unmapped answers) for the cleaning log.
"""

import argparse
from pathlib import Path

import pandas as pd

from ..data import COLUMNS, COMPENSATION_COLUMN, SUPPORTED_YEARS
from . import geography, provisional_fields, role_experience
from .work_arrangement import map_work_arrangement, unmapped_answers

REPO_ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = REPO_ROOT / "data/raw"
EXPORT_PATH = REPO_ROOT / "data/cleaned/survey_2023_2025.csv"

PROFESSIONAL = "I am a developer by profession"
RAW_COLUMNS = (
    "ResponseId", "MainBranch", "Country", "DevType", "WorkExp", "RemoteWork",
    "ConvertedCompYearly", "AISelect",
)


def read_raw_year(raw_dir: Path, year: int) -> pd.DataFrame:
    path = raw_dir / str(year) / "results.csv"
    if not path.exists():
        raise FileNotFoundError(f"Missing raw survey file: {path}")
    return pd.read_csv(path, usecols=lambda c: c in RAW_COLUMNS, dtype=str)


def clean_year(year: int, raw: pd.DataFrame) -> pd.DataFrame:
    """Map one year of raw responses to the export columns."""
    raw = raw.loc[raw["MainBranch"] == PROFESSIONAL].reset_index(drop=True)
    country = geography.canonical_country(raw["Country"])
    cleaned = pd.DataFrame({
        "year": year,
        "response_id": raw["ResponseId"].astype("string"),
        "country": country,
        "region": geography.region_for(country),
        "role": role_experience.map_role(raw["DevType"]),
        "experience_band": role_experience.map_experience_band(raw["WorkExp"]),
        "work_arrangement": map_work_arrangement(raw["RemoteWork"]),
        COMPENSATION_COLUMN: provisional_fields.provisional_compensation(
            raw["ConvertedCompYearly"]
        ),
        "ai_adoption": provisional_fields.provisional_ai_adoption(raw["AISelect"]),
    })
    return cleaned[list(COLUMNS)]


def summarize(year: int, raw: pd.DataFrame, cleaned: pd.DataFrame) -> str:
    lines = [f"{year}: {len(raw):,} responses -> {len(cleaned):,} professional developers"]
    for column in COLUMNS[2:]:
        lines.append(f"    {column:<30} {cleaned[column].notna().sum():>7,} valid")
    professional = raw.loc[raw["MainBranch"] == PROFESSIONAL]
    unmapped_roles = role_experience.unmapped_roles(professional["DevType"])
    lines.append(f"    role answers outside the crosswalk   {unmapped_roles.sum():>7,}")
    unmapped = unmapped_answers(raw["RemoteWork"])
    if unmapped:
        lines.append(f"    UNMAPPED RemoteWork answers: {unmapped}")
    no_region = sorted(set(cleaned.loc[cleaned["region"].isna(), "country"].dropna()))
    if no_region:
        lines.append(f"    Countries without a region: {no_region}")
    return "\n".join(lines)


def build_export(raw_dir: Path = RAW_DIR, years=SUPPORTED_YEARS) -> tuple[pd.DataFrame, str]:
    frames, report = [], []
    for year in years:
        raw = read_raw_year(raw_dir, year)
        cleaned = clean_year(year, raw)
        frames.append(cleaned)
        report.append(summarize(year, raw, cleaned))
    export = pd.concat(frames, ignore_index=True)
    if export.duplicated(["year", "response_id"]).any():
        raise ValueError("Duplicate (year, response_id) pairs in the export")
    return export, "\n".join(report)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--raw-dir", type=Path, default=RAW_DIR)
    parser.add_argument("--output", type=Path, default=EXPORT_PATH)
    args = parser.parse_args()

    export, report = build_export(args.raw_dir)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    export.to_csv(args.output, index=False, encoding="utf-8")
    print(report)
    print(f"\nWrote {len(export):,} rows to {args.output}")
    print("Note: role/experience follow Veer's provisional handoff; pay and AI use"
          " placeholder rules, and pay is nominal USD, not yet inflation-adjusted.")


if __name__ == "__main__":
    main()
