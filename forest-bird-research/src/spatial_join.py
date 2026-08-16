#!/usr/bin/env python3
"""Join BBS routes and counties to forest, climate, population, and roads.

Unmatched records are written to data/processed/unmatched_*.csv.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from paths import EARLY_YEARS, LATE_YEARS, NE_FIPS, NE_NAMES, PROCESSED, RAW, ensure_dirs


def load_population() -> pd.DataFrame:
    pep24 = pd.read_csv(RAW / "census" / "co-est2024-alldata.csv", encoding="latin-1")
    pep20 = pd.read_csv(RAW / "census" / "co-est2020-alldata.csv", encoding="latin-1")
    pep24 = pep24[pep24["SUMLEV"] == 50]
    pep20 = pep20[pep20["SUMLEV"] == 50]
    pep24["geoid"] = pep24["STATE"].astype(str).str.zfill(2) + pep24["COUNTY"].astype(str).str.zfill(3)
    pep20["geoid"] = pep20["STATE"].astype(str).str.zfill(2) + pep20["COUNTY"].astype(str).str.zfill(3)
    pep24 = pep24[pep24["STATE"].astype(str).str.zfill(2).isin(NE_FIPS)]
    pep20 = pep20[pep20["STATE"].astype(str).str.zfill(2).isin(NE_FIPS)]
    # 2010 county FIPS do not match 2024 Connecticut planning-region FIPS.
    # Use 2020–2024 from the 2024 vintage for a consistent geography.
    out = pep24[["geoid", "STNAME", "CTYNAME", "POPESTIMATE2020", "POPESTIMATE2024"]].copy()
    out = out.rename(columns={"POPESTIMATE2020": "pop_2020", "POPESTIMATE2024": "pop_2024"})
    for col in ("pop_2020", "pop_2024"):
        out[col] = pd.to_numeric(out[col].astype(str).str.replace(",", "", regex=False), errors="coerce")
    pop2010_col = "CENSUS2010POP" if "CENSUS2010POP" in pep20.columns else "POPESTIMATE2010"
    p10 = pep20[["geoid", pop2010_col]].copy()
    p10["pop_2010"] = pd.to_numeric(p10[pop2010_col].astype(str).str.replace(",", "", regex=False), errors="coerce")
    out = out.merge(p10[["geoid", "pop_2010"]], on="geoid", how="left")
    return out


def load_climate() -> pd.DataFrame:
    """Parse NOAA ClimDiv county monthly files (tmpccy / pcpncy)."""
    clim_dir = RAW / "noaa_climdiv"
    tmp_files = list(clim_dir.glob("climdiv-tmpccy*"))
    pcp_files = list(clim_dir.glob("climdiv-pcpncy*"))
    if not tmp_files or not pcp_files:
        print("NOAA ClimDiv county files missing; climate columns will be NA.")
        return pd.DataFrame(columns=["geoid", "early_jun_temp_c", "late_jun_temp_c", "early_ann_precip_mm", "late_ann_precip_mm"])

    def parse(path: Path, kind: str) -> pd.DataFrame:
        rows = []
        with path.open() as f:
            for line in f:
                line = line.rstrip("\n")
                if len(line) < 18:
                    continue
                ident = line[:11].strip()
                if len(ident) < 11:
                    continue
                st, cty, year = ident[0:2], ident[2:5], ident[7:11]
                if st not in NE_FIPS:
                    continue
                try:
                    year_i = int(year)
                except ValueError:
                    continue
                if year_i < 2001 or year_i > 2024 or year_i == 2020:
                    continue
                rest = line[11:]
                vals = []
                # monthly values are typically 7-character fields
                if len(rest) >= 84:
                    for i in range(12):
                        chunk = rest[i * 7 : (i + 1) * 7].strip()
                        try:
                            v = float(chunk)
                        except ValueError:
                            v = np.nan
                        if v < -90:
                            v = np.nan
                        vals.append(v)
                else:
                    parts = rest.split()
                    for p in parts[:12]:
                        try:
                            v = float(p)
                        except ValueError:
                            v = np.nan
                        if v is not np.nan and v < -90:
                            v = np.nan
                        vals.append(v)
                    while len(vals) < 12:
                        vals.append(np.nan)
                rec = {"statefp": st, "countyfp": cty, "year": year_i}
                if kind == "tmp":
                    rec["jun_temp_f"] = vals[5]
                    rec["ann_temp_f"] = float(np.nanmean(vals))
                else:
                    rec["ann_precip_in"] = float(np.nansum(vals))
                rows.append(rec)
        return pd.DataFrame(rows)

    tmp = parse(tmp_files[0], "tmp")
    pcp = parse(pcp_files[0], "pcp")
    if tmp.empty:
        return pd.DataFrame(columns=["geoid", "early_jun_temp_c", "late_jun_temp_c", "early_ann_precip_mm", "late_ann_precip_mm"])
    df = tmp.merge(pcp, on=["statefp", "countyfp", "year"], how="outer")
    df["geoid"] = df["statefp"] + df["countyfp"]
    df["jun_temp_c"] = (df["jun_temp_f"] - 32) * 5 / 9
    df["ann_precip_mm"] = df["ann_precip_in"] * 25.4
    early = df[df["year"].isin(EARLY_YEARS)].groupby("geoid").agg(
        early_jun_temp_c=("jun_temp_c", "mean"),
        early_ann_precip_mm=("ann_precip_mm", "mean"),
    )
    late = df[df["year"].isin(LATE_YEARS)].groupby("geoid").agg(
        late_jun_temp_c=("jun_temp_c", "mean"),
        late_ann_precip_mm=("ann_precip_mm", "mean"),
    )
    return early.join(late, how="outer").reset_index()


def load_roads() -> pd.DataFrame:
    import geopandas as gpd

    counties = gpd.read_file(RAW / "census" / "boundaries" / "county" / "cb_2024_us_county_500k.shp")
    counties = counties[counties["STATEFP"].isin(NE_FIPS)].to_crs("EPSG:5070")
    frames = []
    for fips in NE_FIPS:
        shp = list((RAW / "census" / "roads" / fips).glob("*.shp"))
        if not shp:
            continue
        r = gpd.read_file(shp[0]).to_crs("EPSG:5070")
        frames.append(r[["geometry"]])
    if not frames:
        return pd.DataFrame(columns=["geoid", "prisec_road_km", "road_km_per_km2"])
    roads = pd.concat(frames, ignore_index=True)
    roads = gpd.GeoDataFrame(roads, geometry="geometry", crs="EPSG:5070")
    # length per county via intersection
    rows = []
    for _, c in counties.iterrows():
        inter = roads.clip(c.geometry)
        length_km = float(inter.length.sum() / 1000.0) if len(inter) else 0.0
        area_km2 = float(c.geometry.area / 1e6)
        rows.append(
            {
                "geoid": c["GEOID"],
                "prisec_road_km": length_km,
                "land_km2_albers": area_km2,
                "road_km_per_km2": length_km / area_km2 if area_km2 else np.nan,
            }
        )
    return pd.DataFrame(rows)


def main() -> None:
    import geopandas as gpd

    ensure_dirs()
    forest_c = pd.read_csv(PROCESSED / "forest_county_stats.csv")
    forest_c["geoid"] = forest_c["geoid"].astype(str).str.zfill(5)
    pop = load_population()
    clim = load_climate()
    roads = load_roads()

    county = forest_c.merge(pop, on="geoid", how="left")
    county = county.merge(clim, on="geoid", how="left")
    county = county.merge(roads, on="geoid", how="left")
    county["state_name"] = county["statefp"].astype(str).str.zfill(2).map(NE_NAMES)
    county["pop_density_2024"] = county["pop_2024"] / (county["aland_m2"] / 1e6)
    county["pop_change_2020_2024"] = county["pop_2024"] - county["pop_2020"]
    county["pop_pct_change_2020_2024"] = np.where(
        county["pop_2020"] > 0, 100 * county["pop_change_2020_2024"] / county["pop_2020"], np.nan
    )
    # 2010–2024 only where FIPS are comparable (not CT planning regions)
    county["pop_change_2010_2024"] = county["pop_2024"] - county["pop_2010"]
    county["pop_pct_change_2010_2024"] = np.where(
        county["pop_2010"] > 0, 100 * county["pop_change_2010_2024"] / county["pop_2010"], np.nan
    )
    unmatched_pop = county[county["pop_2024"].isna()][["geoid", "county"]]
    unmatched_pop.to_csv(PROCESSED / "unmatched_population.csv", index=False)
    county.to_csv(PROCESSED / "county_analysis_table.csv", index=False)

    # Routes: point-in-polygon county + forest buffer stats
    routes = pd.read_csv(PROCESSED / "bbs_ne_routes.csv")
    forest_r = pd.read_csv(PROCESSED / "forest_route_buffer_stats.csv")
    routes = routes.merge(forest_r, on="route_id", how="left")
    g = gpd.GeoDataFrame(
        routes,
        geometry=gpd.points_from_xy(routes["Longitude"], routes["Latitude"]),
        crs="EPSG:4326",
    )
    counties = gpd.read_file(RAW / "census" / "boundaries" / "county" / "cb_2024_us_county_500k.shp")
    counties = counties[counties["STATEFP"].isin(NE_FIPS)][["GEOID", "NAME", "STATEFP", "geometry"]].to_crs("EPSG:4326")
    joined = gpd.sjoin(g, counties, how="left", predicate="within")
    joined["geoid"] = joined["GEOID"].astype(str)
    county_cov = county[
        [
            "geoid",
            "pop_2024",
            "pop_density_2024",
            "pop_pct_change_2020_2024",
            "pop_pct_change_2010_2024",
            "early_jun_temp_c",
            "late_jun_temp_c",
            "early_ann_precip_mm",
            "late_ann_precip_mm",
            "road_km_per_km2",
            "dominant_driver",
        ]
    ].copy()
    # drop duplicate geoid cols if present
    keep = [c for c in county_cov.columns if c in county.columns or c == "geoid"]
    out = joined.merge(county_cov, on="geoid", how="left")
    if "geometry" in out.columns:
        out = pd.DataFrame(out.drop(columns=["geometry", "index_right"], errors="ignore"))
    unmatched_county = out[out["geoid"].isna() | (out["geoid"] == "nan")][["route_id", "Latitude", "Longitude"]]
    unmatched_county.to_csv(PROCESSED / "unmatched_route_county.csv", index=False)
    out.to_csv(PROCESSED / "route_analysis_table.csv", index=False)
    print(f"counties {len(county)} routes {len(out)} unmatched_county {len(unmatched_county)}")


if __name__ == "__main__":
    main()
