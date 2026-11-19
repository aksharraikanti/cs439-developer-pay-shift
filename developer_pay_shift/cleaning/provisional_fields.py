"""Stand-in mappings for fields whose owners have not sent a rule yet.

These exist only so the first cleaned export has real values in every column and
the charts can be tested on real data. Each owner should replace the function
for their field (or send Wankyu the rule) before the final export.

- annual_compensation_2025_usd: Sourav
- ai_adoption: Lama

Role and experience now come from Veer's handoff in role_experience.py.
"""

import pandas as pd

# -------------------------------------- annual_compensation_2025_usd (Sourav)

TRIM_QUANTILES = (0.01, 0.99)


def provisional_compensation(comp: pd.Series) -> pd.Series:
    """ConvertedCompYearly with the bottom and top 1% removed within one year.

    NOT inflation-adjusted yet: values are nominal USD for each survey year.
    """
    values = pd.to_numeric(comp, errors="coerce")
    values = values.where(values > 0)
    low, high = values.quantile(TRIM_QUANTILES)
    return values.where(values.between(low, high))


# ------------------------------------------------------- ai_adoption (Lama)

def provisional_ai_adoption(ai_select: pd.Series) -> pd.Series:
    """Map AISelect to Using / Planning / No plans (2025's daily/weekly/monthly are all Using)."""
    cleaned = ai_select.astype("string").str.strip()
    result = pd.Series(pd.NA, index=ai_select.index, dtype="string")
    result[cleaned.str.startswith("Yes", na=False)] = "Using"
    result[cleaned == "No, but I plan to soon"] = "Planning"
    result[cleaned == "No, and I don't plan to"] = "No plans"
    return result
