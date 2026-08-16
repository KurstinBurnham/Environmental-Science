# Scientific audit (16 August 2026)

| Claim | Traceable to | Verdict |
|---|---|---|
| ~10.3% of year-2000 forest lost (gross) | `results/forest_regional_summary.json` from Hansen mosaic | Keep; approximate km² |
| Dominant driver logging | WRI v1.2 zonal mode, 45/68 units | Keep as mapped class |
| H1 not supported | Spearman ρ=0.09 p=0.29 vs pre-specified dual rule | Keep |
| H2 supported | ρ 0.69 vs −0.20; interaction CI excludes 0 | Keep |
| H3 not supported | n=95, ρ≈0 | Keep |
| H4 mixed | all-bird edge CI excludes 0; specialist edge includes 0 | Keep both |
| H5 supported | Mann–Whitney p=1.5e-5 | Keep |
| No resilience index | `resilience_index_decision.json` | Keep |
| No evolutionary adaptation | limitations + species pages | Keep |
| No fabricated counts/traits | BBS + AVONET downloads | Keep |
| PIF not used | 404 in download log | Keep |
| eBird not used | documented | Keep |
| BioMap not shown | not downloaded | Keep; do not imply comparison |
| Photos | Wikimedia Commons PD files plus one CC BY-SA warbler; `data/metadata/photo_licenses.csv` | Keep; do not use unlicensed images |
| Shannon/Simpson vs forest | `h1_forest_vs_richness.json` diversity fields | Descriptive only; not an H1 claim |

Website numbers were copied from these JSON/CSV files after the pipeline ran.
