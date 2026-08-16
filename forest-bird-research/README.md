# Forest Loss & Bird Resilience

Independent environmental-science research project on how forest loss and fragmentation relate to breeding-bird communities in New England (2000–2024).

This is a **real-data** project. Raw files are downloaded from official public archives. No statistics, species traits, or citations are invented. Correlation is not treated as causation. “Resilience” here is ecological, not evolutionary.

## Study design

Read these first:

- [research_plan.md](research_plan.md) — questions, hypotheses, methods, support criteria
- [data_sources.md](data_sources.md) — verified sources, licenses, limitations
- [methodology.md](methodology.md) — what the code actually did
- [limitations.md](limitations.md) — scientific limits

**Region:** Connecticut, Maine, Massachusetts, New Hampshire, Rhode Island, Vermont.  
Massachusetts alone does not have enough BBS routes or counties for the planned models; New England is the inferential extent. Massachusetts is highlighted and compared to MassWildlife BioMap.

**Primary bird data:** USGS Breeding Bird Survey 1966–2024 (2025 release), DOI [10.5066/P14SNUV4](https://doi.org/10.5066/P14SNUV4).  
**Primary forest data:** Hansen Global Forest Change v1.12 (2000 canopy; annual loss 2001–2024).  
**Traits:** AVONET (Tobias et al. 2022).

eBird is documented as a candidate and **not** used as the primary dataset (access request + sampling bias).

## Reproduce

```bash
python3 -m pip install -r requirements.txt
# system packages needed for rasters/vectors:
#   sudo apt-get install -y gdal-bin libgdal-dev libspatialindex-dev

python3 src/download_data.py
python3 src/run_all.py
```

`src/download_data.py` writes `data/metadata/download_log.csv` (URL, bytes, SHA-256, status).  
Large GeoTIFFs are gitignored; they are retrieved by the download script.

## Project layout

```
forest-bird-research/
├── research_plan.md
├── data_sources.md
├── methodology.md
├── limitations.md
├── data/raw/          # official downloads
├── data/processed/    # derived tables
├── data/metadata/     # download log, data dictionary
├── analysis/notebooks/  # walk-through of saved result tables
├── src/               # reproducible pipeline
├── figures/           # publication-style charts
├── maps/              # cartographic outputs
├── results/           # statistical tables
└── website/           # static portfolio site
```

## Website

The public portfolio is generated into `website/` and copied to the repository `docs/` folder for GitHub Pages.

Open locally:

```bash
python3 -m http.server --directory website 8000
```

Or open `../docs/index.html` from the repo root.

## Author

Kurstin Burnham. Transitioning into environmental science after five years as a teacher / teaching assistant, with a background in education and information systems. This project is intended for a transfer application to an Environmental Science bachelor’s program.

## AI use

AI tools assisted with research organization, coding, and writing. Original datasets were downloaded from official sources, calculations are in this repository, and conclusions were checked against the data. See the website Methods / AI disclosure page.
