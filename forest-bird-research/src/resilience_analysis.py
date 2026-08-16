#!/usr/bin/env python3
"""Parts V–VIII, XI — species forest associations, traits, index go/no-go, conservation score."""

from __future__ import annotations

import json

import numpy as np
import pandas as pd
from scipy import stats

from bird_analysis import fit_ols, spearman_safe
from paths import PROCESSED, RAW, RESULTS, ensure_dirs

MIN_ROUTES = 20
# "Neutral" requires CI-like interval from Fisher z that excludes |rho|>=0.25
NEUTRAL_ABS_RHO = 0.25

MIGRATION_LABEL = {1: "sedentary", 2: "partially_migratory", 3: "migratory"}
DENSITY_LABEL = {1: "dense", 2: "semi_open", 3: "open"}


def load_avonet() -> pd.DataFrame:
    xl = pd.ExcelFile(RAW / "avonet" / "AVONET_Supplementary_dataset_1.xlsx")
    eb = pd.read_excel(xl, "AVONET2_eBird")
    bl = pd.read_excel(xl, "AVONET1_BirdLife")
    keep = [
        "Species2",
        "Habitat",
        "Habitat.Density",
        "Migration",
        "Trophic.Level",
        "Trophic.Niche",
        "Primary.Lifestyle",
        "Mass",
    ]
    eb = eb[keep].rename(columns={"Species2": "scientific_name"})
    if "Range.Size" in bl.columns:
        rng = bl[["Species1", "Range.Size"]].rename(columns={"Species1": "scientific_name", "Range.Size": "range_size_km2"})
        eb = eb.merge(rng, on="scientific_name", how="left")
    eb["habitat_density_label"] = eb["Habitat.Density"].map(DENSITY_LABEL)
    eb["migration_label"] = eb["Migration"].map(MIGRATION_LABEL)
    eb["forest_specialist"] = (eb["Habitat"] == "Forest") & (eb["Habitat.Density"] == 1)
    eb["forest_associated"] = eb["Habitat"].isin(["Forest", "Woodland"])
    eb["nonforest"] = ~eb["forest_associated"]
    eb["human_modified"] = eb["Habitat"] == "Human Modified"
    # generalist for H2: not forest/woodland, excluding marine/coastal (poorly sampled on BBS)
    eb["generalist_for_test"] = eb["nonforest"] & ~eb["Habitat"].isin(["Marine", "Coastal"])
    eb["binomial"] = eb["scientific_name"].astype(str).str.split().str[:2].str.join(" ")
    return eb


def fisher_ci(rho: float, n: int, alpha: float = 0.05) -> tuple[float, float]:
    if n <= 3 or pd.isna(rho) or abs(rho) >= 1:
        return (np.nan, np.nan)
    z = np.arctanh(rho)
    se = 1 / np.sqrt(n - 3)
    from scipy.stats import norm

    zcrit = norm.ppf(1 - alpha / 2)
    return float(np.tanh(z - zcrit * se)), float(np.tanh(z + zcrit * se))


def species_slopes(species_route: pd.DataFrame, routes: pd.DataFrame, avonet: pd.DataFrame) -> pd.DataFrame:
    m = species_route.merge(
        routes[["route_id", "forest2000_pct_of_land", "loss_pct_of_forest2000", "edge_density_m_per_ha"]],
        on="route_id",
        how="inner",
    )
    rows = []
    for keys, g in m.groupby(["AOU", "English_Common_Name", "scientific_name", "Family"]):
        g = g.dropna(subset=["mean_count", "forest2000_pct_of_land"])
        n = g["route_id"].nunique()
        if n < MIN_ROUTES:
            continue
        rho, p = stats.spearmanr(g["mean_count"], g["forest2000_pct_of_land"])
        lo, hi = fisher_ci(float(rho), n)
        rho_loss = p_loss = np.nan
        if g["loss_pct_of_forest2000"].notna().sum() >= MIN_ROUTES:
            rho_loss, p_loss = stats.spearmanr(g["mean_count"], g["loss_pct_of_forest2000"])
        rho_edge = np.nan
        if g["edge_density_m_per_ha"].notna().sum() >= MIN_ROUTES:
            rho_edge, _ = stats.spearmanr(g["mean_count"], g["edge_density_m_per_ha"])
        rows.append(
            {
                "AOU": keys[0],
                "common_name": keys[1],
                "scientific_name": keys[2],
                "family": keys[3],
                "n_routes": n,
                "mean_count": float(g["mean_count"].mean()),
                "rho_forest": float(rho),
                "p_forest": float(p),
                "rho_forest_ci95_low": lo,
                "rho_forest_ci95_high": hi,
                "rho_loss": float(rho_loss) if pd.notna(rho_loss) else np.nan,
                "p_loss": float(p_loss) if pd.notna(p_loss) else np.nan,
                "rho_edge": float(rho_edge) if pd.notna(rho_edge) else np.nan,
            }
        )
    out = pd.DataFrame(rows)
    out = out.dropna(subset=["rho_forest"])
    out["binomial"] = out["scientific_name"].astype(str).str.split().str[:2].str.join(" ")
    out = out.merge(avonet, on="scientific_name", how="left", suffixes=("", "_av"))
    missing = out["Habitat"].isna()
    if missing.any():
        av2 = avonet.drop_duplicates("binomial")
        out = out.merge(av2, on="binomial", how="left", suffixes=("", "_bin"))
        for col in ["Habitat", "Habitat.Density", "Migration", "Trophic.Level", "Trophic.Niche", "Primary.Lifestyle", "Mass", "forest_specialist", "forest_associated", "nonforest", "generalist_for_test", "habitat_density_label", "migration_label", "range_size_km2"]:
            src = f"{col}_bin"
            if src in out.columns:
                out[col] = out[col].where(out[col].notna(), out[src])
    out["avonet_joined"] = out["Habitat"].notna()
    out["relationship"] = "insufficient_precision"
    pos = (out["rho_forest_ci95_low"] > 0)
    neg = (out["rho_forest_ci95_high"] < 0)
    narrow_zero = (
        (out["rho_forest_ci95_low"] <= 0)
        & (out["rho_forest_ci95_high"] >= 0)
        & (out["rho_forest_ci95_low"] > -NEUTRAL_ABS_RHO)
        & (out["rho_forest_ci95_high"] < NEUTRAL_ABS_RHO)
    )
    out.loc[pos, "relationship"] = "positive_with_forest"
    out.loc[neg, "relationship"] = "negative_with_forest"
    out.loc[narrow_zero, "relationship"] = "neutral_narrow_ci"
    return out


def official_trends() -> pd.DataFrame:
    path = RAW / "bbs_trends" / "BBS_1966-2022_core_trend2.csv"
    t = pd.read_csv(path, encoding="latin-1")
    t.columns = [c.strip() for c in t.columns]
    t["Region Name"] = t["Region Name"].astype(str).str.strip()
    keep_regions = {
        "Connecticut",
        "Maine",
        "Massachusetts",
        "New Hampshire",
        "Rhode Island",
        "Vermont",
        "Atlantic Northern Forest",
        "New England/mid-atlantic Coast",
    }
    t = t[t["Region Name"].isin(keep_regions)].copy()
    t["scientific_or_common"] = t["Species Name"].astype(str).str.strip()
    return t


def guild_route_table(counts: pd.DataFrame, avonet: pd.DataFrame, routes: pd.DataFrame) -> pd.DataFrame:
    c = counts.merge(avonet[["scientific_name", "forest_specialist", "generalist_for_test"]], on="scientific_name", how="left")
    c["forest_specialist"] = c["forest_specialist"].fillna(False)
    c["generalist_for_test"] = c["generalist_for_test"].fillna(False)
    late = c[c["Year"] >= 2011]
    early = c[c["Year"] <= 2010]

    def rich(df, flag, name):
        sub = df[df[flag] == True]  # noqa: E712
        return sub.groupby("route_id")["scientific_name"].nunique().rename(name)

    def mean_count(df, flag, name):
        sub = df[df[flag] == True]  # noqa: E712
        return sub.groupby(["route_id", "Year"])["count"].sum().groupby("route_id").mean().rename(name)

    out = pd.DataFrame({"route_id": routes["route_id"].unique()}).set_index("route_id")
    out = out.join(rich(late, "forest_specialist", "specialist_richness"), how="left")
    out = out.join(rich(late, "generalist_for_test", "generalist_richness"), how="left")
    out = out.join(mean_count(late, "forest_specialist", "specialist_count_late"), how="left")
    out = out.join(mean_count(early, "forest_specialist", "specialist_count_early"), how="left")
    out = out.join(mean_count(late, "generalist_for_test", "generalist_count_late"), how="left")
    out = out.join(mean_count(early, "generalist_for_test", "generalist_count_early"), how="left")
    out = out.fillna(0)
    out["specialist_change"] = out["specialist_count_late"] - out["specialist_count_early"]
    out["generalist_change"] = out["generalist_count_late"] - out["generalist_count_early"]
    return out.reset_index()


def resilience_index_decision(sp: pd.DataFrame) -> dict:
    """Go/no-go for a composite Forest Resilience Index."""
    have = sp.dropna(subset=["rho_forest", "Mass"])
    # independence: official trend join rate
    decision = {
        "attempted": True,
        "used": False,
        "reason": "",
        "components_considered": [
            "rho_forest (from this analysis — NOT independent of the ranking we want)",
            "AVONET Habitat.Density / Habitat (independent trait)",
            "official USGS BBS regional trend (independent analysis, if joined)",
        ],
    }
    # Circular if the index is mostly rho_forest. Require an independent component
    # that actually correlates with rho_forest in a theoretically expected way.
    if "usgs_trend_atlantic_northern_forest" in have.columns:
        sub = have.dropna(subset=["usgs_trend_atlantic_northern_forest"])
        if len(sub) >= 30:
            rho, p = stats.spearmanr(sub["rho_forest"], sub["usgs_trend_atlantic_northern_forest"])
            decision["rho_forest_vs_official_trend"] = {"n": int(len(sub)), "rho": float(rho), "p": float(p)}
    dens = have.dropna(subset=["Habitat.Density"])
    if len(dens) >= 30:
        rho, p = stats.spearmanr(dens["rho_forest"], dens["Habitat.Density"])
        decision["rho_forest_vs_habitat_density"] = {"n": int(len(dens)), "rho": float(rho), "p": float(p)}
    # Do not build a composite: the main empirical signal IS rho_forest.
    # Combining it with traits would double-count habitat and hide uncertainty.
    decision["used"] = False
    decision["reason"] = (
        "A single Forest Resilience Index was not used. The primary empirical quantity "
        "is the species–forest Spearman correlation. Adding AVONET habitat into the same "
        "score would mix an independent classification with the result it is meant to explain. "
        "Official USGS trends are reported beside the correlation instead of being averaged into it. "
        "Components are presented separately."
    )
    return decision


def conservation_score(county: pd.DataFrame) -> pd.DataFrame:
    c = county.copy()
    # Counties with no BBS richness stay unscored for the bird component
    def mm(s):
        s = s.astype(float)
        if s.notna().sum() < 2 or s.max() == s.min():
            return pd.Series(np.nan, index=s.index)
        return (s - s.min()) / (s.max() - s.min())

    c["s_forest"] = mm(c["remaining_forest_pct_of_land"])
    c["s_loss"] = mm(c["loss_pct_of_forest2000"])
    c["s_edge"] = mm(c["edge_density_m_per_ha"])
    pop_col = "pop_pct_change_2020_2024" if "pop_pct_change_2020_2024" in c.columns else "pop_pct_change_2010_2024"
    c["s_pop"] = mm(c[pop_col])
    if "mean_late_specialist_richness" in c.columns:
        c["s_spec"] = mm(c["mean_late_specialist_richness"])
    else:
        c["s_spec"] = np.nan
    parts = ["s_forest", "s_loss", "s_edge", "s_pop", "s_spec"]
    c["n_components"] = c[parts].notna().sum(axis=1)
    c["priority_score_unweighted"] = c[parts].mean(axis=1)
    # sensitivity: down-weight development
    c["priority_score_alt"] = (
        0.3 * c["s_forest"].fillna(0)
        + 0.3 * c["s_spec"].fillna(0)
        + 0.2 * c["s_loss"].fillna(0)
        + 0.15 * c["s_edge"].fillna(0)
        + 0.05 * c["s_pop"].fillna(0)
    )
    c["priority_label"] = "Potential Conservation Priority Areas Based on This Analysis"
    c.loc[c["n_components"] < 3, "priority_score_unweighted"] = np.nan
    return c


def main() -> None:
    ensure_dirs()
    avonet = load_avonet()
    avonet.to_csv(PROCESSED / "avonet_join_table.csv", index=False)
    routes = pd.read_csv(PROCESSED / "route_analysis_table.csv")
    species_route = pd.read_csv(PROCESSED / "bbs_species_route_late.csv")
    counts = pd.read_csv(PROCESSED / "bbs_ne_counts.csv")

    guild = guild_route_table(counts, avonet, routes)
    guild.to_csv(PROCESSED / "route_guild_richness.csv", index=False)

    sp = species_slopes(species_route, routes, avonet)
    # official trends
    tr = official_trends()
    # Species Name in BBS analysis is usually English name
    atl = tr[tr["Region Name"] == "Atlantic Northern Forest"][["scientific_or_common", "Trend", "2.5%CI", "97.5%CI", "N Routes"]]
    atl = atl.rename(
        columns={
            "scientific_or_common": "common_name",
            "Trend": "usgs_trend_atlantic_northern_forest",
            "2.5%CI": "usgs_trend_anf_ci_low",
            "97.5%CI": "usgs_trend_anf_ci_high",
            "N Routes": "usgs_trend_anf_n_routes",
        }
    )
    sp = sp.merge(atl, on="common_name", how="left")
    unmatched_avonet = sp.loc[~sp["avonet_joined"], ["common_name", "scientific_name"]]
    unmatched_avonet.to_csv(PROCESSED / "unmatched_avonet.csv", index=False)
    sp.to_csv(RESULTS / "species_forest_associations.csv", index=False)

    # H5
    ok = sp[sp["avonet_joined"]].copy()
    h5 = {
        "n_species_modeled": int(len(sp)),
        "n_joined_avonet": int(ok["avonet_joined"].sum()) if len(sp) else 0,
        "n_unmatched_avonet": int((~sp["avonet_joined"]).sum()) if len(sp) else 0,
        "specialist_mean_rho": float(ok.loc[ok["forest_specialist"] == True, "rho_forest"].mean()) if len(ok) else np.nan,  # noqa: E712
        "nonforest_mean_rho": float(ok.loc[ok["generalist_for_test"] == True, "rho_forest"].mean()) if len(ok) else np.nan,  # noqa: E712
    }
    spec_r = ok.loc[ok["forest_specialist"] == True, "rho_forest"].dropna()  # noqa: E712
    gen_r = ok.loc[ok["generalist_for_test"] == True, "rho_forest"].dropna()  # noqa: E712
    h5["n_specialists"] = int(len(spec_r))
    h5["n_nonforest"] = int(len(gen_r))
    if len(spec_r) >= 8 and len(gen_r) >= 8:
        u = stats.mannwhitneyu(spec_r, gen_r, alternative="greater")
        h5["mannwhitney_specialist_gt_generalist"] = {"U": float(u.statistic), "p": float(u.pvalue)}
    (RESULTS / "h5_species_guilds.json").write_text(json.dumps(h5, indent=2), encoding="utf-8")

    # H6 traits
    t = ok.dropna(subset=["rho_forest", "Mass", "Habitat.Density", "Migration"])
    h6 = {"n": int(len(t))}
    if len(t) >= 40:
        X = t[["Mass", "Habitat.Density", "Migration"]].copy()
        X["log_mass"] = np.log(X["Mass"])
        h6["ols"] = fit_ols(t["rho_forest"], X[["log_mass", "Habitat.Density", "Migration"]])
        h6["univariate"] = {
            "log_mass": spearman_safe(t["rho_forest"], np.log(t["Mass"])),
            "habitat_density": spearman_safe(t["rho_forest"], t["Habitat.Density"]),
            "migration": spearman_safe(t["rho_forest"], t["Migration"]),
        }
    else:
        h6["note"] = "Species sample < 40; multivariate trait model not fit."
        h6["univariate"] = {
            "log_mass": spearman_safe(t["rho_forest"], np.log(t["Mass"])) if len(t) else {},
            "habitat_density": spearman_safe(t["rho_forest"], t["Habitat.Density"]) if len(t) else {},
        }
    (RESULTS / "h6_traits.json").write_text(json.dumps(h6, indent=2), encoding="utf-8")

    idx = resilience_index_decision(sp)
    (RESULTS / "resilience_index_decision.json").write_text(json.dumps(idx, indent=2), encoding="utf-8")

    # county bird means for conservation score
    county = pd.read_csv(PROCESSED / "county_analysis_table.csv")
    rg = routes.merge(guild, on="route_id", how="left")
    county_bird = rg.groupby("geoid", as_index=False).agg(
        n_bbs_routes=("route_id", "nunique"),
        mean_late_richness=("late_richness", "mean"),
        mean_late_specialist_richness=("specialist_richness", "mean"),
    )
    county["geoid"] = county["geoid"].astype(str).str.zfill(5)
    county_bird["geoid"] = county_bird["geoid"].astype(str).str.zfill(5)
    county = county.merge(county_bird, on="geoid", how="left")
    scored = conservation_score(county)
    scored.to_csv(RESULTS / "county_conservation_score.csv", index=False)

    # case-study candidates: 3 most positive forest specialists / associated, 3 most negative
    pos = ok[ok["forest_associated"] == True].nlargest(8, "rho_forest")  # noqa: E712
    neg = ok[ok["forest_associated"] == True].nsmallest(8, "rho_forest")  # noqa: E712
    pos.to_csv(RESULTS / "case_study_candidates_positive.csv", index=False)
    neg.to_csv(RESULTS / "case_study_candidates_negative.csv", index=False)
    print(f"species modeled {len(sp)} avonet join {sp['avonet_joined'].mean():.2f}")
    print("index used", idx["used"])


if __name__ == "__main__":
    main()
