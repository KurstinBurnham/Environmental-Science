# Data dictionary

## `data/processed/bbs_ne_routes.csv`

| Column | Meaning | Units / codes |
|---|---|---|
| route_id | CountryNum-StateNum-Route | text |
| Latitude, Longitude | BBS route **start** | decimal degrees |
| state_name | New England state | text |
| late_richness | Mean observed native species, 2011–2024 | species / route-year |
| early_richness | Same, 2001–2010 | species / route-year |
| change_richness | late − early | species |
| enough_for_change | ≥4 years in each period | boolean |
| shannon, simpson | Diversity on the count index | unitless |

## `data/processed/forest_county_stats.csv` and `forest_route_buffer_stats.csv`

| Column | Meaning | Units |
|---|---|---|
| forest2000_pct_of_land | Land pixels with canopy ≥30% in 2000 | percent |
| loss_pct_of_forest2000 | Those forest pixels with lossyear 1–24 | percent |
| remaining_forest_pct_of_land | 2000 forest minus loss, as % of land | percent |
| *_km2_approx | Area using cosine-latitude 90 m pixels | km² |
| loss_pixels_YYYY | Loss pixels assigned to that year | count |
| n_patches, mean_patch_km2, edge_density_m_per_ha | Remaining-forest fragmentation | see methodology |
| dominant_driver | WRI/DeepMind zonal mode | class name |
| forest2000_pct_thresh50 | Same forest rule at ≥50% canopy | percent |

## `data/processed/county_analysis_table.csv`

Adds Census population (2020, 2024; 2010 where FIPS match), NOAA June temperature and annual precipitation, TIGER primary/secondary road density.

## `data/processed/route_analysis_table.csv`

Route table joined to 20 km buffer forest metrics and the county of the start point.

## `data/processed/route_guild_richness.csv`

| Column | Meaning |
|---|---|
| specialist_richness | AVONET Forest + density 1 species, late period |
| generalist_richness | Non-forest (excluding marine/coastal), late period |
| specialist_change | Late − early mean specialist count index |

## `results/species_forest_associations.csv`

| Column | Meaning |
|---|---|
| rho_forest | Spearman ρ of late mean count vs buffer forest% |
| rho_forest_ci95_* | Fisher z 95% interval |
| n_routes | Routes used (≥20) |
| relationship | positive_with_forest / negative_with_forest / neutral_narrow_ci / insufficient_precision |
| Habitat, Mass, Migration, … | AVONET |
| usgs_trend_atlantic_northern_forest | Official USGS %/year, 1966–2022, Atlantic Northern Forest |

## `results/county_conservation_score.csv`

Project-derived 0–1 scores. `priority_score_unweighted` is the mean of available min–max components. Not an official priority.

## `data/metadata/photo_licenses.csv`

Wikimedia Commons files used as species-page illustrations. Columns include Commons title, license short name, artist, page URL, and whether the file was used. Photographs are not analysis inputs.
