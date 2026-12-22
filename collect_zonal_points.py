import requests
import pandas as pd
from io import StringIO

base_url = "https://fie.org/athletes/detailed-ranking"

all_records = []

for gender, gender_code in [("Mens", "M"), ("Womens", "F")]:
    params = {
        "category": "S",
        "gender": gender_code,
        "season": 2025,
        "type": "I",
        "weapon": "S"
    }

    response = requests.get(base_url, params=params, timeout=30)
    response.raise_for_status()

    tables = pd.read_html(StringIO(response.text), header=0)

    df = next(
        table for table in tables
        if "Total points" in table.columns
    )

    # Identify the Zonal Championship columns
    zonal_cols = [
        col for col in df.columns
        if "(CHZ)" in str(col)
    ]

    assert len(zonal_cols) == 4

    # Blank cells indicate no points.
    # Parenthesized points are not counted in the official total.
    zonal_points = df[zonal_cols].replace(
        r"^\(.*\)$", 0, regex=True
    ).fillna(0)

    zonal_points = zonal_points.apply(pd.to_numeric)

    result = pd.DataFrame({
        "name": df["Name"],
        "country_code": df["Nat."],
        "gender": gender,
        "fie_rank": df["Rank"],
        "fie_score": df["Total points"],
        "zonal_points": zonal_points.sum(axis=1)
    })

    all_records.append(result)

    print(f"\n{gender}: {len(result)} fencers")
    print(zonal_cols)
    print(result.head(10).to_string(index=False))

combined = pd.concat(all_records, ignore_index=True)

combined.to_csv(
    "data_analysis/zonal_points.csv", index=False
)
print("Saved zonal_points.csv under data_analysis/")