# The Developer Pay Shift

Purdue CS 43900 team project on developer compensation, work arrangement, and AI-tool use in the 2023–2025 Stack Overflow Developer Survey.

## Setup

Accept your GitHub collaborator invitation, then clone with your own GitHub credentials. These commands use Python 3.12 and a POSIX shell.

```sh
git clone https://github.com/aksharraikanti/cs439-developer-pay-shift.git
cd cs439-developer-pay-shift
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m developer_pay_shift
python -m unittest discover -s tests -v
```

The app opens on Trends with median compensation by work arrangement and survey
year, work-arrangement shares, and the role × experience heatmap. Country or region,
role, experience, year range, and minimum valid responses now update a shared
cohort across both tabs. Switch to Cohort Details for compensation box plots and
AI-adoption shares for the selected year. The default input is synthetic
development data. The compensation trends chart shows medians and the middle 50% of valid pay. Counts under each year follow the legend order. A vertical interval remains visible for an isolated year. Groups below the minimum leave a gap.

To fetch the official 2023–2025 surveys, build the cleaned CSV, and open it:

```sh
python -m developer_pay_shift --download
python -m developer_pay_shift --csv data/cleaned/survey_2023_2025.csv
```

The download requires internet access and uses temporary storage for the raw files.
Once built, the cleaned CSV can be opened offline. To rebuild with local raw files,
run `python -m developer_pay_shift.cleaning.build_export`. If Python on macOS
cannot find its certificate bundle, run the download with
`SSL_CERT_FILE=/etc/ssl/cert.pem python -m developer_pay_shift --download`.

The export includes annual compensation in inflation-adjusted 2025 USD. See the
[data dictionary](docs/data_dictionary.md) for mapping rules and coverage.

The test suite uses Qt's offscreen backend by default. To run the GUI tests on the macOS desktop backend:

```sh
QT_QPA_PLATFORM=cocoa python -m unittest discover -s tests -p test_window.py -v
```

## Team workflow

Create a branch from the latest `main`, use your local `.venv`, and open a PR into `main` when your change is ready to review.

```sh
git switch main
git pull --ff-only
git switch -c your-name/short-feature
# Commit your changes and run the relevant tests.
git push -u origin HEAD
```

| Tab | Owner | Module in `developer_pay_shift/charts/` |
| --- | --- | --- |
| Trends | Sourav | `compensation_trends.py` |
| Trends | Wankyu | `work_arrangement_shares.py` |
| Trends | Veer | `role_experience_heatmap.py` |
| Cohort Details | Akshar | `compensation_boxplots.py` |
| Cohort Details | Lama | `ai_adoption_bars.py` |

Akshar owns the window layout and placement of controls. Veer owns shared filter state, filtering, and redraw wiring. Sourav owns the common compensation field. Wankyu owns work-arrangement mapping and assembles the cleaned export and data dictionary. Lama owns AI adoption mapping and coordinates the reports. See the [revised work split](https://docs.google.com/document/d/1oR7rQBKovfzlsuNShxaO-nilSP-4IWKsFeJ3fDZqxFo/edit?tab=t.0#heading=h.wu9nzsfq1o0f).

## Data

- For offline builds, put the [official Stack Overflow downloads](https://github.com/StackExchange/Survey/tree/main/packages/archive) under `data/raw/<year>/`, for example `data/raw/2025/results.csv`.
- The cleaned export `data/cleaned/survey_2023_2025.csv` (154,911 rows) is included in the repository, so the app runs on the real data after cloning. Raw survey files stay local and are ignored by Git. The export is derived from the Stack Overflow Developer Survey 2023–2025, licensed under ODbL 1.0.
- `data/fixtures/synthetic_survey.csv` contains invented responses and pay values for development. Its counts and distributions are for testing.

### Shared cohort filtering

`developer_pay_shift.filters` provides `FilterState` and `filter_cohort(rows, state)`.
Defaults select all pilot years and all categories. Use a country **or** a region,
and optional role and experience-band selections, with the exact export labels.
The function returns a copy and retains responses missing chart-specific fields.
Each renderer applies `state.min_sample_size` to its own valid-response counts.

```python
from developer_pay_shift.filters import FilterState, filter_cohort

state = FilterState(year_range=(2024, 2025), country="United States", role="Full-stack")
cohort = filter_cohort(rows, state)
# The shared controller passes this cohort, state.year_range and
# state.min_sample_size to window.set_cohort(...).
```

`connect_shared_filters()` in `developer_pay_shift/filter_controls.py` populates
and connects the controls once at app startup. `window.filter_state` records the
current common selection. The window keeps a valid details year or selects the
latest supported year in range, and displays a gap message when none is supported.
A reversed year range returns an empty cohort; `None` means no category filter.

### CSV and renderer contract

The cleaned export and app share these columns. The data dictionary records which category mappings still need team agreement. One row represents one response. `year` plus `response_id` identifies it.

| Column | Expected value |
| --- | --- |
| `year`, `response_id` | Survey year (2023–2025), response ID as text |
| `country`, `region` | Canonical country and region labels from the data dictionary |
| `role`, `experience_band` | Canonical developer role and professional work experience band, for example `Full-stack` and `6–10` |
| `work_arrangement` | `Remote`, `Hybrid/Flexible`, or `In Person` |
| `annual_compensation_2025_usd` | Annual total compensation in inflation-adjusted 2025 USD |
| `ai_adoption` | `Using`, `Planning`, or `No plans` |

Keep missing or unmapped answers blank. Retain rows with valid answers for other charts when a pay, work-arrangement, experience, or AI answer is missing. Apply final compensation cleaning upstream and document the exclusions. Each renderer reports its own valid-response denominator. The proposed minimum is 50.

Implement `render(ax, cohort, context)` in each chart module. The shell supplies one Matplotlib `Axes`, a pandas DataFrame of the shared cohort, and context with the inclusive `year_range`, optional `details_year`, `min_sample_size`, and `compensation_units`. Trends receives the cohort across the selected range. Cohort Details receives its slice for the selected year. Each renderer draws into the supplied axes, treats the frame as read-only, and can be called repeatedly.

Register the function with `window.set_renderer("your_chart_module", render)`. Clear the supplied axes before each draw. `ChartContext` is defined in `developer_pay_shift/charts/__init__.py`. The shared controller calls `window.set_cohort(filtered_rows, (start_year, end_year), minimum)` after applying its filters. Pass survey years available in the source when creating the window. Empty cohorts still retain a valid details year. Minimum sample size is applied by each chart after its own validity checks.

## Compensation box plot checks

The chart includes finite, positive pay values for the selected survey year and the three canonical work arrangements. The valid count beside each group uses the same values as its box. The box and median use the 25th, 50th, and 75th percentiles with linear interpolation at zero-based rank `(n - 1) × p`. Whiskers extend to the outermost observations within 1.5 IQR of the box. Individual observations beyond those whiskers appear as points. The logarithmic axis displays the full range of positive pay. All quartiles, whiskers and medians are calculated in dollars before display. See the [Matplotlib box plot reference](https://matplotlib.org/3.10.8/api/_as_gen/matplotlib.axes.Axes.boxplot.html) and [NumPy percentile reference](https://numpy.org/doc/2.2/reference/generated/numpy.percentile.html).

### Rerun with the cleaned export

1. Place Wankyu's cleaned export at `data/cleaned/survey_2023_2025.csv` and confirm the compensation field and units with Sourav. Compare the data dictionary with the provisional column names above. Use `--country`, `--full-stack-role`, `--back-end-role`, or `--experience` if the export uses different category labels.
2. From the activated virtual environment, run:

   ```sh
   python -m scripts.check_cleaned_boxplots data/cleaned/survey_2023_2025.csv
   ```

   The check reads the CSV with Python's standard library and independently calculates valid counts and interpolated quartiles for U.S. full-stack developers and U.S. back-end developers with 6–10 years of experience in 2025. It compares these results with the chart's count labels, displayed boxes, and median lines at the default cutoff of 50. Save the printed results for the report. The earlier raw audit's full-stack counts of 765, 570, and 195 are before final cleaning.
3. Launch the app with the cleaned CSV. On Trends, select the United States and full-stack developers, set the range to include 2025, and check the Trends result. Switch to Cohort Details and confirm the controls carry across and the 2025 counts match the audit. Repeat with back-end and 6–10 years and check the resulting availability labels. To verify redraws, change the cohort on Trends again and compare both tabs with the same filter state.

### Verification

The bootstrap's install, run, and test commands passed in a fresh clone with Python 3.12 on macOS. The feature suite checks the synthetic counts, quartiles, whiskers, threshold boundaries, and rerenders. The GUI tests run offscreen and on macOS Cocoa. On the desktop, the normal app entry point opened both tabs at 1140 × 690. The year picker, cutoff changes, and repeated tab switches passed with the fixture.

The rebuilt team CSV contains 154,911 professional responses. The two U.S. cohort checks matched the rendered counts and quartiles, including the suppressed 14-response group. For the presentation slide, demo sequence, and report contribution, see [Akshar’s handoff](docs/final/akshar/demo.md).

### Role × experience heatmap

`developer_pay_shift/charts/role_experience_heatmap.py` provides the initial renderer.
It pools valid positive compensation responses over the selected year range and
shows the median and valid-response count for each role × experience cell. Cells
below `min_sample_size` are masked; missing or unrecognized experience bands are
excluded. Role categories and the adjusted compensation field come from the
shared export, without additional mapping or compensation cleaning in the chart.
The app registers this renderer on Trends and supplies the shared filtered cohort.
Run its checks with `python -m unittest discover -s tests -v`.

### Shared-control progress evidence

See [Veer's progress handoff](docs/progress/veer-progress.md) for the contribution
update, screenshots of the same selection on both tabs, and current limitations.
The integrated tests use the actual heatmap and box-plot renderers with the
synthetic fixture, including empty selections, sample cutoffs and year recovery.
The same controls were also exercised on the rebuilt team export. Current mapping decisions and caveats are recorded in the data dictionary.
