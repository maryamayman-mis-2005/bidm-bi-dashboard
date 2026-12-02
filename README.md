# Sales Executive BI Dashboard

Interactive Business Intelligence dashboard built with **Streamlit**, **Plotly**, and **Pandas** to analyze sales performance across years, regions, categories, and customer segments.

## Key Features
- **Interactive OLAP Filtering:** Slice and dice data by Year, Region, Category, and Segment with empty-state protection.
- **Executive KPIs & Automated Insights:** Tracks Total Sales, Unique Orders, Average Order Value, and Average Shipping Time with conditional business alerts.
- **Interactive Plotly Visuals:** Top sub-categories horizontal bar chart, dual-axis monthly sales and order trend, and state-level bubble scatter with an OLS trendline.
- **Region Scorecard & CSV Export:** Summarizes performance by region and provides one-click download of filtered records.

## Live Demo
- **Streamlit App:** `https://<maryamayman-mis-2005>-bidm-bi-dashboard.streamlit.app`

## Run Locally
```bash
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py