# 🎬 Netflix Content Intelligence Dashboard

An interactive Business Intelligence dashboard built on top of a completed Netflix EDA notebook — turning static analysis into a live, filterable, executive-facing tool.

## 📌 Project Overview

This project has two layers:

1. **`notebook/NetflixEDA.ipynb`** — the analytical engine. Data cleaning, wrangling, feature engineering, and 15+ areas of exploratory analysis (country, genre, ratings, runtime, actors, directors, correlations, word clouds, business recommendations).
2. **`dashboard/`** — a multi-page Streamlit app that reads the notebook's cleaned output and turns it into an interactive dashboard: 10 pages, sidebar filtering across every dimension, dark Netflix-themed UI, and downloadable tables/charts throughout.

The dashboard never re-runs or duplicates the EDA — it consumes the notebook's cleaned CSVs directly, so the notebook remains the single source of truth.

📄 **Prepping for an interview about this project?** See [`docs/INTERVIEW_PREP.md`](docs/INTERVIEW_PREP.md) for layered explanations (30-second / 2-minute / 5-minute versions) and a deep Q&A on the two hardest decisions in this codebase. The architecture diagram below also lives standalone at `docs/architecture-diagram.svg`.

![Architecture diagram](docs/architecture-diagram.svg)

## 🗂️ Folder Structure

```
Netflix-Content-Intelligence/
├── notebook/
│   └── NetflixEDA.ipynb
├── dashboard/
│   ├── app.py                     # Home page / entry point
│   ├── pages/
│   │   ├── 1_Content_Analysis.py
│   │   ├── 2_Geographical_Analysis.py
│   │   ├── 3_Genre_Analysis.py
│   │   ├── 4_Time_Analysis.py
│   │   ├── 5_Director_Analysis.py
│   │   ├── 6_Actor_Analysis.py
│   │   ├── 7_Correlation.py
│   │   ├── 8_Word_Clouds.py
│   │   └── 9_Insights.py
│   ├── components/
│   │   ├── sidebar.py              # All filters
│   │   ├── cards.py                # KPI card grid
│   │   ├── charts.py               # Reusable Plotly chart builders
│   │   └── tables.py               # Interactive table + CSV download
│   ├── utils/
│   │   ├── loader.py               # Cached data loading (handles exploded vs unique views)
│   │   ├── preprocessing.py        # Shared filter logic
│   │   └── helpers.py              # Formatting + Plotly theming
│   ├── assets/
│   │   └── css.css                 # Netflix dark theme
│   ├── .streamlit/
│   │   └── config.toml             # Streamlit dark theme config
│   └── requirements.txt
├── data/                            # Cleaned CSVs consumed by the dashboard
└── outputs/
```

## ⚠️ A Data Quirk Worth Knowing

The notebook's cleaning step **unnests** `cast`, `country`, and `listed_in` into one row per value — so `netflix_cleaned_data.csv` has ~202K rows but only ~8,807 unique titles. The dashboard's `utils/loader.py` handles this explicitly:

- **Exploded view** (`load_exploded_data()`) is used for genre / country / actor / director breakdowns, where you want one row per value.
- **Deduplicated view** (`load_unique_titles()`) is used for KPI counts and any chart counting titles rather than combinations.

Every page picks the correct view intentionally rather than guessing.

## 🚀 How to Run

```bash
cd Netflix-Content-Intelligence/dashboard
pip install -r requirements.txt
streamlit run app.py
```

The app opens at `http://localhost:8501`. Make sure the `data/` folder (one level above `dashboard/`) contains the three cleaned CSVs.

## 🌐 Deploy a Live Public Link (Streamlit Community Cloud, free)

1. Push this repo to GitHub (public or private).
2. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub.
3. Click **New app**, select this repo, and set:
   - **Main file path**: `dashboard/app.py`
   - **Branch**: `main` (or whichever you push to)
4. Deploy. Streamlit Cloud installs `dashboard/requirements.txt` automatically.
5. You'll get a public URL like `https://<your-app-name>.streamlit.app` — put this directly on your resume and LinkedIn.

Note: Streamlit Community Cloud's free tier runs on shared, resource-constrained containers. If you ever see a query in the SQL Explorer fail with an engine-crash message, that's the isolation layer working as intended — it's designed to catch exactly that kind of environment hiccup without taking down the whole app.

## ✨ Features

- **11 pages**: Home, Content Analysis, Geographical Analysis, Genre Analysis, Time Analysis, Director Analysis, Actor Analysis, Correlation, Word Clouds, Business Insights, **SQL Explorer**
- **SQL Explorer**: run real, arbitrary SQL directly against the cleaned dataset via an embedded DuckDB engine — six example queries plus a free-form query editor. Query execution runs in an isolated worker process with a timeout, so a bad or unexpectedly expensive query can't crash the main app.
- Animated Netflix-style splash screen on first load
- **Global sidebar filters**: Content Type, Country, Genre, Director, Actor, Rating, Release Year, Added Year, Runtime, TV Seasons, Title Search — all charts update dynamically
- **KPI cards**: Total Titles, Movies, TV Shows, Countries, Genres, Directors, Actors, Avg. Runtime, Avg. Seasons, Latest Added
- **Interactive Plotly charts** with hover, zoom, pan, and built-in PNG export
- **Interactive tables** with search, sort, and CSV download
- **World map** (choropleth) for geographic distribution
- **Word clouds** for titles, directors, and actors
- **Dark Netflix-branded theme** throughout

## 🛠️ Tech Stack

Python · Pandas · NumPy · Streamlit · Plotly · WordCloud · Matplotlib

## 🔮 Future Improvements

- Add PyDeck for a 3D geographic view
- Add authentication for a multi-user portfolio demo
- Deploy to Streamlit Community Cloud with a live public URL
- Add a recommendation-engine page (content-based filtering on genre/cast)
- Cache pre-aggregated tables to a Parquet file for faster cold starts on very large filters

## 📝 Resume Description

> Built an end-to-end Netflix content analytics platform: performed exploratory data analysis on 8,800+ titles (cleaning, feature engineering, and business insight generation in Pandas), then engineered a modular, filterable Streamlit + Plotly BI dashboard — including a live SQL query engine (DuckDB) with process-level crash isolation, geographic, genre, temporal, and correlation analytics across an 11-page interactive UI, deployed publicly on Streamlit Community Cloud.

## 🎤 Interview Questions This Project Prepares You For

- How did you handle a dataset where cleaning increased row count 20x (unnesting multi-value columns)? How did you avoid double-counting in downstream aggregations?
- Walk me through how you'd separate an analytical notebook from a production-facing dashboard.
- How do Streamlit's `@st.cache_data` decorators affect performance, and when would cached data go stale?
- How would you scale this dashboard if the dataset were 10x larger?
- What's the difference between counting "distinct titles" vs "rows" in an exploded/unnested table, and why does it matter for KPI accuracy?
- You let users type arbitrary SQL into your app — how did you make that safe? (Answer: restricted to SELECT/WITH statements only, plus running every query in an isolated worker process with a timeout, so a malformed or unexpectedly expensive query can't crash the main application or hang indefinitely.)
- How would you extend this into a content recommendation system?
