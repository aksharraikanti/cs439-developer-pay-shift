"""Canonical country names and regions.

Owner: not yet assigned (proposed: Wankyu, as part of the data dictionary).

Country names are shortened to common English forms, for example
"United States of America" becomes "United States". Regions follow the seven
World Bank regions, except that Malta is placed in Europe & Central Asia.
"Nomadic" keeps its country label and gets no region.
"""

import pandas as pd

COUNTRY_RENAMES = {
    "United States of America": "United States",
    "United Kingdom of Great Britain and Northern Ireland": "United Kingdom",
    "Iran, Islamic Republic of...": "Iran",
    "Russian Federation": "Russia",
    "Viet Nam": "Vietnam",
    "Republic of Korea": "South Korea",
    "Democratic People's Republic of Korea": "North Korea",
    "Republic of Moldova": "Moldova",
    "Republic of North Macedonia": "North Macedonia",
    "The former Yugoslav Republic of Macedonia": "North Macedonia",
    "Venezuela, Bolivarian Republic of...": "Venezuela",
    "Hong Kong (S.A.R.)": "Hong Kong",
    "Congo, Republic of the...": "Republic of the Congo",
    "Micronesia, Federated States of...": "Micronesia",
    "Libyan Arab Jamahiriya": "Libya",
    "Syrian Arab Republic": "Syria",
    "Swaziland": "Eswatini",
    "United Republic of Tanzania": "Tanzania",
    "Lao People's Democratic Republic": "Laos",
    "Brunei Darussalam": "Brunei",
    "Cape Verde": "Cabo Verde",
}

_REGIONS = {
    "North America": ["United States", "Canada"],
    "Latin America & Caribbean": [
        "Antigua and Barbuda", "Argentina", "Bahamas", "Barbados", "Belize", "Bolivia",
        "Brazil", "Chile", "Colombia", "Costa Rica", "Cuba", "Dominica",
        "Dominican Republic", "Ecuador", "El Salvador", "Grenada", "Guatemala", "Guyana",
        "Haiti", "Honduras", "Jamaica", "Mexico", "Nicaragua", "Panama", "Paraguay",
        "Peru", "Saint Kitts and Nevis", "Saint Lucia",
        "Saint Vincent and the Grenadines", "Suriname", "Trinidad and Tobago", "Uruguay",
        "Venezuela",
    ],
    "Europe & Central Asia": [
        "Albania", "Andorra", "Armenia", "Austria", "Azerbaijan", "Belarus", "Belgium",
        "Bosnia and Herzegovina", "Bulgaria", "Croatia", "Cyprus", "Czech Republic",
        "Denmark", "Estonia", "Finland", "France", "Georgia", "Germany", "Greece",
        "Hungary", "Iceland", "Ireland", "Isle of Man", "Italy", "Kazakhstan", "Kosovo",
        "Kyrgyzstan", "Latvia", "Liechtenstein", "Lithuania", "Luxembourg", "Malta",
        "Moldova", "Monaco", "Montenegro", "Netherlands", "North Macedonia", "Norway",
        "Poland", "Portugal", "Romania", "Russia", "San Marino", "Serbia", "Slovakia",
        "Slovenia", "Spain", "Sweden", "Switzerland", "Tajikistan", "Turkey",
        "Turkmenistan", "Ukraine", "United Kingdom", "Uzbekistan",
    ],
    "Middle East & North Africa": [
        "Algeria", "Bahrain", "Djibouti", "Egypt", "Iran", "Iraq", "Israel", "Jordan",
        "Kuwait", "Lebanon", "Libya", "Morocco", "Oman", "Palestine", "Qatar",
        "Saudi Arabia", "Syria", "Tunisia", "United Arab Emirates", "Yemen",
    ],
    "South Asia": [
        "Afghanistan", "Bangladesh", "Bhutan", "India", "Maldives", "Nepal", "Pakistan",
        "Sri Lanka",
    ],
    "East Asia & Pacific": [
        "Australia", "Brunei", "Cambodia", "China", "Fiji", "Hong Kong", "Indonesia",
        "Japan", "Laos", "Malaysia", "Marshall Islands", "Micronesia", "Mongolia",
        "Myanmar", "Nauru", "New Zealand", "North Korea", "Palau", "Papua New Guinea",
        "Philippines", "Samoa", "Singapore", "Solomon Islands", "South Korea", "Taiwan",
        "Thailand", "Timor-Leste", "Vietnam",
    ],
    "Sub-Saharan Africa": [
        "Angola", "Benin", "Botswana", "Burkina Faso", "Burundi", "Cabo Verde",
        "Cameroon", "Central African Republic", "Chad", "Côte d'Ivoire",
        "Democratic Republic of the Congo", "Equatorial Guinea", "Eswatini", "Ethiopia",
        "Gabon", "Gambia", "Ghana", "Guinea", "Guinea-Bissau", "Kenya", "Lesotho",
        "Liberia", "Madagascar", "Malawi", "Mali", "Mauritania", "Mauritius",
        "Mozambique", "Namibia", "Niger", "Nigeria", "Republic of the Congo", "Rwanda",
        "Senegal", "Sierra Leone", "Somalia", "South Africa", "Sudan", "Tanzania", "Togo",
        "Uganda", "Zambia", "Zimbabwe",
    ],
}

COUNTRY_TO_REGION = {
    country: region for region, countries in _REGIONS.items() for country in countries
}
REGIONS = tuple(_REGIONS)


def canonical_country(raw: pd.Series) -> pd.Series:
    """Shorten survey country names to their canonical labels."""
    cleaned = raw.astype("string").str.strip()
    return cleaned.replace(COUNTRY_RENAMES).astype("string")


def region_for(country: pd.Series) -> pd.Series:
    """Return the region of each canonical country name, or missing."""
    return country.map(COUNTRY_TO_REGION).astype("string")
