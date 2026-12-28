## Project Overview - Hannah Liu

Analysis of international fencing rankings using PageRank and TrueSkill ranking models.

## Scripts

### Data Collection & Processing
- `main.py` — collects international fencing competition results and fencer data from the FIE website
- `add_category_to_bouts.py` — adds age category column to bout data
- `combine_fie_data.py` — combines FIE rankings across divisions and seasons into a single file
- `collect_zonal_points.py` — collects detailed FIE ranking points, including zonal championship points
- `merge_rankings.py` — merges rankings for fencers appearing in all three ranking systems into a single file and calculates common-population ranks and rank discrepancies

### Ranking Models  
- `pagerank.py` — builds PageRank rankings per season/division
- `trueskill_model.py` — builds TrueSkill rankings per season/division
- `sensitivity.py` — evaluates PageRank sensitivity to alternative pool-bout weights and damping factors

### Ranking Correlations and Regional Divergences
- `merged_spearman.py` — computes Spearman correlation between ranking models using merged dataset
- `merged_analysis.py` — generates regional ranking comparison scatterplots
- `welch_gameshowell_region_analysis.py` — evaluates regional differences using Welch's ANOVA and Games-Howell post-hoc tests

### Predictive Analysis
- `prediction_data.py` — prepares data for prediction tests with all three models evaluated simultaneously
- `prediction_analysis.py` — calculates primary predictive accuracy and performs exact McNemar tests
- `coverage.py` — identifies missing rankings and tied predictions
- `prediction_bootstrap.py` — conducts 10,000 fencer-level bootstrap iterations and estimates confidence intervals for predictive improvements
- `prediction_expanded.py` — evaluates predictive performance on an expanded sample and computes bootstrap confidence intervals
- `prediction_regional_analysis.py` — compares predictive accuracy across geographic matchups

### Zonal Championship Analysis
- `zonal_sensitivity.py` — reconstructs FIE rankings under alternative zonal point weights
- `zonal_percentage_comparison.py` — calculates the proportion of FIE points earned from zonal championships among top-70 fencers
- `zonal_sensitivity_plot.py` — creates 4 lines graphs visualizing regional ranking gaps under varying zonal point weights

### Competitive Participation Analysis
- `participation_analysis.py` — calculates regional participation statistics and constructs the regression dataset
- `participation_regression.py` — estimates OLS regressions using tournament participation, bout counts, and FIE rank position with HC3 robust standard errors

## Output
The `data_analysis/` folder contains summary tables, figures, and analysis outputs used in the paper.

## Data
Raw bout data was collected using the fie-fencing-dataset scraper 
(amichaelsen, 2021): https://github.com/amichaelsen/fie-fencing-dataset 
with a few edits.
Processed data files are available in `data_analysis/`.

## Requirements
```bash
pip install pandas numpy networkx trueskill scipy matplotlib statsmodels requests beautifulsoup4 lxml progress
```

## Questions
If you have any questions about this project, feel free to reach out to me through email.
