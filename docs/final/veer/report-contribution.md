# Veer's final-report contribution draft

I designed and implemented the role-by-experience compensation heatmap and the shared filtering interface. The heatmap displays median annual compensation and valid salary-response counts for standardized developer roles across five work-experience bands, masking cells with fewer than the selected minimum number of usable salary responses. The shared state and controller connect country/region, role, experience, year range and minimum sample size to the same cohort across both tabs. Each chart then applies its own validity rules and denominator. This preserves useful AI or work-arrangement responses even when salary is missing. Akshar supplied the window layout and box plots; the remaining chart owners supplied their own renderers.

Validation used both synthetic test cases and Wankyu's rebuilt 2023–2025 export. The integrated suite passed 51 tests on November 20. Independent real-data checks on November 21 confirmed 154,911 unique response keys, 86,098 adjusted pay values against the original survey amounts using the team's CPI constants, and preservation of 68,813 missing/invalid pay responses. Checks of 115 heatmap cells confirmed their counts, medians and cutoff behavior, and verified the expected cohorts reached both tabs. For U.S. professional developers with 6–10 years of work experience in 2025, full-stack developers had 413 usable salary responses with a $135,000 median, while back-end developers had 151 with a $175,000 median. These are descriptive associations, not causal effects or comparisons controlling for all other respondent characteristics.

The main limitation is category and question drift. Role crosswalks group changing job categories into seven provisional technical-role groups; unmapped roles stay missing for the heatmap rather than being forced into Other. WorkExp exists in all pilot years, but 2023–2024 ask about working experience and 2025 asks about professional work experience and instructs zero-year respondents to leave the answer blank. Blanks remain missing and are not filled with YearsCodePro. This can underrepresent beginners in 2025 and limits cross-year interpretation. The final report should identify these as current mapping assumptions unless the team explicitly approves a different treatment.

## Evidence and scope

- Validation refers to commit `7dc4f51` and export SHA-256 `9e029300bf78f6f20e243b186cc57b960893d8aed488f9733b86cac27eeb222b`.
- Screenshots in this folder use real data: U.S. full-stack developers, all experience bands, 2025 and N=50.
- The slide table is an editable two-role excerpt, not the full seven-role heatmap.
- The heatmap's count and median checks do not independently validate every other chart, external CPI provenance, or population representativeness.
- Timeline brushing, click-based shortcuts, earlier years and performance caching are not claimed as implemented.
- This is material for Lama to incorporate into the team report, not a substitute for the full team's report or an assertion about its submission status.
