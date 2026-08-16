# Forest Loss & Bird Resilience

## A New England analysis of tree-cover change and breeding-bird communities, 2000–2024

Kurstin Burnham  
Independent environmental-science portfolio project  
16 August 2026

---

## Abstract

This project asks how forest amount, forest loss, and fragmentation relate to breeding-bird communities in New England, using only public datasets. Year-2000 tree cover and 2001–2024 stand-replacement loss come from Hansen Global Forest Change v1.12. Bird data come from the USGS Breeding Bird Survey (2025 release). Species habitat and traits come from AVONET. Across 137 routes, total observed richness is not clearly higher in more forested landscapes (Spearman ρ = 0.09, p = 0.29). Forest-specialist richness is (ρ = 0.69), and non-forest richness is lower (ρ = −0.20). Routes with more mapped tree-cover loss did not show larger 2001–2010 to 2011–2024 changes in richness or specialist counts. About 10% of year-2000 forest in the region experienced gross loss; the dominant mapped driver is logging. Results are associations. They are not causal estimates and they are not evidence of evolutionary adaptation.

## 1. Introduction

New England was largely cleared in the 18th and 19th centuries, then reforested as agriculture receded. The present landscape is a mix of northern industrial forest, high-elevation spruce–fir, southern oak and mixed hardwoods, and a suburban canopy. The research question is not whether forests matter to birds in general—that is already established in landscape ecology—but what a transparent, student-scale analysis of *public* satellite and survey data can and cannot show for this region in 2000–2024.

Massachusetts alone has too few BBS routes and county-equivalents for the planned models. New England is a coherent biogeographic and land-use region and provides 193 established BBS routes, 140 with late-period data, and 95 that meet the change-analysis year rule.

## 2. Questions and hypotheses

Main question: How do forest loss and fragmentation relate to breeding-bird communities over time, and which species are associated with high versus low forest cover?

Hypotheses and pre-specified support rules are in `research_plan.md`. In brief:

- H1: more forest, higher all-bird richness  
- H2: that slope is steeper for forest specialists than for non-forest species  
- H3: more loss, more negative specialist change  
- H4: fragmentation predicts richness after forest amount  
- H5: forest-specialist species have more positive forest associations  
- H6: traits (mass, habitat density, migration) relate to those associations (exploratory)

## 3. Methods

See `methodology.md` for the full pipeline. Essential points:

- Forest = Hansen tree cover ≥30% on land pixels; loss = subsequent stand-replacement; remaining forest = 2000 forest minus loss (not a 2024 map).  
- Birds = BBS `RunType=1`, 2001–2024, no 2020; native identified species.  
- Guilds = AVONET (PIF ACAD spreadsheet not obtained).  
- Route forest metrics = 20 km start-point buffer.  
- Tests = Spearman, OLS with 95% CI, Mann–Whitney for H5.

## 4. Results

### 4.1 Forest change

Approximate year-2000 forest area: **144,935 km²**. Approximate gross loss 2001–2024: **14,917 km²** (**10.3%** of year-2000 forest). County-mean forest cover is high (median ~87% of land). Loss is geographically uneven:

| State | Year-2000 forest (km²) | Gross loss (km²) | Loss % of 2000 forest |
|---|---:|---:|---:|
| Maine | 74,156 | 11,502 | 15.5 |
| New Hampshire | 21,519 | 1,784 | 8.3 |
| Vermont | 20,401 | 634 | 3.1 |
| Massachusetts | 16,382 | 634 | 3.9 |
| Connecticut | 10,472 | 257 | 2.5 |
| Rhode Island | 2,006 | 106 | 5.3 |

The ten highest county-equivalent loss rates are all in Maine or northern New Hampshire (Aroostook 20.7% through Merrimack 10.6%). The WRI/DeepMind 1 km map labels **logging** as the dominant driver in 45 units, **settlements and infrastructure** in 22, and **permanent agriculture** in 1. That is a mapped class, not a field investigation of every pixel.

### 4.2 H1 — all-bird richness vs forest

n = 137 routes. Spearman ρ = 0.09, p = 0.29. OLS slope = +0.18 species per percentage point of forest (95% CI 0.03–0.32, R² = 0.04). The pre-specified rule required **both** the rank correlation and the OLS interval to exclude zero in the positive direction. **H1 is not supported.** After latitude, climate, population density, and road density (n = 99), the forest slope is larger (0.36, CI 0.18–0.54), and latitude is a strong negative predictor. That adjusted model is suggestive, not the pre-specified test.

### 4.3 H2 — specialists vs non-forest species

Specialist richness vs forest: ρ = 0.69, p = 6.9×10⁻²¹; OLS slope 0.48 (CI 0.40–0.56), R² = 0.52.  
Non-forest richness vs forest: ρ = −0.20, p = 0.017; OLS slope −0.20 (CI −0.34 to −0.06).  
Interaction (forest × specialist): 0.68 (CI 0.52–0.84). **H2 is supported.**

### 4.4 H3 — loss vs change over time

n = 95 routes with ≥4 years in each period. Richness change vs loss: ρ = −0.03, p = 0.79. Specialist-count change vs loss: ρ = 0.03, p = 0.74. **H3 is not supported.** Possible reasons, none proven here: much loss is harvest rather than permanent conversion; BBS start-point buffers are coarse; New England remains highly forested; 24 years and a missing 2020 may be a weak design for this question.

### 4.5 H4 — fragmentation beyond area

Edge density is correlated with forest amount (ρ = −0.31). For all-bird richness, edge remains negative after forest% (CI −0.32 to −0.08). **H4 is supported for edge density and total richness.** For forest-specialist richness, the edge CI after forest% includes zero (−0.10 to 0.03). Mean patch size is not significant after forest%. The area–fragmentation confound is real; only one of the planned fragmentation tests clears the pre-specified bar.

### 4.6 H5 and winners/losers

127 species, all joined to AVONET. Mean ρ: specialists 0.17 (n=40), non-forest −0.13 (n=49). Mann–Whitney (specialists greater): p = 1.5×10⁻⁵. **H5 is supported.**

Examples of strong **positive** forest associations (more forest, higher count index): Winter Wren (ρ = 0.63), Hermit Thrush (0.61), Blue-headed Vireo (0.60), White-throated Sparrow (0.56), Red-breasted Nuthatch (0.54), Black-throated Green Warbler (0.51).

Examples of strong **negative** associations (higher count index on less-forested routes): Northern Cardinal (−0.67), Gray Catbird (−0.66), Mourning Dove (−0.56), Carolina Wren (−0.58). Several AVONET “forest” species (Tufted Titmouse, White-breasted Nuthatch) are also negative in this regional snapshot—consistent with suburban deciduous canopy and a southern-to-northern gradient, not with a claim that they avoid forest.

### 4.7 H6 — traits

n = 124 species. Univariate: more open AVONET habitat density, more negative forest ρ (ρ = −0.29); long-distance migrants more positive (ρ = 0.36); larger mass more negative (ρ = −0.36). In a three-predictor OLS, habitat density and migration remain; log mass does not. R² = 0.18. **Exploratory only.** No phylogeny.

### 4.8 Resilience index

Not used. Official Atlantic Northern Forest trends are uncorrelated with spatial forest ρ (ρ = 0.02, n = 116). Averaging those quantities would have created a score that looked precise and meant little.

### 4.9 Current change

The driver map and the geography of loss together say: **the largest area of recent tree-cover loss in this region is forestry in northern New England**, with a smaller settlement-and-infrastructure signal in the south. This project did not find a reliable public data-center layer that fit the geography, and did not force that topic.

### 4.10 Conservation score

The project-derived county score is highest in several Maine and New Hampshire units that combine high remaining forest, high mapped loss (often logging), and specialist richness where routes exist. It is **not** an official priority set and was not compared to BioMap in this run because those polygons were not downloaded.

### 4.11 Descriptive extras (not hypotheses)

Shannon H′ vs forest cover: Spearman ρ = 0.17, p = 0.043, n = 137. Simpson vs forest: ρ = 0.09, p = 0.31. These were not part of the H1 support rule. County 2020–2024 population change vs 2001–2024 loss: ρ = 0.30, p = 0.013, n = 68. That is a confounder plot, not a causal model of harvest or development.

## 5. Evolution vs resilience

Resilience in this report means: a species still occurs, or has a non-negative or negative forest-cover association, in landscapes with less forest. That can be ecological tolerance, behavioral flexibility, or simply a range and climate that coincide with suburban southern New England.

It is **not** evolutionary adaptation. Adaptation would require heritable change in a defined trait, a selection differential linked to forest loss, and enough generations. BBS counts and Hansen pixels cannot supply that evidence. Cardinals becoming common in Massachusetts suburbs is not a demonstration that cardinals evolved to tolerate deforestation.

## 6. Limitations

See `limitations.md`. The short version: roadside counts, no detection model, start-point buffers, tree cover ≠ forest type, harvest ≠ deforestation, latitude confounding, no phylogeny, no causation.

## 7. Conclusions

1. New England remains heavily tree-covered; about one-tenth of year-2000 forest shows gross stand-replacement loss, mostly mapped as logging in the north.  
2. Total BBS richness is a poor indicator of forest amount here.  
3. Forest-specialist richness is a strong indicator of forest amount; non-forest richness is not.  
4. This analysis did not detect a route-level community change associated with 2001–2024 loss.  
5. Species that are common on low-forest routes should be described as associated with those landscapes, not as having adapted to forest loss.

## 8. Reproducibility

`src/download_data.py` and `src/run_all.py`. Raw URLs and SHA-256 hashes: `data/metadata/download_log.csv`.
