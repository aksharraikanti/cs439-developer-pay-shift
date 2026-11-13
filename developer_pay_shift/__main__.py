"""Check that the development dataset can be loaded."""

from .data import FIXTURE_PATH, load_survey


def main() -> None:
    rows = load_survey(FIXTURE_PATH)
    years = ", ".join(str(year) for year in sorted(rows["year"].unique()))
    print(f"Synthetic survey fixture loaded ({len(rows)} rows, survey years {years}).")


if __name__ == "__main__":
    main()
