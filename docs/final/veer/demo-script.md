# Veer's rehearsal script

Target: about 90 seconds for the spoken portion, subject to the team's assigned presentation time. This is Veer's segment, not the whole group presentation.

## Before rehearsal

Use the rebuilt adjusted-pay CSV, not the synthetic fixture. Keep the data local; do not commit respondent rows. From the repo and activated .venv, run:

```sh
python -m developer_pay_shift --csv /path/to/survey_2023_2025.csv
```

Use the same presentation laptop and saved CSV during rehearsal and the live demo. Default minimum N is 50. Set country to United States, start and end year to 2025, role and experience to All, and select Trends. Keep the two real-data screenshots in this folder as backup if the live application cannot run.

## Walkthrough and narration

1. **Show the matrix (about 20 seconds).** “My component is the role-by-experience heatmap. Rows are developer roles, columns are work-experience bands, and color shows median annual compensation. Each cell also reports the number of usable salary responses. Cells below 50 responses are unavailable.”
2. **Narrow the common cohort (about 25 seconds).** Select Full-stack, then experience 6–10. “For U.S. full-stack professional developers in 2025, this cohort has 480 responses. Of those, 413 have usable pay, with a median of $135,000. The sample cutoff uses 413, not the total cohort size.”
3. **Switch to Cohort Details (about 20 seconds).** “The same selection carries across tabs. The box plots compare salary distributions by work arrangement, while the AI bars use their own valid-answer denominators. Different charts can therefore show different counts without using different shared filters.” Do not imply all subgroup boxes must remain visible at N=50. Small groups being unavailable is expected.
4. **Return to Trends and select Back-end (about 15 seconds).** Keep experience 6–10. “The back-end cohort has 151 usable salary responses and a median of $175,000. These are descriptive survey comparisons; they do not establish that a role or work arrangement causes higher pay.”
5. **State the limitation (about 10 seconds).** “Work-experience wording changes across survey years, and the 2025 question tells zero-year respondents to leave the field blank. We keep those blanks missing and document the comparison limit.”

## Useful answers for questions

- **Why median?** It summarizes the center without being as sensitive to extreme reported salaries as the mean. It does not eliminate survey bias or validate extreme observations.
- **What exactly is N?** A heatmap cell's N is its number of finite positive adjusted-pay responses with a mapped role and experience band. The common cohort can be larger.
- **Why use WorkExp?** It exists in all three pilot years. It is not equivalent to YearsCodePro, which is absent in 2025. Cross-year comparability is provisional, not solved by field availability.
- **What happens with a year range?** Trends and the heatmap receive responses across the selected range; the heatmap pools those responses before calculating medians. Cohort Details receives one supported year within that range.
- **What did Veer implement?** Heatmap rendering, shared filter state/function, and control-to-chart wiring. The layout and the other chart implementations belong to their respective owners.

## Before the final presentation

Confirm the official presentation slot, total time, speaker order and final submission deadline. Rehearse transitions with the team. Confirm the provisional mapping decisions in the final report; do not claim a team decision that has not been made. Brushing, click shortcuts and earlier years are not demonstrated by this script.
