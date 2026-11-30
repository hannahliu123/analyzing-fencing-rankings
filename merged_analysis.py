from scipy.stats import spearmanr
import pandas as pd
import matplotlib.pyplot as plt

merged_df = pd.read_csv('data_analysis/merged_rankings.csv')

region_colors = {
    'Europe':            '#4575b4',
    'Asia':              '#d73027',
    'Americas':          '#1a9850',
    'Africa/Middle East':'#fdae61',
    'Other':             '#bababa',
}

plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Arial']

def make_scatter(ax, df, lim, title, rank, rank_name, label_these, use_region, legend=1):
    if use_region==1:   # based on region
        df = df.copy()
        for region, group in df.groupby('region'):
            ax.scatter(
                group['fie_rank_common'], group[rank],
                alpha=0.5, s=20, color=region_colors[region], label=region
            )
    else:
        ax.scatter(
            df['fie_rank_common'], df[rank],
            alpha=0.5, s=20, color='steelblue'
        )

    ax.plot([1, lim-lim/150], [1, lim-lim/150],   # diagonal line
            color='red', linestyle='--', linewidth=1, alpha=0.7, label='Perfect agreement')
    
    for _, row in df.iterrows():
        name = row['name']
        if name in label_these:
            last_name = name.split()[0]
            if last_name == "DI": last_name = "DI CARLO"    # heh shhh
            if (last_name == "BOUAJINA" or last_name == "KIKUCHI") and rank_name == "TrueSkill": continue    # shhh
            horz = lim/60
            vert = lim/90
            if last_name == "WEI" and rank_name == "TrueSkill": 
                horz /= 1.25
                vert *= 3
            ax.annotate(
                last_name,
                xy=(row['fie_rank_common'], row[rank]),
                xytext=(row['fie_rank_common'] + horz, row[rank] - vert),
                fontsize=14, alpha=0.8, 
                fontweight='bold'
            )
    
    ax.set_xlim(-lim/100, lim)
    ax.set_ylim(-lim/100, lim)
    ax.set_xlabel('Official FIE Rank', fontsize=20)
    ax.set_ylabel(f'{rank_name} Rank', fontsize=20)
    ax.set_title(title, fontsize=22, fontweight='bold')
    ax.tick_params(axis='both', which='major', labelsize=14)
    if legend==1:
        ax.legend(loc='lower right', fontsize=14)
    elif legend==0: 
        ax.text(0.65, 0.19, 'Note: Smaller rank\nvalues indicate\nstronger skill\nEx. Rank #1 = Best',
            transform=ax.transAxes, fontsize=14, color='gray', style='italic', ha='left', va='top',
            bbox=dict(boxstyle='round,pad=0.5', facecolor='white', edgecolor='lightgray')
        )
    
    ax.grid(alpha=0.2)
    print(f"Finished plotting {len(df)} fencers with {rank_name}")


# Create scatterplot from merged_rankings.csv -----------------------------------------
sabre_2025 = merged_df[
    (merged_df['weapon'] == 'Sabre') &
    (merged_df['category'] == 'Senior') &
    (merged_df['fie_season'] == '2024/2025')
].copy()
womens = sabre_2025[sabre_2025['gender'] == 'Womens'].copy()
mens = sabre_2025[sabre_2025['gender'] == 'Mens'].copy()


# Decide who to do case studies on
# pr_or_ts = 'ts_rank_3sigma_common'     # pagerank_rank_common or ts_rank_3sigma_common
# diff = 'ts_rank_diff_common'      # pr_rank_diff_common or ts_rank_diff_common
# abs = 'abs_ts_rank_diff_common'     # abs_pr_rank_diff_common or abs_ts_rank_diff_common
# womens_notable = womens[ # ((womens['name']=="DI CARLO Alessia") | (womens['name']=="KIKUCHI Kokona")) |
#     (((womens[pr_or_ts] <= 100) | (womens['fie_rank_common'] <= 100)) & (womens[abs] >= 50))
# ].sort_values(abs, ascending=False)
# mens_notable = mens[ # (mens['name'] == "XU Haojun") |
#     (((mens[pr_or_ts] <= 150) | (mens['fie_rank_common'] <= 150)) & (mens[abs] >= 50))
# ].sort_values(abs, ascending=False)
# print("\n=== WOMENS SABRE SENIOR 2024/2025 — Top 64 Notable Divergences ===")
# print(womens_notable[['name', pr_or_ts, 'fie_rank_common', diff, abs]].to_string(index=False))
# print("\n=== MENS SABRE SENIOR 2024/2025 — Top 64 Notable Divergences ===")
# print(mens_notable[['name', pr_or_ts, 'fie_rank_common', diff, abs]].to_string(index=False))

womens_labels = [
    'BOUAJINA Aicha', 'REZGUI Yesmine', 'ELDOKSH Renad ',   # way far up
    'KEHLI Zohra Nora', 'BENADOUDA Chaima ', 'HAFEZ Nada', 'HEGAZY Alanoud', 'CARVALHO Isabela',
    'WEI Jiayi', 'KIKUCHI Kokona', 'DI CARLO Alessia']
mens_labels = [
    'BOUNABI Akram', 'SAAD Youcef Abdelaziz',  # way far up
    'ZEA Gibran', 'ROMERO Eliecer', 'AMER Mohamed', 'AKINYOSOYE Oluwafolayemi',
    "D'ARMIENTO Francesco", 'XU Haojun', 'TSUBO Hayato']

womens_labels_poster = [
    'BOUAJINA Aicha', 'REZGUI Yesmine', 'ELDOKSH Renad ',   # way far up
    'KEHLI Zohra Nora', 'HAFEZ Nada', 'HEGAZY Alanoud', 'CARVALHO Isabela',
    'WEI Jiayi', 'KIKUCHI Kokona', 'DI CARLO Alessia']
mens_labels_poster = [
    'BOUNABI Akram', 'SAAD Youcef Abdelaziz',  # way far up
    'ZEA Gibran', 'AMER Mohamed', 'AKINYOSOYE Oluwafolayemi',
    "D'ARMIENTO Francesco", 'XU Haojun']


# Country-coded Scatterplot PageRank
# fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 7))
# make_scatter(ax1, womens, 450, 'Womens Sabre Senior 2024/2025', 'pagerank_rank_common', 'PageRank', womens_labels, 1)
# make_scatter(ax2, mens, 650, 'Mens Sabre Senior 2024/2025', 'pagerank_rank_common', 'PageRank', mens_labels, 1)
# fig.suptitle('PageRank vs FIE Rankings by Region — Sabre Senior 2024/2025',
#              fontsize=18, fontweight='bold', y=1.01)
# fig.text(0.5, 0.95, "Note: Smaller rank values indicate stronger skill. Ex. Rank #1 = Best", 
#          fontsize=13, color='gray', ha='center', va='center')
# plt.savefig('data_analysis/merged_pr_scatter_sabre_2025_regional.png', dpi=300, bbox_inches='tight')

# Country-coded Scatterplot PageRank for Poster
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 7))
make_scatter(ax1, womens, 450, 'Womens Sabre Senior 2024/2025', 'pagerank_rank_common', 'PageRank', womens_labels_poster, 1)
make_scatter(ax2, mens, 650, 'Mens Sabre Senior 2024/2025', 'pagerank_rank_common', 'PageRank', mens_labels_poster, 1, 0)
plt.savefig('data_analysis/pr_scatter_sabre_2025_regional.png', dpi=300, bbox_inches='tight')

# Country-coded Scatterplot TrueSkill
# fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 7))
# make_scatter(ax1, womens, 450, 'Womens Sabre Senior 2024/2025', 'ts_rank_3sigma_common', 'TrueSkill', womens_labels, 1)
# make_scatter(ax2, mens, 650, 'Mens Sabre Senior 2024/2025', 'ts_rank_3sigma_common', 'TrueSkill', mens_labels, 1)
# fig.suptitle('TrueSkill vs FIE Rankings by Region — Sabre Senior 2024/2025',
#              fontsize=18, fontweight='bold', y=1.01)
# fig.text(0.5, 0.95, "Note: Smaller rank values indicate stronger skill. Ex. Rank #1 = Best", 
#          fontsize=13, color='gray', ha='center', va='center')
# plt.savefig('data_analysis/merged_ts_scatter_sabre_2025_regional.png', dpi=300, bbox_inches='tight')

# Country-coded Scatterplot TrueSkill for Poster
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 7))
make_scatter(ax1, womens, 450, 'Womens Sabre Senior 2024/2025', 'ts_rank_3sigma_common', 'TrueSkill', womens_labels_poster, 1, -1)
make_scatter(ax2, mens, 650, 'Mens Sabre Senior 2024/2025', 'ts_rank_3sigma_common', 'TrueSkill', mens_labels_poster, 1, -1)
plt.savefig('data_analysis/ts_scatter_sabre_2025_regional.png', dpi=300, bbox_inches='tight')
