"""Provisional AI-use mapping pending the field owner’s validation."""

import pandas as pd


def provisional_ai_adoption(ai_select: pd.Series) -> pd.Series:
    """Map AISelect to Using / Planning / No plans (2025's daily/weekly/monthly are all Using)."""
    cleaned = ai_select.astype("string").str.strip()
    result = pd.Series(pd.NA, index=ai_select.index, dtype="string")
    result[cleaned.str.startswith("Yes", na=False)] = "Using"
    result[cleaned == "No, but I plan to soon"] = "Planning"
    result[cleaned == "No, and I don't plan to"] = "No plans"
    return result
