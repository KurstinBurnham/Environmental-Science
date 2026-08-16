# Short texts for applications

## University application (≈120 words)

Forest Loss & Bird Resilience is an independent study I designed to practice environmental research with public data. I asked how forest amount, loss, and fragmentation relate to breeding birds in New England. I downloaded Hansen satellite tree-cover data (2000–2024) and USGS Breeding Bird Survey counts, joined them to route start locations, and tested pre-specified hypotheses. Total bird richness was only weakly related to forest cover. Forest-specialist richness was strongly related; non-forest species were not. Routes with more recent tree-cover loss did not show larger community declines in this period—much of the mapped loss is logging, not permanent conversion. I treated counts as an index, not abundance, and I did not claim that species have evolved in response to forest loss. The project is fully documented and reproducible.

## Résumé (≈40 words)

Independent geospatial analysis of New England forest change (Hansen GFC 2000–2024) and USGS Breeding Bird Survey data: zonal statistics, fragmentation metrics, regression, and species–habitat associations. Documented methods, limitations, and reproducible Python pipeline.

## If an admissions officer asks

1. **Why New England, not just Massachusetts?** Massachusetts has too few BBS routes for the models I wanted. New England shares a forest history and gave me 137 routes with late-period data.
2. **What is your strongest result?** Forest-specialist richness tracks forest amount (ρ ≈ 0.69). All-bird richness does not (ρ ≈ 0.09). Splitting the community matters.
3. **What did not work?** I could not show that routes with more 2001–2024 tree-cover loss had larger bird declines. I reported that null instead of hunting for a significant subset.
4. **Did birds adapt?** No. I have spatial associations and official survey trends. Adaptation would need heritable change and selection. I wrote a short section so I would not over-claim.
5. **Why not eBird?** It is a real dataset, but the raw file needs a request and is biased by where people bird. BBS is standardized and fully public.
6. **What would you do next?** Occupancy models, actual route paths if USGS releases them, a PIF habitat table, and a Massachusetts-only comparison to BioMap—without calling my score an official priority.
7. **What did you do yourself?** I specified the questions and support rules before seeing results, used official downloads, and rejected a composite “resilience index” when it would have mixed the outcome with the explanation.
