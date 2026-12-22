from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

SEASON = 2025
FIE_SEASON = "2024/2025"

DIVISIONS = [
    ("Mens", "Jun_28_2026", "all_mens_sabre"),
    ("Womens", "Jun_26_2026", "all_womens_sabre"),
]

REGIONS = ["Africa/Middle East", "Americas", "Asia", "Europe"]
METRICS = {
    "n_tournaments": "Tournaments",
    "n_bouts": "Bouts",
    "n_opponents": "Distinct opponents",
}
OUTPUT = Path("data_analysis")


def calculate_participation(bouts):
    columns = ["fencer_ID", "opp_ID", "tournament_ID"]
    if bouts[columns].isna().any().any():
        raise ValueError("Missing fencer or tournament IDs in the bout data.")

    # A bout between A and B contributes one observation to A...
    left = bouts[columns].rename(columns={
        "fencer_ID": "id",
        "opp_ID": "opponent_id",
    })

    # ...and one observation to B.
    right = bouts[columns].rename(columns={
        "opp_ID": "id",
        "fencer_ID": "opponent_id",
    })

    appearances = pd.concat([left, right], ignore_index=True)

    participation = (
        appearances.groupby("id")
        .agg(
            n_tournaments=("tournament_ID", "nunique"),
            n_bouts=("opponent_id", "size"),
            n_opponents=("opponent_id", "nunique"),
        )
        .reset_index()
    )

    # Every original bout contributes exactly two appearances.
    assert participation["n_bouts"].sum() == 2 * len(bouts)
    return participation


def build_dataset(rankings):
    datasets = []

    for gender, date, division in DIVISIONS:
        path = Path("output") / date / f"{division}_bout_data_{date}.csv"
        bouts = pd.read_csv(path)

        bouts = bouts[
            (bouts["season"] == SEASON)
            & (bouts["category"] == "Senior")
        ].copy()

        # Count ALL recorded bouts, including against unranked opponents.
        participation = calculate_participation(bouts)

        division_rankings = rankings[
            (rankings["fie_season"] == FIE_SEASON)
            & (rankings["category"] == "Senior")
            & (rankings["weapon"] == "Sabre")
            & (rankings["gender"] == gender)
            & (rankings["region"].isin(REGIONS))
        ].copy()

        # Keep the same cohort as the regional ANOVA.
        merged = division_rankings.merge(
            participation, on="id", how="left", validate="one_to_one"
        )

        if merged[list(METRICS)].isna().any().any():
            missing_ids = merged.loc[
                merged["n_bouts"].isna(), "id"
            ].tolist()
            raise ValueError(
                f"{gender}: ranked fencers with no matching bouts: {missing_ids}"
            )

        print(f"{gender}: {len(bouts):,} recorded bouts; "
              f"{len(merged):,} fencers in the analysis.")
        datasets.append(merged)

    return pd.concat(datasets, ignore_index=True)


def summarize_participation(data):
    summaries = []

    for metric in METRICS:
        summary = (
            data.groupby(["gender", "region"])[metric]
            .agg(
                count="count",
                mean="mean",
                median="median",
                q1=lambda x: x.quantile(0.25),
                q3=lambda x: x.quantile(0.75),
                std="std",
                min="min",
                max="max",
            )
            .reset_index()
        )
        summary.insert(2, "metric", metric)
        summaries.append(summary)

    return pd.concat(summaries, ignore_index=True)


def plot_participation(data):
    fig, axes = plt.subplots(3, 2, figsize=(12, 10))
    labels = ["Africa/ME", "Americas", "Asia", "Europe"]

    for row, (metric, label) in enumerate(METRICS.items()):
        for col, (gender, _, _) in enumerate(DIVISIONS):
            ax = axes[row, col]
            division = data[data["gender"] == gender]

            values = [
                division.loc[division["region"] == region, metric]
                for region in REGIONS
            ]

            ax.boxplot(values)
            ax.set_xticks(range(1, len(labels) + 1))
            ax.set_xticklabels(labels, rotation=15)
            ax.set_ylabel(label)
            if row == 0:
                ax.set_title("Men's Sabre" if gender == "Mens" else "Women's Sabre")
            ax.grid(axis="y", alpha=0.2)

    fig.suptitle("Observed participation by region — Senior Sabre 2024/2025")
    fig.tight_layout()
    fig.savefig(OUTPUT / "participation_boxplots.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


# generate participation data summary statistics

rankings = pd.read_csv(OUTPUT / "merged_rankings.csv")
data = build_dataset(rankings)
summary = summarize_participation(data)

data.to_csv(OUTPUT / "participation_data.csv", index=False)
summary.to_csv(OUTPUT / "participation_summary.csv", index=False)

for metric, label in METRICS.items():
    print(f"\n=== {label.upper()} BY REGION ===")
    table = summary[summary["metric"] == metric].drop(columns="metric")
    print(table.round(2).to_string(index=False))

plot_participation(data)
print("\nSaved participation_data.csv, participation_summary.csv, "
        "and participation_boxplots.png under data_analysis/.")
