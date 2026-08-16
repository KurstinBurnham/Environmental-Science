#!/usr/bin/env python3
"""Publication-style figures and maps from processed tables only."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

from paths import FIGURES, MAPS, NE_NAMES, PROCESSED, RESULTS, WEBSITE_DATA, ensure_dirs

INK = "#1c1917"
SLATE = "#334155"
RUST = "#9a3412"
PAPER = "#f7f3eb"
TEAL = "#1e4d5c"
OCHRE = "#b45309"
GREY = "#78716c"

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "axes.facecolor": "white",
        "figure.facecolor": "white",
        "axes.edgecolor": INK,
        "axes.labelcolor": INK,
        "text.color": INK,
        "xtick.color": INK,
        "ytick.color": INK,
        "axes.titlesize": 12,
        "axes.labelsize": 10,
        "figure.dpi": 140,
    }
)

CAPTIONS = {}


def _save(fig, name: str, caption: str) -> None:
    FIGURES.mkdir(parents=True, exist_ok=True)
    MAPS.mkdir(parents=True, exist_ok=True)
    path = FIGURES / f"{name}.png"
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    fig.savefig(WEBSITE_DATA / f"{name}.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)
    CAPTIONS[name] = caption
    print("wrote", path)


def fig_annual_loss():
    a = pd.read_csv(RESULTS / "forest_annual_loss.csv")
    fig, ax = plt.subplots(figsize=(8.2, 4.2))
    ax.bar(a["year"], a["loss_km2_approx"], color=RUST, width=0.8)
    ax.set_title("Approximate annual tree-cover loss, New England, 2001–2024")
    ax.set_xlabel("Year")
    ax.set_ylabel("Gross tree-cover loss (km², approx.)")
    ax.axhline(a["loss_km2_approx"].mean(), color=SLATE, ls="--", lw=1, label="Period mean")
    ax.legend(frameon=False)
    ax.text(
        0,
        -0.22,
        "Source: Hansen Global Forest Change v1.12 (UMD). Units: km² from ~90 m pixels. "
        "Loss is stand-replacement tree-cover loss, including timber harvest. Not net deforestation.",
        transform=ax.transAxes,
        fontsize=8,
        color=GREY,
    )
    _save(
        fig,
        "01_annual_forest_loss",
        "Annual gross tree-cover loss in New England, 2001–2024, from Hansen GFC v1.12. "
        "Values are approximate areas from a 90 m mosaic.",
    )


def fig_forest_cover_time_proxy():
    """Remaining forest after cumulative loss — a proxy, clearly labeled."""
    a = pd.read_csv(RESULTS / "forest_annual_loss.csv")
    c = pd.read_csv(PROCESSED / "forest_county_stats.csv")
    start = float(c["forest2000_km2_approx"].sum())
    a = a.sort_values("year")
    remaining = start - a["loss_km2_approx"].cumsum()
    fig, ax = plt.subplots(figsize=(8.2, 4.2))
    ax.plot(a["year"], remaining, color=TEAL, lw=2)
    ax.set_title("Inferred remaining year-2000 forest after cumulative loss (proxy, not a 2024 canopy map)")
    ax.set_xlabel("Year")
    ax.set_ylabel("Remaining 2000-forest (km², approx.)")
    ax.text(
        0,
        -0.22,
        "Source: Hansen GFC v1.12. This subtracts gross loss from year-2000 forest and ignores most gain. "
        "It is not observed canopy in each year.",
        transform=ax.transAxes,
        fontsize=8,
        color=GREY,
    )
    _save(fig, "02_inferred_remaining_forest", "Proxy remaining forest after cumulative Hansen loss.")


def fig_county_maps():
    import geopandas as gpd
    from paths import RAW

    counties = gpd.read_file(RAW / "census" / "boundaries" / "county" / "cb_2024_us_county_500k.shp")
    counties = counties[counties["STATEFP"].isin(["09", "23", "25", "33", "44", "50"])].to_crs("EPSG:5070")
    stats = pd.read_csv(PROCESSED / "forest_county_stats.csv")
    stats["GEOID"] = stats["geoid"].astype(str).str.zfill(5)
    g = counties.merge(stats, left_on="GEOID", right_on="GEOID")

    def choropleth(col, title, fname, cmap, caption, label):
        fig, ax = plt.subplots(figsize=(7.2, 8.0))
        g.plot(column=col, cmap=cmap, linewidth=0.3, edgecolor="white", legend=True, ax=ax, legend_kwds={"label": label, "shrink": 0.6})
        ax.set_axis_off()
        ax.set_title(title)
        fig.text(0.08, 0.04, "Source: Hansen GFC v1.12; Census cartographic counties 2024. New England.", fontsize=8, color=GREY)
        FIGURES.mkdir(parents=True, exist_ok=True)
        fig.savefig(FIGURES / f"{fname}.png", bbox_inches="tight", facecolor="white")
        fig.savefig(MAPS / f"{fname}.png", bbox_inches="tight", facecolor="white")
        fig.savefig(WEBSITE_DATA / f"{fname}.png", bbox_inches="tight", facecolor="white")
        plt.close(fig)
        CAPTIONS[fname] = caption
        print("wrote map", fname)

    choropleth(
        "forest2000_pct_of_land",
        "Year-2000 forest (tree cover ≥30% of land), New England counties",
        "03_forest_cover_2000_map",
        "YlGn",
        "Percent of land pixels with ≥30% tree cover in 2000.",
        "Forest 2000 (% of land)",
    )
    choropleth(
        "loss_pct_of_forest2000",
        "Gross tree-cover loss 2001–2024 as % of year-2000 forest",
        "04_forest_loss_map",
        "YlOrRd",
        "County gross loss 2001–2024 divided by year-2000 forest.",
        "Loss 2001–2024 (% of 2000 forest)",
    )
    choropleth(
        "edge_density_m_per_ha",
        "Remaining-forest edge density (approx.), New England counties",
        "05_fragmentation_edge_map",
        "PuOr_r",
        "Edge density of remaining (2000 minus loss) forest after 90 m aggregation.",
        "Edge density (m / ha remaining forest)",
    )


def fig_richness_map():
    import geopandas as gpd
    from paths import RAW

    routes = pd.read_csv(PROCESSED / "route_analysis_table.csv")
    routes = routes.dropna(subset=["late_richness", "Longitude", "Latitude"])
    counties = gpd.read_file(RAW / "census" / "boundaries" / "county" / "cb_2024_us_county_500k.shp")
    counties = counties[counties["STATEFP"].isin(["09", "23", "25", "33", "44", "50"])].to_crs("EPSG:5070")
    g = gpd.GeoDataFrame(routes, geometry=gpd.points_from_xy(routes.Longitude, routes.Latitude), crs="EPSG:4326").to_crs("EPSG:5070")
    fig, ax = plt.subplots(figsize=(7.2, 8.0))
    counties.plot(ax=ax, color="#e7e5e4", edgecolor="white", linewidth=0.4)
    g.plot(ax=ax, column="late_richness", cmap="cividis", markersize=28, legend=True, legend_kwds={"label": "Mean observed species / route-year", "shrink": 0.6})
    ax.set_axis_off()
    ax.set_title("BBS observed native-species richness, 2011–2024 (no 2020)")
    fig.text(0.08, 0.04, "Source: USGS BBS 1966–2024 (2025 release). Points are route start locations, not route paths. Counts are a detection-limited index.", fontsize=8, color=GREY)
    fig.savefig(FIGURES / "06_richness_map.png", bbox_inches="tight", facecolor="white")
    fig.savefig(MAPS / "06_richness_map.png", bbox_inches="tight", facecolor="white")
    fig.savefig(WEBSITE_DATA / "06_richness_map.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)
    CAPTIONS["06_richness_map"] = "Late-period BBS observed richness at route start points."


def _scatter(df, x, y, title, fname, xlabel, ylabel, caption):
    d = df.dropna(subset=[x, y])
    fig, ax = plt.subplots(figsize=(6.6, 5.2))
    ax.scatter(d[x], d[y], s=28, c=TEAL, alpha=0.75, edgecolor="none")
    if len(d) >= 8:
        coef = np.polyfit(d[x], d[y], 1)
        xs = np.linspace(d[x].min(), d[x].max(), 50)
        ax.plot(xs, np.polyval(coef, xs), color=RUST, lw=1.6)
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.text(0, -0.2, "USGS BBS 2011–2024 (no 2020) × Hansen GFC v1.12 in a 20 km start-point buffer. Line is ordinary least squares for display only.", transform=ax.transAxes, fontsize=8, color=GREY)
    _save(fig, fname, caption)


def fig_scatters():
    r = pd.read_csv(PROCESSED / "route_analysis_table.csv")
    _scatter(
        r,
        "forest2000_pct_of_land",
        "late_richness",
        "Forest cover vs observed bird richness (all native species)",
        "07_forest_vs_richness",
        "Year-2000 forest (% of land, ≥30% canopy)",
        "Mean observed species per route-year (2011–2024)",
        "Route-level forest amount vs late-period observed richness.",
    )
    gpath = PROCESSED / "route_guild_richness.csv"
    if gpath.exists():
        g = r.merge(pd.read_csv(gpath), on="route_id")
        _scatter(
            g,
            "forest2000_pct_of_land",
            "specialist_richness",
            "Forest cover vs forest-specialist richness (AVONET Forest + dense)",
            "08_forest_vs_specialists",
            "Year-2000 forest (% of land, ≥30% canopy)",
            "Mean forest-specialist species (2011–2024)",
            "Specialist richness uses AVONET Habitat=Forest and Habitat.Density=1.",
        )
        _scatter(
            g,
            "forest2000_pct_of_land",
            "generalist_richness",
            "Forest cover vs non-forest species richness",
            "09_forest_vs_generalists",
            "Year-2000 forest (% of land, ≥30% canopy)",
            "Mean non-forest species (2011–2024)",
            "Non-forest guild excludes AVONET Forest/Woodland and marine/coastal habitats.",
        )
        ch = g[g["enough_for_change"] == True]  # noqa: E712
        _scatter(
            ch,
            "loss_pct_of_forest2000",
            "specialist_change",
            "Tree-cover loss vs change in forest-specialist count index",
            "10_loss_vs_specialist_change",
            "Gross tree-cover loss 2001–2024 (% of year-2000 forest)",
            "Change in mean specialist count (late − early)",
            "Early=2001–2010, late=2011–2024 excluding 2020. Count index, not abundance.",
        )
        _scatter(
            g,
            "edge_density_m_per_ha",
            "specialist_richness",
            "Edge density vs forest-specialist richness (unadjusted)",
            "11_edge_vs_specialists",
            "Remaining-forest edge density (m / ha)",
            "Forest-specialist richness (2011–2024)",
            "Unadjusted. H4 requires this relationship after accounting for forest amount.",
        )


def fig_species_ranks():
    sp = pd.read_csv(RESULTS / "species_forest_associations.csv")
    pos = sp.nlargest(12, "rho_forest")
    neg = sp.nsmallest(12, "rho_forest")
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 6.2))
    for ax, d, title, color in (
        (axes[0], pos.sort_values("rho_forest"), "Strongest positive forest associations", TEAL),
        (axes[1], neg.sort_values("rho_forest", ascending=False), "Strongest negative forest associations", RUST),
    ):
        ax.barh(d["common_name"], d["rho_forest"], color=color)
        ax.axvline(0, color=INK, lw=0.8)
        ax.set_xlabel("Spearman ρ (mean count vs forest %)")
        ax.set_title(title)
    fig.text(
        0.06,
        0.02,
        "Species with ≥20 New England BBS routes (2011–2024). ρ is not abundance and is not adaptation. "
        "Error is shown in the results table (Fisher z 95% interval).",
        fontsize=8,
        color=GREY,
    )
    plt.tight_layout(rect=[0, 0.06, 1, 1])
    _save(fig, "12_species_forest_ranks", "Ranked species–forest Spearman correlations.")


def fig_guild_box():
    sp = pd.read_csv(RESULTS / "species_forest_associations.csv")
    sp = sp[sp["avonet_joined"] == True]  # noqa: E712
    sp["guild"] = np.where(sp["forest_specialist"] == True, "Forest specialist", np.where(sp["generalist_for_test"] == True, "Non-forest", "Other/woodland"))  # noqa: E712
    fig, ax = plt.subplots(figsize=(6.8, 4.8))
    data, labels = [], []
    for lab in ["Forest specialist", "Other/woodland", "Non-forest"]:
        vals = sp.loc[sp["guild"] == lab, "rho_forest"].dropna()
        if len(vals):
            data.append(vals)
            labels.append(f"{lab}\n(n={len(vals)})")
    ax.boxplot(data, tick_labels=labels, patch_artist=True, boxprops=dict(facecolor="#e7e5e4"), medianprops=dict(color=RUST, lw=2))
    ax.axhline(0, color=GREY, lw=0.8)
    ax.set_ylabel("Spearman ρ with forest cover")
    ax.set_title("Species–forest association by AVONET habitat class")
    ax.text(0, -0.2, "AVONET (Tobias et al. 2022). Forest specialist = Habitat Forest and dense understorey/midstorey (density=1).", transform=ax.transAxes, fontsize=8, color=GREY)
    _save(fig, "13_specialist_vs_generalist_rho", "Distribution of forest associations by habitat class.")


def fig_traits():
    sp = pd.read_csv(RESULTS / "species_forest_associations.csv")
    sp = sp.dropna(subset=["rho_forest", "Mass", "habitat_density_label"])
    fig, ax = plt.subplots(figsize=(6.6, 5.0))
    colors = {"dense": TEAL, "semi_open": OCHRE, "open": RUST}
    for lab, g in sp.groupby("habitat_density_label"):
        ax.scatter(np.log(g["Mass"]), g["rho_forest"], s=26, c=colors.get(lab, GREY), label=lab, alpha=0.8)
    ax.axhline(0, color=GREY, lw=0.8)
    ax.set_xlabel("ln body mass (g), AVONET")
    ax.set_ylabel("Spearman ρ with forest cover")
    ax.set_title("Does body mass or habitat density track forest association?")
    ax.legend(title="AVONET habitat density", frameon=False)
    ax.text(0, -0.2, "Exploratory. No phylogenetic correction. See H6 JSON for tests.", transform=ax.transAxes, fontsize=8, color=GREY)
    _save(fig, "14_traits_vs_rho", "Trait scatter: mass and habitat density vs forest ρ.")


def fig_priority_map():
    import geopandas as gpd
    from paths import RAW

    path = RESULTS / "county_conservation_score.csv"
    if not path.exists():
        return
    counties = gpd.read_file(RAW / "census" / "boundaries" / "county" / "cb_2024_us_county_500k.shp")
    counties = counties[counties["STATEFP"].isin(["09", "23", "25", "33", "44", "50"])].to_crs("EPSG:5070")
    s = pd.read_csv(path)
    s["GEOID"] = s["geoid"].astype(str).str.zfill(5)
    g = counties.merge(s, left_on="GEOID", right_on="GEOID")
    fig, ax = plt.subplots(figsize=(7.2, 8.0))
    g.plot(
        column="priority_score_unweighted",
        cmap="cividis",
        linewidth=0.3,
        edgecolor="white",
        legend=True,
        ax=ax,
        missing_kwds={"color": "#e7e5e4", "label": "Insufficient components"},
        legend_kwds={"label": "Project-derived score (0–1)", "shrink": 0.6},
    )
    ax.set_axis_off()
    ax.set_title("Potential Conservation Priority Areas Based on This Analysis")
    fig.text(
        0.08,
        0.03,
        "Not an official MassWildlife, PIF, or NABCI product. Unweighted mean of min–max scores: remaining forest, "
        "recent loss, edge density, population change, specialist richness (where BBS exists).",
        fontsize=8,
        color=GREY,
    )
    fig.savefig(FIGURES / "15_priority_map.png", bbox_inches="tight", facecolor="white")
    fig.savefig(MAPS / "15_priority_map.png", bbox_inches="tight", facecolor="white")
    fig.savefig(WEBSITE_DATA / "15_priority_map.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)
    CAPTIONS["15_priority_map"] = "Project-derived county priority score. Not official."


def _ne_counties():
    import geopandas as gpd
    from paths import RAW

    counties = gpd.read_file(RAW / "census" / "boundaries" / "county" / "cb_2024_us_county_500k.shp")
    counties = counties[counties["STATEFP"].isin(["09", "23", "25", "33", "44", "50"])].to_crs("EPSG:5070")
    return counties


def fig_specialist_map():
    import geopandas as gpd

    routes = pd.read_csv(PROCESSED / "route_analysis_table.csv")
    guild = pd.read_csv(PROCESSED / "route_guild_richness.csv")
    routes = routes.merge(guild, on="route_id")
    routes = routes.dropna(subset=["specialist_richness", "Longitude", "Latitude", "late_n_years"])
    routes = routes[routes["late_n_years"] >= 2]
    counties = _ne_counties()
    g = gpd.GeoDataFrame(
        routes, geometry=gpd.points_from_xy(routes.Longitude, routes.Latitude), crs="EPSG:4326"
    ).to_crs("EPSG:5070")
    fig, ax = plt.subplots(figsize=(7.2, 8.0))
    counties.plot(ax=ax, color="#e7e5e4", edgecolor="white", linewidth=0.4)
    g.plot(
        ax=ax,
        column="specialist_richness",
        cmap="YlGn",
        markersize=28,
        legend=True,
        legend_kwds={"label": "Mean forest-specialist species / route-year", "shrink": 0.6},
    )
    ax.set_axis_off()
    ax.set_title("Forest-specialist richness, 2011–2024 (no 2020)")
    fig.text(
        0.08,
        0.04,
        "AVONET Habitat=Forest and Habitat.Density=1. Points are BBS route starts, not route paths. "
        "Source: USGS BBS 2025 release × Hansen GFC v1.12.",
        fontsize=8,
        color=GREY,
    )
    fig.savefig(FIGURES / "16_specialist_richness_map.png", bbox_inches="tight", facecolor="white")
    fig.savefig(MAPS / "16_specialist_richness_map.png", bbox_inches="tight", facecolor="white")
    fig.savefig(WEBSITE_DATA / "16_specialist_richness_map.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)
    CAPTIONS["16_specialist_richness_map"] = "Late-period forest-specialist richness at BBS route starts."
    print("wrote map 16_specialist_richness_map")


def fig_quartile_box():
    r = pd.read_csv(PROCESSED / "route_analysis_table.csv")
    g = pd.read_csv(PROCESSED / "route_guild_richness.csv")
    m = r.merge(g, on="route_id")
    m = m.dropna(subset=["late_richness", "specialist_richness", "forest2000_pct_of_land", "late_n_years"])
    m = m[m["late_n_years"] >= 2]
    m["forest_q"] = pd.qcut(
        m["forest2000_pct_of_land"],
        4,
        labels=["Q1\nlowest forest", "Q2", "Q3", "Q4\nhighest forest"],
    )
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 4.8), sharex=True)
    for ax, col, title, ylab in (
        (axes[0], "late_richness", "All native species", "Mean observed species / route-year"),
        (axes[1], "specialist_richness", "Forest specialists", "Mean specialist species / route-year"),
    ):
        data, labels = [], []
        for lab, grp in m.groupby("forest_q", observed=True):
            data.append(grp[col].dropna().values)
            labels.append(f"{lab}\n(n={len(grp)})")
        ax.boxplot(data, tick_labels=labels, patch_artist=True, boxprops=dict(facecolor="#e7e5e4"), medianprops=dict(color=RUST, lw=2))
        ax.set_title(title)
        ax.set_ylabel(ylab)
    fig.suptitle("Observed richness by year-2000 forest-cover quartile", y=1.02)
    fig.text(
        0.06,
        -0.04,
        "Quartiles of Hansen forest % in a 20 km start-point buffer. Boxes are descriptive; H1/H2 tests are the Spearman/OLS results.",
        fontsize=8,
        color=GREY,
    )
    plt.tight_layout()
    _save(fig, "17_richness_by_forest_quartile", "All-bird and specialist richness by forest-cover quartile.")


def fig_shannon():
    r = pd.read_csv(PROCESSED / "route_analysis_table.csv")
    d = r.dropna(subset=["late_shannon", "forest2000_pct_of_land", "late_n_years"])
    d = d[d["late_n_years"] >= 2]
    rho, p = stats.spearmanr(d["late_shannon"], d["forest2000_pct_of_land"])
    fig, ax = plt.subplots(figsize=(6.6, 5.2))
    ax.scatter(d["forest2000_pct_of_land"], d["late_shannon"], s=28, c=TEAL, alpha=0.75, edgecolor="none")
    coef = np.polyfit(d["forest2000_pct_of_land"], d["late_shannon"], 1)
    xs = np.linspace(d["forest2000_pct_of_land"].min(), d["forest2000_pct_of_land"].max(), 50)
    ax.plot(xs, np.polyval(coef, xs), color=RUST, lw=1.6)
    ax.set_xlabel("Year-2000 forest (% of land, ≥30% canopy)")
    ax.set_ylabel("Mean Shannon H′ (count-index proportions)")
    ax.set_title("Forest cover vs Shannon diversity (exploratory)")
    ax.text(
        0,
        -0.22,
        f"Spearman ρ = {rho:.2f}, p = {p:.3f}, n = {len(d)}. Shannon was not part of the H1 support rule. "
        "Computed on BBS count proportions, not true abundances.",
        transform=ax.transAxes,
        fontsize=8,
        color=GREY,
    )
    _save(
        fig,
        "18_shannon_vs_forest",
        "Exploratory Shannon H′ vs forest cover. Not a pre-specified hypothesis test.",
    )


def fig_driver_map():
    counties = _ne_counties()
    stats = pd.read_csv(PROCESSED / "county_analysis_table.csv")
    stats["GEOID"] = stats["geoid"].astype(str).str.zfill(5)
    g = counties.merge(stats, left_on="GEOID", right_on="GEOID")
    colors = {
        "Logging": TEAL,
        "Settlements and infrastructure": RUST,
        "Permanent agriculture": OCHRE,
    }
    fig, ax = plt.subplots(figsize=(7.2, 8.0))
    g.plot(ax=ax, color="#e7e5e4", edgecolor="white", linewidth=0.4)
    for lab, col in colors.items():
        sub = g[g["dominant_driver"] == lab]
        if len(sub):
            sub.plot(ax=ax, color=col, edgecolor="white", linewidth=0.3, label=lab)
    ax.legend(frameon=False, loc="lower right", title="Zonal-mode driver")
    ax.set_axis_off()
    ax.set_title("Dominant mapped tree-cover-loss driver (WRI/DeepMind 1 km, 2001–2024)")
    fig.text(
        0.08,
        0.03,
        "County-equivalent zonal mode of the 1 km driver raster (v1.2). A 1 km class is not a timber-sale or parcel record. "
        "Source: Sims et al. / WRI Zenodo 10.5281/zenodo.15366671.",
        fontsize=8,
        color=GREY,
    )
    fig.savefig(FIGURES / "19_dominant_driver_map.png", bbox_inches="tight", facecolor="white")
    fig.savefig(MAPS / "19_dominant_driver_map.png", bbox_inches="tight", facecolor="white")
    fig.savefig(WEBSITE_DATA / "19_dominant_driver_map.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)
    CAPTIONS["19_dominant_driver_map"] = "Dominant WRI/DeepMind loss driver by county-equivalent zonal mode."
    print("wrote map 19_dominant_driver_map")


def fig_loss_vs_population():
    c = pd.read_csv(PROCESSED / "county_analysis_table.csv")
    d = c.dropna(subset=["loss_pct_of_forest2000", "pop_pct_change_2020_2024"])
    rho, p = stats.spearmanr(d["loss_pct_of_forest2000"], d["pop_pct_change_2020_2024"])
    colors = {
        "Logging": TEAL,
        "Settlements and infrastructure": RUST,
        "Permanent agriculture": OCHRE,
    }
    fig, ax = plt.subplots(figsize=(6.8, 5.2))
    for lab, col in colors.items():
        sub = d[d["dominant_driver"] == lab]
        ax.scatter(sub["pop_pct_change_2020_2024"], sub["loss_pct_of_forest2000"], s=32, c=col, label=lab, alpha=0.85)
    ax.axvline(0, color=GREY, lw=0.8)
    ax.set_xlabel("Population change 2020–2024 (%)")
    ax.set_ylabel("Gross tree-cover loss 2001–2024 (% of 2000 forest)")
    ax.set_title("Recent population change vs mapped tree-cover loss")
    ax.legend(frameon=False, title="Dominant driver")
    ax.text(
        0,
        -0.24,
        f"Spearman ρ = {rho:.2f}, p = {p:.3f}, n = {len(d)}. Connecticut uses 2020–2024 because 2010 county-equivalents "
        "are not comparable. Association only — not a causal attribution of loss.",
        transform=ax.transAxes,
        fontsize=8,
        color=GREY,
    )
    _save(
        fig,
        "20_loss_vs_population_change",
        "County tree-cover loss vs 2020–2024 population change. Exploratory confounder plot.",
    )


def fig_annual_loss_by_state():
    c = pd.read_csv(PROCESSED / "county_analysis_table.csv")
    year_cols = [col for col in c.columns if col.startswith("loss_pixels_20")]
    long = c.melt(
        id_vars=["statefp", "pixel_area_km2_approx"],
        value_vars=year_cols,
        var_name="col",
        value_name="pixels",
    )
    long["year"] = long["col"].str.extract(r"(\d{4})").astype(int)
    long["km2"] = long["pixels"] * long["pixel_area_km2_approx"]
    long["state"] = long["statefp"].astype(str).str.zfill(2).map(NE_NAMES)
    by = long.groupby(["state", "year"], as_index=False)["km2"].sum()
    states = ["Maine", "New Hampshire", "Vermont", "Massachusetts", "Connecticut", "Rhode Island"]
    fig, axes = plt.subplots(2, 3, figsize=(10.2, 6.0), sharex=True)
    for ax, st in zip(axes.ravel(), states):
        s = by[by["state"] == st]
        ax.bar(s["year"], s["km2"], color=TEAL if st != "Maine" else RUST, width=0.85)
        ax.set_title(st)
        ax.set_ylabel("km²")
    fig.suptitle("Approximate annual gross tree-cover loss by state, 2001–2024")
    fig.text(
        0.06,
        0.01,
        "Hansen GFC v1.12. Y-axis scales differ. Maine’s harvest-dominated loss is an order of magnitude larger than southern states. Not net deforestation.",
        fontsize=8,
        color=GREY,
    )
    plt.tight_layout(rect=[0, 0.05, 1, 0.96])
    _save(fig, "21_annual_loss_by_state", "Annual gross tree-cover loss by New England state. Independent y-axis scales.")


def fig_hotspot_map():
    counties = _ne_counties()
    stats = pd.read_csv(PROCESSED / "county_analysis_table.csv")
    stats["GEOID"] = stats["geoid"].astype(str).str.zfill(5)
    g = counties.merge(stats, left_on="GEOID", right_on="GEOID")
    q80 = g["loss_pct_of_forest2000"].quantile(0.8)
    g["hotspot"] = np.where(g["loss_pct_of_forest2000"] >= q80, "Upper quintile of loss %", "Other")
    fig, ax = plt.subplots(figsize=(7.2, 8.0))
    g[g["hotspot"] == "Other"].plot(ax=ax, color="#e7e5e4", edgecolor="white", linewidth=0.4)
    g[g["hotspot"] != "Other"].plot(ax=ax, color=RUST, edgecolor="white", linewidth=0.4)
    ax.set_axis_off()
    ax.set_title("Upper quintile of gross tree-cover loss (% of year-2000 forest)")
    fig.text(
        0.08,
        0.03,
        f"Threshold: ≥ {q80:.1f}% of year-2000 forest lost, 2001–2024. These units are mostly northern industrial forest. "
        "Source: Hansen GFC v1.12; Census 2024 county-equivalents.",
        fontsize=8,
        color=GREY,
    )
    fig.savefig(FIGURES / "22_loss_hotspot_quintile_map.png", bbox_inches="tight", facecolor="white")
    fig.savefig(MAPS / "22_loss_hotspot_quintile_map.png", bbox_inches="tight", facecolor="white")
    fig.savefig(WEBSITE_DATA / "22_loss_hotspot_quintile_map.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)
    CAPTIONS["22_loss_hotspot_quintile_map"] = "Counties in the upper quintile of 2001–2024 loss as % of 2000 forest."
    print("wrote map 22_loss_hotspot_quintile_map")


def write_caption_file():
    (FIGURES / "captions.json").write_text(json.dumps(CAPTIONS, indent=2), encoding="utf-8")
    (WEBSITE_DATA / "captions.json").write_text(json.dumps(CAPTIONS, indent=2), encoding="utf-8")


def main() -> None:
    ensure_dirs()
    WEBSITE_DATA.mkdir(parents=True, exist_ok=True)
    fig_annual_loss()
    fig_forest_cover_time_proxy()
    fig_county_maps()
    fig_richness_map()
    fig_scatters()
    fig_species_ranks()
    fig_guild_box()
    fig_traits()
    fig_priority_map()
    fig_specialist_map()
    fig_quartile_box()
    fig_shannon()
    fig_driver_map()
    fig_loss_vs_population()
    fig_annual_loss_by_state()
    fig_hotspot_map()
    write_caption_file()
    print("figures done", len(CAPTIONS))


if __name__ == "__main__":
    main()
