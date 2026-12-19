import base64, os, json

CHARTS = r"c:\IBM project\charts"
REPORT = r"c:\IBM project\netflix_report.html"

def b64(name):
    with open(os.path.join(CHARTS, name), 'rb') as f:
        return 'data:image/png;base64,' + base64.b64encode(f.read()).decode()

imgs = {
    'type':     b64('chart1_type_donut.png'),
    'country':  b64('chart2_top_countries.png'),
    'yearly':   b64('chart3_yearly_trend.png'),
    'rating':   b64('chart4_rating_dist.png'),
    'lang':     b64('chart5_languages.png'),
    'plan':     b64('chart6_plan_revenue.png'),
    'scatter':  b64('chart7_scatter.png'),
    'avgrat':   b64('chart8_avg_rating_country.png'),
}

with open(r"c:\IBM project\analysis_results.json") as f:
    res = json.load(f)
s = res['stats']

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Netflix Dataset — Analysis Report</title>
<style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{background:#0d0d0d;color:#f0f0f0;font-family:-apple-system,"Segoe UI",system-ui,sans-serif;font-size:14px;line-height:1.6}}
header{{background:#141414;border-bottom:3px solid #E50914;padding:28px 40px}}
header h1{{font-size:26px;color:#E50914;letter-spacing:1px}}
header p{{color:#aaa;margin-top:4px;font-size:13px}}
.wrap{{max-width:1100px;margin:0 auto;padding:30px 24px}}
/* KPI cards */
.kpi-grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(170px,1fr));gap:14px;margin-bottom:36px}}
.kpi{{background:#1c1c1c;border:1px solid #2a2a2a;border-radius:10px;padding:18px 16px;text-align:center}}
.kpi .val{{font-size:28px;font-weight:700;color:#E50914}}
.kpi .lbl{{font-size:12px;color:#888;margin-top:4px;text-transform:uppercase;letter-spacing:.5px}}
/* Section */
.section{{margin-bottom:40px}}
.section h2{{font-size:16px;color:#E50914;border-bottom:1px solid #2a2a2a;padding-bottom:8px;margin-bottom:18px;text-transform:uppercase;letter-spacing:.6px}}
/* Chart grid */
.chart-grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(480px,1fr));gap:20px}}
.chart-box{{background:#1c1c1c;border:1px solid #2a2a2a;border-radius:10px;padding:12px;text-align:center}}
.chart-box img{{width:100%;border-radius:6px}}
.chart-box .caption{{font-size:12px;color:#666;margin-top:6px}}
/* Table */
table{{width:100%;border-collapse:collapse;font-size:13px}}
thead tr{{background:#E50914;color:#fff}}
th,td{{padding:9px 14px;text-align:left}}
tbody tr:nth-child(even){{background:#1a1a1a}}
tbody tr:hover{{background:#232323}}
td.num{{text-align:right;font-variant-numeric:tabular-nums}}
/* Insight boxes */
.insights{{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:14px;margin-top:12px}}
.insight{{background:#1c1c1c;border-left:4px solid #E50914;border-radius:6px;padding:14px 16px}}
.insight strong{{display:block;color:#f5a623;margin-bottom:4px;font-size:13px}}
footer{{text-align:center;padding:28px;color:#444;font-size:12px;border-top:1px solid #1f1f1f;margin-top:20px}}
</style>
</head>
<body>
<header>
  <h1>Netflix Custom Dataset — Analytical Report</h1>
  <p>2,000 records &nbsp;|&nbsp; Python analysis (pandas, matplotlib, numpy) &nbsp;|&nbsp; Generated 2026-12-17</p>
</header>

<div class="wrap">

<!-- KPIs -->
<div class="section">
  <h2>Key Performance Indicators</h2>
  <div class="kpi-grid">
    <div class="kpi"><div class="val">{s['total_records']:,}</div><div class="lbl">Total Titles</div></div>
    <div class="kpi"><div class="val">{s['movies']:,}</div><div class="lbl">Movies</div></div>
    <div class="kpi"><div class="val">{s['tv_shows']:,}</div><div class="lbl">TV Shows</div></div>
    <div class="kpi"><div class="val">{s['countries']}</div><div class="lbl">Countries</div></div>
    <div class="kpi"><div class="val">{s['languages']}</div><div class="lbl">Languages</div></div>
    <div class="kpi"><div class="val">{s['avg_rating']}</div><div class="lbl">Avg Rating</div></div>
    <div class="kpi"><div class="val">{s['median_rating']}</div><div class="lbl">Median Rating</div></div>
    <div class="kpi"><div class="val">{s['avg_popularity']}</div><div class="lbl">Avg Popularity</div></div>
    <div class="kpi"><div class="val">${s['total_revenue_M']:,.0f}M</div><div class="lbl">Total Revenue</div></div>
    <div class="kpi"><div class="val">${s['avg_revenue']:,.0f}</div><div class="lbl">Avg Revenue / Title</div></div>
    <div class="kpi"><div class="val">{s['year_min']}</div><div class="lbl">Earliest Release</div></div>
    <div class="kpi"><div class="val">{s['year_max']}</div><div class="lbl">Latest Release</div></div>
  </div>
</div>

<!-- Charts Row 1 -->
<div class="section">
  <h2>Content &amp; Distribution</h2>
  <div class="chart-grid">
    <div class="chart-box"><img src="{imgs['type']}" alt="Content Type"><div class="caption">Movies make up {round(s['movies']/s['total_records']*100,1)}% of the catalog; TV Shows {round(s['tv_shows']/s['total_records']*100,1)}%</div></div>
    <div class="chart-box"><img src="{imgs['country']}" alt="Top Countries"><div class="caption">Brazil leads with 153 titles; top 10 countries span 4 continents</div></div>
  </div>
</div>

<div class="section">
  <h2>Release Year Trend</h2>
  <div class="chart-box" style="max-width:100%"><img src="{imgs['yearly']}" alt="Yearly Trend"><div class="caption">Volume of titles added per release year from {s['year_min']} to {s['year_max']}</div></div>
</div>

<!-- Charts Row 2 -->
<div class="section">
  <h2>Ratings &amp; Language</h2>
  <div class="chart-grid">
    <div class="chart-box"><img src="{imgs['rating']}" alt="Rating Distribution"><div class="caption">Ratings are roughly bell-shaped; mean = {s['avg_rating']}, median = {s['median_rating']}</div></div>
    <div class="chart-box"><img src="{imgs['lang']}" alt="Languages"><div class="caption">Hindi is the most common content language ({list(res['top_languages'].values())[0]} titles)</div></div>
  </div>
</div>

<!-- Charts Row 3 -->
<div class="section">
  <h2>Revenue &amp; Engagement</h2>
  <div class="chart-grid">
    <div class="chart-box"><img src="{imgs['plan']}" alt="Plan Revenue"><div class="caption">Premium subscribers generate the highest total revenue at ${list(res['plan_revenue_M'].values())[0]:,.2f}M</div></div>
    <div class="chart-box"><img src="{imgs['scatter']}" alt="Popularity vs Revenue"><div class="caption">Popularity score vs revenue coloured by rating (green = high, red = low)</div></div>
  </div>
</div>

<div class="section">
  <h2>Average Rating by Country</h2>
  <div class="chart-box" style="max-width:100%"><img src="{imgs['avgrat']}" alt="Avg Rating Country"><div class="caption">Countries with at least 10 titles; Australia and India lead with ratings above 3.2</div></div>
</div>

<!-- Data Tables -->
<div class="section">
  <h2>Summary Tables</h2>
  <div class="chart-grid">

    <div>
      <table>
        <thead><tr><th>Country</th><th>Titles</th></tr></thead>
        <tbody>
          {''.join(f'<tr><td>{k}</td><td class="num">{v}</td></tr>' for k,v in res['top_countries'].items())}
        </tbody>
      </table>
    </div>

    <div>
      <table>
        <thead><tr><th>Subscription Plan</th><th>Revenue ($M)</th></tr></thead>
        <tbody>
          {''.join(f'<tr><td>{k}</td><td class="num">${v:,.2f}M</td></tr>' for k,v in res['plan_revenue_M'].items())}
        </tbody>
      </table>
      <br>
      <table>
        <thead><tr><th>Language</th><th>Titles</th></tr></thead>
        <tbody>
          {''.join(f'<tr><td>{k}</td><td class="num">{v}</td></tr>' for k,v in res['top_languages'].items())}
        </tbody>
      </table>
    </div>

  </div>
</div>

<!-- Key Insights -->
<div class="section">
  <h2>Key Insights</h2>
  <div class="insights">
    <div class="insight"><strong>Content Mix</strong>Movies dominate the catalog at 66.2% vs 33.8% TV Shows, suggesting a film-first content strategy.</div>
    <div class="insight"><strong>Geographic Spread</strong>Content spans 15 countries with Brazil, Turkey and Japan leading. No single country holds more than 8% share.</div>
    <div class="insight"><strong>Rating Quality</strong>Average rating of 3.04/5 and median 3.1 indicate a relatively balanced, mid-tier quality catalog with room for premium content.</div>
    <div class="insight"><strong>Revenue Leader</strong>Premium plan generates the most revenue ($1,345.82M), nearly 16% more than the Basic plan — upsell opportunity.</div>
    <div class="insight"><strong>Language Diversity</strong>Hindi leads content language (194 titles) among 12 languages, reflecting strong South Asian representation.</div>
    <div class="insight"><strong>Peak Production Era</strong>Release trend peaks in the 2010–2022 window, consistent with the global streaming boom period.</div>
    <div class="insight"><strong>Popularity vs Revenue</strong>Scatter plot shows no strong linear correlation — high popularity alone does not guarantee high revenue.</div>
    <div class="insight"><strong>Best-Rated Region</strong>Australia (3.27) and India (3.24) produce the highest-rated content on average among countries with 10+ titles.</div>
  </div>
</div>

</div><!-- /wrap -->

<footer>Made with IBM Bob</footer>
</body>
</html>"""

with open(REPORT, 'w', encoding='utf-8') as f:
    f.write(html)

print("Report written:", REPORT)
