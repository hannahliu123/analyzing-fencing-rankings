import pandas as pd
import matplotlib.pyplot as plt

data = pd.read_csv("data_analysis/zonal_sensitivity.csv")

weights = [1.0, 0.75, 0.5, 0.25, 0.0]

# Same colors as merged_analysis.py
region_colors = {
    "Europe":             "#4575b4",
    "Asia":               "#d73027",
    "Americas":           "#1a9850",
    "Africa/Middle East": "#fdae61"
}

plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["font.sans-serif"] = ["Arial"]


def make_line_graph(ax, gender, model, model_rank):
    subset = data[data["gender"] == gender].copy()

    regional_gaps = []

    for w in weights:
        rank_col = f"fie_rank_{w}"

        subset["rank_diff"] = (
            subset[rank_col] - subset[model_rank]
        )

        regional = (
            subset[subset["region"] != "Other"]
            .groupby("region")["rank_diff"]
            .mean()
        )

        gaps = regional - regional.loc["Europe"]
        regional_gaps.append(gaps)

    gaps_df = pd.DataFrame(regional_gaps, index=weights)

    # Plot each non-European region
    for region in region_colors:
        if region == "Europe":
            continue

        ax.plot(
            gaps_df.index * 100,
            gaps_df[region],
            marker="o",
            markersize=5,
            linewidth=2,
            color=region_colors[region],
            label=region
        )

    # Europe is always zero by definition
    ax.axhline(
        y=0,
        color=region_colors["Europe"],
        linestyle="--",
        linewidth=1.5,
        label="Europe (reference)"
    )

    gender_label = "Men's" if gender == "Mens" else "Women's"

    ax.set_title(
        f"Senior {gender_label} Sabre ({model})",
        fontsize=19,
        fontweight="bold"
    )

    ax.set_xticks([100, 75, 50, 25, 0])
    ax.set_xticklabels(["100%", "75%", "50%", "25%", "0%"])
    ax.set_xlim(105, -5)
    if (gender == "Mens"): ax.set_ylim(-120, 20)
    else: ax.set_ylim(-80, 20)

    ax.tick_params(axis="both", labelsize=15)
    ax.grid(axis="y", alpha=0.3)


# Create four-panel figure
fig, axes = plt.subplots(
    2, 2, figsize=(13, 9),
    sharex=True, sharey="row"
)

make_line_graph(axes[0, 0], "Mens", "PageRank", "pr_rank_mid")
make_line_graph(axes[0, 1], "Mens", "TrueSkill", "ts_rank_mid")
make_line_graph(axes[1, 0], "Womens", "PageRank", "pr_rank_mid")
make_line_graph(axes[1, 1], "Womens", "TrueSkill", "ts_rank_mid")

# Axis labels
for ax in axes[1, :]:
    ax.set_xlabel("Zonal Points Retained", fontsize=17)
for ax in axes[:, 0]:
    ax.set_ylabel("Regional Gap Relative to Europe", fontsize=17)

# Shared legend
handles, labels = axes[0, 0].get_legend_handles_labels()

fig.legend(
    handles, labels,
    loc="lower center",
    bbox_to_anchor=(0.5, 0.01),
    ncol=4,
    fontsize=16
)

plt.tight_layout(rect=[0, 0.06, 1, 1])

plt.savefig("data_analysis/zonal_sensitivity.png", dpi=300, bbox_inches="tight")
print("Saved zonal_sensitivity.png under data_analysis/")