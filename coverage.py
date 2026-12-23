import pandas as pd

data = pd.read_csv("data_analysis/prediction_data.csv")

for model in ["fie", "pr", "ts"]:

    missing = ~data[f"{model}_both_ranked"]
    tied = data[f"{model}_tied"]
    predictable = ~missing & ~tied

    print(f"\n=== {model.upper()} ===")

    print(f"Missing rankings: {missing.sum():,} "
          f"({missing.mean():.2%})")

    print(f"Tied rankings: {tied.sum():,} "
          f"({tied.mean():.2%})")

    print(f"Predictable bouts: {predictable.sum():,} "
          f"({predictable.mean():.2%})")