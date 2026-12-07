# Wankyu's contribution for the final report

I built the shared cleaning pipeline (`build_export.py`), which combines the 2023–2025 Stack Overflow Developer Surveys into one export of 154,911 professional-developer responses. It standardizes country names and regions, applies Veer's role and experience mappings, Sourav's inflation-adjusted pay and Lama's AI-adoption mapping, and maps work arrangement to Remote, Hybrid/Flexible and In Person. A data dictionary documents each column's source, rule and owner.

I chose a 100% stacked bar for each survey year because work arrangement is a part-to-whole question. Showing shares rather than counts keeps years comparable even though professional respondents fell from 67,237 in 2023 to 37,467 in 2025. Each bar is labeled with its response count, and years below the shared sample minimum show a note instead of percentages, so small filtered groups are not over-read. Among U.S. full-stack developers who answered, the remote share fell from 61% (3,334 of 5,470) in 2023 to 56% in 2024 and 50% (890 of 1,798) in 2025, while Hybrid/Flexible rose from 30% to 38%. Across all professional developers, remote fell from 44% to 34%.

The chart's percentages and counts match an independent tabulation of the cleaned CSV. The export's role and experience counts match Veer's separate raw-file audit exactly, and rebuilding the export on a second machine produced an identical file. Unit tests cover blank answers, the sample minimum and repeated redraws, and an app test confirms the chart follows the shared year filter. The main limitation is survey wording drift. The 2025 survey replaced the three work-arrangement answers with five, including "Your choice (very flexible, you can come in when you want or just as needed)". We count that answer as Hybrid/Flexible. Counted as Remote instead, the 2025 U.S. full-stack remote share would be 58% rather than 50%, so the direction of the change holds but its size depends on this grouping. The 2025 question was also answered by fewer professional developers (75%, versus about 94% in 2023–2024), and survey respondents are self-selected.

## Evidence for editing and questions

- Export: the team's rebuilt `survey_2023_2025.csv`, 154,911 unique year/response-ID pairs. SHA-256: 9e029300bf78f6f20e243b186cc57b960893d8aed488f9733b86cac27eeb222b (the same file Veer checked).
- The figures below were recounted directly from that export on December 3.

  | Year | U.S. full-stack answered | Remote | Hybrid/Flexible | In Person |
  | --- | ---: | ---: | ---: | ---: |
  | 2023 | 5,470 | 3,334 (61.0%) | 1,614 (29.5%) | 522 (9.5%) |
  | 2024 | 3,202 | 1,805 (56.4%) | 1,002 (31.3%) | 395 (12.3%) |
  | 2025 | 1,798 | 890 (49.5%) | 676 (37.6%) | 232 (12.9%) |

  All professional developers: remote 43.5% → 39.7% → 34.4%; Hybrid/Flexible 42.0% → 41.9% → 49.6%; In Person 14.5% → 18.4% → 16.0% (n = 63,633, 47,223, 28,286).
- 2025 sensitivity: 151 of the 1,798 U.S. full-stack answers were "Your choice". Counted as Remote, 2025 remote is 57.9%; left out entirely, it is 54.0% (890 of 1,647).
- Share of professional developers who answered the work-arrangement question: 94.6% (2023), 94.1% (2024), 75.5% (2025).
- The app shows 49% for 2025 remote because 890 of 1,798 is 49.499%; "about half" or "49.5%" both describe it.
- The 51-test result refers to the integrated repository suite run November 20. Do not claim it was rerun for this handoff.
- Credit the window layout and box plots to Akshar, adjusted pay and trends to Sourav, the heatmap and shared filters to Veer, and AI adoption to Lama. The cleaning pipeline, data dictionary and work-arrangement chart are Wankyu's.
