# Scientific limitations

This project is observational. Every result is a description of association in public datasets, not a proof of how forest loss “affects” birds.

## Sampling and detection

- **BBS is a roadside, daytime, breeding-season count index.** Interior-forest, nocturnal, and shy species are under-sampled. Observed richness is not occupancy-corrected richness.
- **Detection probability is unknown.** A zero can mean absence or a missed bird. We never treat counts as abundance or density.
- **Observer skill and observer change** are classic BBS biases. We used `RunType=1` only. We did not fit the official hierarchical observer model.
- **One visit per year.** Weather and timing still vary.
- **2020 is missing** because BBS was cancelled for COVID-19.
- **Route paths are not in a current official shapefile.** Forest was measured in a 20 km buffer around the start point. A 39 km route can leave that circle.

## eBird

eBird was evaluated and **not used**. The Basic Dataset requires a request and is opportunistic. Using it without effort correction would have added sampling bias, not “more data.”

## Remote sensing

- Hansen measures **tree cover**, not ecological forest type. Suburban canopy, orchards, and regenerating cuts can count.
- **Loss is stand-replacement**, including timber harvest that may later regrow. In this dataset the dominant mapped driver in 45 of 68 county-equivalents is logging.
- **There is no annual canopy layer after 2000.** “Remaining forest” is 2000 forest minus subsequent loss. Gain is only 2000–2012.
- The working mosaic is **~90 m**, not 30 m. Small patches and narrow edges are generalized.
- Pixel area uses a cosine-latitude approximation. Regional km² totals are approximate.
- The WRI/DeepMind driver map is **1 km, one dominant class per cell for 2001–2024**. Mixed causes are hidden.

## Geography and confounding

- New England is still heavily forested. The forest-cover gradient is compressed; many routes sit above 70% forest.
- **Latitude** is a major confounder: northern routes are more forested and have a different avifauna. The adjusted H1 model shows a large negative latitude coefficient.
- **Connecticut 2024 FIPS are planning regions**, not legacy counties. 2010–2024 population change is not comparable there.
- Climate and population are **county-scale**, not route-scale.
- Wetland extent was not obtained as a wall-to-wall layer, so coastal richness is not wetland-controlled.
- Housing, cats, pesticides, collisions, and non-breeding mortality are unmeasured.

## Classification and traits

- AVONET habitat is a **global primary-habitat label**, not a New England field study. Tufted Titmouse and White-breasted Nuthatch are coded Forest but are common in suburban canopy; their negative forest ρ in this region is a reminder that the label is not a local habitat model.
- PIF ACAD was not obtained. Guild tests use AVONET only.
- No phylogenetic correction was applied to trait models.
- Official USGS trends (Atlantic Northern Forest) are **uncorrelated** with our spatial forest ρ (ρ≈0.02). Spatial association is not a population trend.

## Inference

- **Correlation is not causation.** We do not claim that forest loss caused a change in any species.
- **H3 was not supported.** Routes with more 2001–2024 tree-cover loss did not show larger changes in richness or specialist counts. That null is as important as the spatial specialist result.
- **Resilience is not evolution.** Occurrence in low-forest landscapes can reflect range limits, climate, suburban food, or habitat flexibility. Demonstrating adaptation would require heritable change, a defined selection differential, and time. These data cannot do that.
- The conservation map is a **project-derived score**, not a MassWildlife, PIF, or NABCI priority set.

## Missing data (documented, not hidden)

| Gap | Handling |
|---|---|
| BBS 2020 | Excluded; never interpolated |
| PIF ACAD Excel | AVONET used; gap stated |
| eBird | Not used |
| NLCD thematic clip | Not used; Hansen used for forest time series |
| BioMap polygons | Not downloaded in this run; not claimed |
| Current official BBS route paths | Start-point buffers |
| CT 2010 vs 2024 FIPS | 2020–2024 population used instead |
| Species with <20 routes | Listed as insufficient, not “neutral” |
| Constant count vectors | ρ undefined; species dropped from modeled set |

Uncertainty is carried in sample sizes, confidence intervals, and these notes. It is not removed by a polished map.
