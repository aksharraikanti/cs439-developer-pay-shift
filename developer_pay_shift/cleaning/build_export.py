"""Build data/cleaned/survey_2023_2025.csv from the raw Stack Overflow downloads.

Owner: Wankyu.

    python -m developer_pay_shift.cleaning.build_export

Reads local or official archived survey files for 2023-2025, keeps professional developers,
maps every field to the README's CSV contract, and prints a per-year summary
(rows kept, valid answers per column, unmapped answers) for the cleaning log.
"""

import argparse
import sys
from pathlib import Path
from shutil import copyfileobj
from tempfile import TemporaryDirectory
from urllib.request import urlopen

import pandas as pd

from ..data import COLUMNS, COMPENSATION_COLUMN, SUPPORTED_YEARS
from . import geography, provisional_fields, role_experience
from .compensation import RAW_COMPENSATION_COLUMN, adjust_compensation
from .work_arrangement import map_work_arrangement, unmapped_answers

REPO_ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = REPO_ROOT / "data/raw"
EXPORT_PATH = REPO_ROOT / "data/cleaned/survey_2023_2025.csv"
ARCHIVE_URL = "https://media.githubusercontent.com/media/StackExchange/Survey/main/packages/archive"

PROFESSIONAL = "I am a developer by profession"
RAW_COLUMNS = (
    "ResponseId", "MainBranch", "Country", "DevType", "WorkExp", "RemoteWork",
    "AISelect", RAW_COMPENSATION_COLUMN,
)


def read_raw_year(raw_dir: Path, year: int) -> pd.DataFrame:
    path = raw_dir / str(year) / "results.csv"
    if not path.exists():
        raise FileNotFoundError(f"Missing raw survey file: {path}")
    return pd.read_csv(path, usecols=lambda c: c in RAW_COLUMNS, dtype=str)


def download_raw_year(year: int) -> pd.DataFrame:
    """Read one archived survey using a temporary file removed after parsing."""
    url = f"{ARCHIVE_URL}/{year}/results.csv"
    print(f"Downloading the {year} survey...", file=sys.stderr, flush=True)
    with TemporaryDirectory() as directory:
        raw_dir = Path(directory)
        path = raw_dir / str(year) / "results.csv"
        path.parent.mkdir()
        try:
            with urlopen(url, timeout=60) as response, path.open("wb") as output:
                copyfileobj(response, output)
                expected_size = response.headers.get("Content-Length")
                if expected_size is not None and output.tell() != int(expected_size):
                    raise OSError("Incomplete download")
            print(f"Download complete. Reading the {year} survey...", file=sys.stderr, flush=True)
            return read_raw_year(raw_dir, year)
        except (OSError, ValueError) as error:
            raise OSError(f"Could not read the {year} survey from {url}: {error}") from error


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
        COMPENSATION_COLUMN: adjust_compensation(raw[RAW_COMPENSATION_COLUMN], year),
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


def build_export(
    raw_dir: Path = RAW_DIR, years=SUPPORTED_YEARS, *, download: bool = False
) -> tuple[pd.DataFrame, str]:
    frames, report = [], []
    for year in years:
        raw = download_raw_year(year) if download else read_raw_year(raw_dir, year)
        cleaned = clean_year(year, raw)
        frames.append(cleaned)
        report.append(summarize(year, raw, cleaned))
    export = pd.concat(frames, ignore_index=True)
    if export.duplicated(["year", "response_id"]).any():
        raise ValueError("Duplicate (year, response_id) pairs in the export")
    return export, "\n".join(report)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--raw-dir", type=Path, default=RAW_DIR)
    source.add_argument("--download", action="store_true",
                        help="Fetch the official surveys without keeping raw CSVs")
    parser.add_argument("--output", type=Path, default=EXPORT_PATH)
    args = parser.parse_args(argv)

    try:
        export, report = build_export(args.raw_dir, download=args.download)
        print(f"Writing the cleaned CSV to {args.output}...", file=sys.stderr, flush=True)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        export.to_csv(args.output, index=False, encoding="utf-8")
    except OSError as error:
        parser.exit(1, f"{error}\n")
    print(report)
    print(f"\nWrote {len(export):,} rows to {args.output}")
    print("Note: role, experience, and AI-use mappings are provisional.")


if __name__ == "__main__":
    main()
