import pandas as pd
import numpy as np

correct_cols = ["fie_correct", "pr_correct", "ts_correct"]
data = pd.read_csv("data_analysis/prediction_data.csv", dtype={col: "boolean" for col in correct_cols})
common = data.dropna(subset=correct_cols).copy()

# identify unique fencers across both participant columns
all_ids = pd.concat(
    [common["fencer_ID"], common["opp_ID"]],
    ignore_index=True
)
codes, unique_fencers = pd.factorize(all_ids)

n_fencers = len(unique_fencers)
n_bouts = len(common)

fencer_indices = codes[:n_bouts]
opp_indices = codes[n_bouts:]

# calculate paired prediction differences for each bout
fie = common["fie_correct"].astype(int).to_numpy()
pr = common["pr_correct"].astype(int).to_numpy()
ts = common["ts_correct"].astype(int).to_numpy()

pr_diff = pr - fie      # positive indicates model is better predictor (higher accuracy over fie)
ts_diff = ts - fie

# bootstrap settings
B = 10000
rng = np.random.default_rng(42)

pr_boot = []
ts_boot = []

# --------------------------- run B bootstrap iterations --------------------------------
for i in range(B):
    # randomly sample n_fencers athletes with replacement
    sampled = rng.integers(
        0, n_fencers, size=n_fencers
    )

    # count # times each athlete was picked
    multiplicities = np.bincount(
        sampled, minlength=n_fencers
    )

    # account for fencers appearing as fencer or opponent
    weights = (
        multiplicities[fencer_indices] *
        multiplicities[opp_indices]
    )

    total_weight = weights.sum()
    if total_weight == 0: continue

    # calculate WEIGHTED accuracy differences
    pr_boot.append(
        np.sum(weights * pr_diff) / total_weight
    )
    ts_boot.append(
        np.sum(weights * ts_diff) / total_weight
    )

    if (i + 1) % 1000 == 0: print(f"Completed {i + 1} iterations")


# results :)))
def summarize(model, observed_diff, bootstrap_diffs):
    lower, upper = np.percentile(
        bootstrap_diffs, [2.5, 97.5]
    )

    print(f"\n=== FIE vs {model} ===")
    print(f"Observed improvement: {observed_diff * 100:+.3f} pp")
    print(f"Bootstrap mean: {np.mean(bootstrap_diffs) * 100:+.3f} pp")
    print(f"Bootstrap SE: {np.std(bootstrap_diffs, ddof=1) * 100:.3f} pp")
    print(f"95% CI: [{lower * 100:+.3f}, {upper * 100:+.3f}] pp")


print("\n=== BOOTSTRAP SUMMARY ===")
print(f"Unique fencers: {n_fencers:,}")
print(f"Common sample bouts: {n_bouts:,}")
print(f"Valid bootstrap iterations: {len(pr_boot):,}")

summarize("PageRank", pr_diff.mean(), pr_boot)
summarize("TrueSkill", ts_diff.mean(), ts_boot)

pd.DataFrame({
    "pr_diff": pr_boot, "ts_diff": ts_boot
}).to_csv("data_analysis/prediction_bootstrap.csv", index=False)
print("Saved data_analysis/prediction_bootstrap.csv")