import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import io, base64, json, warnings, re
warnings.filterwarnings('ignore')

# ── PALETTE ────────────────────────────────────────────────────────────────
DARK  = '#0d0d0d'
PANEL = '#141414'
RED   = '#E50914'
GOLD  = '#f5a623'
BLUE  = '#3b82f6'
GREEN = '#22c55e'
PURP  = '#a855f7'
TEAL  = '#14b8a6'
ORNG  = '#f97316'
PINK  = '#ec4899'
MULTI = [RED, GOLD, BLUE, GREEN, PURP, TEAL, ORNG, PINK, '#84cc16', '#06b6d4',
         '#fbbf24', '#a3e635', '#38bdf8', '#fb7185', '#c084fc']

def b64(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=140, bbox_inches='tight',
                facecolor=fig.get_facecolor())
    plt.close(fig)
    buf.seek(0)
    return 'data:image/png;base64,' + base64.b64encode(buf.read()).decode()

def style(ax, fig):
    ax.set_facecolor(PANEL); fig.set_facecolor(PANEL)
    ax.tick_params(colors='white')
    ax.spines[:].set_visible(False)
    for lbl in ax.get_xticklabels() + ax.get_yticklabels():
        lbl.set_color('white')

# ══════════════════════════════════════════════════════════════════════════
# LOAD & CLEAN
# ══════════════════════════════════════════════════════════════════════════
df = pd.read_csv(r"c:\IBM project\netflix_custom_dataset_2000_records.csv")
df.columns = df.columns.str.strip().str.lstrip('\ufeff')
df['release_year']     = pd.to_numeric(df['release_year'],     errors='coerce')
df['rating']           = pd.to_numeric(df['rating'],           errors='coerce')
df['popularity_score'] = pd.to_numeric(df['popularity_score'], errors='coerce')
df['revenue']          = pd.to_numeric(df['revenue'],          errors='coerce')

# Parse duration into numeric minutes / seasons
def parse_duration(val, content_type):
    if pd.isna(val):
        return np.nan
    val = str(val)
    if content_type == 'Movie':
        h = re.search(r'(\d+)\s*hr', val)
        m = re.search(r'(\d+)\s*min', val)
        return (int(h.group(1))*60 if h else 0) + (int(m.group(1)) if m else 0)
    else:
        s = re.search(r'(\d+)\s*Season', val)
        return int(s.group(1)) if s else np.nan

df['dur_mins']    = df.apply(lambda r: parse_duration(r['duration'], r['type']) if r['type']=='Movie' else np.nan, axis=1)
df['dur_seasons'] = df.apply(lambda r: parse_duration(r['duration'], r['type']) if r['type']=='TV Show' else np.nan, axis=1)

charts = {}   # key -> {img, title, insight, kind}

# ══════════════════════════════════════════════════════════════════════════
# R1 — Top 20 Titles by Rating  (title vs rating)
# ══════════════════════════════════════════════════════════════════════════
top20 = df.nlargest(20, 'rating')[['title','rating','type']].reset_index(drop=True)
fig, ax = plt.subplots(figsize=(9, 6), facecolor=PANEL)
style(ax, fig)
colors = [RED if t=='Movie' else GOLD for t in top20['type']]
bars = ax.barh(top20['title'][::-1], top20['rating'][::-1], color=colors[::-1], edgecolor='none')
for bar in bars:
    ax.text(bar.get_width()+0.02, bar.get_y()+bar.get_height()/2,
            f'{bar.get_width():.1f}', va='center', color='white', fontsize=9)
ax.set_xlabel('Rating', color='white')
ax.set_title('Top 20 Titles by Rating', color='white', fontsize=13, pad=10)
ax.set_xlim(0, 5.6)
# legend
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=RED, label='Movie'), Patch(color=GOLD, label='TV Show')],
          facecolor=PANEL, labelcolor='white', fontsize=9)
charts['title_rating'] = {
    'img': b64(fig),
    'title': 'Title vs Rating — Top 20 Highest-Rated Titles',
    'insight': 'The top-rated titles score 4.5–5.0 out of 5. Movies and TV Shows are both represented in the top 20, with no clear dominance of one type. Most top titles cluster between 4.5 and 5.0, suggesting rating inflation at the high end.',
    'kind': 'Bar Chart (horizontal)',
}

# ══════════════════════════════════════════════════════════════════════════
# R2 — Rating distribution by content type (type vs rating)
# ══════════════════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(8, 4), facecolor=PANEL)
style(ax, fig)
movie_r = df[df['type']=='Movie']['rating'].dropna()
tv_r    = df[df['type']=='TV Show']['rating'].dropna()
ax.hist(movie_r, bins=25, alpha=0.7, color=RED,  label=f'Movie (n={len(movie_r)})',   edgecolor='none')
ax.hist(tv_r,    bins=25, alpha=0.7, color=GOLD, label=f'TV Show (n={len(tv_r)})', edgecolor='none')
ax.axvline(movie_r.mean(), color=RED,  lw=1.5, linestyle='--')
ax.axvline(tv_r.mean(),    color=GOLD, lw=1.5, linestyle='--')
ax.set_xlabel('Rating', color='white'); ax.set_ylabel('Count', color='white')
ax.set_title('Rating Distribution — Movie vs TV Show', color='white', fontsize=13)
ax.legend(facecolor=PANEL, labelcolor='white')
charts['type_rating'] = {
    'img': b64(fig),
    'title': 'Content Type vs Rating — Distribution Comparison',
    'insight': f'Movies have a mean rating of {movie_r.mean():.2f} and TV Shows {tv_r.mean():.2f}. Both distributions are roughly similar, confirming ratings are not heavily biased toward one content type.',
    'kind': 'Overlapping Histogram',
}

# ══════════════════════════════════════════════════════════════════════════
# R3 — Movie Duration vs Rating (scatter)
# ══════════════════════════════════════════════════════════════════════════
mov = df[df['type']=='Movie'].dropna(subset=['dur_mins','rating'])
fig, ax = plt.subplots(figsize=(8, 5), facecolor=PANEL)
style(ax, fig)
sc = ax.scatter(mov['dur_mins'], mov['rating'], alpha=0.35, s=18,
                c=mov['popularity_score'], cmap='plasma', vmin=0, vmax=100)
cbar = plt.colorbar(sc, ax=ax)
cbar.set_label('Popularity', color='white')
cbar.ax.yaxis.set_tick_params(color='white')
plt.setp(cbar.ax.yaxis.get_ticklabels(), color='white')
# trend line
z = np.polyfit(mov['dur_mins'], mov['rating'], 1)
p = np.poly1d(z)
xs = np.linspace(mov['dur_mins'].min(), mov['dur_mins'].max(), 200)
ax.plot(xs, p(xs), color=GREEN, lw=2, linestyle='--', label='Trend')
ax.set_xlabel('Duration (minutes)', color='white')
ax.set_ylabel('Rating', color='white')
ax.set_title('Movie Duration vs Rating (coloured by Popularity)', color='white', fontsize=13)
ax.legend(facecolor=PANEL, labelcolor='white')
corr_dur_rat = round(float(mov['dur_mins'].corr(mov['rating'])), 3)
charts['duration_rating'] = {
    'img': b64(fig),
    'title': 'Movie Duration vs Rating',
    'insight': f'Pearson correlation between duration and rating = {corr_dur_rat}. The near-flat trend line confirms that longer movies are not rated significantly differently from shorter ones — duration alone does not predict quality.',
    'kind': 'Scatter + Trend Line',
}

# ══════════════════════════════════════════════════════════════════════════
# R4 — Duration vs Subscription Plan (Movie — box plots)
# ══════════════════════════════════════════════════════════════════════════
plans = ['Basic','Mobile','Standard','Premium']
plan_data = [df[(df['type']=='Movie') & (df['subscription_plan']==p)]['dur_mins'].dropna().values
             for p in plans]
fig, ax = plt.subplots(figsize=(8, 5), facecolor=PANEL)
style(ax, fig)
bp = ax.boxplot(plan_data, tick_labels=plans, patch_artist=True,
                medianprops=dict(color=GOLD, lw=2.5),
                whiskerprops=dict(color='white'),
                capprops=dict(color='white'),
                flierprops=dict(marker='o', color=TEAL, alpha=0.3, markersize=3))
box_colors = [RED, BLUE, GREEN, PURP]
for patch, c in zip(bp['boxes'], box_colors):
    patch.set_facecolor(c); patch.set_alpha(0.75)
ax.set_xlabel('Subscription Plan', color='white')
ax.set_ylabel('Duration (minutes)', color='white')
ax.set_title('Movie Duration vs Subscription Plan', color='white', fontsize=13)
charts['duration_plan'] = {
    'img': b64(fig),
    'title': 'Duration vs Subscription Plan — Movie Runtimes Across Plans',
    'insight': 'All four subscription plans carry movies with very similar duration distributions (~90–160 min IQR). This suggests Netflix does not assign longer or shorter movies exclusively to any plan tier — content length is plan-agnostic.',
    'kind': 'Box Plot (grouped)',
}

# ══════════════════════════════════════════════════════════════════════════
# R5 — TV Show Seasons vs Subscription Plan
# ══════════════════════════════════════════════════════════════════════════
plan_data_tv = [df[(df['type']=='TV Show') & (df['subscription_plan']==p)]['dur_seasons'].dropna().values
                for p in plans]
fig, ax = plt.subplots(figsize=(8, 5), facecolor=PANEL)
style(ax, fig)
bp2 = ax.boxplot(plan_data_tv, tick_labels=plans, patch_artist=True,
                 medianprops=dict(color=GOLD, lw=2.5),
                 whiskerprops=dict(color='white'),
                 capprops=dict(color='white'),
                 flierprops=dict(marker='o', color=TEAL, alpha=0.3, markersize=3))
for patch, c in zip(bp2['boxes'], box_colors):
    patch.set_facecolor(c); patch.set_alpha(0.75)
ax.set_xlabel('Subscription Plan', color='white')
ax.set_ylabel('Number of Seasons', color='white')
ax.set_title('TV Show Seasons vs Subscription Plan', color='white', fontsize=13)
charts['seasons_plan'] = {
    'img': b64(fig),
    'title': 'TV Show Seasons vs Subscription Plan',
    'insight': 'Season counts are broadly similar across plans (median ~3–4 seasons). Premium and Standard plans show slightly more spread, hinting at a marginal tendency toward longer-running shows on higher tiers.',
    'kind': 'Box Plot (grouped)',
}

# ══════════════════════════════════════════════════════════════════════════
# R6 — Type vs Country (stacked bar — top 10 countries)
# ══════════════════════════════════════════════════════════════════════════
top10c = df['country'].value_counts().head(10).index.tolist()
ct = df[df['country'].isin(top10c)].groupby(['country','type']).size().unstack(fill_value=0)
ct = ct.reindex(top10c)
fig, ax = plt.subplots(figsize=(10, 5), facecolor=PANEL)
style(ax, fig)
movie_vals = ct.get('Movie', pd.Series(0, index=ct.index))
tv_vals    = ct.get('TV Show', pd.Series(0, index=ct.index))
x = range(len(ct.index))
ax.bar(x, movie_vals, color=RED,  label='Movie',   edgecolor='none')
ax.bar(x, tv_vals,    bottom=movie_vals, color=GOLD, label='TV Show', edgecolor='none')
ax.set_xticks(list(x)); ax.set_xticklabels(ct.index, rotation=25, ha='right')
ax.set_ylabel('Number of Titles', color='white')
ax.set_title('Content Type vs Country — Top 10 Producing Countries', color='white', fontsize=13)
ax.legend(facecolor=PANEL, labelcolor='white')
for i, (mv, tv) in enumerate(zip(movie_vals, tv_vals)):
    ax.text(i, mv+tv+1, str(mv+tv), ha='center', color='white', fontsize=9)
charts['type_country'] = {
    'img': b64(fig),
    'title': 'Type vs Country — Movies & TV Shows per Country',
    'insight': f'Brazil leads total output ({int(movie_vals["Brazil"]+tv_vals["Brazil"])} titles) followed by Turkey and Japan. Movies dominate in every country. South Korea shows the highest TV Show ratio, consistent with its global drama output.',
    'kind': 'Stacked Bar Chart',
}

# ══════════════════════════════════════════════════════════════════════════
# R7 — Country vs Rating (avg rating heatmap style — bar)
# ══════════════════════════════════════════════════════════════════════════
country_rat = df[df['country'].isin(top10c)].groupby('country')['rating'].mean().reindex(top10c)
fig, ax = plt.subplots(figsize=(10, 4), facecolor=PANEL)
style(ax, fig)
bar_colors = [GREEN if v >= country_rat.mean() else RED for v in country_rat]
bars = ax.bar(country_rat.index, country_rat.values, color=bar_colors, edgecolor='none')
ax.axhline(country_rat.mean(), color=GOLD, lw=1.5, linestyle='--', label=f'Overall mean {country_rat.mean():.2f}')
for bar in bars:
    ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.03,
            f'{bar.get_height():.2f}', ha='center', color='white', fontsize=9)
ax.set_xticklabels(country_rat.index, rotation=25, ha='right')
ax.set_ylabel('Avg Rating', color='white')
ax.set_title('Average Rating by Country (Top 10)', color='white', fontsize=13)
ax.legend(facecolor=PANEL, labelcolor='white')
ax.set_ylim(0, 4)
charts['country_rating'] = {
    'img': b64(fig),
    'title': 'Country vs Rating — Which Countries Produce Better-Rated Content?',
    'insight': f'Australia ({country_rat.get("Australia", 0):.2f}) and India ({country_rat.get("India", 0):.2f}) lead avg ratings above the overall mean. Germany and Spain fall slightly below. Green bars = above average, Red = below average.',
    'kind': 'Bar Chart (colour-coded vs mean)',
}

# ══════════════════════════════════════════════════════════════════════════
# R8 — Subscription Plan vs Rating
# ══════════════════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(8, 5), facecolor=PANEL)
style(ax, fig)
plan_rat = [df[df['subscription_plan']==p]['rating'].dropna().values for p in plans]
bp3 = ax.boxplot(plan_rat, tick_labels=plans, patch_artist=True,
                 medianprops=dict(color=GOLD, lw=2.5),
                 whiskerprops=dict(color='white'),
                 capprops=dict(color='white'),
                 flierprops=dict(marker='o', color=TEAL, alpha=0.3, markersize=3))
for patch, c in zip(bp3['boxes'], [RED, BLUE, GREEN, PURP]):
    patch.set_facecolor(c); patch.set_alpha(0.75)
ax.set_xlabel('Subscription Plan', color='white')
ax.set_ylabel('Rating', color='white')
ax.set_title('Subscription Plan vs Rating', color='white', fontsize=13)
plan_means = {p: round(float(df[df['subscription_plan']==p]['rating'].mean()),2) for p in plans}
charts['plan_rating'] = {
    'img': b64(fig),
    'title': 'Subscription Plan vs Rating',
    'insight': f'Avg ratings — Basic: {plan_means["Basic"]}, Mobile: {plan_means["Mobile"]}, Standard: {plan_means["Standard"]}, Premium: {plan_means["Premium"]}. All plans have near-identical rating medians (~3.0), showing content quality is spread evenly across tiers.',
    'kind': 'Box Plot (grouped)',
}

# ══════════════════════════════════════════════════════════════════════════
# R9 — Subscription Plan vs Revenue
# ══════════════════════════════════════════════════════════════════════════
plan_rev = df.groupby('subscription_plan')['revenue'].sum().reindex(plans)
plan_avg = df.groupby('subscription_plan')['revenue'].mean().reindex(plans)
fig, axes = plt.subplots(1, 2, figsize=(11, 4), facecolor=PANEL)
for ax in axes: style(ax, fig)
# total
axes[0].bar(plans, plan_rev/1e6, color=[RED,BLUE,GREEN,PURP], edgecolor='none')
for i, v in enumerate(plan_rev/1e6):
    axes[0].text(i, v+5, f'${v:.0f}M', ha='center', color='white', fontsize=9)
axes[0].set_title('Total Revenue by Plan ($M)', color='white', fontsize=12)
axes[0].set_ylabel('Revenue ($M)', color='white')
# avg
axes[1].bar(plans, plan_avg/1e3, color=[RED,BLUE,GREEN,PURP], edgecolor='none')
for i, v in enumerate(plan_avg/1e3):
    axes[1].text(i, v+5, f'${v:.0f}K', ha='center', color='white', fontsize=9)
axes[1].set_title('Avg Revenue per Title by Plan ($K)', color='white', fontsize=12)
axes[1].set_ylabel('Avg Revenue ($K)', color='white')
plt.tight_layout()
charts['plan_revenue'] = {
    'img': b64(fig),
    'title': 'Subscription Plan vs Revenue — Total & Per-Title Average',
    'insight': f'Premium generates the highest total revenue (${plan_rev["Premium"]/1e6:.1f}M) while Basic is the lowest (${plan_rev["Basic"]/1e6:.1f}M). However per-title averages are very close across all plans, suggesting volume (not plan tier) drives total revenue.',
    'kind': 'Side-by-side Bar Charts',
}

# ══════════════════════════════════════════════════════════════════════════
# R10 — Language vs Rating
# ══════════════════════════════════════════════════════════════════════════
top_langs = df['language'].value_counts().head(10).index.tolist()
lang_rat  = df[df['language'].isin(top_langs)].groupby('language')['rating'].mean().sort_values(ascending=False)
fig, ax = plt.subplots(figsize=(9, 4), facecolor=PANEL)
style(ax, fig)
bar_col = [GREEN if v >= lang_rat.mean() else RED for v in lang_rat]
ax.bar(lang_rat.index, lang_rat.values, color=bar_col, edgecolor='none')
ax.axhline(lang_rat.mean(), color=GOLD, lw=1.5, linestyle='--', label=f'Mean {lang_rat.mean():.2f}')
for i, v in enumerate(lang_rat.values):
    ax.text(i, v+0.03, f'{v:.2f}', ha='center', color='white', fontsize=9)
ax.set_xticklabels(lang_rat.index, rotation=25, ha='right')
ax.set_ylabel('Avg Rating', color='white')
ax.set_title('Language vs Average Rating (Top 10 Languages)', color='white', fontsize=13)
ax.legend(facecolor=PANEL, labelcolor='white')
ax.set_ylim(0, 4)
charts['language_rating'] = {
    'img': b64(fig),
    'title': 'Language vs Rating — Which Language Content Rates Highest?',
    'insight': f'Telugu and Japanese content averages above 3.1, while French and Spanish rate slightly below the mean. Rating differences across languages are small (~0.2 range), suggesting no strong language bias in audience ratings.',
    'kind': 'Bar Chart (colour-coded vs mean)',
}

# ══════════════════════════════════════════════════════════════════════════
# R11 — Release Year vs Revenue (line + scatter)
# ══════════════════════════════════════════════════════════════════════════
yr_rev = df.groupby('release_year')['revenue'].mean()
fig, ax = plt.subplots(figsize=(10, 4), facecolor=PANEL)
style(ax, fig)
ax.scatter(df['release_year'], df['revenue']/1e6, alpha=0.15, s=8, color=BLUE)
ax.plot(yr_rev.index, yr_rev.values/1e6, color=RED, lw=2.5, label='Avg revenue/year')
ax.set_xlabel('Release Year', color='white')
ax.set_ylabel('Revenue ($M)', color='white')
ax.set_title('Release Year vs Revenue', color='white', fontsize=13)
ax.legend(facecolor=PANEL, labelcolor='white')
charts['year_revenue'] = {
    'img': b64(fig),
    'title': 'Release Year vs Revenue — Has Newer Content Earned More?',
    'insight': 'Average revenue per title shows no consistent upward trend over release years — older titles (pre-2000) and newer ones can both generate high revenue. Revenue appears driven more by content quality and popularity than by recency.',
    'kind': 'Scatter + Line (avg trend)',
}

# ══════════════════════════════════════════════════════════════════════════
# R12 — Popularity Score vs Rating
# ══════════════════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(8, 5), facecolor=PANEL)
style(ax, fig)
sc = ax.scatter(df['popularity_score'], df['rating'], alpha=0.3, s=12,
                c=df['revenue']/1e6, cmap='YlOrRd', vmin=0, vmax=5)
cbar = plt.colorbar(sc, ax=ax)
cbar.set_label('Revenue ($M)', color='white')
cbar.ax.yaxis.set_tick_params(color='white')
plt.setp(cbar.ax.yaxis.get_ticklabels(), color='white')
z2 = np.polyfit(df['popularity_score'].dropna(), df['rating'].dropna(), 1)
p2 = np.poly1d(z2)
xs2 = np.linspace(0, 100, 200)
ax.plot(xs2, p2(xs2), color=GREEN, lw=2, linestyle='--', label='Trend')
ax.set_xlabel('Popularity Score', color='white')
ax.set_ylabel('Rating', color='white')
ax.set_title('Popularity Score vs Rating (coloured by Revenue)', color='white', fontsize=13)
ax.legend(facecolor=PANEL, labelcolor='white')
corr_pop_rat = round(float(df['popularity_score'].corr(df['rating'])), 3)
charts['popularity_rating'] = {
    'img': b64(fig),
    'title': 'Popularity Score vs Rating',
    'insight': f'Pearson correlation = {corr_pop_rat}. The flat trend line confirms popularity and rating are essentially uncorrelated — a highly popular title is not necessarily well-rated. High revenue (yellow dots) is scattered across all popularity levels.',
    'kind': 'Scatter + Trend Line',
}

print(f"Generated {len(charts)} relationship charts.")

# ══════════════════════════════════════════════════════════════════════════
# BUILD HTML SECTION (injected into existing 3-panel layout)
# ══════════════════════════════════════════════════════════════════════════

KIND_COLOR = {'unique': '#3b82f6', 'numerical': '#22c55e', 'categorical': '#f5a623'}

# Groups of charts
GROUPS = [
    {
        'label': 'Title & Rating',
        'anchor': 'rel-title',
        'keys': ['title_rating', 'type_rating', 'plan_rating'],
    },
    {
        'label': 'Duration & Plan',
        'anchor': 'rel-duration',
        'keys': ['duration_rating', 'duration_plan', 'seasons_plan'],
    },
    {
        'label': 'Type & Country',
        'anchor': 'rel-country',
        'keys': ['type_country', 'country_rating', 'language_rating'],
    },
    {
        'label': 'Revenue & Popularity',
        'anchor': 'rel-revenue',
        'keys': ['plan_revenue', 'year_revenue', 'popularity_rating'],
    },
]

chart_html = ''
for grp in GROUPS:
    chart_html += f'<div class="rel-group-title" id="{grp["anchor"]}">{grp["label"]}</div>'
    for key in grp['keys']:
        c = charts[key]
        chart_html += f'''
<div class="rel-block">
  <div class="rel-block-header">
    <span class="rel-title">{c["title"]}</span>
    <span class="rel-kind">{c["kind"]}</span>
  </div>
  <img src="{c["img"]}" class="rel-img">
  <div class="rel-insight">{c["insight"]}</div>
</div>'''

# Sub-nav for right panel
sub_nav_html = ''
for grp in GROUPS:
    sub_nav_html += f'<a href="#{grp["anchor"]}" class="sub-link" onclick="scrollToAnchor(\'{grp["anchor"]}\')">{grp["label"]}</a>'

# ══════════════════════════════════════════════════════════════════════════
# READ EXISTING HTML & INJECT NEW SECTION
# ══════════════════════════════════════════════════════════════════════════
with open(r"c:\IBM project\netflix_story.html", 'r', encoding='utf-8') as f:
    html = f.read()

# 1. Add nav link
old_nav_end = "    <div class=\"left-footer\">"
new_nav = f"""    <a href="#relationships" class="nav-link" onclick="activate(this)">Relationships</a>
    <div class="left-footer">"""
html = html.replace(old_nav_end, new_nav)

# 2. Add CSS for relationship section (before </style>)
rel_css = """
/* RELATIONSHIP SECTION */
.rel-group-title{font-size:13px;font-weight:700;color:#E50914;text-transform:uppercase;letter-spacing:.8px;margin:28px 0 12px;padding-bottom:6px;border-bottom:1px solid #1f1f1f}
.rel-block{background:#111;border:1px solid #1a1a1a;border-radius:10px;padding:18px 20px;margin-bottom:20px}
.rel-block-header{display:flex;align-items:flex-start;justify-content:space-between;gap:10px;margin-bottom:12px}
.rel-title{font-size:14px;font-weight:700;color:#f0f0f0;line-height:1.4}
.rel-kind{background:#1f1f1f;color:#888;font-size:10px;padding:3px 8px;border-radius:4px;white-space:nowrap;margin-top:2px;flex-shrink:0}
.rel-img{width:100%;border-radius:6px;display:block;margin-bottom:12px}
.rel-insight{background:#0d0d0d;border-left:3px solid #3b82f6;padding:8px 12px;font-size:12px;color:#aaa;border-radius:4px;line-height:1.6}
.sub-link{display:block;padding:6px 16px;color:#666;font-size:12px;text-decoration:none;border-radius:4px;margin-bottom:2px}
.sub-link:hover{color:#f0f0f0;background:#151515}
"""
html = html.replace('</style>', rel_css + '\n</style>')

# 3. Add new section before </main>
rel_section = f"""
  <!-- SECTION 4: RELATIONSHIPS -->
  <section id="relationships">
    <div class="sec-title">Relationships</div>
    <div class="sec-sub">Cross-column analysis — how pairs of variables relate to each other. Computed entirely in Python using pandas correlations, grouped aggregations and matplotlib charts.</div>
    {chart_html}
  </section>
"""
html = html.replace('</main>', rel_section + '\n</main>')

# 4. Add sub-nav links to right panel (after the Year Range block)
sub_nav_block = f"""
  <h3 style="margin-top:20px">Relationship Groups</h3>
  <div style="margin-top:8px">{sub_nav_html}</div>
"""
html = html.replace('<footer style="display:none">', sub_nav_block + '\n<footer style="display:none">')

# 5. Add scrollToAnchor JS helper
scroll_js = """
function scrollToAnchor(id) {
  var el = document.getElementById(id);
  if (el) { document.querySelector('.center').scrollTop = el.offsetTop - 20; }
}
"""
html = html.replace('function scrollToAnchor', '// already defined\nfunction scrollToAnchor')  # safety
html = html.replace('</script>', scroll_js + '\n</script>')

with open(r"c:\IBM project\netflix_story.html", 'w', encoding='utf-8') as f:
    f.write(html)

size_kb = len(html.encode('utf-8')) // 1024
print(f"Updated netflix_story.html  ({size_kb} KB)")
