# AI disclosure

AI tools were used in this project for:

- organizing the research plan and data-source notes
- writing Python for download, cleaning, joins, models, and figures
- drafting website HTML/CSS and documentation
- exploratory checks of file formats

They were not used as a source of bird counts, forest statistics, species traits, or citations.

What was verified independently of the model’s memory:

- Dataset landing pages and ScienceBase/Figshare/Zenodo file lists (16 August 2026)
- SHA-256 hashes in `data/metadata/download_log.csv`
- Numerical results in `results/*.json` and `results/*.csv`
- Hypothesis calls against the pre-specified rules in `research_plan.md`

If a claim on the website cannot be traced to those files or to a cited official source, it should be treated as an error and removed.
