# Competitive Analysis & Share of Search Tool

A Python tool that pulls Google Trends data to analyse brand search interest, calculate share of search, and identify periods of competitive underperformance — outputting an automated competitive brief.

---

## The Business Problem

Before a client QBR or annual planning session, you need to answer:
- How does our brand's search interest compare to competitors right now?
- Are we gaining or losing share year-over-year?
- When did we underperform — and by how much?

This tool answers all three and generates a written competitive brief automatically.

---

## How It Works

1. Pulls 52 weeks of search interest data from Google Trends for up to 5 brands
2. Converts raw interest scores into **Share of Search** — a competitive market share proxy
3. Calculates H1 vs H2 momentum to identify growing and declining competitors
4. Flags weeks where the focus brand dropped more than 15% below its average
5. Outputs an automated brief with strategic implications

Includes a simulated data fallback if Google Trends is unavailable — the script never crashes.

---

## Share of Search Formula

```
Share of Search = (Brand Search Interest / Total Category Search Interest) × 100
```

Share of Search is used as a leading indicator of market share — brands with growing search interest typically see revenue share follow within 6–12 months. It's a standard metric in competitive benchmarking.

---

## Key Outputs

### 1. Share of Search Over Time
Weekly share of search for all 5 brands. Focus brand highlighted with thicker line and shading.

![Share of search over time](images/share_of_search.png)

---

### 2. Competitive Benchmark
Left: current average search interest (last 4 weeks). Right: YoY momentum — who is growing and who is declining.

![Competitive benchmark](images/competitive_benchmark.png)

---

### 3. Opportunity Gap Analysis
Weeks where the focus brand's share of search dropped more than 15% below its annual average — highlighted in red. These are the periods to investigate for underinvestment.

![Opportunity gap analysis](images/opportunity_gaps.png)

---

### 4. Automated Competitive Brief (Console Output)

```
============================================================
  COMPETITIVE BRIEF: Nike in Athletic Footwear
============================================================

  CURRENT POSITION:
  Nike holds 33.6% share of search
  vs. closest competitor Adidas at 25.2%
  YoY search interest change: -8.4%

  COMPETITIVE DYNAMICS:
  Growing competitors: Adidas, New Balance

  KEY OPPORTUNITIES:
  ⚠  Nike is losing share YoY — defensive investment
     needed to protect current position.
  ⚠  14 weeks of below-average performance identified —
     review investment levels during these periods.
============================================================
```

---

## Configuration

Change these 5 lines at the top of the script to run on any industry:

```python
BRANDS = ["Nike", "Adidas", "Puma", "New Balance", "Under Armour"]
FOCUS_BRAND = "Nike"
CATEGORY = "Athletic Footwear"
TIMEFRAME = "today 12-m"
GEO = "US"
```

Examples:
- Indian e-commerce: `["Amazon", "Flipkart", "Meesho", "Myntra", "Nykaa"]`, `GEO = "IN"`
- Streaming: `["Netflix", "Disney+", "Prime Video", "Hotstar", "Apple TV+"]`
- QSR: `["McDonald's", "Burger King", "Subway", "Domino's", "KFC"]`

---

## How to Run

```bash
pip install pytrends pandas numpy matplotlib seaborn
python competitive_analysis.py
```

If Google Trends rate-limits the request, the script automatically falls back to simulated data. Charts save to `/outputs/`.

---

## Tools Used
Python · pytrends · pandas · NumPy · Matplotlib · Seaborn
