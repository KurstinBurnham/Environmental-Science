#!/usr/bin/env python3
"""Parts II–III — bird diversity and forest-cover associations."""

from __future__ import annotations

import json

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats

from paths import PROCESSED, RESULTS, ensure_dirs


def fit_ols(y: pd.Series, x: pd.DataFrame) -> dict:
    x = x.copy()
    x = sm.add_constant(x)
    mask = y.notna()
    for col in x.columns:
        mask &= x[col].notna()
    yv, xv = y[mask], x[mask]
    if len(yv) < 10:
        return {"n": int(len(yv)), "ok": False}
    model = sm.OLS(yv, xv).fit()
    out = {
        "n": int(model.nobs),
        "ok": True,
        "r2": float(model.rsquared),
        "adj_r2": float(model.rsquared_adj),
    }
    for name in xv.columns:
        out[f"coef_{name}"] = float(model.params[name])
        out[f"se_{name}"] = float(model.bse[name])
        ci = model.conf_int().loc[name]
        out[f"ci95_low_{name}"] = float(ci[0])
        out[f"ci95_high_{name}"] = float(ci[1])
        out[f"p_{name}"] = float(model.pvalues[name])
    return out


def spearman_safe(a, b) -> dict:
    mask = a.notna() & b.notna()
    if mask.sum() < 8:
        return {"n": int(mask.sum()), "rho": np.nan, "p": np.nan}
    rho, p = stats.spearmanr(a[mask], b[mask])
    return {"n": int(mask.sum()), "rho": float(rho), "p": float(p)}


def main() -> None:
    ensure_dirs()
    routes = pd.read_csv(PROCESSED / "route_analysis_table.csv")
    # late-period richness vs forest
    d = routes.dropna(subset=["late_richness", "forest2000_pct_of_land"]).copy()
    d = d[d["late_n_years"] >= 2]

    h1 = {
        "question": "Do routes with greater year-2000 tree-cover (forest %) have higher late-period observed richness?",
        "spearman": spearman_safe(d["late_richness"], d["forest2000_pct_of_land"]),
        "ols_unadjusted": fit_ols(d["late_richness"], d[["forest2000_pct_of_land"]]),
        "shannon_spearman": spearman_safe(d["late_shannon"], d["forest2000_pct_of_land"]),
        "simpson_spearman": spearman_safe(d["late_simpson"], d["forest2000_pct_of_land"]),
        "diversity_note": (
            "Shannon and Simpson are computed on BBS count-index proportions. "
            "They were not part of the pre-specified H1 support rule."
        ),
    }
    controls = [c for c in ["late_jun_temp_c", "pop_density_2024", "road_km_per_km2", "Latitude"] if c in d.columns]
    if controls and len(d) >= 10 * (1 + len(controls)):
        h1["ols_adjusted"] = fit_ols(d["late_richness"], d[["forest2000_pct_of_land"] + controls])
        h1["controls_used"] = controls
        h1["controls_reason"] = {
            "late_jun_temp_c": "Climate can shift community composition independently of land cover.",
            "pop_density_2024": "Human density is associated with both forest amount and bird communities.",
            "road_km_per_km2": "BBS is roadside; major-road density indexes both access and habitat alteration.",
            "Latitude": "Northern New England is more forested and has a different breeding avifauna.",
        }
    else:
        h1["ols_adjusted"] = None
        h1["controls_used"] = []
        h1["note"] = "Adjusted model skipped: fewer than 10 observations per coefficient."

    # Specialist / generalist richness if columns exist (added in resilience/spatial after traits)
    spec_path = PROCESSED / "route_guild_richness.csv"
    h2 = {"status": "pending_guild_table"}
    if spec_path.exists():
        g = pd.read_csv(spec_path)
        m = d.merge(g, on="route_id", how="inner")
        h2 = {
            "specialist_spearman": spearman_safe(m["specialist_richness"], m["forest2000_pct_of_land"]),
            "generalist_spearman": spearman_safe(m["generalist_richness"], m["forest2000_pct_of_land"]),
            "specialist_ols": fit_ols(m["specialist_richness"], m[["forest2000_pct_of_land"]]),
            "generalist_ols": fit_ols(m["generalist_richness"], m[["forest2000_pct_of_land"]]),
        }
        # interaction via stacked model
        long = pd.concat(
            [
                m.assign(guild="specialist", richness=m["specialist_richness"]),
                m.assign(guild="generalist", richness=m["generalist_richness"]),
            ]
        )
        long["is_specialist"] = (long["guild"] == "specialist").astype(int)
        long["forest_x_spec"] = long["forest2000_pct_of_land"] * long["is_specialist"]
        h2["interaction"] = fit_ols(long["richness"], long[["forest2000_pct_of_land", "is_specialist", "forest_x_spec"]])

    # H3 change vs loss
    ch = routes[routes["enough_for_change"] == True].dropna(subset=["change_richness", "loss_pct_of_forest2000"])  # noqa: E712
    h3 = {
        "spearman_richness_change": spearman_safe(ch["change_richness"], ch["loss_pct_of_forest2000"]),
        "ols_richness_change": fit_ols(ch["change_richness"], ch[["loss_pct_of_forest2000"]]),
        "n_routes_enough_for_change": int(len(ch)),
    }
    if spec_path.exists() and "specialist_change" in pd.read_csv(spec_path).columns:
        g = pd.read_csv(spec_path)
        m = ch.merge(g, on="route_id", how="inner")
        h3["specialist_change_spearman"] = spearman_safe(m["specialist_change"], m["loss_pct_of_forest2000"])
        h3["generalist_change_spearman"] = spearman_safe(m["generalist_change"], m["loss_pct_of_forest2000"])

    RESULTS.mkdir(parents=True, exist_ok=True)
    (RESULTS / "h1_forest_vs_richness.json").write_text(json.dumps(h1, indent=2), encoding="utf-8")
    (RESULTS / "h2_specialist_vs_generalist.json").write_text(json.dumps(h2, indent=2), encoding="utf-8")
    (RESULTS / "h3_loss_vs_change.json").write_text(json.dumps(h3, indent=2), encoding="utf-8")
    d[
        [
            "route_id",
            "state_name",
            "late_richness",
            "forest2000_pct_of_land",
            "loss_pct_of_forest2000",
            "change_richness",
            "enough_for_change",
        ]
    ].to_csv(RESULTS / "route_forest_bird_scatterdata.csv", index=False)
    print("H1 spearman", h1["spearman"])
    print("H3 n", h3["n_routes_enough_for_change"], h3["spearman_richness_change"])


if __name__ == "__main__":
    main()
