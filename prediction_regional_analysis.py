import pandas as pd

pred = pd.read_csv("data_analysis/prediction_data.csv")
rankings = pd.read_csv("data_analysis/merged_rankings.csv")

models = ["fie_correct", "pr_correct", "ts_correct"]
data = pred.dropna(subset=models).copy()

for col in models:
    data[col] = (
        data[col].astype(str).str.lower()
        .map({"true": 1, "false": 0, "1": 1, "0": 0, "1.0": 1, "0.0": 0})
    )

data["fie_season"] = data["train_season"].apply(
    lambda s: f"{int(s)-1}/{int(s)}"
)

lookup = rankings[rankings["category"] == "Senior"][[
    "id", "fie_season", "weapon", "gender", "region"
]].drop_duplicates()

# assign region to first fencer
data = data.merge(
    lookup.rename(columns={
        "id": "fencer_ID", "region": "fencer_region"
    }),
    on=["fencer_ID", "fie_season", "weapon", "gender"],
    how="left",
    validate="many_to_one"
)
# assign region to second fencer (oponent)
data = data.merge(
    lookup.rename(columns={
        "id": "opp_ID", "region": "opp_region"
    }),
    on=["opp_ID", "fie_season", "weapon", "gender"],
    how="left",
    validate="many_to_one"
)

regions = ["Africa/Middle East", "Americas", "Asia", "Europe"]

log = []

before = len(data)
data = data[
    data["fencer_region"].isin(regions) &
    data["opp_region"].isin(regions)
].copy()
print(f"Excluded bouts: {before - len(data)}")
print(f"Analyzed bouts: {len(data):,}")
log.append(f"Excluded bouts: {before - len(data)}")
log.append(f"Analyzed bouts: {len(data):,}")

data["matchup_type"] = "Cross-region"
data.loc[
    data["fencer_region"] == data["opp_region"],
    "matchup_type"
] = "Within-region"

data["matchup"] = data.apply(       # matchup labels
    lambda row: " vs ".join(sorted([
        row["fencer_region"], row["opp_region"]
    ])),
    axis=1
)

def summarize(group_cols):
    summary = data.groupby(group_cols).agg(
        bouts=("fie_correct", "size"),
        fie_acc=("fie_correct", "mean"),
        pr_acc=("pr_correct", "mean"),
        ts_acc=("ts_correct", "mean")
    )

    # Accuracy differences in percentage points
    summary["pr_diff"] = (
        summary["pr_acc"] - summary["fie_acc"]
    ) * 100

    summary["ts_diff"] = (
        summary["ts_acc"] - summary["fie_acc"]
    ) * 100

    # Convert accuracy proportions to percentages
    acc_cols = ["fie_acc", "pr_acc", "ts_acc"]
    summary[acc_cols] *= 100

    return summary.round(3)

print("\n=== WITHIN VS CROSS-REGION ===")
print(summarize(["matchup_type"]))
log.append("\n=== WITHIN VS CROSS-REGION ===")
log.append(str(summarize(["matchup_type"])))

print("\n=== REGIONAL MATCHUPS ===")
print(summarize(["matchup"]))
log.append("\n=== REGIONAL MATCHUPS ===")
log.append(str(summarize(["matchup"])))

print("\n=== REGIONAL MATCHUPS BY GENDER ===")
print(summarize(["gender", "matchup"]))
log.append("\n=== REGIONAL MATCHUPS BY GENDER ===")
log.append(str(summarize(["gender", "matchup"])))

with open("data_analysis/prediction_regional.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(log))
print("Saved data_analysis/prediction_regional.txt")