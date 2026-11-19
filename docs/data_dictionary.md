# Data dictionary: `data/cleaned/survey_2023_2025.csv`

Built by `python -m developer_pay_shift.cleaning.build_export` from the official
downloads in `data/raw/<year>/results.csv`. One row per response; `year` plus
`response_id` identifies it. Missing or unmapped answers are left blank.

**Rows kept:** respondents whose `MainBranch` is "I am a developer by profession"
(students, hobbyists, former developers and non-developers are dropped).
*Team decision to confirm.*

| Column | Source column(s) | Rule | Owner | Status |
| --- | --- | --- | --- | --- |
| `year` | file year | 2023, 2024 or 2025 | Wankyu | Final |
| `response_id` | `ResponseId` | Kept as text | Wankyu | Final |
| `country` | `Country` | Long official names shortened, e.g. "United States of America" → "United States" (`cleaning/geography.py`) | Unassigned | Draft |
| `region` | `country` | Seven World Bank regions (Malta placed in Europe & Central Asia); "Nomadic" has none | Unassigned | Draft |
| `role` | `DevType` (single choice in 2023–2025) | Veer's crosswalk (`cleaning/role_experience.py`) to Full-stack, Back-end, Front-end, Mobile, Desktop / embedded / games, Data / AI, Cloud / DevOps / SRE. Roles outside the crosswalk (managers, students, "Other", …) stay blank | Veer | Provisional (team review) |
| `experience_band` | `WorkExp` (all years) | Nonnegative whole years → 0–2, 3–5, 6–10, 11–15, 16+. Blank or invalid stays blank; never filled from `YearsCodePro` | Veer | Provisional (needs agreement) |
| `work_arrangement` | `RemoteWork` | Remote; Hybrid/Flexible (all hybrid answers + 2025 "Your choice"); In Person (`cleaning/work_arrangement.py`) | Wankyu | Final draft |
| `annual_compensation_2025_usd` | `ConvertedCompYearly` | Values ≤ 0 dropped; bottom and top 1% removed per year. **Not yet inflation-adjusted (nominal USD)** | Sourav | Provisional |
| `ai_adoption` | `AISelect` | Any "Yes…" → Using; "No, but I plan to soon" → Planning; "No, and I don't plan to" → No plans | Lama | Provisional |

## Work-arrangement mapping

| Raw answer | Years | Mapped to |
| --- | --- | --- |
| Remote | 2023–2025 | Remote |
| In-person | 2023–2025 | In Person |
| Hybrid (some remote, some in-person) | 2023–2024 | Hybrid/Flexible |
| Hybrid (some remote, leans heavy to in-person) | 2025 | Hybrid/Flexible |
| Hybrid (some in-person, leans heavy to flexibility) | 2025 | Hybrid/Flexible |
| Your choice (very flexible, you can come in when you want or just as needed) | 2025 | Hybrid/Flexible |

## Experience caveat (needs team agreement)

2023–2024 ask "How many years of working experience do you have?" 2025 asks about
*professional* work experience and tells zero-year respondents to leave the field
blank. Blanks therefore stay missing (not 0), which can under-count beginners in
the 2025 0–2 band. Using `WorkExp` in every year is a prototype choice, not proof
the years are comparable.

## Work-arrangement caveat

2025 offers five answers instead of three, so part of the 2025 rise
in Hybrid/Flexible may come from the new wording rather than a real shift.

## Row counts (professional developers)

| Year | Raw responses | Kept | Country | Role | Experience | Work arrangement | Pay | AI |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2023 | 89,184 | 67,237 | 67,237 | 56,044 | 39,821 | 63,633 | 43,498 | 67,237 |
| 2024 | 65,437 | 50,207 | 45,408 | 39,665 | 27,080 | 47,223 | 21,118 | 46,853 |
| 2025 | 49,191 | 37,467 | 27,175 | 27,304 | 34,947 | 28,286 | 19,793 | 26,045 |

Total: 154,911 rows. The build script prints these counts on every run. Role and
experience counts match Veer's raw-file audit (`field_checks.csv`, Nov 13) exactly.
