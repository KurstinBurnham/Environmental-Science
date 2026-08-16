"""Shared paths and constants."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
META = ROOT / "data" / "metadata"
FIGURES = ROOT / "figures"
MAPS = ROOT / "maps"
RESULTS = ROOT / "results"
WEBSITE_DATA = ROOT / "website" / "data"

NE_FIPS = ("09", "23", "25", "33", "44", "50")
NE_NAMES = {
    "09": "Connecticut",
    "23": "Maine",
    "25": "Massachusetts",
    "33": "New Hampshire",
    "44": "Rhode Island",
    "50": "Vermont",
}

# BBS state numbers are not FIPS. Filled from Routes.csv after load.
# CountryNum 840 = USA.

FOREST_THRESHOLD_PRIMARY = 30
FOREST_THRESHOLD_SENSITIVITY = 50
ROUTE_BUFFER_KM = 20
EARLY_YEARS = range(2001, 2011)
LATE_YEARS = [y for y in range(2011, 2025) if y != 2020]
ALL_BIRD_YEARS = [y for y in range(2001, 2025) if y != 2020]

# WRI/DeepMind driver class codes (Sims et al. 2025 / Zenodo v1.2)
DRIVER_LABELS = {
    1: "Permanent agriculture",
    2: "Hard commodities",
    3: "Shifting cultivation",
    4: "Logging",
    5: "Wildfire",
    6: "Settlements and infrastructure",
    7: "Other natural disturbances",
}


def ensure_dirs() -> None:
    for p in (PROCESSED, META, FIGURES, MAPS, RESULTS, WEBSITE_DATA):
        p.mkdir(parents=True, exist_ok=True)
