#!/usr/bin/env python3
"""Part I — forest change summaries for New England."""

from __future__ import annotations

import json

import pandas as pd

from paths import NE_NAMES, PROCESSED, RESULTS, ensure_dirs


def main() -> None:
    ensure_dirs()
    c = pd.read_csv(PROCESSED / "county_analysis_table.csv")
    annual = pd.read_csv(PROCESSED / "forest_annual_loss_new_england.csv")
    c["state_name"] = c["statefp"].astype(str).str.zfill(2).map(NE_NAMES)

    summary = {
        "n_counties": int(len(c)),
        "forest2000_km2": float(c["forest2000_km2_approx"].sum()),
        "loss_km2_2001_2024": float(c["loss_km2_approx"].sum()),
        "loss_pct_of_forest2000": float(100 * c["loss_km2_approx"].sum() / c["forest2000_km2_approx"].sum()),
        "mean_county_forest2000_pct": float(c["forest2000_pct_of_land"].mean()),
        "median_county_forest2000_pct": float(c["forest2000_pct_of_land"].median()),
        "mean_county_loss_pct": float(c["loss_pct_of_forest2000"].mean()),
        "note": (
            "Areas use an approximate 90 m pixel area that varies with latitude. "
            "Loss is gross stand-replacement tree-cover loss, including harvest. "
            "Remaining forest is 2000 forest minus subsequent loss, not a 2024 canopy map."
        ),
    }
    by_state = (
        c.groupby("state_name", as_index=False)
        .agg(
            n_counties=("geoid", "nunique"),
            forest2000_km2=("forest2000_km2_approx", "sum"),
            loss_km2=("loss_km2_approx", "sum"),
            mean_forest_pct=("forest2000_pct_of_land", "mean"),
            mean_loss_pct=("loss_pct_of_forest2000", "mean"),
        )
    )
    by_state["loss_pct_of_forest2000"] = 100 * by_state["loss_km2"] / by_state["forest2000_km2"]
    hottest = c.nlargest(10, "loss_pct_of_forest2000")[
        ["county", "state_name", "forest2000_pct_of_land", "loss_pct_of_forest2000", "loss_km2_approx", "dominant_driver"]
    ]
    most_forest = c.nlargest(10, "forest2000_pct_of_land")[
        ["county", "state_name", "forest2000_pct_of_land", "loss_pct_of_forest2000"]
    ]

    if "dominant_driver" in c.columns:
        drivers = c["dominant_driver"].value_counts(dropna=False).rename_axis("driver").reset_index(name="n_counties")
        drivers.to_csv(RESULTS / "forest_dominant_driver_counties.csv", index=False)
        summary["driver_mode"] = str(c["dominant_driver"].mode().iloc[0]) if c["dominant_driver"].notna().any() else None

    by_state.to_csv(RESULTS / "forest_by_state.csv", index=False)
    hottest.to_csv(RESULTS / "forest_loss_hotspot_counties.csv", index=False)
    most_forest.to_csv(RESULTS / "forest_highest_cover_counties.csv", index=False)
    annual.to_csv(RESULTS / "forest_annual_loss.csv", index=False)
    (RESULTS / "forest_regional_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
