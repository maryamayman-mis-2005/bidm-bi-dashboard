from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

st.set_page_config(
    page_title="Sales Executive BI Dashboard",
    page_icon="📊",
    layout="wide",
)


@st.cache_data
def load_data() -> pd.DataFrame:
    data_path = Path(__file__).parent / "data" / "sales_data.csv"
    df = pd.read_csv(data_path)

    # Parse DD/MM/YYYY dates accurately
    df["Order Date"] = pd.to_datetime(df["Order Date"], dayfirst=True, errors="coerce")
    df["Ship Date"] = pd.to_datetime(df["Ship Date"], dayfirst=True, errors="coerce")
    df["YearMonth"] = df["Order Date"].dt.to_period("M").astype(str)
    df["Year"] = df["Order Date"].dt.year

    # Ensure Sales is numeric and clean
    df["Sales"] = pd.to_numeric(df["Sales"], errors="coerce").fillna(0.0)
    df["Shipping_Days"] = (df["Ship Date"] - df["Order Date"]).dt.days.clip(lower=0)

    return df


df = load_data()

# Sidebar OLAP Filters (4 interactive filters)
st.sidebar.header("🎛️ OLAP Filters")

year_opts = sorted(df["Year"].dropna().unique().tolist())
region_opts = sorted(df["Region"].dropna().unique().tolist())
category_opts = sorted(df["Category"].dropna().unique().tolist())
segment_opts = sorted(df["Segment"].dropna().unique().tolist())

selected_years = st.sidebar.multiselect("Year", options=year_opts, default=year_opts)
selected_regions = st.sidebar.multiselect("Region", options=region_opts, default=region_opts)
selected_categories = st.sidebar.multiselect("Category", options=category_opts, default=category_opts)
selected_segments = st.sidebar.multiselect("Segment", options=segment_opts, default=segment_opts)

filtered_df = df[
    df["Year"].isin(selected_years)
    & df["Region"].isin(selected_regions)
    & df["Category"].isin(selected_categories)
    & df["Segment"].isin(selected_segments)
].copy()

# Guard against empty filter results
if filtered_df.empty:
    st.warning("⚠️ No records match the current filter selection. Please select at least one option in each filter.")
    st.stop()

# Title & Subtitle
st.title("📊 Sales Executive BI Dashboard")
st.caption("Interactive sales performance dashboard across Years, Regions, Categories, and Customer Segments")

# 4 KPI Cards with context
total_sales = filtered_df["Sales"].sum()
overall_sales = df["Sales"].sum()
sales_share = (total_sales / overall_sales * 100.0) if overall_sales > 0 else 0.0

unique_orders = filtered_df["Order ID"].nunique()
avg_order_val = total_sales / max(unique_orders, 1)
avg_ship_days = filtered_df["Shipping_Days"].mean()

k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Sales", f"${total_sales:,.0f}", f"{sales_share:.1f}% of dataset")
k2.metric("Unique Orders", f"{unique_orders:,}", f"{len(filtered_df):,} line items")
k3.metric("Avg Order Value", f"${avg_order_val:,.2f}", "Per unique order")
k4.metric("Avg Shipping Time", f"{avg_ship_days:.1f} days", "Order to ship")

# Automated Business Insights (if / elif / else)
top_cat_row = (
    filtered_df.groupby("Category", as_index=False)["Sales"]
    .sum()
    .sort_values("Sales", ascending=False)
    .iloc[0]
)
top_cat_share = (top_cat_row["Sales"] / total_sales * 100.0) if total_sales > 0 else 0.0

if avg_ship_days > 4.5:
    st.warning(
        f"⚠️ Shipping Alert: Average shipping time is {avg_ship_days:.1f} days. "
        f"Top category is {top_cat_row['Category']} (${top_cat_row['Sales']:,.0f}, {top_cat_share:.1f}% of filtered sales)."
    )
elif top_cat_share >= 40.0:
    st.info(
        f"ℹ️ Category Concentration: {top_cat_row['Category']} leads with ${top_cat_row['Sales']:,.0f} "
        f"({top_cat_share:.1f}% of filtered sales) and avg shipping time of {avg_ship_days:.1f} days."
    )
else:
    st.success(
        f"✅ Balanced Mix: Top category is {top_cat_row['Category']} ({top_cat_share:.1f}% of filtered sales) "
        f"with avg shipping time of {avg_ship_days:.1f} days."
    )

st.divider()

# Row 1: Visual 1 (Ranked Bar) & Visual 2 (Dual-Axis Monthly Trend)
col_left, col_right = st.columns(2)

with col_left:
    st.subheader("1. Top Sub-Categories by Sales")
    sub_cat_df = (
        filtered_df.groupby(["Sub-Category", "Category"], as_index=False)["Sales"]
        .sum()
        .sort_values("Sales", ascending=True)
        .tail(10)
    )
    fig_bar = px.bar(
        sub_cat_df,
        x="Sales",
        y="Sub-Category",
        color="Category",
        orientation="h",
        text_auto=".3s",
        template="plotly_dark",
        labels={"Sales": "Total Sales ($)", "Sub-Category": "Sub-Category"},
    )
    fig_bar.update_layout(height=370, margin=dict(l=10, r=10, t=25, b=10))
    st.plotly_chart(fig_bar, use_container_width=True)

with col_right:
    st.subheader("2. Monthly Sales & Order Volume Trend")
    monthly_df = (
        filtered_df[filtered_df["YearMonth"] != "NaT"]
        .groupby("YearMonth", as_index=False)
        .agg(
            Sales=("Sales", "sum"),
            Orders=("Order ID", "nunique"),
        )
        .sort_values("YearMonth")
    )

    fig_trend = make_subplots(specs=[[{"secondary_y": True}]])
    fig_trend.add_trace(
        go.Bar(
            x=monthly_df["YearMonth"],
            y=monthly_df["Sales"],
            name="Sales ($)",
            marker_color="#3B82F6",
        ),
        secondary_y=False,
    )
    fig_trend.add_trace(
        go.Scatter(
            x=monthly_df["YearMonth"],
            y=monthly_df["Orders"],
            name="Unique Orders",
            mode="lines+markers",
            line=dict(color="#10B981", width=2.5),
        ),
        secondary_y=True,
    )
    fig_trend.update_layout(
        hovermode="x unified",
        template="plotly_dark",
        height=370,
        margin=dict(l=10, r=10, t=25, b=10),
    )
    fig_trend.update_yaxes(title_text="Sales ($)", secondary_y=False)
    fig_trend.update_yaxes(title_text="Unique Orders", secondary_y=True)
    st.plotly_chart(fig_trend, use_container_width=True)

# Row 2: Visual 3 (Bubble Scatter of Orders vs Sales by State with OLS Trendline)
st.subheader("3. Order Volume vs. Total Sales by State (Bubble Size = Avg Order Value, Color = Region)")
state_df = (
    filtered_df.groupby(["State", "Region"], as_index=False)
    .agg(
        Orders=("Order ID", "nunique"),
        Sales=("Sales", "sum"),
    )
)
state_df = state_df[state_df["Orders"] > 0].copy()
state_df["Avg_Order_Value"] = (state_df["Sales"] / state_df["Orders"]).clip(lower=1.0)

fig_scatter = px.scatter(
    state_df,
    x="Orders",
    y="Sales",
    size="Avg_Order_Value",
    color="Region",
    hover_name="State",
    hover_data=["Avg_Order_Value"],
    trendline="ols",
    template="plotly_dark",
    labels={
        "Orders": "Unique Orders",
        "Sales": "Total Sales ($)",
        "Avg_Order_Value": "Avg Order Value ($)",
    },
)
fig_scatter.update_layout(height=390, margin=dict(l=10, r=10, t=25, b=10))
st.plotly_chart(fig_scatter, use_container_width=True)

# Scorecard Table + CSV Download
st.subheader("📋 Region Performance Scorecard & Export")
region_scorecard = (
    filtered_df.groupby("Region", as_index=False)
    .agg(
        Sales=("Sales", "sum"),
        Orders=("Order ID", "nunique"),
        Avg_Ship_Days=("Shipping_Days", "mean"),
    )
    .sort_values("Sales", ascending=False)
)

st.dataframe(
    region_scorecard,
    use_container_width=True,
    hide_index=True,
    column_config={
        "Sales": st.column_config.ProgressColumn(
            "Total Sales ($)",
            format="$%.0f",
            min_value=0,
            max_value=max(float(region_scorecard["Sales"].max()), 1.0),
        ),
        "Orders": st.column_config.NumberColumn("Unique Orders", format="%d"),
        "Avg_Ship_Days": st.column_config.NumberColumn("Avg Ship Days", format="%.1f d"),
    },
)

csv_bytes = filtered_df.to_csv(index=False).encode("utf-8")
st.download_button(
    label="⬇️ Download Filtered Data (CSV)",
    data=csv_bytes,
    file_name="filtered_sales_data.csv",
    mime="text/csv",
)