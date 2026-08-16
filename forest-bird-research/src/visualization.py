#!/usr/bin/env python3
"""Publication-style figures and maps from processed tables only."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd

from paths import FIGURES, MAPS, PROCESSED, RESULTS, WEBSITE_DATA, ensure_dirs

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
    write_caption_file()
    print("figures done", len(CAPTIONS))


if __name__ == "__main__":
    main()
