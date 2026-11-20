"""Convert the survey's ConvertedCompYearly values to 2025 USD.

Multiply nominal annual USD compensation by 2025 CPI-U divided by survey-year
CPI-U. Blank, nonnumeric, nonpositive and nonfinite amounts stay missing.

CPI-U is the Consumer Price Index for All Urban Consumers. It tracks changes
in prices for a basket of goods and services. These are BLS annual averages
for all items across U.S. cities.
For example, $100,000 in 2023 becomes about $105,658 in 2025 USD
by multiplying by 321.943 / 304.702.
https://www.bls.gov/regions/mid-atlantic/data/consumerpriceindexannualandsemiannual_table.htm
"""

import numpy as np
import pandas as pd

RAW_COMPENSATION_COLUMN = "ConvertedCompYearly"
CPI_U = {2023: 304.702, 2024: 313.689, 2025: 321.943}


def adjust_compensation(nominal_usd: pd.Series, year: int) -> pd.Series:
    """Return annual compensation in 2025 USD or missing for each response."""
    pay = pd.to_numeric(nominal_usd, errors="coerce").astype(float)
    valid_pay = pay.where(np.isfinite(pay) & pay.gt(0))
    adjusted = valid_pay * (CPI_U[2025] / CPI_U[year])
    return adjusted.where(np.isfinite(adjusted))
