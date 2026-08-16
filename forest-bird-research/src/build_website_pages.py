#!/usr/bin/env python3
"""Write remaining static HTML pages with a shared chrome."""

from pathlib import Path

WEB = Path(__file__).resolve().parents[1] / "website"

NAV = """
      <a href="index.html">Home</a>
      <a href="question.html">The question</a>
      <a href="forest.html">Forest change</a>
      <a href="birds.html">Bird response</a>
      <a href="winners.html">Winners &amp; losers</a>
      <a href="traits.html">What makes a bird resilient?</a>
      <a href="fragmentation.html">Fragmentation</a>
      <a href="conservation.html">Conservation</a>
      <a href="species.html">Species profiles</a>
      <a href="methods.html">Methods</a>
      <a href="limitations.html">Limitations</a>
      <a href="data.html">Data &amp; code</a>
      <a href="about.html">About</a>
"""

HEAD = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link href="https://fonts.googleapis.com/css2?family=Source+Sans+3:wght@400;600;700&family=Source+Serif+4:wght@500;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="styles.css">
</head>
<body>
<header>
  <div class="wrap">
    <div class="brand">Forest Loss <span>&amp; Bird Resilience</span></div>
    <nav>{nav}</nav>
  </div>
</header>
<main>
<p class="kicker">{kicker}</p>
<h1>{h1}</h1>
"""

FOOT = """
</main>
<footer><div class="wrap">Kurstin Burnham · Independent portfolio project · Public data only</div></footer>
</body>
</html>
"""


def page(name, title, kicker, h1, body, current=None):
    nav = NAV
    if current:
        nav = nav.replace(f'href="{current}"', f'href="{current}" aria-current="page"')
    html = HEAD.format(title=title, nav=nav, kicker=kicker, h1=h1) + body + FOOT
    (WEB / name).write_text(html, encoding="utf-8")
    print("wrote", name)


page(
    "question.html",
    "The question — Forest Loss & Bird Resilience",
    "Design",
    "Why forests, why birds, and what we asked",
    """
<p class="lede">Forests are the dominant terrestrial cover in New England. Breeding birds are one of the few vertebrate groups with a long, public, standardized survey. Together they allow a student project to practice real landscape ecology without inventing a dataset.</p>
<h2>Why forests</h2>
<p>Hansen tree-cover maps record stand-replacement disturbance every year from 2001 through 2024. That is not the same as “deforestation.” In this region a large share of mapped loss is forestry. The project treats that distinction as part of the science, not a footnote.</p>
<h2>Why birds</h2>
<p>The USGS Breeding Bird Survey is a roadside point-count program. It is public, continental, and designed for trend work. eBird is richer in casual coverage but requires a data request and is biased by where people go. This project uses BBS and says so.</p>
<h2>Questions</h2>
<ol>
<li>How has tree cover changed in New England since 2000, and where?</li>
<li>Do more-forested routes support higher observed richness — for all birds, specialists, and non-forest species?</li>
<li>Do routes with more 2001–2024 loss show larger community change?</li>
<li>Does fragmentation add information after forest amount?</li>
<li>Which species, and which published traits, track forest cover?</li>
</ol>
<h2>Hypotheses (written before results)</h2>
<p>H1: more forest, higher all-bird richness. H2: the slope is steeper for specialists. H3: more loss, more negative specialist change. H4: edge or small patches predict richness after forest amount. H5: forest-specialist species have higher forest correlations. H6: traits relate to those correlations (exploratory).</p>
<p>Support rules required confidence intervals, not a star on a p-value. See the research plan in the repository.</p>
""",
    "question.html",
)

page(
    "forest.html",
    "Forest change — Forest Loss & Bird Resilience",
    "Part I",
    "Forest and tree-cover change, 2000–2024",
    """
<p class="lede">About 145,000 km² of New England land met a ≥30% year-2000 canopy rule. About 14,900 km² of that layer later showed stand-replacement loss — roughly 10%. These areas are approximate 90 m pixel sums.</p>
<figure class="plot"><img src="data/03_forest_cover_2000_map.png" alt="Map of year-2000 forest cover by county"><figcaption>Year-2000 forest as percent of land (canopy ≥30%). Hansen GFC v1.12; Census 2024 county-equivalents. Connecticut units are planning regions.</figcaption></figure>
<figure class="plot"><img src="data/04_forest_loss_map.png" alt="Map of tree-cover loss"><figcaption>Gross tree-cover loss 2001–2024 as a percent of year-2000 forest. Highest rates are in northern Maine.</figcaption></figure>
<figure class="plot"><img src="data/01_annual_forest_loss.png" alt="Bar chart of annual loss"><figcaption>Annual gross loss, region-wide. Not net change. Harvest years can appear as spikes.</figcaption></figure>
<figure class="plot"><img src="data/02_inferred_remaining_forest.png" alt="Line chart of remaining forest proxy"><figcaption>Proxy remaining 2000-forest after cumulative loss. This is not observed canopy in each year; gain after 2012 is missing.</figcaption></figure>
<h2>Where loss is concentrated</h2>
<table>
<tr><th>State</th><th>2000 forest (km²)</th><th>Gross loss (km²)</th><th>Loss %</th></tr>
<tr><td>Maine</td><td>74,156</td><td>11,502</td><td>15.5</td></tr>
<tr><td>New Hampshire</td><td>21,519</td><td>1,784</td><td>8.3</td></tr>
<tr><td>Vermont</td><td>20,401</td><td>634</td><td>3.1</td></tr>
<tr><td>Massachusetts</td><td>16,382</td><td>634</td><td>3.9</td></tr>
<tr><td>Connecticut</td><td>10,472</td><td>257</td><td>2.5</td></tr>
<tr><td>Rhode Island</td><td>2,006</td><td>106</td><td>5.3</td></tr>
</table>
<h2>Mapped drivers</h2>
<p>The WRI/Google DeepMind 1 km product (v1.2, 2001–2024) assigns one dominant driver per cell. Among 68 county-equivalents the zonal mode was logging in 45, settlements and infrastructure in 22, and permanent agriculture in 1. A 1 km class is not a timber-sale record.</p>
<div class="note">Causes are assigned only where this layer exists. Wildfire is not the regional story in these data. Data-center footprints were not available as a reliable public layer for this geography and were not forced into the narrative.</div>
""",
    "forest.html",
)

page(
    "birds.html",
    "Bird response — Forest Loss & Bird Resilience",
    "Parts II–IV",
    "How bird communities line up with forest",
    """
<p class="lede">137 BBS routes have late-period richness (2011–2024, no 2020). 95 have enough years to compare an early window (2001–2010) with that late window.</p>
<figure class="plot"><img src="data/06_richness_map.png" alt="Map of BBS richness"><figcaption>Observed native-species richness at route start points. This is not a density map and not a route-path map.</figcaption></figure>
<h2>H1. All birds vs forest cover — not supported</h2>
<figure class="plot"><img src="data/07_forest_vs_richness.png" alt="Scatter of forest vs all-bird richness"><figcaption>Spearman ρ = 0.09, p = 0.29. OLS slope is slightly positive (CI 0.03–0.32) but the pre-specified rule required both tests. H1 fails that rule.</figcaption></figure>
<h2>H2. Specialists vs non-forest species — supported</h2>
<div class="split">
<figure class="plot"><img src="data/08_forest_vs_specialists.png" alt="Specialist scatter"><figcaption>Forest specialists (AVONET Forest + dense): ρ = 0.69, R² = 0.52.</figcaption></figure>
<figure class="plot"><img src="data/09_forest_vs_generalists.png" alt="Non-forest scatter"><figcaption>Non-forest species: ρ = −0.20. Interaction CI 0.52–0.84.</figcaption></figure>
</div>
<h2>H3. Loss vs change over time — not supported</h2>
<figure class="plot"><img src="data/10_loss_vs_specialist_change.png" alt="Loss versus specialist change"><figcaption>Specialist count-index change vs 2001–2024 loss: ρ = 0.03, p = 0.74. All-bird richness change is also null. A spatial habitat pattern is not a detected 24-year loss response.</figcaption></figure>
<div class="callout">BBS numbers on this page are observed counts. They are not populations, densities, or occupancy probabilities.</div>
""",
    "birds.html",
)

page(
    "winners.html",
    "Winners and losers — Forest Loss & Bird Resilience",
    "Part V",
    "Species that track high or low forest cover",
    """
<p class="lede">127 species had at least 20 New England routes. Each species received a Spearman correlation between its late-period mean count and buffer forest cover, with a Fisher z 95% interval.</p>
<figure class="plot"><img src="data/12_species_forest_ranks.png" alt="Bar charts of species ranks"><figcaption>Tails of the distribution. Positive ρ means higher counts on more-forested routes. Negative ρ means higher counts on less-forested routes — not “adapted to deforestation.”</figcaption></figure>
<figure class="plot"><img src="data/13_specialist_vs_generalist_rho.png" alt="Boxplots by guild"><figcaption>H5: forest specialists have higher forest ρ than non-forest species (Mann–Whitney p = 1.5×10⁻⁵).</figcaption></figure>
<h2>How to say this without overselling</h2>
<p>Winter Wren and Hermit Thrush are associated with high-forest routes. Northern Cardinal and Mourning Dove are associated with low-forest routes and, in official USGS Atlantic Northern Forest trends, are increasing. Gray Catbird is also common on low-forest routes but its official ANF trend is negative. Spatial “success” and temporal trend are not the same variable — they were correlated at ρ ≈ 0.02.</p>
<p>A composite Forest Resilience Index was not built. The empirical signal already is the forest correlation. Folding AVONET habitat into the same score would have explained the result with the label used to define it.</p>
""",
    "winners.html",
)

page(
    "traits.html",
    "Traits — Forest Loss & Bird Resilience",
    "Part VIII",
    "What is associated with a high forest correlation?",
    """
<p class="lede">This section is exploratory. Traits are from AVONET. There is no phylogenetic correction. Sample: 124 species with mass, habitat density, and migration scores.</p>
<figure class="plot"><img src="data/14_traits_vs_rho.png" alt="Mass and habitat density versus forest rho"><figcaption>More open AVONET habitat density is associated with more negative forest ρ (univariate ρ = −0.29). Long-distance migrants tend to have more positive forest ρ (ρ = 0.36). Body mass drops out of a three-predictor OLS.</figcaption></figure>
<p>OLS R² = 0.18. Habitat density coefficient −0.09 (CI −0.17 to −0.02). Migration coefficient +0.13 (CI 0.06–0.20). These are associations among species in one region, not a mechanistic model of resilience.</p>
<div class="note"><strong>Resilience is not evolution.</strong> Ecological tolerance, behavioral flexibility, and a southern range that overlaps suburbs can all produce a negative forest ρ. Evolutionary adaptation would require heritable change and selection tied to forest loss. These data cannot show that.</div>
""",
    "traits.html",
)

page(
    "fragmentation.html",
    "Fragmentation — Forest Loss & Bird Resilience",
    "Part IX",
    "Does configuration matter after forest amount?",
    """
<p class="lede">Two landscapes can share a forest percentage and differ in patch size and edge. Fragmentation metrics were computed on remaining forest after 90 m aggregation.</p>
<figure class="plot"><img src="data/05_fragmentation_edge_map.png" alt="Edge density map"><figcaption>Edge density of remaining forest (m / ha). Northern interior forest is less edged than southern mosaics — and also has more forest, which is the confound.</figcaption></figure>
<figure class="plot"><img src="data/11_edge_vs_specialists.png" alt="Edge versus specialist richness"><figcaption>Unadjusted specialist–edge plot. The test that matters is the model that already includes forest percent.</figcaption></figure>
<h2>H4 outcome</h2>
<ul class="plain">
<li>Edge density vs forest amount: ρ = −0.31 (the confound is present).</li>
<li>All-bird richness ~ forest% + edge: edge CI −0.32 to −0.08. <strong>Supported for total richness.</strong></li>
<li>Specialist richness ~ forest% + edge: edge CI includes 0. <strong>Not supported for specialists.</strong></li>
<li>Mean patch size after forest%: CI includes 0.</li>
</ul>
<p>Connectivity as a resistance/circuit model was not fit. Patch counts on a 90 m grid already generalize small gaps.</p>
""",
    "fragmentation.html",
)

page(
    "conservation.html",
    "Conservation — Forest Loss & Bird Resilience",
    "Parts X–XI",
    "Potential conservation priority areas based on this analysis",
    """
<p class="lede">This map is a transparent project score. It is not MassWildlife BioMap, not Partners in Flight, and not a government priority list.</p>
<figure class="plot"><img src="data/15_priority_map.png" alt="Project priority map"><figcaption>Unweighted mean of min–max scores: remaining forest, recent loss, edge density, 2020–2024 population change, and specialist richness where BBS routes exist. Gray: fewer than three components.</figcaption></figure>
<p>High scores cluster where high forest, high mapped loss (often logging), and specialist richness coincide — several Maine and New Hampshire units. That can mean “attention to working forest and birds,” not “stop all harvest” and not “this is official core habitat.”</p>
<p>BioMap polygons were documented as the right official comparison inside Massachusetts and were not downloaded in this run. They are therefore not shown and not used as validation.</p>
""",
    "conservation.html",
)

page(
    "species.html",
    "Species profiles — Forest Loss & Bird Resilience",
    "Case studies",
    "Three forest-associated species and three low-forest associates",
    """
<p class="lede">Traits below are from AVONET unless noted. Nesting microhabitat is not in AVONET and is not invented. Official trends are USGS BBS analysis results 1966–2022 for the Atlantic Northern Forest. Photographs are omitted where a public-domain file was not confirmed.</p>
<div class="species">
  <article class="sp">
    <span class="tag vuln">Higher counts on high-forest routes</span>
    <h3>Winter Wren</h3>
    <p><em>Troglodytes hiemalis</em></p>
    <p>AVONET: Forest, dense, invertivore, insessorial, migratory, mass 8.9 g. This analysis: ρ = 0.63 (CI 0.49–0.73), 98 routes. USGS ANF trend +0.34%/yr (CI −0.72 to 1.12) — interval includes zero. Appears forest-associated in space; official long-term trend is uncertain in this region.</p>
  </article>
  <article class="sp">
    <span class="tag vuln">Higher counts on high-forest routes</span>
    <h3>Hermit Thrush</h3>
    <p><em>Catharus guttatus</em></p>
    <p>AVONET: Forest, dense, invertivore, generalist lifestyle, migratory, mass 30.1 g. ρ = 0.61 (0.48–0.71), 116 routes. USGS ANF +0.15%/yr (CI −0.38 to 0.61). A forest-interior associate in this snapshot, not a demonstrated decline from 2001–2024 loss.</p>
  </article>
  <article class="sp">
    <span class="tag vuln">Higher counts on high-forest routes</span>
    <h3>Black-throated Green Warbler</h3>
    <p><em>Setophaga virens</em></p>
    <p>AVONET: Forest, dense, invertivore, insessorial, migratory, mass 8.7 g. ρ = 0.51 (0.36–0.63), 117 routes. USGS ANF −0.16%/yr (CI −0.59 to 0.27). Forest specialist label and spatial correlation agree; the official regional trend interval includes zero.</p>
  </article>
  <article class="sp">
    <span class="tag res">Higher counts on low-forest routes</span>
    <h3>Northern Cardinal</h3>
    <p><em>Cardinalis cardinalis</em></p>
    <p>AVONET: Shrubland, semi-open, omnivore, insessorial, sedentary, mass 42.6 g. ρ = −0.67 (−0.76 to −0.55), 117 routes. USGS ANF <strong>+6.29%/yr</strong> (5.36–7.29). Common on less-forested, more southern routes and increasing in the official time series. That is range and suburban habitat, not a measured evolutionary response to forest loss.</p>
  </article>
  <article class="sp">
    <span class="tag res">Higher counts on low-forest routes</span>
    <h3>Gray Catbird</h3>
    <p><em>Dumetella carolinensis</em></p>
    <p>AVONET: Shrubland, dense, invertivore, insessorial, migratory, mass 35.3 g. ρ = −0.66 (−0.74 to −0.55), 134 routes. USGS ANF <strong>−0.79%/yr</strong> (−1.12 to −0.47). Spatially associated with lower forest, temporally declining in the official ANF analysis. “Resilient” in space is not “doing well over time.”</p>
  </article>
  <article class="sp">
    <span class="tag res">Higher counts on low-forest routes</span>
    <h3>Mourning Dove</h3>
    <p><em>Zenaida macroura</em></p>
    <p>AVONET: Human modified, open, granivore, terrestrial, sedentary, mass 118.9 g. ρ = −0.56 (−0.66 to −0.43), 132 routes. USGS ANF <strong>+4.40%/yr</strong> (3.85–4.92). A textbook open-habitat associate in these data.</p>
  </article>
</div>
""",
    "species.html",
)

page(
    "methods.html",
    "Methods — Forest Loss & Bird Resilience",
    "Methods · GIS · statistics · AI",
    "How the analysis was done",
    """
<p class="lede">Full write-up: methodology.md in the repository. This page is the short version.</p>
<h2>Datasets</h2>
<ul class="plain">
<li>Hansen GFC v1.12 — tree cover 2000, loss 2001–2024, two 10° tiles covering New England.</li>
<li>USGS BBS 1966–2024 (DOI 10.5066/P14SNUV4) and official trends 1966–2022 (DOI 10.5066/P9IU1UZ6).</li>
<li>AVONET (Tobias et al. 2022).</li>
<li>WRI/DeepMind drivers v1.2 (Zenodo 10.5281/zenodo.15366671).</li>
<li>Census boundaries, PEP population, TIGER primary/secondary roads; NOAA ClimDiv.</li>
</ul>
<p>eBird and PIF ACAD Excel were evaluated. eBird was not used. PIF Excel was not obtained (404 on candidate static URLs).</p>
<h2>GIS</h2>
<p>Tiles mosaicked and aggregated to ~90 m. Forest = canopy ≥30% on land. Route metrics: 20 km buffer on the start point (no current official path shapefile). Fragmentation: 4-connected patches and edge density on remaining forest. Areas use a cosine-latitude pixel-size approximation.</p>
<h2>Statistics</h2>
<p>Spearman; OLS with 95% CI; interaction model for H2; Mann–Whitney for H5. Controls added only when residual degrees of freedom met a 10-observations-per-coefficient rule. Spatial autocorrelation was not given a full GLS treatment; latitude was included as a geographic control in the adjusted H1 model.</p>
<h2>AI disclosure</h2>
<p>AI tools were used for research assistance, coding, data cleaning, exploratory analysis, visualization, and documentation. Original datasets were downloaded from official URLs and logged with SHA-256 hashes. Calculations live in <span class="mono">src/</span>. Sources are listed in references.md. Conclusions were checked against the JSON/CSV outputs: if a hypothesis failed its pre-specified rule, the website says so.</p>
""",
    "methods.html",
)

page(
    "limitations.html",
    "Limitations — Forest Loss & Bird Resilience",
    "Uncertainty",
    "What this project cannot claim",
    """
<p class="lede">The longer list is limitations.md. These are the points that change how a figure should be read.</p>
<ul class="plain">
<li>BBS is roadside, one dawn visit, incomplete detection. Richness is observed, not occupancy-corrected.</li>
<li>2020 does not exist in BBS. It was not interpolated.</li>
<li>Forest is measured around a start point, not along the 39 km route.</li>
<li>Hansen loss includes harvest. “10% loss” is not “10% of New England was permanently cleared.”</li>
<li>Remaining forest is not a 2024 canopy map.</li>
<li>Latitude, climate, and housing co-vary with forest. Correlation is not causation.</li>
<li>AVONET habitat is global, not a New England field key. PIF scores were not in hand.</li>
<li>Official trends and spatial forest ρ are essentially uncorrelated.</li>
<li>No result here demonstrates evolutionary adaptation.</li>
</ul>
""",
    "limitations.html",
)

page(
    "data.html",
    "Data and code — Forest Loss & Bird Resilience",
    "Reproducibility",
    "Source data, code, and project layout",
    """
<pre class="note" style="overflow:auto">forest-bird-research/
  research_plan.md
  data_sources.md
  methodology.md
  limitations.md
  references.md
  src/           download, clean, join, analyze, plot
  data/raw/      official downloads (large rasters gitignored)
  data/processed/
  data/metadata/ download_log.csv, data_dictionary.md
  results/       JSON, CSV, report, executive summary
  figures/  maps/  website/</pre>
<p>Reproduce:</p>
<pre class="note">python src/download_data.py
python src/run_all.py</pre>
<p>Every download row has URL, bytes, HTTP status, and SHA-256. If a source failed (PIF Excel), the failure is in the log and the analysis uses the documented fallback.</p>
<p>Application-length summaries: <span class="mono">results/application_texts.md</span>.</p>
""",
    "data.html",
)

page(
    "about.html",
    "About — Forest Loss & Bird Resilience",
    "About",
    "Who this is for, and who I am",
    """
<p>I am Kurstin Burnham. I am transitioning into environmental science after five years working as a teacher and teaching assistant. My earlier training is in education and information systems. I do not have a professional ecology job history, and this site does not pretend otherwise.</p>
<p>I built this project to show that I can ask a bounded question, use official public data, write a reproducible pipeline, and accept a null result. The specialist-versus-all-bird contrast is the finding I would talk about first. The unsupported loss-versus-change test is the finding I would talk about second.</p>
<p>Contact via the GitHub repository for this site.</p>
""",
    "about.html",
)
