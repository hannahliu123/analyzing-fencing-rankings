import pandas as pd
import numpy as np
from statsmodels.formula.api import ols

df = pd.read_csv("data_analysis/participation_data.csv")

df["log_tournaments"] = np.log(df["n_tournaments"])
df["log_bouts"] = np.log(df["n_bouts"])

# Scale ranks to keep coefficient magnitudes manageable
df["rank_scaled"] = df["fie_rank_common"] / 100

region = "C(region, Treatment(reference='Europe'))"
rank = "rank_scaled + I(rank_scaled ** 2)"

formulas = {
    "M1": region,
    "M2": region + " + log_tournaments",
    "M3": region + " + log_bouts",
    "M4": region + " + " + rank,
    "M5": region + " + " + rank + " + log_tournaments",
    "M6": region + " + " + rank + " + log_bouts",
}

for gender in ["Mens", "Womens"]:
    data = df[df["gender"] == gender].copy()

    for target in ["pr_rank_diff_common", "ts_rank_diff_common"]:
        print(f"\n=== {gender} | {target} ===")

        results = {}

        for name, formula in formulas.items():
            model = ols(
                f"{target} ~ {formula}",
                data=data
            ).fit(cov_type="HC3")

            ci = model.conf_int()

            # Store the statistical results for each coefficient
            results[name] = pd.DataFrame({
                "coef": model.params,
                "std_err": model.bse,
                "p_value": model.pvalues,
                "ci_lower": ci[0],
                "ci_upper": ci[1]
            })

            print(f"\n{name} | R² = {model.rsquared:.4f}")

            print(results[name].to_string(
                float_format=lambda x: f"{x:.4g}"
            ))