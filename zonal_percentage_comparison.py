import pandas as pd

zonal = pd.read_csv("data_analysis/zonal_points.csv")
rankings = pd.read_csv("data_analysis/zonal_sensitivity.csv")

# normalize names for merging
for df in [zonal, rankings]:
    df["name_key"] = (
        df["name"].str.strip().str.upper()
        .str.replace(r"\s+", " ", regex=True)
    )

top70 = zonal[zonal["fie_rank"] <= 70].copy()
top70 = top70.merge(
    rankings[["name_key", "gender", "fie_rank", "region"]],
    on=["name_key", "gender", "fie_rank"],
    how="left",
    validate="one_to_one"
)


top70["zonal_percentage"] = top70["zonal_points"] / top70["fie_score"] * 100

# Summary statistics for all regions combined
overall = top70.groupby("gender")["zonal_percentage"].agg(
    count="count",
    mean="mean",
    median="median",
    std="std",
    min="min",
    max="max"
).reset_index()

overall["region"] = "All Regions"

# Summary statistics by individual region
regional = top70.groupby(
    ["gender", "region"]
)["zonal_percentage"].agg(
    count="count",
    mean="mean",
    median="median",
    std="std",
    min="min",
    max="max"
).reset_index()

summary = pd.concat([overall, regional], ignore_index=True)
summary = summary[
    ["gender", "region", "count", "mean",
     "median", "std", "min", "max"]
].sort_values(["gender", "region"])

print("\n=== TOP 70 FIE ZONAL POINT PERCENTAGES ===")
print(summary.round(2).to_string(index=False))

summary.to_csv("data_analysis/top70_zonal_summary.csv", index=False)
print("Saved top70_zonal_summary.csv under data_analysis/")