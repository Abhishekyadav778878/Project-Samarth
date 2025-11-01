from flask import Flask, request, render_template, send_file
import pandas as pd, numpy as np, os, io, base64
from scipy.stats import pearsonr
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

app = Flask(__name__)

# -------------------
# Load & Clean Data
# -------------------
DATA_PATH = os.path.join(os.path.dirname(__file__), "climate_change_impact_on_agriculture_2024.csv")

def load_and_clean():
    df = pd.read_csv(DATA_PATH)
    rename_map = {
        'Region': 'region',
        'Year': 'year',
        'Crop_Type': 'crop',
        'Total_Precipitation_mm': 'precip_mm',
        'Average_Temperature_C': 'temp_c',
        'Crop_Yield_MT_per_HA': 'yield_mt_ha',
        'Economic_Impact_Million_USD': 'econ_impact_musd',
        'Extreme_Weather_Events': 'extreme_events'
    }
    df = df.rename(columns=rename_map)
    num_cols = ['year','precip_mm','temp_c','yield_mt_ha','econ_impact_musd','extreme_events']
    for c in num_cols:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors='coerce')
    df['region'] = df['region'].astype(str).str.strip().str.title()
    df['crop'] = df['crop'].astype(str).str.strip().str.title()
    return df

DF = load_and_clean()

# -------------------
# Helper functions
# -------------------
def plot_trend(years, yvals, ylabel, title, color='blue'):
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.plot(years, yvals, marker='o', color=color)
    ax.set_xlabel("Year")
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    plt.tight_layout()

    # Save both base64 and file
    buf = io.BytesIO()
    plt.savefig(buf, format='png')
    buf.seek(0)
    img_base64 = base64.b64encode(buf.read()).decode('utf-8')

    # Also save in static folder
    static_path = os.path.join("static", "latest_plot.png")
    os.makedirs("static", exist_ok=True)
    plt.savefig(static_path)
    plt.close(fig)
    return img_base64, static_path

def generate_insight(series, label, region):
    if len(series) < 2:
        return f"Not enough data for {label.lower()} trend analysis in {region}."
    change = ((series.iloc[-1] - series.iloc[0]) / series.iloc[0]) * 100 if series.iloc[0] != 0 else 0
    trend = "increased" if change > 0 else "decreased"
    return f"{label} in {region} has {trend} by {abs(change):.1f}% from {int(series.index[0])} to {int(series.index[-1])}."

# -------------------
# Flask route
# -------------------
@app.route('/', methods=['GET','POST'])
def index():
    summary_html = ""
    if request.method == 'POST':
        q = request.form.get('q', '').strip().lower()

        if "compare" in q and "rainfall" in q:
            parts = q.replace("compare", "").replace("rainfall", "").split("and")
            if len(parts) >= 2:
                r1 = parts[0].strip().split()[-1].title()
                r2 = parts[1].strip().split()[0].title()
            else:
                r1, r2 = "Maharashtra", "Karnataka"
            years = sorted(DF['year'].unique())[-5:]
            summary_html += f"<h3>Rainfall Comparison ({r1} vs {r2})</h3>"
            for reg in [r1, r2]:
                sub = DF[(DF['region'].str.contains(reg)) & (DF['year'].isin(years))]
                avg_rain = sub['precip_mm'].mean()
                summary_html += f"<p><b>{reg}</b>: Avg rainfall = {avg_rain:.2f} mm</p>"

        elif "trend" in q and "temperature" in q:
            region = q.split("in")[-1].strip().title()
            sub = DF[DF['region'].str.contains(region, na=False)]
            grp = sub.groupby('year')['temp_c'].mean()
            img, path = plot_trend(grp.index, grp.values, 'Temperature (°C)', f'Temperature Trend in {region}', 'orange')
            insight = generate_insight(grp, "Temperature", region)
            summary_html += f"<h3>Temperature Trend in {region}</h3><img src='data:image/png;base64,{img}' style='max-width:600px;'><p>{insight}</p><a href='/{path}' download>📥 Download Graph</a>"

        elif "trend" in q and "yield" in q:
            tokens = q.split()
            region = tokens[-1].title()
            crop = tokens[2].title() if len(tokens) > 2 else "Rice"
            sub = DF[(DF['region'].str.contains(region, na=False)) & (DF['crop'].str.contains(crop, na=False))]
            grp = sub.groupby('year')['yield_mt_ha'].mean()
            img, path = plot_trend(grp.index, grp.values, 'Yield (MT/ha)', f'{crop} Yield Trend in {region}', 'green')
            insight = generate_insight(grp, f"{crop} Yield", region)
            summary_html += f"<h3>{crop} Yield Trend in {region}</h3><img src='data:image/png;base64,{img}' style='max-width:600px;'><p>{insight}</p><a href='/{path}' download>📥 Download Graph</a>"

        elif "economic impact" in q or "loss" in q:
            region = q.split("in")[-1].strip().title()
            sub = DF[DF['region'].str.contains(region, na=False)]
            grp = sub.groupby('year')['econ_impact_musd'].mean()
            img, path = plot_trend(grp.index, grp.values, 'Economic Impact (Million USD)', f'Economic Impact Trend in {region}', 'red')
            insight = generate_insight(grp, "Economic Impact", region)
            summary_html += f"<h3>Economic Impact Trend in {region}</h3><img src='data:image/png;base64,{img}' style='max-width:600px;'><p>{insight}</p><a href='/{path}' download>📥 Download Graph</a>"

        elif "extreme" in q and "weather" in q:
            region = q.split("in")[-1].strip().title()
            sub = DF[DF['region'].str.contains(region, na=False)]
            grp = sub.groupby('year')['extreme_events'].mean()
            img, path = plot_trend(grp.index, grp.values, 'Extreme Weather Events', f'Extreme Events in {region}', 'purple')
            insight = generate_insight(grp, "Extreme Weather Events", region)
            summary_html += f"<h3>Extreme Weather Events in {region}</h3><img src='data:image/png;base64,{img}' style='max-width:600px;'><p>{insight}</p><a href='/{path}' download>📥 Download Graph</a>"

        else:
            summary_html = """<p>Query not recognized. Try examples like:<ul>
            <li>Compare rainfall in Maharashtra and Karnataka</li>
            <li>Trend of Rice yield in Maharashtra</li>
            <li>Show temperature trend in Gujarat</li>
            <li>Economic impact trend in Uttar Pradesh</li>
            <li>Extreme weather trend in Tamil Nadu</li></ul></p>"""

    return render_template("index.html", summary=summary_html)

if __name__ == "__main__":
    app.run(debug=True)
