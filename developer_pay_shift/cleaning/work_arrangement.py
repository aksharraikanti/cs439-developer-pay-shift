"""Map the survey's RemoteWork answers to the team's three work-arrangement labels.

Owner: Wankyu.

2023 and 2024 ask "Which best describes your current work situation?" with three
answers. 2025 asks the same question with five answers: two hybrid variants and a
"Your choice" option. Every hybrid or flexible answer becomes ``Hybrid/Flexible``.
Blank answers stay blank, and so does any answer this table does not list, so a
wording change in a future survey shows up as unmapped instead of being guessed.
"""

import pandas as pd

from ..data import WORK_ARRANGEMENTS

REMOTE, HYBRID_FLEXIBLE, IN_PERSON = WORK_ARRANGEMENTS

RAW_TO_WORK_ARRANGEMENT = {
    # 2023-2025
    "Remote": REMOTE,
    "In-person": IN_PERSON,
    # 2023-2024
    "Hybrid (some remote, some in-person)": HYBRID_FLEXIBLE,
    # 2025
    "Hybrid (some remote, leans heavy to in-person)": HYBRID_FLEXIBLE,
    "Hybrid (some in-person, leans heavy to flexibility)": HYBRID_FLEXIBLE,
    "Your choice (very flexible, you can come in when you want or just as needed)": HYBRID_FLEXIBLE,
    # 2022 wording, kept in case the team adds older years
    "Fully remote": REMOTE,
    "Full in-person": IN_PERSON,
}


def map_work_arrangement(raw: pd.Series) -> pd.Series:
    """Return ``Remote``, ``Hybrid/Flexible``, ``In Person`` or missing for each answer."""
    cleaned = raw.astype("string").str.strip()
    return cleaned.map(RAW_TO_WORK_ARRANGEMENT).astype("string")


def unmapped_answers(raw: pd.Series) -> list[str]:
    """List non-blank answers that the mapping does not cover."""
    answers = raw.dropna().astype(str).str.strip()
    answers = answers[answers != ""]
    return sorted(set(answers) - set(RAW_TO_WORK_ARRANGEMENT))
