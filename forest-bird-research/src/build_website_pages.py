#!/usr/bin/env python3
"""Write remaining static HTML pages with a shared chrome."""

from __future__ import annotations

import csv
import html as htmlmod
import json
import shutil
from pathlib import Path

WEB = Path(__file__).resolve().parents[1] / "website"
DOCS = Path(__file__).resolve().parents[2] / "docs"
PHOTO_LOG = Path(__file__).resolve().parents[1] / "data" / "metadata" / "photo_licenses.csv"
PHOTO_DIR = WEB / "data" / "species_photos"
GITHUB = "https://github.com/KurstinBurnham/Environmental-Science"

NAV_ITEMS = [
    ("index.html", "Overview"),
    ("question.html", "Question"),
    ("forest.html", "Forest"),
    ("birds.html", "Birds"),
    ("species.html", "Species"),
    ("conservation.html", "Conservation"),
    ("methods.html", "Methods"),
    ("about.html", "About"),
]

STORY = [
    ("index.html", "Overview"),
    ("question.html", "The question"),
    ("forest.html", "Forest change"),
    ("birds.html", "Bird response"),
    ("winners.html", "Species ranks"),
    ("species.html", "Profiles"),
    ("traits.html", "Traits"),
    ("evolution.html", "Evolution"),
    ("fragmentation.html", "Fragmentation"),
    ("conservation.html", "Conservation"),
    ("methods.html", "Methods"),
    ("limitations.html", "Limitations"),
    ("data.html", "Data"),
    ("figures.html", "Figures"),
    ("about.html", "About"),
]

HEAD = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="Independent New England analysis of forest change and breeding birds. Public data only. Associations reported; causation and evolutionary adaptation are not claimed.">
  <link rel="icon" href="favicon.svg" type="image/svg+xml">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link href="https://fonts.googleapis.com/css2?family=Source+Sans+3:wght@400;600;700&family=Source+Serif+4:wght@500;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="styles.css">
</head>
<body>
<a class="skip" href="#content">Skip to content</a>
<header>
  <div class="bar">
    <a class="brand" href="index.html">Forest Loss <span>&amp; Bird Resilience</span></a>
    <input type="checkbox" id="nav-toggle">
    <label class="nav-btn" for="nav-toggle">Menu</label>
    <nav>{nav}</nav>
  </div>
</header>
<main id="content">
"""

HEAD_TITLE = """<p class="kicker">{kicker}</p>
<h1>{h1}</h1>
"""

FOOT = """
{pager}
</main>
<footer>
  <div class="wrap">
    <strong>Kurstin Burnham</strong> · Independent environmental-science portfolio · Public data only
    <div class="links">
      <a href="index.html">Overview</a>
      <a href="winners.html">Ranks</a>
      <a href="traits.html">Traits</a>
      <a href="evolution.html">Evolution</a>
      <a href="fragmentation.html">Fragmentation</a>
      <a href="limitations.html">Limitations</a>
      <a href="data.html">Data</a>
      <a href="figures.html">All figures</a>
      <a href="{github}">GitHub</a>
    </div>
    <p>BBS counts are a roadside index, not abundance. Hansen loss includes harvest. Remaining forest is year-2000 forest minus later loss — not a 2024 canopy map.</p>
  </div>
</footer>
</body>
</html>
"""


def nav_html(current: str | None) -> str:
    bits = []
    for href, label in NAV_ITEMS:
        cur = ' aria-current="page"' if href == current else ""
        bits.append(f'<a href="{href}"{cur}>{label}</a>')
    return "\n      ".join(bits)


def pager_html(current: str | None) -> str:
    names = [p[0] for p in STORY]
    if current not in names:
        return ""
    i = names.index(current)
    prev_link = next_link = ""
    if i > 0:
        href, label = STORY[i - 1]
        prev_link = f'<a href="{href}"><span class="dir">Previous</span>{label}</a>'
    if i < len(names) - 1:
        href, label = STORY[i + 1]
        next_link = f'<a href="{href}" style="margin-left:auto;text-align:right"><span class="dir">Next</span>{label}</a>'
    return f'<div class="pager">{prev_link}{next_link}</div>'


def page(name, title, kicker, h1, body, current=None, include_title=True):
    current = current or name
    html = HEAD.format(title=title, nav=nav_html(current))
    if include_title:
        html += HEAD_TITLE.format(kicker=kicker, h1=h1)
    html += body + FOOT.format(pager=pager_html(current), github=GITHUB)
    (WEB / name).write_text(html, encoding="utf-8")
    print("wrote", name)


def photo_html(key: str, alt: str) -> str:
    img = PHOTO_DIR / f"{key}.jpg"
    if not img.exists():
        return ""
    credit = ""
    if PHOTO_LOG.exists():
        with PHOTO_LOG.open(encoding="utf-8") as f:
            for row in csv.DictReader(f):
                if row.get("species_key") == key and row.get("used") == "yes":
                    artist = row.get("artist") or ""
                    lic = row.get("license") or ""
                    url = row.get("page_url") or ""
                    credit = (
                        f'<p class="photo-credit">Photograph: {htmlmod.escape(artist)}. '
                        f"{htmlmod.escape(lic)}. "
                        f'<a href="{htmlmod.escape(url)}">Wikimedia Commons</a>.</p>'
                    )
                    break
    return f'<img src="data/species_photos/{key}.jpg" alt="{htmlmod.escape(alt)}">{credit}'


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
<figure class="plot"><img src="data/21_annual_loss_by_state.png" alt="Annual loss by state"><figcaption>Same annual series split by state. Y-axis scales differ: Maine’s mapped loss is much larger than southern New England.</figcaption></figure>
<figure class="plot"><img src="data/02_inferred_remaining_forest.png" alt="Line chart of remaining forest proxy"><figcaption>Proxy remaining 2000-forest after cumulative loss. This is not observed canopy in each year; gain after 2012 is missing.</figcaption></figure>
<figure class="plot"><img src="data/22_loss_hotspot_quintile_map.png" alt="Upper quintile of loss"><figcaption>County-equivalents in the upper quintile of loss as a percent of year-2000 forest. These units are mostly northern industrial forest.</figcaption></figure>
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
<figure class="plot"><img src="data/19_dominant_driver_map.png" alt="Dominant loss-driver map"><figcaption>Zonal mode of the 1 km driver raster. Logging dominates northern industrial forest; settlements dominate many southern units.</figcaption></figure>
<figure class="plot"><img src="data/20_loss_vs_population_change.png" alt="Loss versus population change"><figcaption>Exploratory: 2020–2024 population change vs 2001–2024 tree-cover loss (ρ = 0.30, n = 68). This is a confounder plot, not a causal model of why trees were cut.</figcaption></figure>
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
<figure class="plot"><img src="data/16_specialist_richness_map.png" alt="Map of forest-specialist richness"><figcaption>Forest-specialist richness (AVONET Forest + dense) at the same start points. The north–south gradient is stronger than for all-bird richness.</figcaption></figure>
<figure class="plot"><img src="data/17_richness_by_forest_quartile.png" alt="Richness by forest quartile"><figcaption>Descriptive boxplots. Specialist richness rises across forest quartiles; total richness does not show a comparable step.</figcaption></figure>
<h2>H1. All birds vs forest cover — not supported</h2>
<figure class="plot"><img src="data/07_forest_vs_richness.png" alt="Scatter of forest vs all-bird richness"><figcaption>Spearman ρ = 0.09, p = 0.29. OLS slope is slightly positive (CI 0.03–0.32) but the pre-specified rule required both tests. H1 fails that rule.</figcaption></figure>
<figure class="plot"><img src="data/18_shannon_vs_forest.png" alt="Shannon diversity versus forest"><figcaption>Exploratory Shannon H′ vs forest (ρ = 0.17, p = 0.043, n = 137). This was not part of the H1 support rule. Simpson diversity was not associated with forest (ρ = 0.09, p = 0.31).</figcaption></figure>
<h2>H2. Specialists vs non-forest species — supported</h2>
<div class="split">
<figure class="plot"><img src="data/08_forest_vs_specialists.png" alt="Specialist scatter"><figcaption>Forest specialists (AVONET Forest + dense): ρ = 0.69, R² = 0.52.</figcaption></figure>
<figure class="plot"><img src="data/09_forest_vs_generalists.png" alt="Non-forest scatter"><figcaption>Non-forest species: ρ = −0.20. Interaction CI 0.52–0.84.</figcaption></figure>
</div>
<h2>H3. Loss vs change over time — not supported</h2>
<figure class="plot"><img src="data/10_loss_vs_specialist_change.png" alt="Loss versus specialist change"><figcaption>Specialist count-index change vs 2001–2024 loss: ρ = 0.03, p = 0.74. All-bird richness change is also null. A spatial habitat pattern is not a detected 24-year loss response.</figcaption></figure>
<div class="callout">BBS numbers on this page are observed counts. They are not populations, densities, or occupancy probabilities.</div>
<p>Species ranks and case studies continue on <a href="winners.html">winners and losers</a> and <a href="species.html">species profiles</a>.</p>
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
<p>A longer explanation of why these patterns are not evolutionary adaptation is on the <a href="evolution.html">evolution page</a>.</p>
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
<p>BioMap polygons were documented as the right official comparison inside Massachusetts and were not downloaded in this run. They are therefore not shown and not used as validation. The planned Massachusetts inset comparing this score to BioMap Forest Core is omitted for that reason — not because the two products agreed or disagreed.</p>
<figure class="plot"><img src="data/19_dominant_driver_map.png" alt="Driver map repeated for conservation context"><figcaption>The same driver map as on the forest page. Priority scores that load on “recent loss” will light up logging landscapes. That is a feature of the score, not independent proof of threat from development.</figcaption></figure>
""",
    "conservation.html",
)

page(
    "species.html",
    "Species profiles — Forest Loss & Bird Resilience",
    "Case studies",
    "Three forest-associated species and three low-forest associates",
    f"""
<p class="lede">Traits below are from AVONET unless noted. Nesting microhabitat is not in AVONET and is not invented. Official trends are USGS BBS analysis results 1966–2022 for the Atlantic Northern Forest. Photographs are Wikimedia Commons files with a logged public-domain or CC BY-SA license.</p>
<div class="species">
  <article class="sp">
    <span class="tag vuln">Higher counts on high-forest routes</span>
    <h3>Winter Wren</h3>
    <p><em>Troglodytes hiemalis</em></p>
    {photo_html("winter_wren", "Winter Wren")}
    <p>AVONET: Forest, dense, invertivore, insessorial, migratory, mass 8.9 g. This analysis: ρ = 0.63 (CI 0.49–0.73), 98 routes. USGS ANF trend +0.34%/yr (CI −0.72 to 1.12) — interval includes zero. Appears forest-associated in space; official long-term trend is uncertain in this region.</p>
  </article>
  <article class="sp">
    <span class="tag vuln">Higher counts on high-forest routes</span>
    <h3>Hermit Thrush</h3>
    <p><em>Catharus guttatus</em></p>
    {photo_html("hermit_thrush", "Hermit Thrush")}
    <p>AVONET: Forest, dense, invertivore, generalist lifestyle, migratory, mass 30.1 g. ρ = 0.61 (0.48–0.71), 116 routes. USGS ANF +0.15%/yr (CI −0.38 to 0.61). A forest-interior associate in this snapshot, not a demonstrated decline from 2001–2024 loss.</p>
  </article>
  <article class="sp">
    <span class="tag vuln">Higher counts on high-forest routes</span>
    <h3>Black-throated Green Warbler</h3>
    <p><em>Setophaga virens</em></p>
    {photo_html("black_throated_green_warbler", "Black-throated Green Warbler")}
    <p>AVONET: Forest, dense, invertivore, insessorial, migratory, mass 8.7 g. ρ = 0.51 (0.36–0.63), 117 routes. USGS ANF −0.16%/yr (CI −0.59 to 0.27). Forest specialist label and spatial correlation agree; the official regional trend interval includes zero.</p>
  </article>
  <article class="sp">
    <span class="tag res">Higher counts on low-forest routes</span>
    <h3>Northern Cardinal</h3>
    <p><em>Cardinalis cardinalis</em></p>
    {photo_html("northern_cardinal", "Northern Cardinal")}
    <p>AVONET: Shrubland, semi-open, omnivore, insessorial, sedentary, mass 42.6 g. ρ = −0.67 (−0.76 to −0.55), 117 routes. USGS ANF <strong>+6.29%/yr</strong> (5.36–7.29). Common on less-forested, more southern routes and increasing in the official time series. That is range and suburban habitat, not a measured evolutionary response to forest loss.</p>
  </article>
  <article class="sp">
    <span class="tag res">Higher counts on low-forest routes</span>
    <h3>Gray Catbird</h3>
    <p><em>Dumetella carolinensis</em></p>
    {photo_html("gray_catbird", "Gray Catbird")}
    <p>AVONET: Shrubland, dense, invertivore, insessorial, migratory, mass 35.3 g. ρ = −0.66 (−0.74 to −0.55), 134 routes. USGS ANF <strong>−0.79%/yr</strong> (−1.12 to −0.47). Spatially associated with lower forest, temporally declining in the official ANF analysis. “Resilient” in space is not “doing well over time.”</p>
  </article>
  <article class="sp">
    <span class="tag res">Higher counts on low-forest routes</span>
    <h3>Mourning Dove</h3>
    <p><em>Zenaida macroura</em></p>
    {photo_html("mourning_dove", "Mourning Dove")}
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
<h2>Figures</h2>
<p>Figures 01–15 are the core set. Figures 16–22 are supplements: specialist richness map, forest-quartile boxes, Shannon scatter, driver map, population-change scatter, annual loss by state, and the upper-quintile loss map. Shannon was not part of the H1 support rule.</p>
<p>Case-study photographs are Wikimedia Commons files with licenses logged in <span class="mono">data/metadata/photo_licenses.csv</span>. They are illustrations, not data.</p>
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
  analysis/notebooks/
  data/raw/      official downloads (large rasters gitignored)
  data/processed/
  data/metadata/ download_log.csv, data_dictionary.md
  results/       JSON, CSV, report, executive summary
  figures/  maps/  website/</pre>
<p>Reproduce:</p>
<pre class="note">python src/download_data.py
python src/run_all.py</pre>
<p>Every download row has URL, bytes, HTTP status, and SHA-256. If a source failed (PIF Excel), the failure is in the log and the analysis uses the documented fallback.</p>
<p>A walk-through of the saved result tables is in <span class="mono">analysis/notebooks/01_key_results.ipynb</span>.</p>
<p>Application-length summaries: <span class="mono">results/application_texts.md</span>.</p>
""",
    "data.html",
)

page(
    "about.html",
    "About — Forest Loss & Bird Resilience",
    "About",
    "Who this is for, and who I am",
    f"""
<p class="lede">This site is a transfer-application research portfolio. It is meant to be read, not to impersonate a lab or a government product.</p>
<p>I am Kurstin Burnham. I am transitioning into environmental science after five years working as a teacher and teaching assistant. My earlier training is in education and information systems. I do not have a professional ecology job history, and this site does not pretend otherwise.</p>
<p>I built this project to show that I can ask a bounded question, use official public data, write a reproducible pipeline, and accept a null result. The specialist-versus-all-bird contrast is the finding I would talk about first. The unsupported loss-versus-change test is the finding I would talk about second.</p>
<p>Short texts for applications are in the repository: <span class="mono">results/application_texts.md</span>.</p>
<p><a href="{GITHUB}">GitHub repository</a> · <a href="data.html">How to reproduce</a> · <a href="methods.html">AI disclosure</a></p>
""",
    "about.html",
)

page(
    "evolution.html",
    "Resilience is not evolution — Forest Loss & Bird Resilience",
    "Interpretation",
    "Resilience here is ecological, not evolutionary",
    """
<p class="lede">This page exists so a spatial correlation is not read as a story about birds evolving to survive deforestation. The data in this project cannot support that story.</p>
<h2>What “resilient” means in this analysis</h2>
<p>A species is described as associated with low-forest routes when its late-period mean BBS count has a negative Spearman correlation with year-2000 forest cover in a 20 km start-point buffer. That is a spatial pattern. It is not a fitness estimate, not a selection gradient, and not a claim that the species is doing well over time.</p>
<p>Gray Catbird is the cautionary example: negative forest ρ (−0.66) and an official USGS Atlantic Northern Forest trend of <strong>−0.79%/yr</strong>. Common on less-forested routes is not the same as increasing.</p>
<h2>What evolutionary adaptation would require</h2>
<ul class="plain">
<li>A defined heritable trait (not “being a cardinal”).</li>
<li>A selection differential linked to forest loss or fragmentation, not just to climate, feeders, or range filling.</li>
<li>Enough generations, and a design that can separate plasticity from genetic change (common-garden, pedigree, or genomic evidence).</li>
</ul>
<p>Breeding Bird Survey counts and Hansen pixels do not measure heritability. AVONET habitat labels are global ecological categories, not local-adaptation scores.</p>
<h2>Better explanations for the low-forest associates</h2>
<p>Northern Cardinal (ρ = −0.67; official ANF trend +6.29%/yr) and Mourning Dove (ρ = −0.56; +4.40%/yr) are open- and shrub-associated species whose ranges and suburban habitats overlap southern New England. Those facts explain a negative forest correlation without invoking evolution in response to 2001–2024 tree-cover loss.</p>
<p>Across 116 species with both a spatial forest ρ and an official ANF trend, the two quantities are essentially uncorrelated (ρ ≈ 0.02). A composite “Forest Resilience Index” was not built for that reason.</p>
<h2>What this project did claim</h2>
<p>Forest-specialist richness tracks forest amount (H2). All-bird richness does not, under the pre-specified dual test (H1). Species classified independently as forest specialists have higher forest ρ than non-forest species (H5). Those are community and correlation results. They stop there.</p>
""",
    "evolution.html",
)

page(
    "index.html",
    "Forest Loss & Bird Resilience — Kurstin Burnham",
    "",
    "",
    f"""
<div class="hero">
  <div>
    <p class="kicker">Independent environmental-science portfolio · New England · 2000–2024</p>
    <h1>How does forest loss relate to breeding-bird communities?</h1>
    <p class="who">Kurstin Burnham · transfer applicant · five years as a teacher / TA · education and information systems background, not a professional ecology job history.</p>
    <p class="lede">A real-data study of Hansen satellite tree cover and the USGS Breeding Bird Survey. Associations are reported. Causation and evolutionary adaptation are not claimed.</p>
    <div class="actions">
      <a class="btn primary" href="question.html">Start the story</a>
      <a class="btn ghost" href="figures.html">All figures</a>
      <a class="btn ghost" href="{GITHUB}">Code on GitHub</a>
    </div>
  </div>
  <figure class="plot" style="margin:0">
    <img src="data/08_forest_vs_specialists.png" alt="Forest cover versus forest-specialist bird richness">
    <figcaption>The result I would talk about first: forest-specialist richness tracks forest amount. All-bird richness does not.</figcaption>
  </figure>
</div>

<div class="cards">
  <div class="card"><span class="status no">H1 not supported</span><strong>0.09</strong><span>All-bird richness vs forest cover (Spearman ρ)</span></div>
  <div class="card"><span class="status yes">H2 supported</span><strong>0.69</strong><span>Forest-specialist richness vs forest cover</span></div>
  <div class="card"><span class="status no">H3 not supported</span><strong>n.s.</strong><span>Local 2001–2024 loss vs community change</span></div>
  <div class="card"><span class="status mix">Mapped loss</span><strong>10.3%</strong><span>of year-2000 forest; includes harvest</span></div>
</div>

<h2>Walk through the project</h2>
<p class="lede">Seven short chapters. Read them in order, or jump to the maps.</p>
<div class="chapters">
  <a class="chapter" href="question.html">
    <div class="pad"><div class="n">01</div><h3>The question</h3><p>Why New England, why BBS, and the hypotheses written before results.</p></div>
  </a>
  <a class="chapter" href="forest.html">
    <img src="data/04_forest_loss_map.png" alt="">
    <div class="pad"><div class="n">02</div><h3>Forest change</h3><p>Where tree cover was lost, and that logging—not wildfire—is the mapped driver.</p></div>
  </a>
  <a class="chapter" href="birds.html">
    <img src="data/08_forest_vs_specialists.png" alt="">
    <div class="pad"><div class="n">03</div><h3>Bird response</h3><p>Specialists track forest. Total richness does not. Loss vs change is null.</p></div>
  </a>
  <a class="chapter" href="species.html">
    <img src="data/species_photos/winter_wren.jpg" alt="">
    <div class="pad"><div class="n">04</div><h3>Species</h3><p>Winter Wren and Hermit Thrush vs Cardinal, Catbird, and Mourning Dove.</p></div>
  </a>
  <a class="chapter" href="fragmentation.html">
    <img src="data/05_fragmentation_edge_map.png" alt="">
    <div class="pad"><div class="n">05</div><h3>Fragmentation</h3><p>Edge density after forest amount: mixed, and the area confound is real.</p></div>
  </a>
  <a class="chapter" href="conservation.html">
    <img src="data/15_priority_map.png" alt="">
    <div class="pad"><div class="n">06</div><h3>Conservation</h3><p>A project score only. Not BioMap, not PIF, not a government list.</p></div>
  </a>
</div>

<h2>Hypothesis scorecard</h2>
<table class="hyp-table">
<tr><th>Test</th><th>Prediction</th><th>Result</th></tr>
<tr><td>H1</td><td>More forest, higher all-bird richness</td><td>Not supported (ρ = 0.09, p = 0.29)</td></tr>
<tr><td>H2</td><td>Steeper slope for forest specialists</td><td>Supported (ρ = 0.69 vs −0.20)</td></tr>
<tr><td>H3</td><td>More loss, more negative specialist change</td><td>Not supported (ρ ≈ 0)</td></tr>
<tr><td>H4</td><td>Edge or small patches after forest amount</td><td>Mixed: edge for all birds; not for specialists</td></tr>
<tr><td>H5</td><td>Specialist species have higher forest ρ</td><td>Supported (Mann–Whitney p = 1.5×10⁻⁵)</td></tr>
<tr><td>H6</td><td>Traits relate to forest ρ</td><td>Exploratory only (R² = 0.18, no phylogeny)</td></tr>
</table>

<div class="callout">
  <strong>How to read this site.</strong> BBS values are a roadside count index, not abundance. Hansen “loss” is stand-replacement tree-cover loss, including timber harvest. Remaining forest is year-2000 forest minus later loss — not a 2024 canopy map. A composite Forest Resilience Index was considered and not used.
</div>
<p><a href="about.html">About the author</a> · <a href="methods.html">Methods and AI disclosure</a> · <a href="limitations.html">Limitations</a></p>
""",
    "index.html",
    include_title=False,
)


def figures_page() -> None:
    captions = {}
    cap_path = WEB / "data" / "captions.json"
    if cap_path.exists():
        captions = json.loads(cap_path.read_text(encoding="utf-8"))
    cards = []
    for name, caption in captions.items():
        img = WEB / "data" / f"{name}.png"
        if not img.exists():
            continue
        cards.append(
            f'<a class="chapter" href="data/{name}.png">'
            f'<img src="data/{name}.png" alt="">'
            f'<div class="pad"><div class="n">{name.split("_")[0]}</div>'
            f"<h3>{name.replace('_', ' ')}</h3>"
            f"<p>{htmlmod.escape(caption)}</p></div></a>"
        )
    page(
        "figures.html",
        "Figures — Forest Loss & Bird Resilience",
        "Gallery",
        "All maps and charts from this analysis",
        "<p class='lede'>Core figures 01–15 plus supplements 16–22. Click a thumbnail for the full PNG. Captions are also in <span class='mono'>figures/captions.json</span>.</p>"
        f"<div class='gallery'>{''.join(cards)}</div>",
        "figures.html",
    )


def publish_docs() -> None:
    """Copy the static site to /docs for GitHub Pages."""
    if DOCS.exists():
        shutil.rmtree(DOCS)
    shutil.copytree(WEB, DOCS, ignore=shutil.ignore_patterns(".DS_Store"))
    (DOCS / ".nojekyll").write_text("", encoding="utf-8")
    print("published", DOCS)


figures_page()
publish_docs()
