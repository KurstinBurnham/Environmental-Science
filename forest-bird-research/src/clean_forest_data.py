#!/usr/bin/env python3
"""Build a New England Hansen mosaic and summarize forest change.

Steps:
1. Window the two GFC-2024-v1.12 tiles to the New England bbox (+20 km).
2. Downsample by 3 (~90 m) so zonal stats and fragmentation are tractable.
3. Write processed rasters (gitignored).
4. Zonal statistics for counties and 20 km BBS start-point buffers.

"Remaining forest" = year-2000 forest pixels (treecover >= threshold) that
do not have a loss year in 2001–2024. This is not a true 2024 canopy map.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import rasterio
from rasterio.enums import Resampling
from rasterio.merge import merge
from rasterio.windows import from_bounds
from shapely.geometry import Point, box, mapping

from paths import (
    FOREST_THRESHOLD_PRIMARY,
    FOREST_THRESHOLD_SENSITIVITY,
    PROCESSED,
    RAW,
    ROUTE_BUFFER_KM,
    ensure_dirs,
)

HANSEN_DIR = RAW / "hansen"
TILES = ["50N_080W", "50N_070W"]
ALBERS = "EPSG:5070"
# New England + buffer for 20 km route buffers near borders
BBOX = (-74.1, 40.7, -66.7, 47.6)  # minx, miny, maxx, maxy
DOWNSAMPLE = 3


def _tile_path(layer: str, tile: str):
    return HANSEN_DIR / f"Hansen_GFC-2024-v1.12_{layer}_{tile}.tif"


def tiles_ready() -> bool:
    return all(_tile_path(layer, tile).exists() for layer in ("treecover2000", "lossyear", "datamask") for tile in TILES)


def mosaic_layer(layer: str, out_path, resampling=Resampling.nearest) -> None:
    srcs = [rasterio.open(_tile_path(layer, t)) for t in TILES]
    try:
        arr, transform = merge(
            srcs,
            bounds=BBOX,
            res=(DOWNSAMPLE / 3600.0, DOWNSAMPLE / 3600.0),
            resampling=resampling,
            nodata=0,
        )
        meta = srcs[0].meta.copy()
        meta.update(
            {
                "height": arr.shape[1],
                "width": arr.shape[2],
                "transform": transform,
                "compress": "lzw",
                "nodata": 0,
                "count": 1,
            }
        )
        out_path.parent.mkdir(parents=True, exist_ok=True)
        with rasterio.open(out_path, "w", **meta) as dst:
            dst.write(arr[0], 1)
        print(f"wrote {out_path} shape={arr.shape}")
    finally:
        for s in srcs:
            s.close()


def pixel_area_km2(lat: float, scale: int = DOWNSAMPLE) -> float:
    m = 30.87 * scale
    return (m * np.cos(np.deg2rad(lat)) * m) / 1e6


def zonal(src_tc, src_ly, src_dm, geom, threshold: int, src_gain=None) -> dict:
    from rasterio.mask import mask

    try:
        tc, _ = mask(src_tc, [mapping(geom)], crop=True, filled=True, nodata=0)
        ly, _ = mask(src_ly, [mapping(geom)], crop=True, filled=True, nodata=0)
        dm, _ = mask(src_dm, [mapping(geom)], crop=True, filled=True, nodata=0)
    except ValueError:
        return {}
    tc, ly, dm = tc[0], ly[0], dm[0]
    land = dm == 1
    if land.sum() == 0:
        return {"land_pixels": 0}
    forest = land & (tc >= threshold)
    lost = forest & (ly >= 1) & (ly <= 24)
    remaining = forest & ~lost
    minx, miny, maxx, maxy = geom.bounds
    lat_c = (miny + maxy) / 2
    px = pixel_area_km2(lat_c)
    from scipy import ndimage

    labeled, n_patches = ndimage.label(remaining, structure=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]]))
    if n_patches:
        sizes = ndimage.sum(remaining, labeled, index=np.arange(1, n_patches + 1))
        sizes_km2 = np.asarray(sizes) * px
        mean_patch = float(sizes_km2.mean())
        median_patch = float(np.median(sizes_km2))
    else:
        mean_patch = median_patch = np.nan
    f = remaining.astype(np.uint8)
    up = np.pad(f, ((1, 0), (0, 0)))[:-1]
    down = np.pad(f, ((0, 1), (0, 0)))[1:]
    left = np.pad(f, ((0, 0), (1, 0)))[:, :-1]
    right = np.pad(f, ((0, 0), (0, 1)))[:, 1:]
    edge = remaining & ((up == 0) | (down == 0) | (left == 0) | (right == 0))
    forest_ha = float(remaining.sum() * px * 100)
    edge_m = float(edge.sum() * 30.87 * DOWNSAMPLE)
    land_n = int(land.sum())
    forest_n = int(forest.sum())
    loss_n = int(lost.sum())
    rem_n = int(remaining.sum())
    out = {
        "land_pixels": land_n,
        "forest2000_pixels": forest_n,
        "loss_pixels": loss_n,
        "remaining_pixels": rem_n,
        "pixel_area_km2_approx": px,
        "land_km2_approx": land_n * px,
        "forest2000_km2_approx": forest_n * px,
        "loss_km2_approx": loss_n * px,
        "remaining_km2_approx": rem_n * px,
        "mean_treecover2000_pct": float(tc[land].mean()),
        "forest2000_pct_of_land": 100 * forest_n / land_n if land_n else np.nan,
        "loss_pct_of_forest2000": 100 * loss_n / forest_n if forest_n else np.nan,
        "remaining_forest_pct_of_land": 100 * rem_n / land_n if land_n else np.nan,
        "n_patches": int(n_patches),
        "mean_patch_km2": mean_patch,
        "median_patch_km2": median_patch,
        "patch_density_per_100km2": (100 * n_patches / (land_n * px)) if land_n else np.nan,
        "edge_density_m_per_ha": (edge_m / forest_ha) if forest_ha > 0 else np.nan,
        "threshold": threshold,
    }
    for y in range(1, 25):
        out[f"loss_pixels_{2000 + y}"] = int((forest & (ly == y)).sum())
    if src_gain is not None:
        try:
            gn, _ = mask(src_gain, [mapping(geom)], crop=True, filled=True, nodata=0)
            out["gain_pixels_2000_2012"] = int(((dm == 1) & (gn[0] == 1)).sum())
        except ValueError:
            out["gain_pixels_2000_2012"] = np.nan
    return out


def driver_zonal(src, geom) -> dict:
    from rasterio.mask import mask
    from paths import DRIVER_LABELS

    try:
        arr, _ = mask(src, [mapping(geom)], crop=True, filled=True, nodata=0)
    except ValueError:
        return {}
    a = arr[0]
    # band 1 is typically the discrete class
    vals, counts = np.unique(a[(a >= 1) & (a <= 7)], return_counts=True)
    total = counts.sum() if len(counts) else 0
    out = {f"driver_n_{DRIVER_LABELS.get(int(v), v)}": int(c) for v, c in zip(vals, counts)}
    if total:
        # dominant among cells that have a class
        out["dominant_driver"] = DRIVER_LABELS.get(int(vals[np.argmax(counts)]), "unknown")
        out["dominant_driver_share"] = float(counts.max() / total)
    else:
        out["dominant_driver"] = "no_classified_loss"
        out["dominant_driver_share"] = np.nan
    return out


def main() -> None:
    import geopandas as gpd

    ensure_dirs()
    if not tiles_ready():
        print("Hansen tiles not downloaded yet.")
        raise SystemExit(2)

    mosaic_dir = PROCESSED / "rasters"
    tc_p = mosaic_dir / "ne_treecover2000_90m.tif"
    ly_p = mosaic_dir / "ne_lossyear_90m.tif"
    dm_p = mosaic_dir / "ne_datamask_90m.tif"
    gn_p = mosaic_dir / "ne_gain_90m.tif"
    if not tc_p.exists():
        mosaic_layer("treecover2000", tc_p, Resampling.average)
    if not ly_p.exists():
        mosaic_layer("lossyear", ly_p, Resampling.nearest)
    if not dm_p.exists():
        mosaic_layer("datamask", dm_p, Resampling.nearest)
    if _tile_path("gain", "50N_080W").exists() and not gn_p.exists():
        mosaic_layer("gain", gn_p, Resampling.nearest)

    counties = gpd.read_file(RAW / "census" / "boundaries" / "county" / "cb_2024_us_county_500k.shp")
    counties = counties[counties["STATEFP"].isin(["09", "23", "25", "33", "44", "50"])].to_crs("EPSG:4326")

    gain_src = rasterio.open(gn_p) if gn_p.exists() else None
    driver_path = RAW / "wri_drivers" / "drivers_forest_loss_1km_2001_2024_v1_2.tif"
    driver_src = rasterio.open(driver_path) if driver_path.exists() else None

    rows = []
    with rasterio.open(tc_p) as tc, rasterio.open(ly_p) as ly, rasterio.open(dm_p) as dm:
        for _, rec in counties.iterrows():
            stats = zonal(tc, ly, dm, rec.geometry, FOREST_THRESHOLD_PRIMARY, gain_src)
            stats50 = zonal(tc, ly, dm, rec.geometry, FOREST_THRESHOLD_SENSITIVITY, None)
            stats["geoid"] = rec["GEOID"]
            stats["county"] = rec["NAME"]
            stats["statefp"] = rec["STATEFP"]
            stats["aland_m2"] = rec["ALAND"]
            stats["forest2000_pct_thresh50"] = stats50.get("forest2000_pct_of_land", np.nan)
            stats["loss_pct_thresh50"] = stats50.get("loss_pct_of_forest2000", np.nan)
            if driver_src is not None:
                stats.update(driver_zonal(driver_src, rec.geometry))
            rows.append(stats)
            print(f"county {rec['NAME']} forest%={stats.get('forest2000_pct_of_land')}")
    if gain_src:
        gain_src.close()
    if driver_src:
        driver_src.close()

    county_df = pd.DataFrame(rows)
    county_df.to_csv(PROCESSED / "forest_county_stats.csv", index=False)

    year_cols = [c for c in county_df.columns if c.startswith("loss_pixels_20")]
    annual = county_df[year_cols].sum()
    annual_df = pd.DataFrame(
        {
            "year": [int(c.split("_")[-1]) for c in year_cols],
            "loss_pixels": annual.values,
            "loss_km2_approx": annual.values * county_df["pixel_area_km2_approx"].median(),
        }
    )
    annual_df.to_csv(PROCESSED / "forest_annual_loss_new_england.csv", index=False)

    routes = pd.read_csv(PROCESSED / "bbs_ne_routes.csv")
    routes = routes.dropna(subset=["Latitude", "Longitude"])
    g = gpd.GeoDataFrame(
        routes,
        geometry=[Point(xy) for xy in zip(routes["Longitude"], routes["Latitude"])],
        crs="EPSG:4326",
    )
    g_buf = g.to_crs(ALBERS)
    g_buf["geometry"] = g_buf.buffer(ROUTE_BUFFER_KM * 1000)
    g_buf = g_buf.to_crs("EPSG:4326")

    rrows = []
    with rasterio.open(tc_p) as tc, rasterio.open(ly_p) as ly, rasterio.open(dm_p) as dm:
        for _, rec in g_buf.iterrows():
            stats = zonal(tc, ly, dm, rec.geometry, FOREST_THRESHOLD_PRIMARY, None)
            stats["route_id"] = rec["route_id"]
            rrows.append(stats)
    pd.DataFrame(rrows).to_csv(PROCESSED / "forest_route_buffer_stats.csv", index=False)
    print("Wrote forest zonal statistics.")


if __name__ == "__main__":
    main()
