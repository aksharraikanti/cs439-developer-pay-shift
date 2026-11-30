# Akshar’s presentation and report handoff

Akshar Raikanti’s slide is available in [Google Slides](https://docs.google.com/presentation/d/1TLwh_o42PCXzSaC39XMskw4n13YT1DqehbMlM7ijv3Y/edit). Teammates can also [download the editable PowerPoint with speaker notes](compensation.pptx) or [open the slide as a PDF](compensation.pdf) directly from this repository. The speaking notes and final-report contribution are below.

## Live walkthrough (about 75 seconds)

Before presenting, open the rebuilt survey offline from the repo with the project environment active.

```sh
python -m developer_pay_shift --csv data/cleaned/survey_2023_2025.csv
```

[Open Cohort Details. Keep United States and Full-stack selected. Choose 2025.]

I built the two-tab layout so we could move from trends to individual survey years and keep the same filters. My question was what a U.S. full-stack developer comparing work arrangements could learn from the spread of reported pay.

Each color identifies a work arrangement. The white line is the median and the box covers the middle half of responses. The medians are $148,000 remote, $133,150 hybrid/flexible, and $110,000 in person. The boxes overlap. A work arrangement alone tells you little about what one person will earn.

A few very high salaries flattened the boxes on a linear axis. I switched to a labeled log scale so you can see both the boxes and the outliers. I checked the counts and quartiles against the cleaned CSV. The groups have 765, 570, and 195 usable pay responses.

[Select 0–2 years of experience.] Now we have only 22, 35, and 32 responses. All three boxes disappear at our cutoff of 50. For a new graduate, that is a reason to broaden the comparison before drawing a conclusion. [Restore All experience.] Lama, what did this same group say about using AI tools?

If asked: whiskers extend to the most extreme observations within 1.5 times the interquartile range of the box. Dots are observations beyond the whiskers. We compute all statistics in dollars before scaling the axis. This is a self-selected survey. The 2025 survey told people with zero years to leave experience blank.

If a live filter change stalls, show the slide. The three medians and counts come from the same export.

## Checked figures for the report

2025 U.S. full-stack professional developers, annual compensation in 2025 USD.

| Work arrangement | Valid pay | 25th percentile | Median | 75th percentile |
| --- | ---: | ---: | ---: | ---: |
| Remote | 765 | $112,500 | $148,000 | $186,000 |
| Hybrid/Flexible | 570 | $100,000 | $133,150 | $175,000 |
| In Person | 195 | $80,000 | $110,000 | $165,000 |

Akshar built the two-tab PyQt6 layout, placed the shared controls, and implemented the single-year compensation box plots. Independent calculations from the cleaned CSV matched the plotted quartiles and counts for U.S. full-stack developers and the sparse back-end cohort. The log scale preserves the survey’s long compensation tail. Respondents self-selected into the survey, and the distributions describe associations within the selected cohort.

To reproduce the counts, run `python -m scripts.check_cleaned_boxplots data/cleaned/survey_2023_2025.csv`. The shared export contains 154,911 professional responses from the 2023–2025 Stack Overflow surveys.

## Team rehearsal and recording

[Captioned dashboard walkthrough, 76 seconds](../walkthrough.mp4). The video shows all five charts, the shared selection, and small-sample behavior on the real survey export.

The grader asked what a CS major entering the job market can learn. Open with a concrete question: “I’m considering U.S. full-stack roles. What pay did people report, and how much evidence applies to someone starting out?”

- **Wankyu:** Introduce the survey and its professional-developer population. Select United States and Full-stack. Among respondents who answered the arrangement question, 890 of 1,798 worked remotely in 2025 (about 50%), compared with 3,334 of 5,470 in 2023 (about 61%). Survey wording and respondents change across years.
- **Sourav:** Using those same filters, compare 2025 median annual pay across the three arrangements and point out the interquartile bands. Pay counts are smaller than arrangement counts. Each year uses a different survey sample.
- **Veer:** On the heatmap, compare experience bands within U.S. full-stack. Pooling 2023–2025 gives 455 valid pay responses and an adjusted median of about $85,200 for 0–2 years. The 2025 survey asks people with zero years to leave experience blank, so this band can underrepresent new entrants.
- **Akshar:** Follow the box-plot walkthrough above. Then select Full-stack and 0–2 years for 2025: only 22 remote, 35 hybrid/flexible and 32 in-person valid pay responses. All three groups fall below 50. A graduating student can use the pooled experience median as background and see why this narrower comparison is too small to report.
- **Lama:** Restore All experience. In 2025, 673 of 867 remote U.S. full-stack respondents reported using AI tools (78%), compared with 513 of 658 hybrid/flexible (78%) and 163 of 227 in person (72%). Close with the limits of self-selection and the 2025 wording changes. Possible extension: compare earlier years after checking field compatibility.

Each presenter should explain one visual choice and one finding. Practice passing the same filtered cohort between speakers. The audience can explore other roles and countries after seeing how the demo question is answered.

The [instructor’s rubric](https://piazza.com/class/mt7h5brul9vt3/post/137) assigns 45% to the presentation, 45% to the final package and 10% to the proposal. The final package includes the report, code and demo video. The [progress feedback](https://www.gradescope.com/courses/1371511/assignments/9035647/submissions/450998795) asks specifically about the tool’s audience, purpose and findings.
