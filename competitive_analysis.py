"""
Competitive Analysis & Market Intelligence Tool
================================================
Pulls Google Trends data and simulates competitive share-of-search analysis
across brands and categories. Generates an automated competitive brief.

Uses:
    - pytrends (Google Trends API wrapper) for real search data
    - Simulated data fallback if API unavailable

Usage:
    pip install pytrends pandas matplotlib seaborn
    python competitive_analysis.py
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import os
import warnings
from datetime import datetime, timedelta
warnings.filterwarnings('ignore')

sns.set_theme(style="whitegrid", palette="muted")
plt.rcParams.update({'figure.dpi': 120, 'font.family': 'sans-serif'})
OUTPUT_DIR = "outputs"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ── Configuration ──────────────────────────────────────────────────────────
# Change these to any brands/keywords you want to analyse
BRANDS = ["Nike", "Adidas", "Puma", "New Balance", "Under Armour"]
FOCUS_BRAND = "Nike"          # The brand you're analysing
CATEGORY = "Athletic Footwear"
TIMEFRAME = "today 12-m"      # Last 12 months
GEO = "US"


# ── Data Layer ─────────────────────────────────────────────────────────────
def fetch_trends_data(brands, timeframe, geo):
    """Fetch Google Trends data. Falls back to simulation if unavailable."""
    try:
        from pytrends.request import TrendReq
        pytrends = TrendReq(hl='en-US', tz=360)
        # Google Trends max 5 keywords at once
        pytrends.build_payload(brands[:5], cat=0, timeframe=timeframe, geo=geo)
        df = pytrends.interest_over_time()
        if 'isPartial' in df.columns:
            df = df.drop(columns=['isPartial'])
        print("  ✓ Google Trends data fetched successfully")
        return df
    except Exception as e:
        print(f"  ⚠ Could not connect to Google Trends ({e}). Using simulated data.")
        return simulate_trends_data(brands)


def simulate_trends_data(brands):
    """Generate realistic simulated trends data for demo purposes."""
    np.random.seed(42)
    # Generate exactly 52 weekly dates ending today
    end_date = datetime.today()
    weeks = pd.date_range(end=end_date, periods=52, freq='7D')
    data = {}

    # Assign realistic relative market positions
    base_shares = {"Nike": 70, "Adidas": 50, "Puma": 25,
                   "New Balance": 30, "Under Armour": 20}

    for brand in brands:
        base = base_shares.get(brand, 30)
        # Add seasonality (peak in Sept/Jan for athletic wear) and noise
        seasonal = np.array([
            5 * np.sin(2 * np.pi * (i + 9) / 52) for i in range(52)
        ])
        noise = np.random.normal(0, 3, 52)
        trend = np.linspace(0, np.random.uniform(-5, 5), 52)
        values = np.clip(base + seasonal + noise + trend, 5, 100)[:len(weeks)]
        data[brand] = values.astype(int)

    return pd.DataFrame(data, index=weeks)


# ── Analysis Functions ─────────────────────────────────────────────────────
def calculate_share_of_search(df):
    """Share of search = brand interest / total category interest."""
    total = df.sum(axis=1)
    sos = df.divide(total, axis=0) * 100
    return sos


def calculate_yoy_change(df):
    """YoY change in search interest for each brand."""
    if len(df) >= 52:
        recent = df.tail(26).mean()
        prior = df.head(26).mean()
        return ((recent - prior) / prior * 100).round(1)
    return (df.tail(4).mean() - df.head(4).mean()) / df.head(4).mean() * 100


def identify_opportunity_gaps(sos_df, focus_brand):
    """
    Identify periods where focus brand lost share — potential missed opportunity.
    """
    avg_sos = sos_df[focus_brand].mean()
    gaps = sos_df[sos_df[focus_brand] < avg_sos * 0.85][[focus_brand]]
    gaps['gap_vs_avg'] = gaps[focus_brand] - avg_sos
    return gaps


# ── Visualisations ─────────────────────────────────────────────────────────
def plot_share_of_search(sos_df, focus_brand):
    fig, ax = plt.subplots(figsize=(14, 6))
    colors = sns.color_palette("tab10", len(sos_df.columns))

    for col, color in zip(sos_df.columns, colors):
        lw = 2.5 if col == focus_brand else 1.5
        alpha = 1.0 if col == focus_brand else 0.6
        ax.plot(sos_df.index, sos_df[col], label=col,
                linewidth=lw, alpha=alpha, color=color)

    # Highlight focus brand
    ax.fill_between(sos_df.index, sos_df[focus_brand], alpha=0.1,
                    color=colors[list(sos_df.columns).index(focus_brand)])

    ax.set_title(f'Share of Search — {CATEGORY}\n(Weekly, Last 12 Months)',
                 fontsize=13, fontweight='bold')
    ax.set_ylabel('Share of Search (%)')
    ax.set_xlabel('')
    ax.legend(loc='upper right', fontsize=10)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'{x:.0f}%'))
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/01_share_of_search.png")
    plt.close()
    print("  ✓ Share of search chart saved")


def plot_competitive_benchmark(df, yoy_changes):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

    # Current average interest
    avg_interest = df.tail(4).mean().sort_values(ascending=True)
    colors = ['#1f77b4' if b == FOCUS_BRAND else '#aec7e8' for b in avg_interest.index]
    ax1.barh(avg_interest.index, avg_interest.values, color=colors)
    ax1.set_title('Average Search Interest\n(Last 4 Weeks)', fontweight='bold')
    ax1.set_xlabel('Relative Search Interest (0-100)')

    # YoY change
    yoy_sorted = yoy_changes.sort_values(ascending=True)
    colors2 = ['#d62728' if v < 0 else '#2ca02c' for v in yoy_sorted]
    ax2.barh(yoy_sorted.index, yoy_sorted.values, color=colors2)
    ax2.axvline(0, color='black', linewidth=1)
    ax2.set_title('YoY Change in Search Interest\n(H2 vs H1)', fontweight='bold')
    ax2.set_xlabel('YoY Change (%)')
    for i, (idx, val) in enumerate(yoy_sorted.items()):
        label = f"+{val:.1f}%" if val >= 0 else f"{val:.1f}%"
        ax2.text(val + 0.3, i, label, va='center', fontsize=9)

    plt.suptitle(f'Competitive Benchmark — {CATEGORY}', fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/02_competitive_benchmark.png")
    plt.close()
    print("  ✓ Competitive benchmark chart saved")


def plot_opportunity_gaps(df, gaps, focus_brand):
    fig, ax = plt.subplots(figsize=(14, 5))
    sos = calculate_share_of_search(df)
    avg = sos[focus_brand].mean()

    ax.plot(sos.index, sos[focus_brand], linewidth=2,
            color='steelblue', label=f'{focus_brand} Share of Search')
    ax.axhline(avg, color='gray', linestyle='--', linewidth=1, label=f'Average ({avg:.1f}%)')
    ax.fill_between(sos.index,
                    sos[focus_brand],
                    avg,
                    where=(sos[focus_brand] < avg * 0.85),
                    alpha=0.3, color='red', label='Underperformance Gap')
    ax.set_title(f'{focus_brand} — Share of Search Gap Analysis',
                 fontsize=13, fontweight='bold')
    ax.set_ylabel('Share of Search (%)')
    ax.legend()
    plt.tight_layout()
    plt.savefig(f"{OUTPUT_DIR}/03_opportunity_gaps.png")
    plt.close()
    print("  ✓ Opportunity gap analysis chart saved")


# ── Automated Brief ────────────────────────────────────────────────────────
def generate_brief(df, sos_df, yoy_changes, focus_brand):
    recent_sos = sos_df[focus_brand].tail(4).mean()
    peak_competitor = sos_df.drop(columns=[focus_brand]).tail(4).mean().idxmax()
    peak_comp_sos = sos_df[peak_competitor].tail(4).mean()
    focus_yoy = yoy_changes[focus_brand]
    comp_yoy = yoy_changes.drop(index=focus_brand)
    growing_competitors = comp_yoy[comp_yoy > 0].index.tolist()

    print("\n" + "="*60)
    print(f"  COMPETITIVE BRIEF: {focus_brand} in {CATEGORY}")
    print("="*60)
    print(f"\n  CURRENT POSITION:")
    print(f"  {focus_brand} holds {recent_sos:.1f}% share of search")
    print(f"  vs. closest competitor {peak_competitor} at {peak_comp_sos:.1f}%")
    print(f"  YoY search interest change: {focus_yoy:+.1f}%")
    print(f"\n  COMPETITIVE DYNAMICS:")
    if growing_competitors:
        print(f"  Growing competitors: {', '.join(growing_competitors)}")
    print(f"\n  KEY OPPORTUNITIES:")
    if focus_yoy < 0:
        print(f"  ⚠  {focus_brand} is losing share YoY — defensive investment")
        print(f"     needed to protect current position.")
    else:
        print(f"  ✓  {focus_brand} is growing YoY — opportunity to press")
        print(f"     advantage during peak seasons.")
    gaps = identify_opportunity_gaps(sos_df, focus_brand)
    if len(gaps) > 0:
        print(f"  ⚠  {len(gaps)} weeks of below-average performance identified —")
        print(f"     review investment levels during these periods.")
    print("="*60 + "\n")


# ── Main ───────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print(f"\n🚀 Running Competitive Analysis for {FOCUS_BRAND} in {CATEGORY}...\n")
    df = fetch_trends_data(BRANDS, TIMEFRAME, GEO)
    sos_df = calculate_share_of_search(df)
    yoy_changes = calculate_yoy_change(df)
    gaps = identify_opportunity_gaps(sos_df, FOCUS_BRAND)

    print("Generating charts...")
    plot_share_of_search(sos_df, FOCUS_BRAND)
    plot_competitive_benchmark(df, yoy_changes)
    plot_opportunity_gaps(df, gaps, FOCUS_BRAND)
    generate_brief(df, sos_df, yoy_changes, FOCUS_BRAND)
    print(f"✅ All outputs saved to /{OUTPUT_DIR}/\n")
