# Methodology

This document describes what the code actually did. Design intent is in `research_plan.md`.

**Software:** Python 3.12; pandas, geopandas, rasterio, scipy, statsmodels, matplotlib.  
**Run command:** `python src/run_all.py` after `python src/download_data.py`.  
**Access date for bulk downloads:** 16 August 2026.

---

## 1. Geographic units

- **New England** = Census 2024 state FIPS 09, 23, 25, 33, 44, 50.
- **County-equivalent units** = Census 2024 cartographic counties. In Connecticut these are **planning regions**, not the eight legacy counties. 2010–2024 population change is therefore missing for Connecticut and is not imputed.
- **BBS routes** = USGS `CountryNum=840` and `StateNum` in {18 CT, 44 ME, 47 MA, 58 NH, 77 RI, 87 VT}, verified against start coordinates and route names. New York routes that fall in the bounding box (StateNum 61) were excluded.

## 2. Forest processing

Hansen GFC-2024-v1.12 tiles `50N_080W` and `50N_070W` were mosaicked to the New England bbox (−74.1, 40.7, −66.7, 47.6) and aggregated to ~90 m (3 arc-seconds).

- **Forest 2000:** `datamask==1` and `treecover2000 ≥ 30`. Sensitivity at ≥50 is stored as `forest2000_pct_thresh50`.
- **Loss:** forest-2000 pixels with `lossyear` 1–24 (2001–2024).
- **Remaining forest:** forest-2000 pixels without a loss year. **Not a 2024 canopy map.** Gain (2000–2012 only) is tabulated and not used to offset post-2012 loss.
- **Pixel area:** 30.87 m × scale × cos(latitude), so km² values are approximate.
- **Fragmentation:** 4-connected patches on remaining forest; edge density = edge pixels × 30.87 × 3 m, divided by remaining-forest hectares.
- **Drivers:** WRI/DeepMind 1 km dominant-driver raster (v1.2, 2001–2024), zonal mode per county-equivalent. Classes are as published (logging, settlements and infrastructure, etc.).

BBS forest covariates use a **20 km buffer around the official route start point** (USGS no longer publishes a current route-path shapefile).

## 3. Bird processing

- Source: USGS BBS 1966–2024 (2025 release), DOI 10.5066/P14SNUV4.
- Years: 2001–2024 excluding 2020.
- Runs: `RunType==1` only, joined via `RouteDataID`.
- Taxa: identified species (Genus + Species). Unidentified groups dropped (0 unmatched AOU codes in the New England extract).
- Introduced species excluded from community metrics: *Columba livia*, *Sturnus vulgaris*, *Passer domesticus*, *Cygnus olor*, *Phasianus colchicus*.
- Route-year richness, Shannon, and Simpson use native identified species.
- Early period = 2001–2010; late = 2011–2024 (no 2020). Change analyses require ≥4 acceptable years in each period (95 routes).
- Counts are a **relative index**. Detection is not modeled.

## 4. Traits and guilds

AVONET eBird taxonomy (Tobias et al. 2022), with a binomial fallback for BBS subspecies names (`Setophaga coronata coronata` → `Setophaga coronata`). After that fallback, 127/127 modeled species joined.

- **Forest specialist:** Habitat = Forest and Habitat.Density = 1 (dense).
- **Forest-associated:** Habitat in {Forest, Woodland}.
- **Non-forest / generalist for tests:** not Forest/Woodland, excluding Marine and Coastal.

PIF ACAD 2024 Excel was not obtained (interactive portal; candidate static URLs returned 404). Guilds are therefore AVONET, not PIF.

## 5. Statistical models

Pre-specified in the research plan.

- Spearman rank correlation (primary for H1–H3).
- OLS with 95% CI (statsmodels). Adjusted H1 model includes June temperature, population density, major-road density, and latitude, and was fit only because residual df met the ≥10 observations per coefficient rule (n=99).
- H2 interaction: stacked specialist/generalist richness with `forest × specialist`.
- H4: richness ~ forest% + edge density (and separately + mean patch size).
- Species-level: Spearman ρ of late-period mean count vs buffer forest%, n≥20 routes. Fisher z 95% interval. “Neutral” only if the interval includes 0 and excludes |ρ|≥0.25.
- H5: one-sided Mann–Whitney on species ρ (specialists > non-forest).
- H6: OLS of ρ on ln(mass), habitat density, migration; plus univariate Spearman. No phylogenetic correction.

A composite Forest Resilience Index was **not** calculated (see `results/resilience_index_decision.json`).

## 6. Conservation score

County-equivalents received an unweighted mean of min–max scores for remaining forest, recent loss, edge density, 2020–2024 population change, and mean late specialist richness where BBS routes exist. Units with fewer than three components are unscored. The map title is **Potential Conservation Priority Areas Based on This Analysis**. It is not an official product.

## 7. What was not done

- eBird was not analyzed.
- Occupancy or distance sampling was not fit.
- Official USGS hierarchical observer models were not refit; published 1966–2022 trends were used as an independent column.
- Evolutionary analyses were not performed.
- MassWildlife BioMap polygons were not downloaded in this run (optional MA comparison remains a documented next step, not a silent claim).

## 8. Figures

`src/visualization.py` writes numbered PNGs to `figures/`, copies maps to `maps/`, and copies all charts to `website/data/`. Captions are stored in `figures/captions.json`. Figures 01–15 are the core set; 16–22 are supplements (specialist map, forest-quartile boxes, Shannon scatter, driver map, population-change scatter, annual loss by state, loss-hotspot quintile). Shannon/Simpson versus forest were computed as descriptive extras and were **not** part of the H1 support rule.

## 9. Photographs

`src/download_photos.py` fetches Wikimedia Commons thumbnails only when the file license is public domain (or CC BY for the Black-throated Green Warbler fallback). License, artist, and Commons URL are logged in `data/metadata/photo_licenses.csv`. Photographs are illustrations, not data.
