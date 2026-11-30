# Akshar’s presentation and report handoff

[Compensation slide with speaker notes](compensation.pptx)

## Live walkthrough (about 75 seconds)

Before presenting, open the rebuilt survey offline from the repo with the project environment active.

```sh
python -m developer_pay_shift --csv data/cleaned/survey_2023_2025.csv
```

1. On Trends, leave 2023–2025 and the minimum of 50 selected. Set Country or region to **Country: United States** and Role to **Full-stack**. After the trends presenter finishes, switch to **Cohort Details**. Point out the same controls and 2025 in the year picker.
2. “The line in each box is the median. The box spans the middle half of reported annual pay. Remote respondents had a median of $148,000, hybrid/flexible $133,150, and in-person $110,000. The boxes overlap. These are differences among survey respondents, and other factors could explain them.”
3. “The dollar axis is logarithmic so we can show the full spread, including very high and very low responses. The counts under the boxes include only respondents with usable pay.” If asked about the dots, explain that they mark observations beyond the 1.5-IQR whiskers. The chart retains those observations.
4. Change Role to **Back-end** and Professional experience to **6–10**. “The in-person group has 14 valid responses. The dashboard shows that count and withholds its box. The hybrid group has 51, just enough to display.”
5. Restore **Full-stack** and **All** experience. Hand off to Lama on the same tab. “For these same people, how does AI use differ? The bars count people who answered the AI question, so their denominators can differ.”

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
