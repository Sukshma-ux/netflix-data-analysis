import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import os, json, warnings
warnings.filterwarnings('ignore')

OUTPUT = r"c:\IBM project\charts"
os.makedirs(OUTPUT, exist_ok=True)

# ── 1. LOAD ────────────────────────────────────────────────────────────────
df = pd.read_csv(r"c:\IBM project\netflix_custom_dataset_2000_records.csv")
df.columns = df.columns.str.strip().str.lstrip('\ufeff')

# ── 2. CLEAN ───────────────────────────────────────────────────────────────
before = len(df)
df.drop_duplicates(inplace=True)
df.dropna(subset=['title','type','country','release_year'], inplace=True)
df['release_year'] = pd.to_numeric(df['release_year'], errors='coerce')
df['rating']       = pd.to_numeric(df['rating'],       errors='coerce')
df['popularity_score'] = pd.to_numeric(df['popularity_score'], errors='coerce')
df['revenue']      = pd.to_numeric(df['revenue'],      errors='coerce')
after = len(df)

# ── 3. STATISTICS ──────────────────────────────────────────────────────────
stats = {
    "total_records":   int(before),
    "clean_records":   int(after),
    "removed_rows":    int(before - after),
    "movies":          int((df['type']=='Movie').sum()),
    "tv_shows":        int((df['type']=='TV Show').sum()),
    "countries":       int(df['country'].nunique()),
    "languages":       int(df['language'].nunique()),
    "year_min":        int(df['release_year'].min()),
    "year_max":        int(df['release_year'].max()),
    "avg_rating":      round(float(df['rating'].mean()), 2),
    "median_rating":   round(float(df['rating'].median()), 2),
    "avg_popularity":  round(float(df['popularity_score'].mean()), 2),
    "total_revenue_M": round(float(df['revenue'].sum() / 1e6), 2),
    "avg_revenue":     round(float(df['revenue'].mean()), 2),
}

# ── COLOUR PALETTE ─────────────────────────────────────────────────────────
RED   = '#E50914'
DARK  = '#141414'
GRAY  = '#564d4d'
LIGHT = '#f5f5f5'
GOLD  = '#f5a623'
BLUE  = '#3b82f6'
GREEN = '#22c55e'

PALETTE = [RED, GOLD, BLUE, GREEN, '#a855f7', '#f97316', '#06b6d4', '#ec4899',
           '#84cc16', '#14b8a6']

def save(fig, name):
    fig.savefig(os.path.join(OUTPUT, name), dpi=130, bbox_inches='tight',
                facecolor=fig.get_facecolor())
    plt.close(fig)

# ── CHART 1 : Content Type (Donut) ────────────────────────────────────────
type_counts = df['type'].value_counts()
fig, ax = plt.subplots(figsize=(5,5), facecolor=DARK)
wedges, texts, autos = ax.pie(
    type_counts, labels=type_counts.index, autopct='%1.1f%%',
    colors=[RED, GOLD], startangle=90,
    wedgeprops=dict(width=0.55, edgecolor=DARK),
    textprops=dict(color='white', fontsize=12))
ax.set_title('Content Type Split', color='white', fontsize=14, pad=12)
save(fig, 'chart1_type_donut.png')

# ── CHART 2 : Top 10 Countries ────────────────────────────────────────────
top_countries = df['country'].value_counts().head(10)
fig, ax = plt.subplots(figsize=(8,5), facecolor=DARK)
ax.set_facecolor(DARK)
bars = ax.barh(top_countries.index[::-1], top_countries.values[::-1],
               color=RED, edgecolor='none')
for bar in bars:
    ax.text(bar.get_width() + 3, bar.get_y() + bar.get_height()/2,
            str(int(bar.get_width())), va='center', color='white', fontsize=9)
ax.set_xlabel('Number of Titles', color='white')
ax.set_title('Top 10 Countries by Content Volume', color='white', fontsize=13)
ax.tick_params(colors='white'); ax.spines[:].set_visible(False)
save(fig, 'chart2_top_countries.png')

# ── CHART 3 : Content Over Years ──────────────────────────────────────────
yearly = df.groupby(['release_year','type']).size().unstack(fill_value=0)
fig, ax = plt.subplots(figsize=(10,4), facecolor=DARK)
ax.set_facecolor(DARK)
if 'Movie' in yearly.columns:
    ax.plot(yearly.index, yearly['Movie'], color=RED,  lw=2, label='Movie')
if 'TV Show' in yearly.columns:
    ax.plot(yearly.index, yearly['TV Show'], color=GOLD, lw=2, label='TV Show')
ax.set_title('Titles Released Per Year', color='white', fontsize=13)
ax.set_xlabel('Year', color='white'); ax.set_ylabel('Count', color='white')
ax.tick_params(colors='white'); ax.spines[:].set_visible(False)
ax.legend(facecolor=DARK, labelcolor='white')
save(fig, 'chart3_yearly_trend.png')

# ── CHART 4 : Rating Distribution ─────────────────────────────────────────
fig, ax = plt.subplots(figsize=(8,4), facecolor=DARK)
ax.set_facecolor(DARK)
ax.hist(df['rating'].dropna(), bins=20, color=RED, edgecolor=DARK, alpha=0.9)
ax.axvline(df['rating'].mean(), color=GOLD, lw=2, linestyle='--', label=f"Mean {stats['avg_rating']}")
ax.set_title('Rating Distribution', color='white', fontsize=13)
ax.set_xlabel('Rating', color='white'); ax.set_ylabel('Count', color='white')
ax.tick_params(colors='white'); ax.spines[:].set_visible(False)
ax.legend(facecolor=DARK, labelcolor='white')
save(fig, 'chart4_rating_dist.png')

# ── CHART 5 : Top 10 Languages ────────────────────────────────────────────
top_lang = df['language'].value_counts().head(10)
fig, ax = plt.subplots(figsize=(7,5), facecolor=DARK)
ax.set_facecolor(DARK)
ax.bar(top_lang.index, top_lang.values, color=PALETTE[:10], edgecolor='none')
ax.set_title('Top 10 Languages', color='white', fontsize=13)
ax.set_xlabel('Language', color='white'); ax.set_ylabel('Count', color='white')
ax.tick_params(axis='x', rotation=30, colors='white')
ax.tick_params(axis='y', colors='white')
ax.spines[:].set_visible(False)
save(fig, 'chart5_languages.png')

# ── CHART 6 : Subscription Plan Revenue ──────────────────────────────────
plan_rev = df.groupby('subscription_plan')['revenue'].sum().sort_values(ascending=False)
fig, ax = plt.subplots(figsize=(7,4), facecolor=DARK)
ax.set_facecolor(DARK)
colors_plan = [RED, GOLD, BLUE, GREEN][:len(plan_rev)]
ax.bar(plan_rev.index, plan_rev.values / 1e6, color=colors_plan, edgecolor='none')
ax.set_title('Total Revenue by Subscription Plan ($M)', color='white', fontsize=13)
ax.set_xlabel('Plan', color='white'); ax.set_ylabel('Revenue ($M)', color='white')
ax.tick_params(colors='white'); ax.spines[:].set_visible(False)
save(fig, 'chart6_plan_revenue.png')

# ── CHART 7 : Popularity vs Revenue Scatter ───────────────────────────────
fig, ax = plt.subplots(figsize=(8,5), facecolor=DARK)
ax.set_facecolor(DARK)
scatter = ax.scatter(df['popularity_score'], df['revenue']/1e6,
                     alpha=0.4, s=15, c=df['rating'], cmap='RdYlGn', vmin=1, vmax=5)
cbar = plt.colorbar(scatter, ax=ax)
cbar.ax.yaxis.set_tick_params(color='white')
plt.setp(cbar.ax.yaxis.get_ticklabels(), color='white')
cbar.set_label('Rating', color='white')
ax.set_title('Popularity Score vs Revenue', color='white', fontsize=13)
ax.set_xlabel('Popularity Score', color='white'); ax.set_ylabel('Revenue ($M)', color='white')
ax.tick_params(colors='white'); ax.spines[:].set_visible(False)
save(fig, 'chart7_scatter.png')

# ── CHART 8 : Avg Rating by Country (Top 10) ────────────────────────────
avg_rat_country = (df.groupby('country')['rating']
                     .agg(['mean','count'])
                     .query('count >= 10')
                     .sort_values('mean', ascending=False)
                     .head(10))
fig, ax = plt.subplots(figsize=(8,5), facecolor=DARK)
ax.set_facecolor(DARK)
ax.barh(avg_rat_country.index[::-1], avg_rat_country['mean'][::-1],
        color=GOLD, edgecolor='none')
ax.set_title('Avg Rating by Country (min 10 titles)', color='white', fontsize=13)
ax.set_xlabel('Average Rating', color='white')
ax.tick_params(colors='white'); ax.spines[:].set_visible(False)
save(fig, 'chart8_avg_rating_country.png')

# ── SAVE STATS JSON ────────────────────────────────────────────────────────
# Extra tables for the HTML
top_countries_dict  = top_countries.to_dict()
plan_rev_dict       = {k: round(v/1e6, 2) for k,v in plan_rev.items()}
top_lang_dict       = top_lang.to_dict()
avg_rat_dict        = {k: round(v,2) for k,v in avg_rat_country['mean'].items()}

result = {
    "stats": stats,
    "top_countries": top_countries_dict,
    "plan_revenue_M": plan_rev_dict,
    "top_languages": top_lang_dict,
    "avg_rating_country": avg_rat_dict,
}

with open(r"c:\IBM project\analysis_results.json", "w") as f:
    json.dump(result, f, indent=2)

print("Analysis complete.")
print(json.dumps(stats, indent=2))
