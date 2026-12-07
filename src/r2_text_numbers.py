"""Every table-dependent number printed in the R2 manuscript text, computed from a results tree.

Usage (from anywhere): python src/r2_text_numbers.py <repository root or run directory> <out.csv>
The value column is formatted the way the manuscript prints it: on the v1.1 (stored-table)
outputs it reproduces the numbers of the R2 text written before the correction, and on the
bc-r2 outputs it gives the corrected values.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(sys.argv[1])
T = ROOT / "results/revision/tables"
R = ROOT / "results/tables"
SP = ["Pontastacus leptodactylus", "Austropotamobius fulcisianus", "Austropotamobius pallipes"]
AB = {SP[0]: "P.lep", SP[1]: "A.ful", SP[2]: "A.pal"}
rows = []


def add(key, where, what, val):
    rows.append({"key": key, "where": where, "what": what, "value": val})


def f(x, d):
    return f"{x:.{d}f}"


def pct(x, d=1):
    return f"{100 * x:.{d}f}"


summ = pd.read_csv(T / "r1_classification_summary.csv")


def g(sp, model, cv, col, fs="all"):
    r = summ[(summ.species == sp) & (summ.model == model) & (summ.cv == cv) & (summ.feature_set == fs)]
    return float(r[col].iloc[0])


MET = pd.read_csv(T / "r1_classification_metrics.csv")


def sd1(sp, fs="all", model="RF", cv="spatial_100km"):
    q = MET[(MET.species == sp) & (MET.feature_set == fs) & (MET.model == model) & (MET.cv == cv)].balanced_accuracy
    return float(q.std(ddof=1))


def rng(vals, d):
    lo, hi = min(vals), max(vals)
    return f"{lo:.{d}f}--{hi:.{d}f}" if f"{lo:.{d}f}" != f"{hi:.{d}f}" else f"{lo:.{d}f}"


# ---- records and variables (Section 2.2, Table 2, 4.6)
t2 = pd.read_csv(T / "r1_Table2.csv").set_index("species")
unc = pd.read_csv(T / "r1_uncertain_records.csv")
full = unc[(unc.subset == "full") & (unc.model == "RF") & (unc.cv == "stratified")].set_index("species")
ntot = 0
for sp in SP:
    nn, nnn = int(full.loc[sp, "n_native"]), int(full.loc[sp, "n_nonnative"])
    ntot += nn + nnn
    add(f"n_{AB[sp]}", "2.2, Table 2, 4.6", f"records native / non-native, {AB[sp]}", f"{nn:,} / {nnn:,}")
    add(f"nvar_{AB[sp]}", "Table 2", f"variables, {AB[sp]}", str(int(t2.loc[sp, "n_variables"])))
add("n_total", "2.2", "records retained, total", f"{ntot:,}")
add("nvar_range", "2.2, 2.5", "variables per species (all)", rng([t2.loc[s, "n_variables"] for s in SP], 0))

# ---- Table 2 and Section 3.1
for sp in SP:
    a = AB[sp]
    add(f"T2_base_{a}", "Table 2", f"majority baseline, {a}", f(t2.loc[sp, "majority_baseline"], 3))
    add(f"T2_dt_bacc_{a}", "Table 2", f"DT BAcc, {a}", f(t2.loc[sp, "dt_balanced_accuracy"], 3))
    add(f"T2_rf_acc_{a}", "Table 2", f"RF Acc, {a}", f(t2.loc[sp, "rf_accuracy"], 3))
    add(f"T2_rf_bacc_{a}", "Table 2, 3.1", f"RF BAcc, {a}", f(t2.loc[sp, "rf_balanced_accuracy"], 3))
    add(f"T2_rec_{a}", "Table 2", f"RF recall N / NN, {a}",
        f"{t2.loc[sp, 'rf_recall_native']:.3f} / {t2.loc[sp, 'rf_recall_nonnative']:.3f}")
    add(f"T2_mcc_{a}", "Table 2", f"RF MCC, {a}", f(t2.loc[sp, "rf_mcc"], 3))
    add(f"T2_auc_{a}", "Table 2", f"RF AUC, {a}", f(t2.loc[sp, "rf_auc"], 3))
    add(f"T2_sp100_{a}", "Table 2", f"RF BAcc 100 km blocks, {a}",
        f"{t2.loc[sp, 'rf_balanced_accuracy_spatial100']:.3f} ± "
        f"{sd1(sp):.3f}")
    add(f"txt_mcc_{a}", "3.1", f"RF MCC (2 dp), {a}", f(t2.loc[sp, "rf_mcc"], 2))
    add(f"abs_bacc_{a}", "Abstract", f"RF BAcc (2 dp), {a}", f(t2.loc[sp, "rf_balanced_accuracy"], 2))
    add(f"txt_base_pct_{a}", "3.1", f"majority-class accuracy %, {a}", pct(t2.loc[sp, "majority_baseline"]))
    add(f"txt_rfacc_pct_{a}", "3.1", f"RF accuracy %, {a}", pct(t2.loc[sp, "rf_accuracy"]))
add("txt_recall_native_Aful", "3.1", "recall native A.ful (2 dp)", f(t2.loc[SP[1], "rf_recall_native"], 2))
add("txt_recall_nonnative_Apal", "3.1", "recall non-native A.pal (2 dp)", f(t2.loc[SP[2], "rf_recall_nonnative"], 2))

ds = pd.read_csv(T / "r1_downsampling_summary.csv")
for sp in SP[1:]:
    r = ds[(ds.species == sp) & (ds.model == "RF") & (ds.cv == "stratified")].iloc[0]
    add(f"down_{AB[sp]}", "3.1", f"balanced subsamples RF BAcc mean (2 dp), {AB[sp]}", f(r.balanced_accuracy_mean, 2))
    add(f"down_ci_{AB[sp]}", "3.1", f"balanced subsamples 95% interval, {AB[sp]}",
        f"{r.balanced_accuracy_q025:.3f}--{r.balanced_accuracy_q975:.3f}")

for sp in SP:
    s = g(sp, "RF", "stratified", "balanced_accuracy_mean")
    for b in (100, 500):
        sb = g(sp, "RF", f"spatial_{b}km", "balanced_accuracy_mean")
        add(f"drop{b}_{AB[sp]}", "3.1", f"BAcc decrease (pp) under {b} km blocks, {AB[sp]}", pct(s - sb))
    add(f"sp100_{AB[sp]}", "3.1", f"RF BAcc 100 km blocks (3 dp), {AB[sp]}",
        f(g(sp, "RF", "spatial_100km", "balanced_accuracy_mean"), 3))
for b in (250, 500):
    add(f"sp{b}_all", "4.6 (qualitative)", f"RF BAcc {b} km blocks, all species",
        ", ".join(f(g(sp, "RF", f"spatial_{b}km", "balanced_accuracy_mean"), 3) for sp in SP))

u = unc[(unc.model == "RF") & (unc.cv == "stratified")]
pl = u[(u.species == SP[0]) & (u.subset != "full")]
add("unc_Plep", "3.1", "P.lep BAcc after removing records within 25-100 km of the other range",
    rng(pl.balanced_accuracy, 2) + "  [" + "; ".join(f"{s}: {b:.3f}" for s, b in zip(pl.subset, pl.balanced_accuracy)) + "]")
for sp in SP[1:]:
    q = u[(u.species == sp) & (u.subset != "full")]
    add(f"unc_{AB[sp]}", "3.1", f"BAcc with least uncertain non-native records only, {AB[sp]}",
        "; ".join(f"{s}: {b:.3f} (n {int(nn)}/{int(nnn)})" for s, b, nn, nnn in
                  zip(q.subset, q.balanced_accuracy, q.n_native, q.n_nonnative)))

# ---- Table 3 and Section 3.2
t3 = pd.read_csv(T / "r1_Table3.csv").set_index("species")
for sp in SP:
    a = AB[sp]
    for k, lab in (("climate", "Climate"), ("topography", "Topography"), ("soil", "Soil"), ("land", "Land cover")):
        add(f"T3_dt_{k}_{a}", "Table 3", f"DT Gini % {lab}, {a}", f(t3.loc[sp, f"dt_{k}_pct"], 1))
        add(f"T3_gini_{k}_{a}", "Table 3", f"RF Gini % {lab}, {a}", f(t3.loc[sp, f"rf_gini_{k}_pct"], 1))
        add(f"T3_shap_{k}_{a}", "Table 3", f"RF SHAP % {lab}, {a}", f(t3.loc[sp, f"rf_shap_{k}_pct"], 1))
        add(f"T3_perm_{k}_{a}", "Table 3", f"RF grouped permutation {lab} (100 km), {a}",
            f"{t3.loc[sp, f'rf_grouped_drop_bacc_{k}']:.3f} ({t3.loc[sp, f'rf_grouped_drop_bacc_{k}_spatial100']:.3f})")
add("clim_gini_range", "3.2", "climate % of RF Gini (range)", rng([t3.loc[s, "rf_gini_climate_pct"] for s in SP], 1))
add("clim_shap_range", "3.2", "climate % of RF SHAP (range)", rng([t3.loc[s, "rf_shap_climate_pct"] for s in SP], 1))
add("topo_Plep", "3.2", "P.lep topography % Gini and SHAP",
    f"{t3.loc[SP[0], 'rf_gini_topography_pct']:.1f} and {t3.loc[SP[0], 'rf_shap_topography_pct']:.1f}")
add("soil_Austro_gini", "3.2", "Austro soil % Gini (range)", rng([t3.loc[s, "rf_gini_soil_pct"] for s in SP[1:]], 1))
add("soil_Austro_shap", "3.2", "Austro soil % SHAP (range)", rng([t3.loc[s, "rf_shap_soil_pct"] for s in SP[1:]], 1))
for k in ("climate", "topography"):
    add(f"perm_{k}", "3.2", f"grouped permutation drop, {k} (2 dp)",
        ", ".join(f(t3.loc[s, f"rf_grouped_drop_bacc_{k}"], 2) for s in SP))
add("perm_soil_max", "3.2", "grouped permutation drop, soil, max (2 dp)",
    f(max(t3.loc[s, "rf_grouped_drop_bacc_soil"] for s in SP), 2))
# ranking of domains by grouped permutation, stratified vs 100 km
same = []
for sp in SP:
    o1 = sorted(["climate", "topography", "soil", "land"], key=lambda k: -t3.loc[sp, f"rf_grouped_drop_bacc_{k}"])
    o2 = sorted(["climate", "topography", "soil", "land"], key=lambda k: -t3.loc[sp, f"rf_grouped_drop_bacc_{k}_spatial100"])
    same.append(f"{AB[sp]}: {'>'.join(o1)} | {'>'.join(o2)}")
add("perm_rank", "3.2", "grouped permutation ranking stratified | 100 km (text: unchanged)", "; ".join(same))
add("perm_var_Plep", "3.2", "P.lep single-variable permutation: topography vs climate %",
    f"{t3.loc[SP[0], 'rf_perm_topography_pct']:.1f}% vs {t3.loc[SP[0], 'rf_perm_climate_pct']:.1f}%")
add("dt_clim", "3.2", "DT climate % (three species)", ", ".join(f(t3.loc[s, "dt_climate_pct"], 1) for s in SP))
for sp in SP:
    dt = pd.read_csv(R / f"{sp.replace(' ', '_').lower()}_feature_importances.csv").sort_values("importance", ascending=False)
    tot = dt.importance.sum()
    add(f"dt_top_{AB[sp]}", "3.2", f"DT top variable and share, {AB[sp]}",
        f"{dt.variable.iloc[0]}; {100 * dt.importance.iloc[0] / tot:.1f}%")
s2 = pd.read_csv(T / "r1_TableS2.csv")
add("fold_sd_max", "3.2", "max domain-level SD across folds (pp)", f(s2.sd_pct.max(), 1))
for fs, lab in (("no_climate", "without climate"), ("no_climate_no_cellstep", "without climate and cell-step"),
                ("climate_only", "climate only")):
    add(f"fs_{fs}", "3.2", f"RF BAcc {lab}, stratified", ", ".join(f(g(s, "RF", "stratified", "balanced_accuracy_mean", fs), 3) for s in SP))
    if fs != "climate_only":
        add(f"fs_{fs}_sp100", "3.2", f"RF BAcc {lab}, 100 km blocks",
            ", ".join(f(g(s, "RF", "spatial_100km", "balanced_accuracy_mean", fs), 3) for s in SP))
add("abs_noclim_range", "Abstract", "RF BAcc without climate and cell-step (range, 2 dp)",
    rng([g(s, "RF", "stratified", "balanced_accuracy_mean", "no_climate_no_cellstep") for s in SP], 2))
nct = pd.read_csv(T / "r1_noclimate_top_variables.csv")
for fs in ("no_climate", "no_climate_no_cellstep"):
    q = nct[nct.feature_set == fs]
    add(f"noclim_soilshare_{fs}", "3.2", f"soil share % of importance, {fs}",
        ", ".join(f"{AB[s]} {q[q.species == s]['model_share_Soil'].iloc[0]:.1f}" for s in SP))
    for sp in SP:
        add(f"noclim_top_{fs}_{AB[sp]}", "3.2", f"leading variables, {fs}, {AB[sp]}",
            ", ".join(q[q.species == sp].sort_values("rank").variable.head(6)))

# ---- ecospat: Table 4, Section 3.3, 4.1-4.4, Abstract
eco = pd.read_csv(T / "r1_table_ecospat.csv")
sens = pd.read_csv(T / "r1_table_ecospat_sensitivity.csv")
for vs in ("climate", "non_climate", "all"):
    for sp in SP:
        r = eco[(eco.variable_set == vs) & (eco.species == sp)].iloc[0]
        a = AB[sp]
        add(f"T4_{vs}_{a}", "Table 4" if vs != "all" else "Fig S6 / Table S4",
            f"{vs}: D, I, equiv p, simil p (->/<-), exp, stab, unfill, {a}",
            f"D {r.D:.3f}; I {r.I:.3f}; equiv {r.equivalency_p_lower:.3f}; simil {r.similarity_nat_to_non_p_higher:.3f} / "
            f"{r.similarity_non_to_nat_p_higher:.3f}; exp {r.expansion_i01:.3f}; stab {r.stability_i01:.3f}; unfill {r.unfilling_i01:.3f}")
        add(f"pcvar_{vs}_{a}", "2.5", f"PC1+PC2 variance %, {vs}, {a}", pct(r.pc1_var + r.pc2_var, 0))
        add(f"nvar_{vs}_{a}", "2.5", f"variables, {vs}, {a}", str(int(r.n_variables)))
ec = eco[eco.variable_set == "climate"].set_index("species")
en = eco[eco.variable_set == "non_climate"].set_index("species")
add("D_text", "3.3", "D climatic / non-climatic (2 dp)",
    "; ".join(f"{AB[s]} {ec.loc[s, 'D']:.2f} / {en.loc[s, 'D']:.2f}" for s in SP))
add("stab_text", "Abstract, 3.3, 4.1-4.3", "climatic stability P.lep, A.ful (3 dp)",
    f"{ec.loc[SP[0], 'stability_i01']:.3f}, {ec.loc[SP[1], 'stability_i01']:.3f}")
add("unfill_Aful", "3.3, 4.3", "climatic unfilling A.ful (2 dp)", f(ec.loc[SP[1], "unfilling_i01"], 2))
add("exp_Apal", "Abstract, 3.3, 4.1, 4.4", "climatic expansion A.pal (2 dp)", f(ec.loc[SP[2], "expansion_i01"], 2))
add("unfill_Apal", "3.3", "climatic unfilling A.pal (2 dp)", f(ec.loc[SP[2], "unfilling_i01"], 2))
add("exp_noncl_max", "3.3, 4.1", "max non-climatic expansion (3 dp)", f(en.expansion_i01.max(), 3))
add("D_clim_range", "4.1", "climatic D range", rng(ec.D, 2))
add("D_noncl_range", "4.1", "non-climatic D range", rng(en.D, 2))
eqv = []
for vs, e in (("climatic", ec), ("non-climatic", en)):
    for s in SP:
        eqv.append(f"{vs} {AB[s]} p={e.loc[s, 'equivalency_p_lower']:.3f}")
add("equiv", "3.3", "equivalency p (low = rejected)", "; ".join(eqv))
sim = []
for vs, e in (("climatic", ec), ("non-climatic", en)):
    for s in SP:
        sim.append(f"{vs} {AB[s]} {e.loc[s, 'similarity_nat_to_non_p_higher']:.3f}/{e.loc[s, 'similarity_non_to_nat_p_higher']:.3f}")
add("simil", "3.3", "similarity p (native->non-native / reverse)", "; ".join(sim))
pc = eco.assign(v=eco.pc1_var + eco.pc2_var)
add("pcvar_clim_range", "2.5, 4.6", "PC1+2 variance %, climatic (range)", rng(100 * pc[pc.variable_set == "climate"].v, 0))
add("pcvar_other_range", "2.5, 4.6", "PC1+2 variance %, non-climatic and all (range)",
    rng(100 * pc[pc.variable_set != "climate"].v, 0))
add("nvar_clim_range", "2.5", "climatic variables per species (range)", rng(ec.n_variables, 0))
add("nvar_noncl_range", "2.5", "non-climatic variables per species (range)", rng(en.n_variables, 0))

# sensitivity
sc = sens[(sens.variable_set == "climate")]
add("sens_Dclim", "3.3", "climatic D at 50/100/200 km (range per species)",
    "; ".join(f"{AB[s]} {rng(sc[sc.species == s].D, 2)}" for s in SP))
icol = "expansion_i01" if "expansion_i01" in sens.columns else None
for vs in ("climate", "non_climate"):
    q = sens[(sens.variable_set == vs) & (sens.species == SP[2])].sort_values("buffer_km")
    add(f"sens_exp_Apal_{vs}", "3.3, 4.4", f"A.pal expansion at 50/100/200 km, {vs}",
        ", ".join(f"{int(b)}: {e:.2f}" for b, e in zip(q.buffer_km, q[icol])))
# ranking of overlap across backgrounds and variable sets
rk = []
for (vs, b), q in sens.groupby(["variable_set", "buffer_km"]):
    order = q.sort_values("D", ascending=False).species.map(AB).tolist()
    rk.append(f"{vs}/{int(b)}: {'>'.join(order)}")
add("sens_rank", "3.3", "ranking of D (text: same as main)", "; ".join(rk))

out = pd.DataFrame(rows)
out.to_csv(sys.argv[2], index=False)
print(out.to_string(index=False, max_colwidth=120))
