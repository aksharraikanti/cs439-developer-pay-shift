"""Role groups and professional-experience bands.

Owner: Veer. Copied from his provisional handoff (role_mapping.csv and README,
Nov 2026). These are prototype mappings, not validated cross-year definitions.

- role: exact raw DevType answers map to seven groups. Answers not in the
  crosswalk (managers, students, "Other", ...) stay missing, not "Other".
- experience_band: numeric WorkExp in every year. Blank or invalid answers stay
  missing. In 2025, zero-year respondents were told to leave WorkExp blank, so a
  blank is ambiguous and is never converted to 0. YearsCodePro is a different
  measure and is not used to fill gaps.
"""

import numpy as np
import pandas as pd

ROLE_MAPPING = {
    "Developer, full-stack": "Full-stack",
    "Developer, back-end": "Back-end",
    "Developer, front-end": "Front-end",
    "Developer, mobile": "Mobile",
    "Developer, desktop or enterprise applications": "Desktop / embedded / games",
    "Developer, embedded applications or devices": "Desktop / embedded / games",
    "Developer, game or graphics": "Desktop / embedded / games",
    "Engineer, data": "Data / AI",
    "Data engineer": "Data / AI",
    "Data scientist or machine learning specialist": "Data / AI",
    "Data scientist": "Data / AI",
    "AI/ML engineer": "Data / AI",
    "Developer, AI": "Data / AI",
    "Developer, AI apps or physical AI": "Data / AI",
    "DevOps specialist": "Cloud / DevOps / SRE",
    "DevOps engineer or professional": "Cloud / DevOps / SRE",
    "Cloud infrastructure engineer": "Cloud / DevOps / SRE",
    "Engineer, site reliability": "Cloud / DevOps / SRE",
}
ROLE_GROUPS = tuple(dict.fromkeys(ROLE_MAPPING.values()))
EXPERIENCE_BANDS = ("0–2", "3–5", "6–10", "11–15", "16+")


def map_role(dev_type: pd.Series) -> pd.Series:
    """Return the role group for each DevType answer, or missing if unmapped."""
    cleaned = dev_type.astype("string").str.strip()
    return cleaned.map(ROLE_MAPPING).astype("string")


def unmapped_roles(dev_type: pd.Series) -> pd.Series:
    """Count present DevType answers outside the crosswalk, largest first."""
    answers = dev_type.dropna().astype(str).str.strip()
    answers = answers[(answers != "") & ~answers.isin(list(ROLE_MAPPING))]
    return answers.value_counts()


def map_experience_band(work_exp: pd.Series) -> pd.Series:
    """Band numeric WorkExp; blank, negative or non-whole values stay missing."""
    years = pd.to_numeric(work_exp, errors="coerce")
    years = years.where(np.isfinite(years) & (years >= 0) & (years == np.floor(years)))
    bands = pd.cut(years, bins=[-np.inf, 2, 5, 10, 15, np.inf], labels=EXPERIENCE_BANDS)
    return bands.astype("string")
