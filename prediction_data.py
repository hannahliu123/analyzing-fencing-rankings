import pandas as pd

# Load rankings for all three systems
fie_df = pd.read_csv("data_analysis/all_fie_rankings.csv")
pr_df = pd.read_csv("data_analysis/all_pagerank_rankings.csv")
ts_df = pd.read_csv("data_analysis/all_trueskill_rankings.csv")

groups = ["season", "weapon", "gender", "category"]

pr_df["pagerank_rank"] = (
    pr_df.groupby(groups)["pagerank_score"]
    .rank(method="min", ascending=False)
)

ts_df["ts_rank_3sigma"] = (
    ts_df.groupby(groups)["ts_score_3sigma"]
    .rank(method="min", ascending=False)
)

divisions = [
    ("Foil", "Womens", "Jun_25_2026", "all_womens_foil"),
    ("Epee", "Womens", "Jun_27_2026", "all_womens_epee"),
    ("Sabre", "Womens", "Jun_26_2026", "all_womens_sabre"),
    ("Sabre", "Mens", "Jun_28_2026", "all_mens_sabre"),
    ("Epee", "Mens", "Jun_29_2026", "all_mens_epee"),
    ("Foil", "Mens", "Jun_30_2026", "all_mens_foil")
]

season_pairs = [
    (2022, 2023),
    (2023, 2024),
    (2024, 2025)
]

models = ["fie", "pr", "ts"]

def get_rankings(df, season, weapon, gender, rank_col):
    subset = df[
        (df["season"].astype(str) == str(season)) &
        (df["weapon"] == weapon) &
        (df["gender"] == gender) &
        (df["category"] == "Senior")
    ]

    return subset.set_index("id")[rank_col].to_dict()


# Generate prediction records
records = []
invalid_bouts = 0

for weapon, gender, date, div in divisions:
    path = f"output/{date}/{div}_bout_data_{date}.csv"
    bout_df = pd.read_csv(path)
    print(f"Processing {gender} {weapon}...")

    for sx, sx1 in season_pairs:
        rankings = {
            "fie": get_rankings(
                fie_df, f"{sx-1}/{sx}",
                weapon, gender, "fie_rank"
            ),
            "pr": get_rankings(
                pr_df, sx,
                weapon, gender, "pagerank_rank"
            ),
            "ts": get_rankings(
                ts_df, sx,
                weapon, gender, "ts_rank_3sigma"
            )
        }

        bouts = bout_df[
            (bout_df["season"] == sx1) &
            (bout_df["category"] == "Senior")
        ]

        for bout in bouts.itertuples():
            f_id = bout.fencer_ID
            o_id = bout.opp_ID
            winner_id = bout.winner_ID

            # make sure the bout has valid participants and a winner
            if (
                pd.isna(f_id) or pd.isna(o_id) or
                pd.isna(winner_id) or f_id == o_id or
                winner_id not in (f_id, o_id)
            ):
                invalid_bouts += 1
                continue

            record = {
                "weapon": weapon,
                "gender": gender,
                "train_season": sx,
                "test_season": sx1,
                "tournament_ID": bout.tournament_ID,
                "bout_type": bout.bout_type,
                "fencer_ID": f_id,
                "opp_ID": o_id,
                "winner_ID": winner_id
            }

            for model in models:
                f_rank = rankings[model].get(f_id)
                o_rank = rankings[model].get(o_id)

                record[f"{model}_fencer_rank"] = f_rank
                record[f"{model}_opp_rank"] = o_rank

                both_ranked = (
                    pd.notna(f_rank) and pd.notna(o_rank)
                )

                tied = both_ranked and f_rank == o_rank

                # Missing or tied ranks: no prediction
                if not both_ranked or tied:
                    prediction = None
                    correct = None
                else:
                    prediction = (
                        f_id if f_rank < o_rank else o_id
                    )
                    correct = prediction == winner_id

                record[f"{model}_both_ranked"] = both_ranked
                record[f"{model}_tied"] = tied
                record[f"{model}_prediction"] = prediction
                record[f"{model}_correct"] = correct

            records.append(record)


data = pd.DataFrame(records)
data["common_sample"] = data[["fie_correct", "pr_correct", "ts_correct"]].notna().all(axis=1)
data.to_csv("data_analysis/prediction_data.csv", index=False)
print("\nSaved data_analysis/prediction_data.csv")


common = data[data["common_sample"]]
print("\n=== PREDICTION SUMMARY ===")
print(f"Invalid bouts excluded: {invalid_bouts:,}")
print(f"Total valid bouts: {len(data):,}")
print(f"Common sample: {len(common):,}")
print(f"Common coverage: {len(common) / len(data):.2%}")

for model in models:
    coverage = data[f"{model}_correct"].notna().mean()
    accuracy = common[f"{model}_correct"].mean()

    print(f"\n{model.upper()}")
    print(f"Individual coverage: {coverage:.2%}")
    print(f"Common sample accuracy: {accuracy:.2%}")
