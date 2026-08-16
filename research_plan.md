# Research Plan: Forest Loss & Bird Resilience

**Project title:** Forest Loss & Bird Resilience  
**Study region:** New England, United States (Connecticut, Maine, Massachusetts, New Hampshire, Rhode Island, Vermont)  
**Analysis period:** Forest change 2000–2024; bird surveys 2001–2024 (overlap window), with longer BBS context 1966–2024  
**Analysis units:** (1) USGS Breeding Bird Survey (BBS) routes; (2) counties  
**Plan date:** 16 August 2026  
**Status:** Design locked to datasets that have been verified at their official sources. No results are claimed in this document.

This plan is written *before* analysis. Hypotheses are directional expectations from landscape ecology, not findings.

---

## Why New England, not Massachusetts alone

The request asked to start with Massachusetts / New England and expand only if data quality is insufficient.

**Massachusetts alone is not statistically adequate for the analyses requested.**

| Constraint | Massachusetts only | New England |
|---|---|---|
| Counties | 14 | 67 |
| BBS routes with start coordinates in-state | on the order of ~20–30 historically active routes | on the order of ~150+ historically established routes |
| Multivariate models with 6–8 controls | degrees of freedom collapse; overfitting is almost certain | still modest, but usable if models are kept simple |
| Forest-loss gradient | most of the state is a mix of reforestation and suburbanization; little contrast | includes northern industrial forest (ME), high-elevation spruce–fir (NH/VT/ME), southern oak–hickory and suburban mosaic (CT/RI/MA) |
| Fragmentation contrast | limited | stronger north–south and rural–urban contrast |

A 14-county or ~25-route sample cannot support:

- separate regressions for all birds / forest specialists / generalists with controls
- a trait model across species
- a fragmentation model that also includes total forest cover
- a conservation-priority scoring exercise that is more than a map of the few remaining forested towns

**Nationwide analysis is the wrong expansion.** Western forest loss is dominated by wildfire and insects; midwestern loss is more agricultural; southeastern loss includes intensive pine plantation rotation. Pooling those systems would confound “forest loss” with entirely different disturbance regimes and bird communities.

**Decision:** Primary geographic scope is **New England**. Massachusetts is retained as a highlighted subset (maps, case discussion, and comparison to MassWildlife BioMap). If New England route-level sample size after quality filters is still too small for a particular model, that model will be simplified or reported as underpowered rather than expanded to the full United States.

The northeastern United States (adding New York, New Jersey, Pennsylvania) remains a **pre-specified fallback** only if New England yields fewer than ~60 quality-filtered BBS routes for the 2001–2024 window. That threshold is about the minimum for a regression with a handful of covariates without immediate overfitting.

---

## 1. Main research question

How does forest loss and fragmentation affect breeding-bird communities over time in New England, and which bird species are most resilient to declining or fragmented forest habitat?

“Resilient” is used here in an **ecological**, not evolutionary, sense: a species that continues to occur, and does not show a strongly negative association, in landscapes with lower forest cover, higher recent tree-cover loss, or more fragmented forest. This is not evidence of adaptation. See the planned “Resilience is not necessarily evolution” section.

---

## 2. Secondary research questions

1. How has tree cover changed in New England since 2000, and where has loss been concentrated?
2. Where data permit, what are the dominant mapped *drivers* of tree-cover loss (logging, settlements/infrastructure, agriculture, fire, other)?
3. Do landscapes with more remaining forest support higher breeding-bird richness, and does that relationship differ for forest specialists versus habitat generalists?
4. Do areas with greater tree-cover loss (2001–2024) show larger changes in bird community metrics?
5. Which species have the strongest positive, neutral, or negative associations with forest cover?
6. After accounting for total forest amount, does fragmentation (patch size, edge density) explain additional variation in forest-specialist richness?
7. Which independently measured species traits (habitat, diet, migration, body size, range size) are associated with forest-cover relationships?
8. Where do high forest-specialist diversity, high recent loss, and high fragmentation overlap — as *potential* conservation-attention areas based on this analysis only?
9. How do those areas compare with an official product (MassWildlife / MassGIS BioMap) inside Massachusetts?

---

## 3. Hypotheses

These are a priori. Support is defined in Section 13. Failure to support a hypothesis is a valid scientific result.

**H1 — Forest amount and richness.**  
Among BBS routes, percent tree cover in a 20 km buffer around the route start is positively associated with breeding-season species richness (all native landbirds meeting sample criteria).

**H2 — Specialists vs generalists (space).**  
The forest-cover–richness slope is steeper (more positive) for forest-specialist richness than for habitat-generalist richness.

**H3 — Forest loss and community change (time).**  
Routes with greater percent tree-cover loss (2001–2024) show more negative change in forest-specialist counts (late vs early period) than in generalist counts.

**H4 — Fragmentation beyond area.**  
After statistically accounting for total forest cover, higher forest edge density and/or smaller mean forest-patch size is associated with lower forest-specialist richness.

**H5 — Species-level forest dependence.**  
Species classified independently as forest or woodland breeders (AVONET primary habitat; PIF ACAD if a complete official download is obtained) have more positive forest-cover associations than species classified as non-forest.

**H6 — Traits and resilience (exploratory).**  
Among species with sufficient route-level data, habitat openness/density, trophic niche, and migration strategy explain part of the among-species variation in forest-cover slopes. This hypothesis is exploratory because the species-level sample will be modest and traits are intercorrelated.

**H7 — Conservation overlap (descriptive, not a hypothesis test).**  
Counties that score high on this project’s transparent priority index will partially overlap MassWildlife BioMap Core Habitat / Forest Core inside Massachusetts, but the two products answer different questions and will not be treated as validation of either.

---

## 4. Geographic scope

**Primary:** New England (CT, ME, MA, NH, RI, VT).

**Spatial bounds (approximate):** 40.95°N–47.50°N, 73.75°W–66.88°W.

**Analysis units:**

1. **BBS route** — primary inferential unit for bird–forest relationships. Forest, climate, roads, and development covariates are summarized in a **20 km radius buffer around the official route start point**. USGS no longer maintains a current public route-path shapefile; using start-point buffers is therefore required and is a documented limitation (a 39 km roadside route is not a point).
2. **County** — unit for maps, forest-change geography, conservation scoring, and alignment with Census / NOAA county datasets.

**Massachusetts subset:** All New England analyses are repeated as a descriptive MA-only view where sample size allows. Inferential models are not fit on Massachusetts alone.

**Fallback:** Northeast (NY, NJ, PA added) only if quality-filtered New England routes < 60.

---

## 5. Time period

| Theme | Period | Reason |
|---|---|---|
| Tree cover baseline | 2000 | Hansen Global Forest Change `treecover2000` |
| Annual tree-cover loss | 2001–2024 | Hansen `lossyear` (v1.12) |
| Forest gain | 2000–2012 only | Hansen `gain` is not annual and ends 2012; gain will be reported as a limited layer, not treated as a complete offset to loss |
| Breeding bird counts | 2001–2024 | overlap with Hansen loss years; **2020 is missing** (BBS cancelled for COVID-19) |
| Official species trends | 1966–2024 and shorter windows published by USGS | used for species profiles and as an *independent* trend source |
| Early vs late bird window | 2001–2010 vs 2011–2024 (excluding 2020) | needed for change analysis; years chosen to split the Hansen era without using 2020 |
| Climate normals / county climate | NOAA ClimDiv monthly series aggregated to the same bird windows | control for temperature and precipitation |
| Population / housing | Census 2000, 2010, 2020 and latest PEP estimates | urbanization control |
| BioMap comparison | 2022 product (static) | official MA conservation geography |

---

## 6. Required datasets

Must have (analysis cannot proceed without these):

1. Hansen/UMD Global Forest Change v1.12 — tree cover 2000, loss year 2001–2024, data mask, gain 2000–2012  
2. USGS BBS 1966–2024 raw dataset — routes, weather/run quality, species list, state count files  
3. Census cartographic county and state boundaries  
4. Independent species habitat / trait table (AVONET; PIF ACAD if obtainable)

Should have (needed for planned controls or interpretation):

5. USGS BBS official analysis results (species × region trends)  
6. NOAA ClimDiv county temperature and precipitation  
7. Census county population and housing estimates  
8. Census TIGER primary/secondary roads  
9. WRI/Google DeepMind dominant drivers of forest loss (~1 km)  
10. MassGIS BioMap (Massachusetts comparison only)

Nice to have (used if a complete, licensed, downloadable file is obtained; otherwise omitted with an explanation):

11. PIF Avian Conservation Assessment Database full Excel (habitat + concern scores)  
12. Annual NLCD or NLCD 2001/2021 land-cover rasters clipped to New England (development, wetlands, agriculture classes)  
13. National Wetlands Inventory or MassGIS wetlands  
14. USGS 3DEP / GMTED elevation  
15. eBird Status and Trends or eBird Basic Dataset — **not used as primary data** (see below)

**Explicitly not used as if they were obtained:**

- **eBird raw checklists** — require a Cornell data request and have severe spatial/temporal sampling bias. BBS is the appropriate public, standardized alternative.
- **Invented species trait tables.**
- **Any dataset that cannot be downloaded from an official or publisher archive and cited.**

---

## 7. Candidate data sources

Verified at official pages before this plan was finalized. Full field-level documentation is in `data_sources.md`.

| Need | Primary candidate | Organization | Why this source |
|---|---|---|---|
| Tree cover & annual loss | Global Forest Change 2024 v1.12 | University of Maryland / Hansen et al.; hosted by Google | 30 m, annual loss 2001–2024, public tiles, New England covered by two 10° tiles |
| Loss drivers | Global drivers of forest loss, 1 km | WRI & Google DeepMind; Zenodo / WRI Data Explorer | Only publicly documented wall-to-wall driver map aligned with Hansen loss |
| Breeding bird counts | BBS Dataset 1966–2024 (2025 release) | USGS / Environment and Climate Change Canada | Standardized roadside point counts; public domain; route coordinates |
| Official trends | BBS Analysis Results 1966–2024 (or 1966–2022 if 2024 files are unavailable) | USGS | Hierarchical model trends; better than homemade trends for species profiles |
| Habitat & traits | AVONET | Tobias et al. 2022, Ecology Letters; Figshare | Complete, published, citable traits for all birds |
| Habitat / concern (NA-specific) | PIF ACAD 2024 | Partners in Flight / Bird Conservancy of the Rockies | Best NA breeding-habitat classification; used if the official spreadsheet is obtained |
| Counties / states | TIGER/Cartographic Boundary | U.S. Census Bureau | Standard FIPS geography |
| Population / housing | Population Estimates Program | U.S. Census Bureau | County time series without an API key |
| Climate | nClimDiv / ClimDiv | NOAA NCEI | Official U.S. county temperature and precipitation |
| Roads | TIGER primary & secondary roads | U.S. Census Bureau | Public road geometry for density |
| MA conservation context | BioMap (2022) | MassGIS / MassWildlife / TNC | Official MA biodiversity conservation map |
| MA land cover (optional) | MassGIS 2016 Land Cover/Land Use | MassGIS / NOAA C-CAP | Higher-resolution MA-only context; not used as the regional forest time series |

**Evaluated and not selected as primary:**

| Source | Reason |
|---|---|
| eBird Basic Dataset | Access request; opportunistic effort; not comparable across space/time without heavy bias correction |
| NLCD full CONUS zip (1.8 GB+) | Authoritative, but the full lower-48 archive is larger than needed; Hansen already provides annual loss. NLCD remains the preferred source *if* a New England clip can be obtained without fabricating land-cover statistics |
| USFS FIA plot data | Excellent for timber/forest type, but plot confidentiality and different sampling frame make route-level joins harder than 30 m wall-to-wall maps |
| NatureServe / IUCN range maps | Licensing or API keys; not required if BBS + AVONET are in hand |
| Birds of the World species accounts | Not a bulk public dataset; used only as a cited reference for case-study natural history, never as a hidden trait table |

---

## 8. Statistical methods

All tests are two-sided unless a hypothesis is explicitly one-sided. Effect sizes and 95% confidence intervals are reported. p-values are not treated as a yes/no substitute for effect size.

### 8.1 Data filters (pre-specified)

**BBS runs kept only if:**

- `RunType = 1` (standard acceptable run; see USGS RunType documentation)
- Country = United States; state in the New England set
- Year in 2001–2024, excluding 2020
- Route start coordinates present and fall inside the New England bounding box (plus a small tolerance for border routes whose start is just outside but whose path is in-region — border cases will be flagged, not silently included)

**Taxa kept only if:**

- Identified to species (no “unidentified woodpecker” groups)
- Native breeding landbirds in the region (introduced species such as European Starling and House Sparrow are retained in a separate “introduced” tally and excluded from specialist/generalist tests)
- Waterbirds, raptors with tiny sample sizes, and nocturnal species are retained in “all species” richness only if they meet the observation threshold; they are excluded from specialist analyses when habitat class is wetland/marine/unknown

**Route inclusion for trend/change analyses:**

- At least 4 acceptable runs in 2001–2010 **and** 4 in 2011–2024  
- This will drop many routes; the dropped set is reported.

**Species inclusion for species-level forest slopes:**

- Detected on at least 20 distinct included routes, **or**
- Mean annual route-level count sufficiently non-zero that a Poisson/negative-binomial model converges  
- Species that fail this rule are listed as “insufficient data,” not as “neutral.”

### 8.2 Forest metrics

From Hansen, inside each county and each 20 km route buffer:

- **Tree-cover 2000:** mean percent canopy (`treecover2000`) on land pixels (`datamask = 1`)
- **Forest 2000 (binary):** percent of land pixels with `treecover2000 ≥ 30` (GFW/Hansen conventional threshold). Sensitivity: also compute ≥50%
- **Gross loss 2001–2024:** percent of year-2000 forest pixels with `lossyear` in 1–24
- **Annual loss series:** count of loss pixels by year
- **Remaining forest (approx. 2024):** year-2000 forest pixels that did not lose cover. **This is not a true 2024 canopy map.** Hansen does not provide annual canopy percent after 2000; gain is only 2000–2012. This limitation is carried into every “current forest” statement.

### 8.3 Bird community metrics (route-year, then route-period)

BBS counts are **relative abundance indices**, not true abundance. Detection is incomplete. We will say “count index” and “observed richness,” not “population size.”

- Observed species richness  
- Shannon diversity \(H' = -\sum p_i \ln p_i\)  
- Simpson diversity \(1 - \sum p_i^2\)  
- Forest-specialist richness and count-sum  
- Generalist richness and count-sum  

Period means: early (2001–2010) and late (2011–2024, no 2020). Change = late − early, also as percent change where early > 0.

### 8.4 Spatial association models (H1, H2, H4)

Unit = route (one row per route; bird metrics averaged over acceptable years in 2011–2024).

- Spearman rank correlation (robust to outliers)  
- OLS or GLM (Gaussian or negative binomial for counts)  
- Predictors: forest cover; then forest cover + edge density (H4)  
- Controls added only if sample size allows a residual df rule of thumb: **at least 10 observations per estimated coefficient**. If not, controls are shown one-at-a-time, not in a kitchen-sink model.

Candidate controls (each has a stated reason in Section 11):

- mean temperature and precipitation (NOAA ClimDiv, county of route start)  
- log population density (Census)  
- road density (TIGER)  
- elevation (if a DEM is obtained)  
- wetland percent (if NLCD/NWI obtained; otherwise omitted)

Spatial autocorrelation: Moran’s *I* on residuals. If significant, a note is added and a simple spatial-lag or clustered-by-state check is reported. We will not claim a full spatial GLS unless residuals require it and the model is stable.

### 8.5 Temporal association models (H3)

Unit = route.

- Response: change in specialist (or generalist) count index  
- Predictor: percent tree-cover loss 2001–2024 in the buffer  
- Same control and sample-size rules as 8.4  
- Secondary: correlation between official USGS species trends (New England / BCR / state, whichever the official file provides) and species-level forest-loss slopes

### 8.6 Species-level forest association (winners/losers)

For each species meeting the sample rule, fit a GLM (Poisson or negative binomial) or a rank correlation of mean count vs buffer forest cover across routes.

Report:

- slope or Spearman ρ  
- 95% CI  
- n routes  
- mean count  

Rank species. Do **not** convert a non-significant slope into “neutral” without showing the interval. “Neutral” = CI includes 0 **and** the interval is narrow enough to exclude large effects (defined in Section 13).

### 8.7 Trait models (H6)

Unit = species.

- Response: species-level forest-cover slope (or ρ)  
- Predictors from AVONET: Habitat, Habitat.Density, Migration, Trophic.Niche, Mass, Range.Size  
- Method: OLS or phylogenetic-unaware linear model first. A phylogenetic model will **not** be fit unless an official phylogeny join is clean; absence of phylogenetic correction will be listed as a limitation  
- Sample-size rule: if n species < 40, use univariate trait tests with a simple false-discovery note, not a 6-predictor regression

### 8.8 Forest Resilience Index (go / no-go)

A single index will be built **only if** all of the following are true after the analyses exist:

1. Each component is defined in writing before scoring.  
2. At least one component is independent of the forest-cover slope (e.g., official USGS trend, AVONET habitat breadth).  
3. Sensitivity to two alternative weightings does not reverse the top/bottom species ranks completely.  
4. The index is labeled **project-derived**, not an established ecological metric.

If those fail, components are presented separately and **no composite score is used**.

### 8.9 Conservation scoring (descriptive)

County-level 0–1 min–max scores, then an unweighted mean (and a sensitivity weighted mean):

- high late-period forest-specialist richness (BBS routes in county; counties with no qualifying route are marked **no bird data**, not scored as zero)  
- high remaining forest  
- high recent tree-cover loss  
- high fragmentation (edge density)  
- high housing/population growth (development pressure)

Output title: **“Potential Conservation Priority Areas Based on This Analysis.”**  
This is not a MassWildlife, PIF, or NABCI priority set.

---

## 9. GIS methods

| Step | Method |
|---|---|
| CRS for area calculations | NAD83 / Conus Albers (EPSG:5070) or UTM 18N/19N; degrees used only for display |
| Hansen tiles | `50N_080W` and `50N_070W` from GFC-2024-v1.12 |
| Mosaic / clip | Clip to New England state polygons plus 20 km; land only via Hansen `datamask` |
| Forest binary | `treecover2000 ≥ 30` (sensitivity 50) |
| Loss | `lossyear` 1–24 on forest-2000 pixels |
| Route buffers | 20 km geodesic/projected buffer on start point |
| Zonal statistics | Mean tree cover; percent forest; percent loss; loss by year |
| Fragmentation | On a binary forest raster, per county and per buffer: number of patches (4-connectivity), mean patch size, patch density, edge density (proportion of forest-pixel sides adjacent to non-forest). Computed after aggregating to 90 m or 150 m if 30 m is computationally prohibitive; the aggregation is documented |
| Connectivity | Mean distance to nearest neighboring patch centroid, or a simple proportion of forest in a moving window — only if patch layers are valid. No gravity or circuit model unless data and time allow a documented implementation |
| Hotspots | Getis-Ord G* or simple upper-quintile of county loss; method named on the map |
| Roads | Intersect TIGER primary/secondary roads with county and buffers; km / km² |
| Maps | Static cartography (matplotlib); every map has title, units, legend, source, time period, caption |

No GIS result will be hand-edited to look “cleaner.”

---

## 10. Expected limitations

These are expected *before* seeing results. A longer limitations document will be written after analysis.

1. **BBS is a roadside, daytime, breeding-season count index.** It under-samples interior forest, nocturnal species, and shy species. It is not eBird, and it is not a census.  
2. **Detection probability is not estimated.** Richness and counts are observed, not occupancy-corrected.  
3. **2020 is missing.** COVID-19 cancelled BBS.  
4. **Route paths are not public in a current official shapefile.** 20 km start-point buffers misalign forest measured around the start with birds counted along ~39 km of road.  
5. **Hansen measures tree cover, not “forest” in an ecological sense.** Orchards, suburban canopy, and regenerating cuts can all register as tree cover. Loss is stand-replacement disturbance, including harvest that may later regrow.  
6. **No annual canopy after 2000.** “Forest 2024” is inferred from 2000 cover minus loss, ignoring most gain and all partial thinning.  
7. **Gain (2000–2012) is incomplete** and will not be used to compute net forest change after 2012.  
8. **Driver maps are 1 km dominant-driver, not 30 m cause.** A cell labeled “logging” can contain mixed processes.  
9. **County climate and population are not route-scale.**  
10. **Spatial autocorrelation and observer effects** can inflate apparent precision.  
11. **Correlation is not causation.** Housing growth, climate, and forest loss co-occur.  
12. **AVONET habitat is a global primary-habitat label**, not a New England breeding-habitat study.  
13. **PIF ACAD may be unavailable** if the official spreadsheet cannot be downloaded without an interactive portal.  
14. **No claim of evolutionary adaptation** is possible from these data.  
15. **Massachusetts BioMap answers a different question** (rare species, communities, climate resilience) than this bird–forest analysis.

---

## 11. Potential confounding variables

| Variable | Why it can confound | Planned handling |
|---|---|---|
| Human population density / housing growth | Causes both forest loss and bird-community change (cats, noise, feeders, invasives) | Census county density and 2000–2020 change as a control; not a forest metric |
| Road density | BBS is roadside; high-road landscapes differ in both detection and habitat | TIGER road density; also inherent BBS limitation |
| Observer skill and observer change | Classic BBS bias | `RunType` filter; we will **not** fit a full observer-effect hierarchical model (that is the official USGS analysis). Official trends used for species profiles |
| Temperature / precipitation | Climate change can shift bird communities independently of land cover | NOAA ClimDiv county means for the same periods |
| Elevation / latitude | Northern ME is more forested *and* has a different bird community | Latitude of route start always included or examined; elevation if DEM obtained |
| Wetland extent | Inflates richness with marsh birds in low-forest coastal counties | Wetland control only if NLCD/NWI obtained; otherwise coastal counties flagged |
| Forest type (spruce–fir vs oak–pine vs suburban canopy) | “Tree cover” treats them as equal | Cannot fully resolve without NLCD/FIA; discussed qualitatively |
| Timber harvest vs permanent conversion | Harvest can look like “loss” but habitat may return | WRI driver layer used to separate logging-dominated vs settlement-dominated loss where the 1 km map allows |
| Insect outbreaks / ice storms / fire | Natural disturbance, not development | Assigned only if the driver map or another official layer supports it |
| Hunting, pesticides, window collision, cats | Affect birds without changing Hansen tree cover | Unmeasured; listed as residual confounding |
| Migration-season mortality | Breeding counts can fall because of non-breeding threats | Unmeasured; discussed in species profiles using cited literature only |

Each control is included only to reduce a named bias, not because it improved R² after peeking.

---

## 12. Proposed visualizations

Every figure: title, units, legend, source, time period, caption. No truncated axes that invent a trend.

1. New England tree cover 2000 (map)  
2. Cumulative tree-cover loss 2001–2024 (map)  
3. Annual tree-cover loss time series (region and by state)  
4. Loss hotspot / upper-quintile county map  
5. Dominant loss-driver map (if WRI layer obtained)  
6. Forest fragmentation (edge density or mean patch size) map  
7. BBS observed richness (late period) map  
8. Forest-specialist richness map  
9. Scatter: forest cover vs all-bird richness  
10. Scatter: forest cover vs specialist richness  
11. Scatter: forest cover vs generalist richness  
12. Scatter: tree-cover loss vs specialist change  
13. Ranked bar chart: species forest-cover associations (vulnerable / resilient tails)  
14. Specialist vs generalist coefficient comparison  
15. Fragmentation vs specialist richness, conditioned on forest amount  
16. Trait vs forest-association plot (if H6 is estimable)  
17. Potential conservation-priority county map (project-derived)  
18. Massachusetts inset: project priorities vs BioMap Forest Core (comparison, not validation)

Approximately 12–15 of these will appear in the website and report; extras go to `figures/` as supplements.

---

## 13. Criteria for deciding whether each hypothesis is supported

Written before results. “Supported” means the evidence is consistent with the hypothesis under these rules — not that the hypothesis is proven.

**General rules**

- Primary evidence is the **sign and 95% CI** of the pre-specified coefficient or rank correlation.  
- A result is **supported** if the interval excludes 0 in the predicted direction.  
- A result is **not supported** if the interval includes 0, or if the sign is opposite.  
- A result is **inconclusive** if the sample fails the pre-specified size rule, the model does not converge, or missing data remove a key region.  
- Effect size is required: e.g., change in richness per 10 percentage-point change in forest cover.  
- Sensitivity (30% vs 50% canopy threshold; with/without the most urban counties) must not be the only thing producing the result. If the finding flips under a pre-specified sensitivity, it is reported as **not robust**.

**H1**  
Supported if Spearman ρ and the OLS/GLM slope for late-period richness ~ forest cover are both positive with CIs excluding 0. Not supported if either primary test is null or negative. Urban-county sensitivity must be shown.

**H2**  
Supported if the forest-cover slope for specialist richness is greater than the slope for generalist richness (difference in slopes; bootstrap or interaction model) and the CI for the difference excludes 0. A significant specialist slope alone is not enough.

**H3**  
Supported if the loss–specialist-change slope is negative and the CI excludes 0, **and** the specialist slope is more negative than the generalist slope (interaction or difference). Loss associated with *all* birds equally is not support for a specialist-vulnerability claim.

**H4**  
Supported if, in a model that already includes total forest cover, edge density (or mean patch size) has the predicted sign and a CI excluding 0. A raw fragmentation correlation that disappears after including forest amount is **not** support (that is the classic area–fragmentation confound).

**H5**  
Supported if the mean (or meta-analytic) forest-cover slope for AVONET Forest/Woodland species is greater than for non-forest species and the CI for the difference excludes 0. Species with insufficient data are excluded, not coded as zero.

**H6**  
Exploratory. “Consistent with” a trait effect if a pre-specified trait remains associated after a simple multiple-testing note. Never described as a definitive mechanistic result.

**H7**  
No support/reject. Overlap is described with a map and a numeric overlap statistic. Disagreement is expected and will be explained.

**Resilience Index**  
Used only if Section 8.8 go/no-go passes. Otherwise the section reports why a composite score was not scientifically justified.

---

## 14. What this project will not claim

- Causation from a spatial correlation  
- That BBS counts are true abundance  
- That Hansen loss is always deforestation (it includes harvest and natural stand replacement)  
- That birds have evolved in response to New England forest loss  
- That project priority counties are official conservation priorities  
- That eBird was analyzed, if it was not  
- Any species diet, nest, or migration fact that is not in AVONET, PIF, or a cited primary source  

---

## 15. Reproducibility

All downloads, filters, joins, models, and figures are produced by scripts in `forest-bird-research/src/`. Raw files stay in `data/raw/`. Processed files are derived only from raw files plus code. Access dates and source URLs are stored in `data/metadata/`.

---

## 16. Immediate next step

Verify and download the datasets listed in `data_sources.md`, then implement the pipeline. The website is built only after the analyses exist.
