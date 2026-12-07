# Paper 2 — niche retention in historically translocated crayfish

Code and processed outputs for:

> Pârvulescu L., Petko O. N., Miok K. *Environmental niche and spatial behaviour of
> historically translocated crayfish populations: implications for conservation
> assessment.* Biodiversity and Conservation (in revision; submission ID
> 9468c89f-7df4-4107-a27e-78698586f69c). Earlier title: *Historically translocated crayfish
> populations retain most of their native environmental niche: implications for
> conservation assessment.*

**Release bc-r2 (December 2026)** reruns every table-dependent analysis on the corrected
master table (repair v1); see "Revision R2" below. The outputs in `results/` are those of
that run. Release v1.1 holds the outputs of the first revision, computed on the stored
table before the correction.

Native vs non-native ("Introduced" in the GeoTraits `Status` column) occurrences of
*Pontastacus leptodactylus*, *Austropotamobius fulcisianus* and *A. pallipes*.

This repository is the published copy of the folder `conservation/` of
[github.com/KristianMiok/niche-shift](https://github.com/KristianMiok/niche-shift), which
also holds Paper 1 (Miok et al. 2026, *Journal of Biogeography*, doi:10.1111/jbi.70332).
It carries its own copy of the pipeline, because Paper 2 changes the species list and
status labels in `src/species_selector.py`.

## Running

All paths in the scripts are relative to the repository root, and the input files go
to `data/raw/` (not tracked). From R2 on, the input is the repaired master table v1, made
from the stored table with `src/r2_repair_master.py`:

```bash
python src/r2_repair_master.py data/raw/combined_data_true_master.csv \
    data/raw/combined_data_true_master_repaired_v1.csv
python src/random_forest_shap.py --input data/raw/combined_data_true_master_repaired_v1.csv
```

The `r1_` scripts read `data/raw/combined_data_true_master_repaired_v1.csv`
(`INPUT` in `src/r1_common.py`; override with the environment variable
`GEOTRAITS_MASTER`).

Python 3.12 with the versions pinned in `requirements.txt`; the ecospat step needs R 4.3.3
with ecospat 4.1.4 and ade4 1.7-24.

Input: `data/raw/combined_data_true_master.csv`, the GeoTraits master table as stored (file
of 18 February 2026; 115,191 records, 419 columns, 264,508,600 bytes, MD5
0670eba9ae3098cb6c816493d8b13f79), its repair v1 (same size, MD5
63999a8fd8cbfb5b70db94e29cf8997d), and `data/raw/S2.xlsx` (variable glossary, MD5
bda6e042b7ac1e20a0d4c3ab2701cd6c). None is tracked.

## Scripts and outputs (submitted version)

| Script | Outputs in `results/` | Manuscript |
|---|---|---|
| `decision_tree.py` | `tables/*_decision_rules.*`, `*_feature_importances.csv`, `dt_summary.json`; `figures/*_decision_tree.png`, `*_feature_importance.png` | Table 2 (DT), Table 3 (DT), Fig. S1, Fig. S2, Table S1 |
| `random_forest_shap.py` | `tables/*_rf_gini_importances.csv`, `*_rf_shap_importances.csv`, `rf_shap_summary.json`; `figures/*_shap_summary.png` | Table 2 (RF), Table 3 (RF), Fig. S3 |
| `cross_species_comparison.py` | `figures/cross_species_*.png`, `rf_importance_by_type_stacked.png` | Fig. 2, Fig. S4 |
| `niche_overlap_metrics.py`, `niche_overlap_conservation_figure.py` | `tables/niche_overlap_summary.*`; `figures/niche_overlap/*` | Section 3.3, Fig. 3, Fig. S7 |
| `separate_niche_models.py`, `separate_niche_table_s4.py` | `tables/*_threshold_comparison.csv`, `separate_niche_summary.json`, `table_s4_expanded*` | Section 3.4, Table S4 |
| `cv_importance_stability.py` | `tables/cv_stability/*`; `figures/cv_stability/*` | Table S2, Fig. S5 |
| `pseudoabsence_sensitivity.py` | `pseudoabsence_sensitivity/*`; `figures/pseudoabsence_sensitivity/*` | Table S3, Fig. S6 |
| `spatial_cv_rf.py` | `tables/spatial_cv_rf_*` | Table S5 |
| `cross_paper_comparison.py` | `figures/cross_paper_*.png` (uses `results/paper1_reference_*.json`) | not in manuscript |

`null_model_dichotomy.py`, `sample_size_sensitivity.py` and `eda.py` are part of the
inherited pipeline; their outputs were not regenerated for this paper.

The outputs above were regenerated in the pinned environment for the revision. Record
counts, decision trees and D/I reproduce the first submission exactly. Random-forest
values in Tables 2 and 3 move by up to about 2 percentage points, and the basin-grouped
spatial accuracies of Table S5 by up to 3.4 (earlier scikit-learn version). The separate
niche models reproduce Table S4, but four lower splits of the native *A. pallipes*
presence-background tree differ. Figures are saved at 300 dpi.

## Revision R1 (October 2026)

New scripts, all prefixed `r1_` and sharing `src/r1_common.py` (settings identical to
the submitted pipeline). Outputs go to `results/revision/tables/` and
`results/revision/figures/`.

| Script | Outputs | Revision item |
|---|---|---|
| `r1_classification.py` | `r1_classification_{metrics,summary,per_fold}.csv`, `r1_noclimate_top_variables.csv` | KM-2 (balanced accuracy, MCC, class metrics), KM-4 (models without climate, and without climate and the cell-step variables), KM-7 (grid-block spatial CV) |
| `r1_downsampling.py` | `r1_downsampling_{replicates,summary}.csv` | KM-2 (100 balanced subsamples) |
| `r1_permutation_importance.py` | `r1_permutation_{grouped,variable}.csv`, `r1_importance_domain_comparison.csv` | KM-3 |
| `r1_ecospat_prepare.py`, `r1_ecospat.R`, `r1_ecospat_figure.R` | `r1_ecospat_background_summary.csv`, `r1_ecospat_results_<set>.csv`, `r1_ecospat_null_D_<set>_<species>.csv`, `r1_ecospat_versions_<set>.json` (sets: `climate`, `non_climate`, `all`); `figures/Fig3_ecospat_niche_dynamics.png`, `FigS6_ecospat_niche_dynamics_all_variables.png`, `FigS7_ecospat_null_distributions.png` | KM-5, item 19 |
| `r1_separate_models_audit.py` | `r1_background_geography.csv`, `r1_threshold_stability_*.csv`, `r1_separate_models_geo100*.csv` | KM-6, item 11 (background limits) |
| `r1_basin_id_audit.py` | `r1_basin_id_audit.csv` | KM-7 (why basin_id was replaced) |
| `r1_uncertain_records.py` | `r1_uncertain_records.csv` | KM-8 |
| `r1_status_by_country.py` | `r1_status_by_country.csv` | item 10 |
| `r1_figures.py` | `figures/Fig2_domain_importance.png`, `FigS2_top20_dt_by_domain.png`, `FigS4_dt_importance_heatmap.png`, `FigS5_type_stability*.png` | items 16-17, Figs. S4-S5 |
| `r1_tables.py` | `r1_Table2.csv`, `r1_Table3.csv`, `r1_TableS1.csv`, `r1_TableS2.csv`, `r1_TableS5.csv`, `r1_table_feature_sets.csv`, `r1_table_ecospat.csv`, `r1_table_ecospat_sensitivity.csv`, `r1_submitted_vs_regenerated.csv` | Tables 2, 3, S1, S2, S5 and the new tables |

Run order (from the repository root): `r1_classification.py` (then
`--sets no_climate_no_cellstep`), `r1_permutation_importance.py`, `r1_downsampling.py`,
`r1_uncertain_records.py`, `r1_separate_models_audit.py`, `r1_basin_id_audit.py`,
`r1_status_by_country.py`, `r1_ecospat_prepare.py`,
`ECOSPAT_SET=<set> Rscript src/r1_ecospat.R` for `climate`, `non_climate` and `all`,
`Rscript src/r1_ecospat_figure.R`, `r1_figures.py`, `r1_tables.py`. The ecospat step
needs R with ecospat (4.1.4 used, 1000 replicates; 30-45 min per set on one core); its
record-level inputs in `results/revision/ecospat_input/` are not tracked, in line with
the World of Crayfish data policy, and are rebuilt by `r1_ecospat_prepare.py`.

Item 18: `decision_tree.py`, `niche_overlap_metrics.py` and `pseudoabsence_sensitivity.py`
now label the second class "non-native" in figures and rule files (outputs regenerated;
values unchanged). Internal variable and JSON key names of the inherited pipeline still
say "invasive". The SHAP summary plots of `random_forest_shap.py` (Fig. S3) label each
variable with its description and state that positive SHAP values push a record towards
non-native.

### Files behind each item of the revised manuscript (R2 numbering)

| Item | File |
|---|---|
| Table 2 | `results/revision/tables/r1_Table2.csv`; as printed: `results/revision/manuscript/Table2.xlsx` |
| Table 3 | `results/revision/tables/r1_Table3.csv`; `results/revision/manuscript/Table3.xlsx` |
| Table 4 (ecospat) | `results/revision/tables/r1_table_ecospat.csv`; `results/revision/manuscript/Table4.xlsx` |
| Figure 2 | `results/revision/figures/Fig2_domain_importance.png` |
| Figure 3 | `results/revision/figures/Fig3_ecospat_niche_dynamics.png` |
| Table S1 | `results/revision/tables/r1_TableS1.csv` (top 20 variables by RF SHAP, plus the other decision-tree variables) |
| Table S2 | `results/revision/tables/r1_TableS2.csv` |
| Table S3 | `r1_classification_metrics.csv` (merged former Tables S3 and S5); `results/revision/manuscript/Table_S3.xlsx` |
| Table S4 | `r1_table_ecospat_sensitivity.csv` (former Table S5); `results/revision/manuscript/Table_S4.xlsx` |
| Figure S1 | `results/figures/*_decision_tree.png` |
| Figure S2 | `results/revision/figures/FigS2_top20_dt_by_domain.png` |
| Figure S3 | `results/figures/*_shap_summary.png` |
| Figure S4 | `results/revision/figures/FigS4_dt_importance_heatmap.png` |
| Figure S5 | `results/revision/figures/FigS5_type_stability*.png` |
| Figure S6 | `results/revision/figures/FigS6_ecospat_niche_dynamics_all_variables.png` |
| Figure S7 | `results/revision/figures/FigS7_ecospat_null_distributions.png` |

Section 3.4, the former Tables S3-S4 and the former Figure S6 (separate niche models)
were dropped in the revision; their scripts stay in the repository.

## Revision R2 (December 2026): corrected master table

The stored master table joins a record block (coordinates, accuracy, species, status,
year, snapping) and an environment block (WoCID, basin and sub-catchment IDs, all `l_` and
`u_` predictors) row by row. Five rows of the environment block are out of place, so
between WoCID WH7060 and WL0066 (33,004 rows) each record carried the environment of a
record one to five rows further down; 30,485 records (26.5 %) carried another record's
sub-catchment. `src/r2_repair_master.py` sorts the environment block by WoCID and leaves
the record block in place (no record removed, no value changed); its output is repair v1
(MD5 63999a8f...), the table used for all papers from December 2026.

Shares of the quality-filtered records of this paper that carried another record's
environment (native / non-native): *P. leptodactylus* 59.1 / 81.3 %, *A. fulcisianus*
30.4 / 0.2 %, *A. pallipes* 0.1 / 84.0 %. Deduplication per stream segment uses the
sub-catchment ID, so the record counts change as well (5,582 to 5,529).

Procedure:
1. Reproduction check: the whole R1 chain (decision trees, classification, ecospat
   preparation, ecospat climate set) was rerun on the stored table in the pinned
   environment (Python 3.12, `requirements.txt`; R 4.3.3, ecospat 4.1.4, ade4 1.7-24,
   adehabitatHR 0.4.22). Decision-tree outputs and the classification summary are identical
   to v1.1 (AUC within 1.4 × 10⁻⁶); ecospat D, I, PC variance, dynamic indices and
   background sizes are identical.
2. Rerun on v1, same scripts and seeds: `decision_tree.py`, `r1_classification.py` (all
   sets), `r1_ecospat_prepare.py`, `random_forest_shap.py`, `cv_importance_stability.py`,
   `r1_uncertain_records.py`, `r1_downsampling.py`, `r1_permutation_importance.py`,
   `r1_status_by_country.py`, `r1_ecospat.R` (three sets, 1000 replicates),
   `r1_ecospat_figure.R`, `r1_figures.py`, `r1_tables.py`, then the new
   `r2_manuscript_tables.py`, `r2_missingness.py` and `r2_text_numbers.py`.
3. Every number of the R2 manuscript text that depends on the table is computed by
   `src/r2_text_numbers.py` (`results/revision/r2/text_numbers_v1.csv`); on the v1.1
   outputs the same script reproduces the numbers of the R2 text submitted before the
   correction (`text_numbers_r1_stored.csv`), apart from three roundings in that text
   (Abstract 0.84 for 0.835; Section 3.3 0.28 and 0.15 for 0.275 and 0.145).
   `text_numbers_diff.csv` lists both side by side.

New in R2:
- `src/r2_repair_master.py` (from github.com/KristianMiok/silent-miscalibration, release
  eds-r2).
- `src/r2_manuscript_tables.py`: Tables 2-4 as printed and Tables S1-S4 as uploaded
  (`results/revision/manuscript/`). Standard deviations across fold allocations use n - 1
  (Table 2 used n in R1).
- `src/r2_missingness.py`: the missing-value figures of Section 2.2
  (`results/revision/r2/missingness_v1.csv`).
- `src/r2_text_numbers.py`: see step 3.
- `src/r1_figures.py`: headroom in Figure 2C so the note does not cover a bar.
- Outputs of analyses that are no longer in the paper (occurrence-only niche overlap,
  separate niche models and threshold shifts, pseudo-absence sensitivity, basin-grouped
  spatial CV, the basin_id audit, cross-species and cross-paper figures) were computed on
  the stored table and are not regenerated; they are removed from `results/` here and
  remain in release v1.1.

The World of Crayfish analyses of the paper (Table 1 range metrics, Section 3.4 and
Table 5) do not use this table and are not affected.

## Provenance

From R2 on, this repository is the reference copy of the Paper 2 pipeline; the folder
`conservation/` of niche-shift stays at its R1 state. R1: copy of `conservation/` in
niche-shift at commit d1e8b56 (26 October 2026). The history
continues the earlier commits of this repository; 4d5a99f (6 April 2026) is the version
of the first submission. Script docstrings that say "from conservation/" refer to the
niche-shift layout; here the same commands run from the repository root.
