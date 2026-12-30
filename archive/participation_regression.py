import pandas as pd
import numpy as np
from statsmodels.formula.api import ols

df = pd.read_csv("data_analysis/participation_data.csv")

df["log_tournaments"] = np.log(df["n_tournaments"])
df["log_bouts"] = np.log(df["n_bouts"])

region = "C(region, Treatment(reference='Europe'))"
rank = "fie_rank_scaled"
formulas = {
    "M1": region,
    "M2": region + " + log_tournaments",
    "M3": region + " + log_bouts",
    "M4": region + " + " + rank,
    "M5": region + " + " + rank + " + log_tournaments",
    "M6": region + " + " + rank + " + log_bouts",
}

log = []

for gender in ["Mens", "Womens"]:
    data = df[df["gender"] == gender].copy()
    data["fie_rank_scaled"] = (data["fie_rank_common"] - data["fie_rank_common"].mean()) / 100      # center F

    r = data["fie_rank_common"] / 100
    r_centered = data["fie_rank_scaled"]
    log.append(f"\n========= {gender} =========")
    log.append(f"Before centering: {r.corr(r ** 2)}")
    log.append(f"After centering: {r_centered.corr(r_centered ** 2)}")

    for target in ["pr_rank_diff_common", "ts_rank_diff_common"]:
        log.append(f"\n=== {gender} | {target} ===")

        results = {}
        for name, formula in formulas.items():
            model = ols(
                f"{target} ~ {formula}",
                data=data
            ).fit(cov_type="HC3")

            ci = model.conf_int()   # confidence intervals

            # Store the statistical results for each coefficient
            results[name] = pd.DataFrame({
                "coef": model.params,       # regression coefficients
                "std_err": model.bse,       # robust standard errors
                "p_value": model.pvalues,
                "ci_lower": ci[0],
                "ci_upper": ci[1]
            })

            print(f"Observations: {int(model.nobs)}")
            log.append(f"\n{name} | R² = {model.rsquared:.4f}")
            log.append(results[name].to_string(float_format=lambda x: f"{x:.4g}"))

with open("data_analysis/participation_regression.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(log))
print("Saved data_analysis/participation_regression.txt")