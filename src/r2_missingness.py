"""Section 2.2 missing-value numbers for one table.

Usage (from the repository root, PYTHONPATH=src): python src/r2_missingness.py <filtered.pkl> <out.csv>
filtered.pkl is the cache written by r1_classification.py --cache.
Reports, per species: records dropped for > 50 % missing, share of missing cells in the
retained variables (<= 30 % missing) before imputation, and the same share restricted to
the final variable set (after constant and |r| > 0.98 removal); and the largest
native/non-native difference in the share missing of any retained variable.
"""
import sys

import numpy as np
import pandas as pd

from data_loader import COL_SPECIES, COL_STATUS
from r1_common import SPECIES, build_species_frame, env_columns
from species_selector import STATUS_ALIEN, STATUS_NATIVE

dff = pd.read_pickle(sys.argv[1])
env = env_columns(dff)
rows = []
for sp in SPECIES:
    s = dff[(dff[COL_SPECIES] == sp) & dff[COL_STATUS].isin([STATUS_NATIVE, STATUS_ALIEN])]
    miss = s[env].isnull().mean()
    kept = miss[miss <= 0.3].index.tolist()
    rec_miss = s[kept].isnull().mean(axis=1)
    s2 = s[rec_miss <= 0.5]
    _, final = build_species_frame(dff, sp, env)
    nat = s2[s2[COL_STATUS] == STATUS_NATIVE][kept].isnull().mean()
    non = s2[s2[COL_STATUS] == STATUS_ALIEN][kept].isnull().mean()
    natf = s2[s2[COL_STATUS] == STATUS_NATIVE][final].isnull().mean()
    nonf = s2[s2[COL_STATUS] == STATUS_ALIEN][final].isnull().mean()
    rows.append({
        "species": sp, "n_records": len(s), "n_dropped_gt50": int((rec_miss > 0.5).sum()),
        "max_record_missing_pct": 100 * rec_miss.max(),
        "n_vars_le30": len(kept), "n_vars_final": len(final),
        "missing_cells_pct_retained": 100 * s2[kept].isnull().to_numpy().mean(),
        "missing_cells_pct_final": 100 * s2[final].isnull().to_numpy().mean(),
        "max_status_diff_pp_retained": 100 * (nat - non).abs().max(),
        "max_status_diff_pp_final": 100 * (natf - nonf).abs().max(),
    })
out = pd.DataFrame(rows)
out.to_csv(sys.argv[2], index=False)
print(out.round(2).to_string(index=False))
