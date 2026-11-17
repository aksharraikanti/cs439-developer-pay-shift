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

On the bootstrap branch, the run command loads the synthetic fixture and prints its size and years.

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

- Put the [official Stack Overflow downloads](https://github.com/StackExchange/Survey/tree/main/packages/archive) under `data/raw/<year>/`, for example `data/raw/2025/results.csv`.
- Put the team export at `data/cleaned/survey_2023_2025.csv`. Both directories are local and ignored by Git. Share the cleaned file through the team's agreed channel.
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
# App wiring will pass this cohort, state.year_range and state.min_sample_size
# to window.set_cohort(...); the window handles the Cohort Details year slice.
```

This module is independent of the pending layout and chart PRs. Connecting the
controls and testing cross-tab redraws are the next integration step. A reversed
year range returns an empty cohort; `None` means no filter for a category.

### Provisional CSV and renderer contract

Confirm these names and category values with the field owners before integrating the first cleaned export. One row represents one response. `year` plus `response_id` identifies it.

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

### Role × experience heatmap

`developer_pay_shift/charts/role_experience_heatmap.py` provides the initial renderer.
It pools valid positive compensation responses over the selected year range and
shows the median and valid-response count for each role × experience cell. Cells
below `min_sample_size` are masked; missing or unrecognized experience bands are
excluded. Role categories and the adjusted compensation field come from the
shared export, without additional mapping or compensation cleaning in the chart.
The renderer is not yet registered with the app or connected to shared controls.
Run its checks with `python -m unittest discover -s tests -v`.
