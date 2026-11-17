# Veer's progress handoff — November 17, 2026

## Contribution update for Lama

I implemented the role × experience heatmap and shared filter state/function, then connected my heatmap and Akshar's existing box plots to the same country/region, role, experience, year-range, and sample-size controls. The integrated suite passes 26 tests, including changing the same selection across both tabs, valid-year retention/fallback, empty selections, missing salary values, and cutoff redraws. The current app demo uses synthetic data; final category mappings and real-data validation are still pending the team's cleaned CSV and checked compensation field.

## Screenshots

These are offscreen captures of the actual PyQt app using **invented development data**, not findings from the Stack Overflow survey. Both screenshots use the same country (United States), role (Full-stack), all experience bands, and 2023–2025 range. Minimum N is set to **10 for this small synthetic demo**, rather than the default 50. Trends receives 224 fixture rows across the range; Cohort Details receives the 88 fixture rows in the selected year, 2025. Individual chart counts exclude missing/invalid responses.

![Trends tab with shared controls and the heatmap](trends-shared-controls.png)

![Cohort Details tab preserving the selection and displaying Akshar's box plots](details-shared-controls.png)

## Checks completed

- Full suite: `QT_QPA_PLATFORM=offscreen python -m unittest discover -s tests -v` — 26 passed with the pinned dependencies.
- Real heatmap and box-plot renderers receive the identical filtered cohort, with the details renderer receiving its single-year slice.
- Country versus region selection, combined role/experience/year filters, sample-minimum changes, and changing controls from either tab.
- Empty selection and reset; retaining missing pay for charts that do not require pay.
- Details-year retention, latest-year fallback, unsupported/reversed range and recovery.
- Readable screenshots reviewed at the normal 1140 × 690 window size. Other owners' unconnected charts remain visibly pending.

## Scope and remaining work

This completes Veer's planned prototype and shared-control integration for the progress milestone, using synthetic data. It does not complete the final project or certify the real-data mappings. Do not report the fixture values as survey results.

The integration branch includes the existing commits from PRs #1 (Veer's heatmap), #2 (Akshar's layout and box plots), and #3 (Veer's filter module) to exercise them together. The original remote branches and main are unchanged; the team still reviews and merges the PRs. The new integration changes do not rewrite Akshar's window layout or compensation renderer.

Wankyu/Sourav: supply the shared export and confirm country/role/experience labels and adjusted compensation units. Once available, rerun the existing cleaned-boxplot checker and compare selected heatmap counts and medians directly with the export. The experience wording/coverage caveat and role crosswalk from the earlier raw-file audit still need to be resolved with the field owners. Other owners connect their own remaining renderers. Brushing, click shortcuts, earlier years and additional polish stay outside this milestone.
