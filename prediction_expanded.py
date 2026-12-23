import pandas as pd
import numpy as np

data = pd.read_csv("data_analysis/prediction_data.csv")
models = ["fie", "pr", "ts"]

# expanded prediction rule (at least one fencer ranked)
for model in models:
    f_rank = data[f"{model}_fencer_rank"].fillna(np.inf)
    o_rank = data[f"{model}_opp_rank"].fillna(np.inf)

    correct = (
        ((f_rank < o_rank) &
         (data["fencer_ID"] == data["winner_ID"])) |
        ((o_rank < f_rank) &
         (data["opp_ID"] == data["winner_ID"]))
    )

    data[f"{model}_expanded_correct"] = (
        correct.astype("boolean").where(f_rank != o_rank)   # equal ranks or two missing ranks remain unpredictable
    )

expanded_cols = [f"{model}_expanded_correct" for model in models]

expanded = data.dropna(subset=expanded_cols)
print("\n=== EXPANDED PREDICTION SAMPLE ===")
print(f"Bouts: {len(expanded):,}")
print(f"Coverage: {len(expanded) / len(data):.2%}")

for model in models:
    accuracy = expanded[f"{model}_expanded_correct"].mean()
    diff = accuracy - expanded["fie_expanded_correct"].mean()

    print(f"\n{model.upper()}")
    print(f"Accuracy: {accuracy:.3%}")
    print(f"Improvement: {diff * 100:+.3f} pp")

# evaluate only newly included bouts
new_bouts = expanded[~expanded["common_sample"]]
print(f"\nNewly included bouts: {len(new_bouts):,}")
print(new_bouts[expanded_cols].mean())


# ------------------------- bootstrap for expanded prediction sample ---------------------------
B = 10000
rng = np.random.default_rng(42)

all_ids = pd.concat([expanded["fencer_ID"], expanded["opp_ID"]], ignore_index=True)
codes, unique_fencers = pd.factorize(all_ids)

n_fencers = len(unique_fencers)
n_bouts = len(expanded)

fencer_indices = codes[:n_bouts]
opp_indices = codes[n_bouts:]

fie = expanded["fie_expanded_correct"].astype(int).to_numpy()
pr = expanded["pr_expanded_correct"].astype(int).to_numpy()
ts = expanded["ts_expanded_correct"].astype(int).to_numpy()

pr_diff = pr - fie
ts_diff = ts - fie

pr_boot = []
ts_boot = []

for i in range(B):
    sampled = rng.integers(0, n_fencers, size=n_fencers)

    multiplicities = np.bincount(
        sampled, minlength=n_fencers
    )

    weights = (
        multiplicities[fencer_indices] *
        multiplicities[opp_indices]
    )

    total_weight = weights.sum()

    if total_weight == 0: continue

    pr_boot.append(np.sum(weights * pr_diff) / total_weight)

    ts_boot.append(np.sum(weights * ts_diff) / total_weight)

    if (i + 1) % 1000 == 0: print(f"Completed {i + 1} iterations")


def summarize(model, observed_diff, bootstrap_diffs):
    lower, upper = np.percentile(
        bootstrap_diffs, [2.5, 97.5]
    )

    print(f"\n=== FIE vs {model} ===")
    print(f"Observed improvement: {observed_diff * 100:+.3f} pp")
    print(f"Bootstrap mean: {np.mean(bootstrap_diffs) * 100:+.3f} pp")
    print(f"Bootstrap SE: {np.std(bootstrap_diffs, ddof=1) * 100:.3f} pp")
    print(f"95% CI: [{lower * 100:+.3f}, {upper * 100:+.3f}] pp")


print("\n=== EXPANDED SAMPLE BOOTSTRAP SUMMARY ===")
print(f"Unique fencers: {n_fencers:,}")
print(f"Evaluated bouts: {n_bouts:,}")
print(f"Valid iterations: {len(pr_boot):,}")

summarize("PageRank", pr_diff.mean(), pr_boot)
summarize("TrueSkill", ts_diff.mean(), ts_boot)

pd.DataFrame({
    "pr_diff": pr_boot,
    "ts_diff": ts_boot
}).to_csv("data_analysis/prediction_expanded_bootstrap.csv", index=False)
print("Saved data_analysis/prediction_expanded_bootstrap.csv")