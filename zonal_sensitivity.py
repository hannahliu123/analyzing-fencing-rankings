import pandas as pd
import numpy as np
from scipy.stats import spearmanr

merged = pd.read_csv("data_analysis/merged_rankings.csv")
zonal = pd.read_csv("data_analysis/zonal_points.csv")

merged = merged[
    (merged["fie_season"] == "2024/2025") &
    (merged["weapon"] == "Sabre") &
    (merged["category"] == "Senior")
].copy()

merged = merged[merged["id"] != 61541].copy()   # invalid duplicate

# normalize names to account for whitespace and capitalization
for df in [merged, zonal]:
    df["name_key"] = (
        df["name"].str.strip()
        .str.upper()
        .str.replace(r"\s+", " ", regex=True)
    )

data = merged.merge(
    zonal[[
        "name_key", "gender", "fie_rank",
        "fie_score", "zonal_points"
    ]],
    on=["name_key", "gender"],
    how="left",
    suffixes=("", "_downloaded"),
    validate="one_to_one"
)

# percent weight to give to zonals (1.0 means normal fie weighting and 0.0 means completely ignore zonals)
weights = [1.0, 0.75, 0.50, 0.25, 0.0]

# consistent treatment of ties (pr and ts)
data["pr_rank_mid"] = (
    data.groupby("gender")["pagerank_score"].rank(method="average", ascending=False)
)
data["ts_rank_mid"] = (
    data.groupby("gender")["ts_score_3sigma"].rank(method="average", ascending=False)
)

# calcualte fie ranks
for w in weights:
    score_col = f"fie_score_{w}"
    rank_col = f"fie_rank_{w}"
    
    data[score_col] = (
        data["fie_score"] - (1 - w) * data["zonal_points"]
    )

    data = data.sort_values(
        ["gender", score_col, "fie_rank"],
        ascending=[True, False, True]
    )

    data["position"] = data.groupby("gender").cumcount() + 1

    data[rank_col] = (
        data.groupby(["gender", score_col, "fie_rank"])["position"].transform("mean")
    )


# ----------------- double check tie breaking effects --------------------------

print(data.groupby(["gender", "region"]).size())

rank_pairs = [
    ("fie_rank_common", "fie_rank_1.0"),
    ("pagerank_rank_common", "pr_rank_mid"),
    ("ts_rank_3sigma_common", "ts_rank_mid")
]

for old, new in rank_pairs:
    diff = data[new] - data[old]

    print(f"\n{old} vs {new}")
    print(diff.abs().describe())

# ----------------------------------- START ANALYSIS -----------------------------------

results = []

for gender in ["Mens", "Womens"]:
    subset = data[data["gender"] == gender].copy()
    print(f"\n=== {gender} Sabre ===")

    for w in weights:
        rank_col = f"fie_rank_{w}"

        subset["pr_diff"] = (
            subset[rank_col] - subset["pr_rank_mid"]
        )
        subset["ts_diff"] = (
            subset[rank_col] - subset["ts_rank_mid"]
        )

        regional = (
            subset[subset["region"] != "Other"]
            .groupby("region")[["pr_diff", "ts_diff"]]
            .mean()
        )

        gaps = regional - regional.loc["Europe"]

        # store results for plotting and further analysis
        summary = regional.reset_index()

        summary["pr_gap"] = gaps["pr_diff"].values
        summary["ts_gap"] = gaps["ts_diff"].values

        summary["gender"] = gender
        summary["zonal_weight"] = w

        results.append(summary)

        print(f"\nZonal weight: {w:.0%}")

        print("\nRegional mean differences:")
        print(regional.round(2))

        print("\nRegional gaps relative to Europe:")
        print(gaps.round(2))

data.to_csv("data_analysis/zonal_sensitivity.csv", index=False)
pd.concat(results, ignore_index=True).to_csv("data_analysis/zonal_sensitivity_summary.csv", index=False)
print("Saved zonal_sensitivity.csv and zonal_sensitivity_summary.csv under data_analysis/")
