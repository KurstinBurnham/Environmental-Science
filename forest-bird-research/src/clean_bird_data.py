#!/usr/bin/env python3
"""Clean USGS BBS counts for New England (2001–2024, no 2020).

BBS counts are a relative index, not true abundance. RunType=1 only.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from paths import (
    ALL_BIRD_YEARS,
    EARLY_YEARS,
    LATE_YEARS,
    PROCESSED,
    RAW,
    ensure_dirs,
)

# USGS BBS StateNum values for New England (verified from Routes.csv + geography)
NE_STATE_NUM = {
    18: "Connecticut",
    44: "Maine",
    47: "Massachusetts",
    58: "New Hampshire",
    77: "Rhode Island",
    87: "Vermont",
}

NE_STATE_FILES = {
    18: "Connect.csv",
    44: "Maine.csv",
    47: "Massach.csv",
    58: "NHampsh.csv",
    77: "RhodeIs.csv",
    87: "Vermont.csv",
}

# Established Old-World / non-native breeders in the region (scientific names).
INTRODUCED = {
    "Columba livia",
    "Sturnus vulgaris",
    "Passer domesticus",
    "Cygnus olor",
    "Phasianus colchicus",
}

# Unidentified / taxon groups are dropped (AOU codes often > 10000 or missing species epithet)
MIN_YEARS_PER_PERIOD = 4


def _read_csv(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, encoding="latin-1")


def load_species() -> pd.DataFrame:
    sp = _read_csv(RAW / "bbs" / "SpeciesList.csv")
    sp["scientific_name"] = (sp["Genus"].astype(str).str.strip() + " " + sp["Species"].astype(str).str.strip())
    sp["introduced"] = sp["scientific_name"].isin(INTRODUCED)
    sp["identified_species"] = (
        sp["Genus"].notna()
        & sp["Species"].notna()
        & ~sp["Species"].astype(str).str.contains("sp\\.|/", regex=True)
        & ~sp["English_Common_Name"].astype(str).str.contains("unid\\.|hybrid|sp\\.", case=False, regex=True)
    )
    return sp


def load_routes() -> pd.DataFrame:
    routes = _read_csv(RAW / "bbs" / "Routes.csv")
    routes = routes[routes["CountryNum"] == 840].copy()
    routes = routes[routes["StateNum"].isin(NE_STATE_NUM)].copy()
    routes["state_name"] = routes["StateNum"].map(NE_STATE_NUM)
    routes["route_id"] = (
        routes["CountryNum"].astype(str)
        + "-"
        + routes["StateNum"].astype(str)
        + "-"
        + routes["Route"].astype(str)
    )
    return routes


def load_weather() -> pd.DataFrame:
    w = _read_csv(RAW / "bbs" / "Weather.csv")
    w = w[w["CountryNum"] == 840]
    w = w[w["StateNum"].isin(NE_STATE_NUM)]
    w = w[w["Year"].isin(ALL_BIRD_YEARS)]
    w = w[w["RunType"] == 1].copy()
    return w


def load_counts() -> pd.DataFrame:
    frames = []
    base = RAW / "bbs" / "states_unzipped" / "States"
    for state_num, fname in NE_STATE_FILES.items():
        df = _read_csv(base / fname)
        df = df[df["Year"].isin(ALL_BIRD_YEARS)]
        frames.append(df)
    return pd.concat(frames, ignore_index=True)


def shannon(counts: np.ndarray) -> float:
    counts = counts[counts > 0]
    if counts.size == 0:
        return np.nan
    p = counts / counts.sum()
    return float(-(p * np.log(p)).sum())


def simpson(counts: np.ndarray) -> float:
    counts = counts[counts > 0]
    if counts.size == 0:
        return np.nan
    p = counts / counts.sum()
    return float(1.0 - (p**2).sum())


def main() -> None:
    ensure_dirs()
    species = load_species()
    routes = load_routes()
    weather = load_weather()
    counts = load_counts()

    # Keep only acceptable runs via RouteDataID
    ok_ids = set(weather["RouteDataID"])
    counts = counts[counts["RouteDataID"].isin(ok_ids)].copy()

    counts = counts.merge(
        species[["AOU", "English_Common_Name", "scientific_name", "Order", "Family", "introduced", "identified_species"]],
        on="AOU",
        how="left",
    )
    unmatched_aou = counts[counts["scientific_name"].isna()]["AOU"].nunique()
    counts = counts[counts["identified_species"] == True]  # noqa: E712
    counts["route_id"] = (
        counts["CountryNum"].astype(str) + "-" + counts["StateNum"].astype(str) + "-" + counts["Route"].astype(str)
    )
    counts["count"] = pd.to_numeric(counts["SpeciesTotal"], errors="coerce").fillna(0)

    # Route-year community table (all identified species)
    def _community(df: pd.DataFrame, label: str) -> pd.DataFrame:
        rows = []
        for (rid, year), g in df.groupby(["route_id", "Year"]):
            c = g["count"].to_numpy()
            rows.append(
                {
                    "route_id": rid,
                    "year": int(year),
                    "n_species": int((c > 0).sum()),
                    "total_count": float(c.sum()),
                    "shannon": shannon(c),
                    "simpson": simpson(c),
                    "subset": label,
                }
            )
        return pd.DataFrame(rows)

    native = counts[counts["introduced"] == False]  # noqa: E712
    comm_all = _community(native, "native_identified")

    # Period means per route
    def period_table(comm: pd.DataFrame) -> pd.DataFrame:
        early = comm[comm["year"].isin(EARLY_YEARS)]
        late = comm[comm["year"].isin(LATE_YEARS)]
        e = early.groupby("route_id").agg(
            early_n_years=("year", "nunique"),
            early_richness=("n_species", "mean"),
            early_count=("total_count", "mean"),
            early_shannon=("shannon", "mean"),
            early_simpson=("simpson", "mean"),
        )
        l = late.groupby("route_id").agg(
            late_n_years=("year", "nunique"),
            late_richness=("n_species", "mean"),
            late_count=("total_count", "mean"),
            late_shannon=("shannon", "mean"),
            late_simpson=("simpson", "mean"),
        )
        out = e.join(l, how="outer")
        out["change_richness"] = out["late_richness"] - out["early_richness"]
        out["change_count"] = out["late_count"] - out["early_count"]
        out["pct_change_count"] = np.where(
            out["early_count"] > 0, 100 * out["change_count"] / out["early_count"], np.nan
        )
        out["enough_for_change"] = (out["early_n_years"] >= MIN_YEARS_PER_PERIOD) & (
            out["late_n_years"] >= MIN_YEARS_PER_PERIOD
        )
        return out.reset_index()

    route_period = period_table(comm_all)

    # Species x route mean counts (late period) for species-level models
    late_counts = counts[(counts["Year"].isin(LATE_YEARS)) & (counts["introduced"] == False)]
    species_route = (
        late_counts.groupby(["route_id", "AOU", "English_Common_Name", "scientific_name", "Family"], as_index=False)
        .agg(mean_count=("count", "mean"), n_years=("Year", "nunique"), occupancy_years=("count", lambda s: int((s > 0).sum())))
    )

    # Species detection frequency across routes (late)
    late_routes = set(weather[weather["Year"].isin(LATE_YEARS)]["RouteDataID"])
    # number of distinct routes surveyed in late period
    late_route_ids = set(
        weather[weather["Year"].isin(LATE_YEARS)]
        .assign(route_id=lambda d: d["CountryNum"].astype(str) + "-" + d["StateNum"].astype(str) + "-" + d["Route"].astype(str))["route_id"]
    )
    occ = (
        species_route.groupby(["AOU", "English_Common_Name", "scientific_name", "Family"], as_index=False)
        .agg(n_routes=("route_id", "nunique"), mean_count=("mean_count", "mean"), median_count=("mean_count", "median"))
    )
    occ["n_late_routes_surveyed"] = len(late_route_ids)
    occ["occupancy"] = occ["n_routes"] / occ["n_late_routes_surveyed"]

    routes_out = routes.merge(route_period, on="route_id", how="left")

    # QA notes
    qa = pd.DataFrame(
        [
            {"item": "unmatched_AOU_codes_dropped", "value": unmatched_aou},
            {"item": "ne_routes_in_routes_csv", "value": len(routes)},
            {"item": "acceptable_runs_2001_2024", "value": len(weather)},
            {"item": "count_rows_after_runtype_and_id", "value": len(counts)},
            {"item": "routes_with_late_community", "value": int(route_period["late_n_years"].notna().sum())},
            {"item": "routes_enough_for_change", "value": int(route_period["enough_for_change"].fillna(False).sum())},
            {"item": "late_routes_surveyed", "value": len(late_route_ids)},
            {"item": "year_2020_included", "value": 0},
            {"item": "introduced_species_excluded_from_community", "value": ",".join(sorted(INTRODUCED))},
        ]
    )

    counts.to_csv(PROCESSED / "bbs_ne_counts.csv", index=False)
    comm_all.to_csv(PROCESSED / "bbs_route_year_community.csv", index=False)
    routes_out.to_csv(PROCESSED / "bbs_ne_routes.csv", index=False)
    species_route.to_csv(PROCESSED / "bbs_species_route_late.csv", index=False)
    occ.to_csv(PROCESSED / "bbs_species_occupancy_late.csv", index=False)
    species.to_csv(PROCESSED / "bbs_species_list_clean.csv", index=False)
    qa.to_csv(PROCESSED / "bbs_qa.csv", index=False)
    print(qa.to_string(index=False))
    print("Wrote BBS processed tables.")


if __name__ == "__main__":
    main()
