#!/usr/bin/env python3
"""Part IX — does fragmentation predict richness after forest amount?"""

from __future__ import annotations

import json

import pandas as pd

from bird_analysis import fit_ols, spearman_safe
from paths import PROCESSED, RESULTS, ensure_dirs


def main() -> None:
    ensure_dirs()
    r = pd.read_csv(PROCESSED / "route_analysis_table.csv")
    r = r.dropna(subset=["late_richness", "forest2000_pct_of_land", "edge_density_m_per_ha", "mean_patch_km2"])
    r = r[r["late_n_years"] >= 2]

    raw_edge = spearman_safe(r["late_richness"], r["edge_density_m_per_ha"])
    raw_patch = spearman_safe(r["late_richness"], r["mean_patch_km2"])
    # area–fragmentation confound
    edge_vs_area = spearman_safe(r["forest2000_pct_of_land"], r["edge_density_m_per_ha"])

    h4 = {
        "n": int(len(r)),
        "raw_edge_vs_richness": raw_edge,
        "raw_mean_patch_vs_richness": raw_patch,
        "edge_vs_forest_amount": edge_vs_area,
        "ols_forest_only": fit_ols(r["late_richness"], r[["forest2000_pct_of_land"]]),
        "ols_forest_plus_edge": fit_ols(r["late_richness"], r[["forest2000_pct_of_land", "edge_density_m_per_ha"]]),
        "ols_forest_plus_patch": fit_ols(r["late_richness"], r[["forest2000_pct_of_land", "mean_patch_km2"]]),
        "interpretation_rule": (
            "H4 is supported only if edge density (or smaller mean patch size) retains the predicted "
            "sign after forest amount is in the model and the 95% CI excludes 0. A raw fragmentation "
            "correlation that disappears after including forest amount is the classic confound."
        ),
    }
    spec = PROCESSED / "route_guild_richness.csv"
    if spec.exists():
        g = pd.read_csv(spec)
        m = r.merge(g, on="route_id")
        h4["specialist_forest_plus_edge"] = fit_ols(
            m["specialist_richness"], m[["forest2000_pct_of_land", "edge_density_m_per_ha"]]
        )
    (RESULTS / "h4_fragmentation.json").write_text(json.dumps(h4, indent=2), encoding="utf-8")
    print("H4 n", h4["n"], "edge vs area", edge_vs_area)


if __name__ == "__main__":
    main()
