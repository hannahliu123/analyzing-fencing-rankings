# ANOVA analysis on merged dataset (alternative to regression)

import pandas as pd
import statsmodels.api as sm
from statsmodels.formula.api import ols
from statsmodels.stats.multicomp import pairwise_tukeyhsd
from statsmodels.stats.oneway import anova_oneway

df = pd.read_csv('data_analysis/merged_rankings.csv')
log = []

df = df[
    (df["fie_season"] == "2024/2025")
    & (df["weapon"] == "Sabre")
    & (df["category"] == "Senior")
].copy()
# Remove invalid Vivian Lu profile
df = df[df["id"] != 61541].copy()
df = df[df["region"] != "Other"].copy()

# Recalculate common rankings
df["fie_rank_common"] = (
    df.groupby("gender")["fie_rank"]
    .rank(method="min", ascending=True)
)
df["pagerank_rank_common"] = (
    df.groupby("gender")["pagerank_score"]
    .rank(method="min", ascending=False)
)
df["ts_rank_3sigma_common"] = (
    df.groupby("gender")["ts_score_3sigma"]
    .rank(method="min", ascending=False)
)
df["pr_rank_diff_common"] = df["fie_rank_common"] - df["pagerank_rank_common"]
df["ts_rank_diff_common"] = df["fie_rank_common"] - df["ts_rank_3sigma_common"]
df = df[df["region"] != "Other"].copy()

def run_analysis(data, target_col, title):
    log.append("\n" + "=" * 80)
    log.append(title)
    print("\n" + title)
    log.append("=" * 80)

    # means by region (and cnt and stdev)
    region_summary = (
        data.groupby("region")[target_col]
        .agg(count="count", mean="mean", std="std")
        .reset_index()
        .sort_values("region")
    )
    log.append("\nRegion summary:")
    log.append(region_summary.to_string(index=False))

    # unequal variances: use welch's anova instead of regular anova
    welch = anova_oneway(
        data[target_col],
        groups=data["region"],
        use_var="unequal"
    )
    log.append("\nWelch's ANOVA:")
    log.append(f"p-value: {welch.pvalue:.6e}")
    print("\nWelch's ANOVA:")
    print(f"p-value: {welch.pvalue:.6e}")

    # unequal variances: use welch's games-howell post hoc test instead of tukey hsd
    games_howell = pairwise_tukeyhsd(
        endog=data[target_col],
        groups=data["region"],
        alpha=0.05,
        use_var="unequal"
    )
    table = games_howell.summary().data
    results = pd.DataFrame(table[1:], columns=table[0])
    results["p-adj"] = games_howell.pvalues
    log.append("\nGames-Howell post-hoc test:")
    log.append(results.to_string(index=False))
    print("\nGames-Howell post-hoc test:")
    print(results.to_string(index=False))

for gender in ["Mens", "Womens"]:
    data = df[df["gender"] == gender].copy()
    run_analysis(data, "pr_rank_diff_common", f"{gender} Sabre - PageRank vs FIE")
    run_analysis(data, "ts_rank_diff_common", f"{gender} Sabre - TrueSkill vs FIE")

# log everything
# with open("data_analysis/anova_tukey_results.txt", "w", encoding="utf-8") as f:
#     f.write("\n".join(log))
# print("Saved data_analysis/anova_tukey_results.txt")
with open("data_analysis/welch_gameshowell_results.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(log))
print("Saved data_analysis/welch_gameshowell_results.txt")