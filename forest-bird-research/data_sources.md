# Data Sources

**Project:** Forest Loss & Bird Resilience  
**Access date for this document:** 16 August 2026  
**Rule:** Every source below was opened at its official landing page or publisher archive. Search-engine snippets were not treated as the dataset.

Sources that could not be fully downloaded are marked **NOT OBTAINED** with the reason. They are not used in calculations.

---

## How to read each entry

Each record includes name, organization, URL, access date, years, resolution, variables, units, format, license, limitations, and intended use. File-level checksums are written to `forest-bird-research/data/metadata/download_log.csv` when a file is actually retrieved.

---

## 1. Hansen Global Forest Change, version 1.12 (2024)

| Field | Value |
|---|---|
| **Name** | Global Forest Change 2000–2024, version 1.12 |
| **Organization** | University of Maryland, Department of Geographical Sciences (Hansen / Global Land Analysis & Discovery). Distribution via Google storage used by the official project page. |
| **Landing page** | https://storage.googleapis.com/earthenginepartners-hansen/GFC-2024-v1.12/download.html |
| **Peer-reviewed methods paper** | Hansen, M.C., et al. 2013. High-resolution global maps of 21st-century forest cover change. *Science* 342: 850–853. https://doi.org/10.1126/science.1244693 |
| **Access date** | 16 August 2026 |
| **Years available** | Tree canopy circa 2000; annual loss 2001–2024; gain 2000–2012 only |
| **Geographic resolution** | ~1 arc-second (~30 m at the equator); 10° × 10° tiles |
| **Tiles used** | `50N_080W` (40–50°N, 80–70°W) and `50N_070W` (40–50°N, 70–60°W). Together these cover all of New England. |
| **Variables / units** | `treecover2000`: canopy closure of vegetation >5 m, percent 0–100 per pixel. `lossyear`: 0 = no loss; 1–24 = year 2001–2024 of stand-replacement loss. `gain`: 1 = forest gain 2000–2012, 0 = none. `datamask`: 0 = no data, 1 = land, 2 = water. |
| **File format** | GeoTIFF, unsigned 8-bit |
| **Example URLs** | `https://storage.googleapis.com/earthenginepartners-hansen/GFC-2024-v1.12/Hansen_GFC-2024-v1.12_treecover2000_50N_080W.tif` (same pattern for `lossyear`, `gain`, `datamask` and `_50N_070W`) |
| **License / use** | Public research use as distributed by the project. Cite Hansen et al. 2013 and the version string GFC-2024-v1.12. |
| **Limitations** | Measures *tree cover*, not ecological forest type. Loss is stand-replacement only (harvest, conversion, fire, blowdown). No annual canopy product after 2000. Gain is not annual and stops in 2012. Suburban trees and orchards can count as tree cover. |
| **How it will be used** | Regional forest-cover baseline, annual loss, county and BBS-buffer zonal statistics, fragmentation of the year-2000 forest layer, inferred remaining forest (2000 forest minus subsequent loss). |

**Verification:** Official download HTML for v1.12 was retrieved. Tile naming matches the project’s documented `Hansen_GFC-2024-v1.12_<layer>_<tile>.tif` scheme.

---

## 2. USGS / CWS North American Breeding Bird Survey Dataset, 1966–2024 (2025 release)

| Field | Value |
|---|---|
| **Name** | 2025 Release — North American Breeding Bird Survey Dataset (1966–2024) |
| **Organization** | U.S. Geological Survey, Eastern Ecological Science Center; Environment and Climate Change Canada |
| **DOI** | https://doi.org/10.5066/P14SNUV4 |
| **USGS catalog** | https://data.usgs.gov/datacatalog/data/USGS:691cfb53d4be021d1d89b482 |
| **ScienceBase item** | https://www.sciencebase.gov/catalog/item/691cfb53d4be021d1d89b482 |
| **Citation** | Ziolkowski, D., Lutmerding, M., Skalos, S.M., English, W.B., and Hudson, M.R., 2025, North American Breeding Bird Survey Dataset 1966–2024: U.S. Geological Survey data release, https://doi.org/10.5066/P14SNUV4 |
| **Access date** | 16 August 2026 |
| **Years available** | 1966–2024. **No 2020 data** (survey cancelled, COVID-19). |
| **Geographic resolution** | Route start coordinates; each route ~39.2 km with 50 stops at ~800 m. Counts are route-level in the `States` files (10-stop summaries) and stop-level in `50-StopData` (1997–present). |
| **Variables** | Route ID, state, BCR, start latitude/longitude, year, observer, weather, `RunType`, species AOU/code, counts. Species list with English and scientific names. |
| **Units** | Birds counted per route-year (or per 10-stop / 50-stop block). This is a **count index**, not density. |
| **File format** | CSV and ZIP of CSV |
| **Files used** | `Routes.csv`, `Weather.csv`, `SpeciesList.csv`, `States.zip`, `RunType.pdf`, metadata XML. `50-StopData.zip` and `VehicleData.csv` optional. |
| **License** | U.S. Public Domain / CC0 (USGS data release; USA.gov public-domain label on the catalog record) |
| **Limitations** | Roadside only; one visit per year; detection incomplete; observer change; 2020 missing; current official route-*path* shapefile is **not** maintained (USGS BBS GIS page states the office no longer maintains a current route-path shapefile). |
| **How it will be used** | Primary bird dataset: richness, diversity, species count indices, early-vs-late change, species–forest associations. |

**Verification:** ScienceBase item JSON listed 10 files including `Routes.csv`, `Weather.csv`, `SpeciesList.csv`, and `States.zip`. Direct file URLs were recorded from that JSON.

**Why not eBird as primary:** The eBird Basic Dataset requires a Cornell Lab request and is opportunistic. BBS is the standardized, fully public alternative that matches a transfer-portfolio requirement for reproducible public data.

---

## 3. USGS BBS official analysis results (population change)

| Field | Value |
|---|---|
| **Name** | The North American Breeding Bird Survey, Analysis Results 1966–2024 |
| **Organization** | USGS Eastern Ecological Science Center |
| **DOI (2024 analysis)** | https://doi.org/10.5066/P13NU2PR |
| **USGS page** | https://www.usgs.gov/data/north-american-breeding-bird-survey-analysis-results-1966-2024 |
| **ScienceBase item (listed)** | https://www.sciencebase.gov/catalog/item/692f0fa7d4be026ff273a98e |
| **Fallback DOI (1966–2022)** | https://doi.org/10.5066/P9IU1UZ6 — Hostetler, J.A., Sauer, J.R., Hines, J.E., Ziolkowski, D., and Lutmerding, M., 2023 |
| **Fallback catalog** | https://data.usgs.gov/datacatalog/data/USGS:650325c9d34ed30c2058be3b |
| **Access date** | 16 August 2026 |
| **Years** | Long-term ~1966–2024 (or 1966–2022 in the fallback); shorter published windows in the same release |
| **Resolution** | Species × region (survey-wide, state/province, BCR, some route-level products depending on the release files) |
| **Variables** | Annual percent change (trend), credible/confidence limits, annual indices, model-selection metadata |
| **Format** | Spreadsheets (xlsx/csv) on ScienceBase |
| **License** | CC0 1.0 (stated on the USGS product page) |
| **Limitations** | Regional trends are not the same as a New England-only custom analysis. We will use the geography the file actually contains and name it. |
| **How it will be used** | Species profiles and an *independent* trend source. Not a substitute for route-level counts in the forest-loss regressions. |

**Verification status:** DOI and USGS product pages confirmed. ScienceBase file list for item `692f0fa7d4be026ff273a98e` did not return JSON on first request (empty/non-JSON response). Files will be downloaded from the working ScienceBase item or the 1966–2022 fallback. If neither file list is obtainable, official numeric trends will be omitted and only raw-BBS route indices will be used — that gap will be stated, not filled with invented numbers.

---

## 4. AVONET bird traits

| Field | Value |
|---|---|
| **Name** | AVONET: morphological, ecological and geographical data for all birds |
| **Organization** | Tobias et al.; published in *Ecology Letters* |
| **Paper** | Tobias, J.A., et al. 2022. AVONET: morphological, ecological and geographical data for all birds. *Ecology Letters* 25: 581–597. https://doi.org/10.1111/ele.13898 |
| **Data archive** | Figshare article 16586228, version 7. https://doi.org/10.6084/m9.figshare.16586228.v7 |
| **File used** | `AVONET Supplementary dataset 1.xlsx` — https://ndownloader.figshare.com/files/34480856 |
| **Access date** | 16 August 2026 |
| **Years** | Trait compilation; not a time series |
| **Resolution** | Species-level (BirdLife, eBird, and BirdTree taxonomies) |
| **Variables (ecological)** | Habitat, Habitat.Density, Migration, Trophic.Level, Trophic.Niche, Primary.Lifestyle, Range.Size, centroid coordinates; plus morphological traits including Mass |
| **Units** | Habitat = categorical primary habitat; Mass in grams; Range.Size as published in the data dictionary inside the workbook |
| **Format** | Excel workbook |
| **License** | Published as open data with the paper (Open Data / Open Materials badges). Cite Tobias et al. 2022 and the Figshare DOI. |
| **Limitations** | Global primary habitat, not a New England field study. One habitat label per species. Taxonomy must be joined carefully to BBS names. |
| **How it will be used** | Forest vs non-forest classification, diet/trophic niche, migration, body size, range size for trait analysis and species profiles. |

**Verification:** Figshare API `https://api.figshare.com/v2/articles/16586228` returned the article title, DOI, and the four official files including the 21.5 MB supplementary dataset.

---

## 5. Partners in Flight Avian Conservation Assessment Database (ACAD)

| Field | Value |
|---|---|
| **Name** | Avian Conservation Assessment Database, version 2024 |
| **Organization** | Partners in Flight; maintained by Bird Conservancy of the Rockies |
| **URL** | https://pif.birdconservancy.org/avian-conservation-assessment-database/ |
| **Handbook** | Panjabi, A.O., et al. 2024. Avian Conservation Assessment Database Handbook, Version 2024. PIF Technical Series. http://pif.birdconservancy.org/acad.handbook.pdf |
| **Required citation form** | Partners in Flight. 2024. Avian Conservation Assessment Database, version 2024. Available at http://pif.birdconservancy.org/ACAD. Accessed on 16 August 2026. |
| **Access date** | 16 August 2026 |
| **Status** | **CANDIDATE — full spreadsheet not yet obtained.** The official page states scores can be viewed online and downloaded as Excel. The “downloadable data resources” URL returned HTTP 404 on 16 August 2026. The interactive ACAD viewer is not a bulk file. |
| **Intended variables** | Primary breeding habitat, secondary habitat, continental concern scores, population trend scores |
| **How it will be used if obtained** | North America–specific habitat class to complement AVONET; conservation-concern context for case studies |
| **If not obtained** | AVONET remains the trait/habitat source. We will **not** type habitat classes from memory. |

---

## 6. U.S. Census cartographic boundaries (states and counties)

| Field | Value |
|---|---|
| **Name** | Cartographic Boundary Files, counties and states |
| **Organization** | U.S. Census Bureau |
| **URL pattern** | https://www2.census.gov/geo/tiger/GENZ2023/shp/cb_2023_us_county_500k.zip and `cb_2023_us_state_500k.zip` (2024 folder used if present at download time) |
| **Parent page** | https://www.census.gov/geographies/mapping-files/time-series/geo/cartographic-boundary.html |
| **Access date** | 16 August 2026 |
| **Years** | Vintage of the boundary file (2023 or 2024) |
| **Resolution** | 1:500,000 generalized polygons |
| **Variables** | STATEFP, COUNTYFP, GEOID, NAME, ALAND, AWATER |
| **Units** | Land/water area in square meters |
| **Format** | Shapefile in ZIP |
| **License** | U.S. government work; public domain |
| **Limitations** | Generalized coastlines; county boundaries are political, not ecological |
| **How it will be used** | Study-area mask, county maps, areal denominators, join keys (FIPS) |

New England state FIPS: 09 CT, 23 ME, 25 MA, 33 NH, 44 RI, 50 VT.

---

## 7. U.S. Census Population Estimates Program (county)

| Field | Value |
|---|---|
| **Name** | County population estimates / intercensal and vintage PEP files |
| **Organization** | U.S. Census Bureau |
| **URL** | https://www2.census.gov/programs-surveys/popest/datasets/ |
| **Access date** | 16 August 2026 |
| **Years** | 2000, 2010, 2020, and latest available PEP year |
| **Resolution** | County |
| **Variables** | Resident population; housing-unit estimates where the same PEP vintage publishes them |
| **Units** | Persons; housing units |
| **Format** | CSV |
| **License** | Public domain |
| **Limitations** | Estimates, not a 100% count except in decennial years. County of a BBS start point is not the full route. |
| **How it will be used** | Population density and change as a development-pressure control |

---

## 8. Census TIGER roads

| Field | Value |
|---|---|
| **Name** | TIGER/Line Primary and Secondary Roads |
| **Organization** | U.S. Census Bureau |
| **URL** | https://www2.census.gov/geo/tiger/TIGER2024/PRISECROADS/ (state files `tl_2024_<FIPS>_prisecroads.zip`) |
| **Access date** | 16 August 2026 |
| **Years** | TIGER vintage 2024 (or latest present) |
| **Resolution** | Road centerlines; not all local streets |
| **Variables** | Linear geometry of primary and secondary roads |
| **Units** | Length computed in a projected CRS, then km / km² |
| **Format** | Shapefile |
| **License** | Public domain |
| **Limitations** | Omits most local streets, so density is an index of major-road pressure, not total road surface. Current vintage, not a 2000–2024 time series. |
| **How it will be used** | Road-density control for counties and route buffers |

---

## 9. NOAA nClimDiv / ClimDiv county climate

| Field | Value |
|---|---|
| **Name** | nClimDiv county temperature and precipitation |
| **Organization** | NOAA National Centers for Environmental Information |
| **URL** | https://www.ncei.noaa.gov/pub/data/cirs/climdiv/ |
| **Documentation** | https://www.ncei.noaa.gov/access/monitoring/dyk/nclimdiv-info |
| **Access date** | 16 August 2026 |
| **Years** | Monthly series from the late 19th century through the current year |
| **Resolution** | NOAA climate-division county codes (join to FIPS via NOAA county-FIPS documentation) |
| **Variables** | Average temperature, precipitation (and related ClimDiv elements if downloaded) |
| **Units** | Temperature in °F in the native files (converted to °C in processed tables); precipitation in inches (converted to mm) |
| **Format** | Fixed-width / text |
| **License** | U.S. government work |
| **Limitations** | County climate is not microclimate. Join between NOAA county codes and Census FIPS must be checked, not assumed. |
| **How it will be used** | Period-mean temperature and precipitation controls |

---

## 10. WRI / Google DeepMind global drivers of forest loss (~1 km)

| Field | Value |
|---|---|
| **Name** | Global drivers of forest loss at 1 km resolution (latest public version at download time; v1.2/v1.3 documented) |
| **Organization** | World Resources Institute and Google DeepMind |
| **Paper** | Sims et al. 2025. Global drivers of forest loss at 1 km resolution. *Environmental Research Letters*. https://doi.org/10.1088/1748-9326/add606 |
| **Zenodo (v1.2, 2001–2024)** | https://zenodo.org/records/15366671 |
| **WRI catalog (v1.3)** | https://datasets.wri.org/datasets/dominant-drivers-of-tree-cover-loss-at-1km |
| **Earth Engine catalog** | https://developers.google.com/earth-engine/datasets/catalog/projects_landandcarbon_assets_wri_gdm_drivers_forest_loss_1km_v1_3_2001_2025 |
| **Access date** | 16 August 2026 |
| **Years** | Dominant driver over 2001–2024 or 2001–2025 depending on version |
| **Resolution** | ~0.01° / 1 km |
| **Variables** | Dominant driver class: permanent agriculture, hard commodities, shifting cultivation, logging, wildfires, settlements and infrastructure, other natural disturbances; class probabilities in some files |
| **Units** | Categorical class per 1 km cell |
| **Format** | Cloud-optimized GeoTIFF |
| **License** | As stated on the Zenodo/WRI record (open research use; cite Sims et al. and the version) |
| **Limitations** | One dominant driver per 1 km cell for the whole period. Mixed causes and sequences are hidden. Not a 30 m cause map. Accuracy varies by biome. |
| **How it will be used** | Only to describe *mapped dominant drivers* of tree-cover loss in New England. Causes will not be assigned where the cell is mixed or the version cannot be downloaded. |

---

## 11. MassGIS / MassWildlife BioMap (2022)

| Field | Value |
|---|---|
| **Name** | BioMap: The Future of Conservation (BioMap 3) |
| **Organization** | MassGIS; Massachusetts Division of Fisheries and Wildlife (MassWildlife) Natural Heritage & Endangered Species Program; The Nature Conservancy |
| **URL** | https://www.mass.gov/info-details/massgis-data-biomap-the-future-of-conservation |
| **Program page** | https://www.mass.gov/info-details/biomap-the-future-of-conservation-in-massachusetts |
| **Access date** | 16 August 2026 |
| **Years** | Static 2022 product |
| **Resolution** | Vector polygons (statewide) |
| **Variables** | Core Habitat, Critical Natural Landscape, Forest Core (`BM3_CH_FOREST_CORE`), and other components |
| **Format** | Shapefile ZIP (~220 MB) or file geodatabase (~125 MB) from the MassGIS page |
| **License** | MassGIS data terms on mass.gov; government open data for the published layers. Cite MassGIS/MassWildlife/TNC BioMap 2022. |
| **Limitations** | Massachusetts only. Built for rare species, natural communities, and climate resilience — not for BBS forest-bird richness. |
| **How it will be used** | Comparison map inside Massachusetts. **Not** treated as ground truth for this project’s scores and **not** copied as if they were our results. |

---

## 12. MassGIS 2016 Land Cover / Land Use (optional, MA only)

| Field | Value |
|---|---|
| **Name** | MassGIS 2016 Land Cover/Land Use |
| **Organization** | MassGIS; land-cover base from NOAA C-CAP |
| **URL** | https://www.mass.gov/info-details/massgis-data-2016-land-coverland-use |
| **Access date** | 16 August 2026 |
| **Years** | 2016 (not a change product) |
| **Resolution** | 1 m land cover / parcel-linked use (vectorized) |
| **Status** | Optional. Statewide file GDB is 2.8 GB. Used only if a manageable extract is obtained. |
| **How it will be used** | Qualitative MA context (development vs forest), never as the New England time series. |

---

## 13. USGS National Land Cover Database (evaluated)

| Field | Value |
|---|---|
| **Name** | NLCD 2021 Land Cover Products / Annual NLCD |
| **Organization** | USGS EROS / MRLC Consortium |
| **ScienceBase 2021** | https://www.sciencebase.gov/catalog/item/649595d8d34ef77fcb01dca1 |
| **MRLC** | https://www.mrlc.gov/data |
| **Annual NLCD access** | https://www.usgs.gov/centers/eros/science/annual-nlcd-data-access |
| **Status** | **Authoritative but not the primary forest-change layer.** The published 2021 land-cover zip for the lower 48 is ~1.82 GB. Annual NLCD is preferred if a New England clip is obtained. |
| **Why Hansen is primary** | Hansen provides *annual* loss 2001–2024 at 30 m in two downloadable tiles. NLCD remains the better source for *thematic* classes (developed, wetland, crop) if clipped data are obtained. |
| **How it will be used if obtained** | Developed/wetland/agriculture controls; not a replacement for Hansen annual loss. |

---

## 14. eBird (evaluated, not primary)

| Field | Value |
|---|---|
| **Name** | eBird Basic Dataset / eBird Status and Trends |
| **Organization** | Cornell Lab of Ornithology |
| **URL** | https://ebird.org/science/download-ebird-data-products |
| **Status** | **Not used as a primary dataset.** Raw EBD requires a data request. Status and Trends products require the `ebirdst` workflow and Cornell terms. |
| **Why documented** | The project brief listed eBird. It is a real, important source, but it is the wrong primary source for a fully reproducible public-data portfolio without an approved EBD request. |
| **If used later** | Only after an official download, with sampling-bias methods documented. |

---

## 15. Elevation (optional)

| Field | Value |
|---|---|
| **Name** | GMTED2010 or 3DEP elevation derivative |
| **Organization** | USGS |
| **Status** | Optional control. If a small public DEM is obtained, county/route mean elevation is computed. If not, latitude is used as the terrain/climate-position proxy and the gap is stated. |

---

## 16. Species photographs (website only)

Only public-domain or clearly licensed stills will be used (U.S. FWS, USGS, or Wikimedia Commons files with a recorded license and author). No unlicensed stock photos. If a clean license cannot be confirmed, the profile uses a typographic treatment instead of an image.

---

## Sources checked and rejected for this project

| Source | Why rejected |
|---|---|
| Invented or “typical” species trait tables | Fabrication |
| NatureServe Explorer bulk | API/licensing not confirmed for bulk reuse |
| IUCN Red List spatial data | Needs an IUCN account/token |
| Birds of the World text as a hidden database | Subscription; may be cited as a reference for a case study only |
| Global Forest Watch web charts without the underlying file | Screenshots are not a dataset |
| Search-engine county forest percentages | Not traceable |

---

## Join keys (planned, not assumed clean until code checks them)

| Join | Key | Risk |
|---|---|---|
| BBS routes → states | `StateNum` / `CountryNum` | Historic numbering; verify against `Routes.csv` |
| BBS species → AVONET | Scientific name (and eBird taxonomy sheet in AVONET) | Synonyms, subspecies, AOU code changes |
| Routes → counties | Point-in-polygon on start coordinates | Route crosses county lines |
| Counties → Census PEP | 5-digit GEOID / FIPS | Changing county equivalents (none expected in New England) |
| Counties → NOAA ClimDiv | NOAA county code → FIPS crosswalk | Incorrect crosswalk would silently mis-assign climate |

Unmatched records are written to `data/processed/unmatched_*.csv` and counted in the methods, not dropped silently.

---

## Access-date log

All bulk downloads performed for this project should append a row to:

`forest-bird-research/data/metadata/download_log.csv`

Columns: `datetime_utc`, `source_name`, `url`, `local_path`, `bytes`, `sha256`, `http_status`, `notes`.
