import pandas as pd
from scipy.stats import binomtest

models = ["fie", "pr", "ts"]
correct_cols = [f"{model}_correct" for model in models]     # contans True, False, or missing values
data = pd.read_csv("data_analysis/prediction_data.csv", dtype={col: "boolean" for col in correct_cols})
common = data.dropna(subset=correct_cols)   # some model can't make a prediction

# prediction accuracy by division
summary = common.groupby(["gender", "weapon"]).agg(
    bouts=("fie_correct", "size"),
    fie_acc=("fie_correct", "mean"),
    pr_acc=("pr_correct", "mean"),
    ts_acc=("ts_correct", "mean")
)
summary["pr_diff"] = summary["pr_acc"] - summary["fie_acc"]
summary["ts_diff"] = summary["ts_acc"] - summary["fie_acc"]

print("\n=== PREDICTION ACCURACY BY DIVISION ===")
print(summary.round(4))


# Exact McNemar test
def mcnemar_test(df, model):
    fie = df["fie_correct"]
    alternative = df[f"{model}_correct"]

    a = (fie & alternative).sum()
    b = (fie & ~alternative).sum()
    c = (~fie & alternative).sum()
    d = (~fie & ~alternative).sum()

    if b + c == 0:
        p_value = 1.0
    else:
        p_value = binomtest(
            b,
            n=b + c,
            p=0.5,
            alternative="two-sided"
        ).pvalue

    print(f"\n=== FIE vs {model.upper()} ===")
    print(f"Both correct:      {a:,}")
    print(f"Only FIE correct:  {b:,}")
    print(f"Only {model.upper()} correct:   {c:,}")
    print(f"Both incorrect:    {d:,}")
    print(f"Discordant bouts:  {b + c:,}")
    print(f"Net improvement:   {c - b:,} bouts")
    print(f"Accuracy increase: {(c - b) / len(df):+.2%}")
    print(f"McNemar p-value:    {p_value:.6e}")


mcnemar_test(common, "pr")
mcnemar_test(common, "ts")