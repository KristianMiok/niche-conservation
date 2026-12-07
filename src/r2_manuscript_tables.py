"""
r2_manuscript_tables.py — the tables of the R2 manuscript in the layout of the manuscript
(Tables 2-4) and of the supplementary files (Tables S1-S4), built from the outputs of the
R1 scripts (results/revision/tables, results/tables).

Writes results/revision/manuscript/:
  Table2.xlsx, Table3.xlsx, Table4.xlsx  main-text tables, values rounded as printed
  Table_S1.xlsx ... Table_S4.xlsx        supplementary tables (S3 and S4 in the layout
                                         of the files uploaded with the R2 manuscript)

Run (from the repository root): python src/r2_manuscript_tables.py [--table-note TEXT]
"""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font

T = Path("results/revision/tables")
R = Path("results/tables")
OUT = Path("results/revision/manuscript")
SP = ["Pontastacus leptodactylus", "Austropotamobius fulcisianus", "Austropotamobius pallipes"]
SHORT = {SP[0]: "P. leptodactylus", SP[1]: "A. fulcisianus", SP[2]: "A. pallipes"}
DOM = [("climate", "Climate"), ("topography", "Topography"), ("soil", "Soil"), ("land", "Land cover")]


def write_xlsx(path, title, caption, header, rows):
    wb = Workbook()
    ws = wb.active
    ws.title = path.stem[:31]
    ws.append([title])
    ws["A1"].font = Font(bold=True)
    ws.append([caption])
    ws.append(header)
    for c in ws[3]:
        c.font = Font(bold=True)
    for r in rows:
        ws.append(r)
    ws["A2"].alignment = Alignment(wrap_text=False)
    wb.save(path)


def sample_sd(sp, fs, model, cv, col="balanced_accuracy"):
    """SD across fold allocations with n - 1 (as in the Table S3 uploaded with R2); 0 for one allocation."""
    m = pd.read_csv(T / "r1_classification_metrics.csv")
    q = m[(m.species == sp) & (m.feature_set == fs) & (m.model == model) & (m.cv == cv)][col]
    return float(q.std(ddof=1)) if len(q) > 1 else 0.0


def table2(note):
    t2 = pd.read_csv(T / "r1_Table2.csv").set_index("species")
    unc = pd.read_csv(T / "r1_uncertain_records.csv")
    full = unc[(unc.subset == "full") & (unc.model == "RF") & (unc.cv == "stratified")].set_index("species")
    summ = pd.read_csv(T / "r1_classification_summary.csv")
    rows = []
    for sp in SP:
        r = t2.loc[sp]
        sd = sample_sd(sp, "all", "RF", "spatial_100km")
        rows.append([SHORT[sp], f"{int(full.loc[sp, 'n_native']):,} / {int(full.loc[sp, 'n_nonnative']):,}",
                     int(r.n_variables), round(r.majority_baseline, 3), round(r.dt_balanced_accuracy, 3),
                     round(r.rf_accuracy, 3), round(r.rf_balanced_accuracy, 3),
                     f"{r.rf_recall_native:.3f} / {r.rf_recall_nonnative:.3f}", round(r.rf_mcc, 3), round(r.rf_auc, 3),
                     f"{r.rf_balanced_accuracy_spatial100:.3f} ± {sd:.3f}"])
    write_xlsx(OUT / "Table2.xlsx", "Table 2. Records retained after quality filtering and classification performance",
               "Out-of-fold predictions, 5-fold stratified cross-validation. Base, accuracy of a classifier that always "
               "predicts the majority class; DT, decision tree; RF, random forest; Acc, accuracy; BAcc, balanced accuracy; "
               "Recall N / NN, recall of native and of non-native occurrences; MCC, Matthews correlation coefficient; "
               "AUC, area under the ROC curve. The last column gives RF balanced accuracy under 100 km spatial blocks "
               "(mean ± SD over five allocations; SD with n − 1)." + note,
               ["Species", "Native / non-native (n)", "Vars", "Base", "DT BAcc", "RF Acc", "RF BAcc", "RF Recall N / NN",
                "RF MCC", "RF AUC", "RF BAcc, 100 km blocks"], rows)


def table3(note):
    t3 = pd.read_csv(T / "r1_Table3.csv").set_index("species")
    rows = []
    for sp in SP:
        r = t3.loc[sp]
        rows.append([f"{SHORT[sp]}, DT Gini (%)"] + [round(r[f"dt_{k}_pct"], 1) for k, _ in DOM])
        rows.append([f"{SHORT[sp]}, RF Gini (%)"] + [round(r[f"rf_gini_{k}_pct"], 1) for k, _ in DOM])
        rows.append([f"{SHORT[sp]}, RF SHAP (%)"] + [round(r[f"rf_shap_{k}_pct"], 1) for k, _ in DOM])
        rows.append([f"{SHORT[sp]}, RF grouped permutation"] +
                    [f"{r[f'rf_grouped_drop_bacc_{k}']:.3f} ({r[f'rf_grouped_drop_bacc_{k}_spatial100']:.3f})".replace("-0.000", "0.000")
                     for k, _ in DOM])
    write_xlsx(OUT / "Table3.xlsx", "Table 3. Importance of environmental domains in separating native from non-native occurrences",
               "Gini and SHAP importances are percentages of the total; grouped permutation importance is the loss of "
               "balanced accuracy on held-out folds when all variables of a domain are permuted together (stratified "
               "cross-validation; 100 km spatial blocks in brackets). DT, decision tree; RF, random forest." + note,
               ["Species / measure", "Climate", "Topography", "Soil", "Land cover"], rows)


def table4(note):
    eco = pd.read_csv(T / "r1_table_ecospat.csv")
    rows = []
    for sp in SP:
        for vs, lab in (("climate", "Climatic"), ("non_climate", "Non-climatic")):
            r = eco[(eco.species == sp) & (eco.variable_set == vs)].iloc[0]
            rows.append([SHORT[sp], lab, round(r.D, 3), round(r.I, 3), round(r.equivalency_p_lower, 3),
                         f"{r.similarity_nat_to_non_p_higher:.3f} / {r.similarity_non_to_nat_p_higher:.3f}",
                         round(r.expansion_i01, 3), round(r.stability_i01, 3), round(r.unfilling_i01, 3)])
    write_xlsx(OUT / "Table4.xlsx", "Table 4. Niche overlap, equivalency, similarity and niche dynamics",
               "Non-native relative to native occurrences (ecospat, PCA-env; backgrounds within 100 km of the focal "
               "records). Equivalency p, probability that D is as low as under random reallocation of records between "
               "ranges (low values reject equivalency). Similarity p, probability that D is as high when the non-native "
               "niche is placed at random in the non-native background (native → non-native) or the native niche in the "
               "native background (reverse). Exp., expansion; Stab., stability; Unfill., unfilling, computed within the "
               "environments of both ranges after removing the 10% most marginal environments of each." + note,
               ["Species", "Variables", "D", "I", "Equiv. p", "Simil. p (→ / ←)", "Exp.", "Stab.", "Unfill."], rows)


def table_s1(note):
    s1 = pd.read_csv(T / "r1_TableS1.csv")
    s1["species"] = s1.species.map(SHORT)
    cols = ["species", "selection", "variable", "domain", "description", "shap_pct", "rf_gini_pct", "dt_gini_pct",
            "rank_shap", "rank_rf_gini", "rank_dt_gini"]
    rows = [[None if pd.isna(v) else v for v in r] for r in s1[cols].itertuples(index=False)]
    write_xlsx(OUT / "Table_S1.xlsx", "Table S1. Variable importances",
               "For each species, the 20 variables with the largest random forest SHAP importance, with their shares (% of "
               "each model's total) and ranks under SHAP, random forest Gini and decision tree Gini importance, followed by "
               "the other variables used by the decision tree." + note,
               ["Species", "Selection", "Variable", "Domain", "Description", "SHAP (%)", "RF Gini (%)", "DT Gini (%)",
                "Rank SHAP", "Rank RF Gini", "Rank DT Gini"], rows)


def table_s2(note):
    s2 = pd.read_csv(T / "r1_TableS2.csv")
    rows = [[SHORT[r.species], r.domain, round(r.mean_pct, 2), round(r.sd_pct, 2), r.mean_sd] for r in s2.itertuples()]
    write_xlsx(OUT / "Table_S2.xlsx", "Table S2. Cross-validation fold stability",
               "Domain-level random forest Gini importance (mean ± SD over five stratified folds) per species." + note,
               ["Species", "Domain", "Mean (%)", "SD (%)", "Mean ± SD"], rows)


def table_s3(note):
    summ = pd.read_csv(T / "r1_classification_summary.csv")
    fsets = [("all", "All variables"), ("no_climate", "Without climate"),
             ("no_climate_no_cellstep", "Without climate and cell-step variables"),
             ("climate_only", "Climatic variables only")]
    cvs_all = [("stratified", "Stratified 5-fold"), ("spatial_50km", "50 km blocks"), ("spatial_100km", "100 km blocks"),
               ("spatial_250km", "250 km blocks"), ("spatial_500km", "500 km blocks")]
    rows = []
    for sp in SP:
        for fs, fl in fsets:
            cvs = cvs_all if fs == "all" else [cvs_all[0], cvs_all[2]]
            for cv, cl in cvs:
                for model in ("RF", "DT"):
                    q = summ[(summ.species == sp) & (summ.feature_set == fs) & (summ.model == model) & (summ.cv == cv)].iloc[0]
                    rows.append([SHORT[sp], fl, int(q.n_variables), model, cl, int(q.n_seeds), q.accuracy_mean,
                                 q.balanced_accuracy_mean, sample_sd(sp, fs, model, cv), q.recall_native_mean,
                                 q.recall_nonnative_mean, q.mcc_mean, q.auc_mean])
    write_xlsx(OUT / "Table_S3.xlsx", "Table S3. Classification performance by variable set and cross-validation scheme",
               "Random forests (RF) and decision trees (DT) separating native from non-native occurrences, for four "
               "variable sets (all variables; without climatic variables; without climatic and cell-step variables "
               "l_TOP101–104 and u_TOP101–104, a latitude proxy; climatic variables only), under stratified 5-fold "
               "cross-validation and spatial blocks (latitude-corrected grid cells allocated to five folds with "
               "StratifiedGroupKFold). All variables were evaluated with 50, 100, 250 and 500 km blocks, the other "
               "variable sets with 100 km blocks. Values are means over fold allocations; SD across allocations (n − 1). MCC, "
               "Matthews correlation coefficient; AUC, area under the ROC curve. Source: r1_classification_metrics.csv."
               + note,
               ["Species", "Variable set", "Variables (n)", "Model", "Cross-validation", "Fold allocations", "Accuracy",
                "Balanced accuracy", "Balanced accuracy SD", "Recall, native", "Recall, non-native", "MCC", "AUC"], rows)


def table_s4(note):
    s = pd.read_csv(T / "r1_table_ecospat_sensitivity.csv")
    lab = {"climate": "Climatic", "non_climate": "Non-climatic", "all": "All"}
    bg = pd.read_csv(T / "r1_ecospat_background_summary.csv")
    rows = []
    for vs in ("climate", "non_climate", "all"):
        for sp in SP:
            for b in (50, 100, 200):
                r = s[(s.variable_set == vs) & (s.species == sp) & (s.buffer_km == b)].iloc[0]
                rows.append([SHORT[sp], lab[vs], b, int(r.n_bg_native), int(r.n_bg_nonnative), r.pc1_var, r.pc2_var,
                             r.D, r.I, r.expansion_i01, r.stability_i01, r.unfilling_i01, r.expansion_i0, r.stability_i0,
                             r.unfilling_i0])
    write_xlsx(OUT / "Table_S4.xlsx", "Table S4. Sensitivity of the ecospat niche analyses",
               "Niche overlap (D, I) and niche dynamics of non-native relative to native occurrences (PCA-env, ecospat) "
               "with target-group backgrounds within 50, 100 and 200 km of the focal records, for climatic, non-climatic "
               "and all variables. Dynamic indices are given within the environments of both ranges after removing the "
               "10% most marginal environments of each (int. 0.1) and over the full extent (full). PC variance as fraction "
               "of total. Source: r1_table_ecospat_sensitivity.csv." + note,
               ["Species", "Variables", "Background (km)", "Background, native (n)", "Background, non-native (n)",
                "PC1 variance", "PC2 variance", "Schoener's D", "Warren's I", "Expansion (int. 0.1)",
                "Stability (int. 0.1)", "Unfilling (int. 0.1)", "Expansion (full)", "Stability (full)",
                "Unfilling (full)"], rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--table-note", default="")
    a = ap.parse_args()
    note = (" " + a.table_note) if a.table_note else ""
    OUT.mkdir(parents=True, exist_ok=True)
    for fn in (table2, table3, table4, table_s1, table_s2, table_s3, table_s4):
        fn(note)
    print("written:", ", ".join(sorted(p.name for p in OUT.glob("*.xlsx"))))


if __name__ == "__main__":
    main()
