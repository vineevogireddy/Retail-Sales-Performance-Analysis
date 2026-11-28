import streamlit as st
import pandas as pd
import plotly.express as px
import html
import streamlit.components.v1 as components
from pathlib import Path
# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Retail Sales Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================================
# 2. PROFESSIONAL DARK THEME
# =====================================================

st.markdown("""
<style>
.stApp {
    background-color: #0B1120;
    color: #F1F5F9;
}

[data-testid="stSidebar"] {
    background-color: #111C30;
}

h1 {
    color: #38BDF8 !important;
    font-weight: 800;
}

h2, h3 {
    color: #5EEAD4 !important;
}

p, label {
    color: #E2E8F0;
}

[data-testid="stMetric"] {
    background-color: #17243A;
    border: 1px solid #263B55;
    padding: 18px;
    border-radius: 12px;
}

[data-testid="stMetricValue"] {
    color: #2DD4BF;
}

[data-testid="stMetricLabel"] {
    color: #CBD5E1;
}

[data-testid="stPlotlyChart"] {
    background-color: #111C30;
    border: 1px solid #263B55;
    border-radius: 12px;
    padding: 10px;
}

.stDownloadButton button {
    background-color: #0D9488;
    color: white;
    border-radius: 8px;
    border: none;
    padding: 10px 20px;
}

.stDownloadButton button:hover {
    background-color: #14B8A6;
    color: white;
}

hr {
    border-color: #263B55;
}

.recommendation-card {
    background-color: #17243A;
    border: 1px solid #2DD4BF;
    border-left: 5px solid #2DD4BF;
    border-radius: 12px;
    padding: 18px;
    margin-bottom: 14px;
    color: #F1F5F9;
    font-size: 16px;
}

.recommendation-title {
    color: #38BDF8;
    font-size: 18px;
    font-weight: bold;
    margin-bottom: 8px;
}

.customer-table {
    width: 100%;
    border-collapse: collapse;
    background-color: #111C30;
    color: #F1F5F9;
    font-family: Arial, sans-serif;
    border-radius: 10px;
    overflow: hidden;
}

.customer-table th {
    background-color: #0F766E;
    color: white;
    padding: 14px;
    text-align: left;
}

.customer-table td {
    padding: 12px 14px;
    border-bottom: 1px solid #263B55;
}

.customer-table tr:nth-child(even) {
    background-color: #17243A;
}

.customer-table tr:hover {
    background-color: #263B55;
}

.customer-table .number {
    text-align: right;
    font-variant-numeric: tabular-nums;
}
</style>
""", unsafe_allow_html=True)


# =====================================================
# 3. COMMON CHART THEME
# =====================================================

DARK_COLORS = [
    "#2DD4BF",
    "#38BDF8",
    "#F59E0B",
    "#A78BFA",
    "#F472B6"
]


def apply_dark_theme(fig):

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#0B1120",
        plot_bgcolor="#111C30",
        font=dict(
            color="#F1F5F9",
            family="Arial",
            size=13
        ),
        title_font=dict(
            color="#38BDF8",
            size=20
        ),
        legend=dict(
            font=dict(color="#F1F5F9")
        ),
        margin=dict(
            l=30,
            r=30,
            t=65,
            b=30
        ),
        hoverlabel=dict(
            bgcolor="#17243A",
            font_color="#FFFFFF"
        )
    )

    fig.update_xaxes(
        color="#E2E8F0",
        gridcolor="#263B55",
        zerolinecolor="#263B55"
    )

    fig.update_yaxes(
        color="#E2E8F0",
        gridcolor="#263B55",
        zerolinecolor="#263B55"
    )

    return fig


# =====================================================
# 4. LOAD DATASET
# =====================================================

@st.cache_data
def load_data():
    DATA_PATH = Path(__file__).resolve().parent / "data" / "SampleSuperstore.csv"

    df = pd.read_csv(DATA_PATH, encoding="latin1")

    df["Order Date"] = pd.to_datetime(
        df["Order Date"], errors="coerce"
    )

    return df


df = load_data()

df = df.dropna(subset=["Order Date"]).copy()

if df.empty:
    st.error("No valid order dates found in the dataset.")
    st.stop()


# =====================================================
# 5. DASHBOARD HEADER
# =====================================================

st.title("📊 Retail Sales Performance Dashboard")

st.markdown(
    "### Business Intelligence | Sales | Profit | Customers"
)

st.caption(
    "An interactive dashboard for retail business performance analysis."
)

st.divider()


# =====================================================
# 6. SIDEBAR FILTERS
# =====================================================

st.sidebar.title("🎯 Dashboard Filters")

st.sidebar.markdown(
    "Select options to analyse business performance."
)

region = st.sidebar.multiselect(
    "🌍 Select Region",
    options=sorted(df["Region"].dropna().unique()),
    default=sorted(df["Region"].dropna().unique()),
    key="region_filter"
)

category = st.sidebar.multiselect(
    "📦 Select Category",
    options=sorted(df["Category"].dropna().unique()),
    default=sorted(df["Category"].dropna().unique()),
    key="category_filter"
)

segment = st.sidebar.multiselect(
    "👥 Select Customer Segment",
    options=sorted(df["Segment"].dropna().unique()),
    default=sorted(df["Segment"].dropna().unique()),
    key="segment_filter"
)

ship_mode = st.sidebar.multiselect(
    "🚚 Select Ship Mode",
    options=sorted(df["Ship Mode"].dropna().unique()),
    default=sorted(df["Ship Mode"].dropna().unique()),
    key="ship_mode_filter"
)

st.sidebar.subheader("📅 Date Range")

min_date = df["Order Date"].min().date()
max_date = df["Order Date"].max().date()

date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
    key="date_range_filter"
)

if isinstance(date_range, (tuple, list)):

    if len(date_range) == 2:
        start_date, end_date = date_range

    elif len(date_range) == 1:
        start_date = end_date = date_range[0]

    else:
        start_date, end_date = min_date, max_date

else:
    start_date = end_date = date_range


# =====================================================
# 7. APPLY ALL FILTERS
# =====================================================

filtered_df = df[
    (df["Region"].isin(region)) &
    (df["Category"].isin(category)) &
    (df["Segment"].isin(segment)) &
    (df["Ship Mode"].isin(ship_mode)) &
    (df["Order Date"].dt.date >= start_date) &
    (df["Order Date"].dt.date <= end_date)
].copy()

st.sidebar.divider()

st.sidebar.metric(
    "Filtered Records",
    f"{len(filtered_df):,}"
)


# =====================================================
# 8. CHECK FILTERED DATA
# =====================================================

if filtered_df.empty:

    st.warning(
        "No data available for the selected filters. "
        "Please select different filter options."
    )

    st.stop()


# =====================================================
# 9. BUSINESS OVERVIEW - KPI METRICS
# =====================================================

st.subheader("📌 Business Overview")

total_sales = filtered_df["Sales"].sum()
total_profit = filtered_df["Profit"].sum()
total_orders = filtered_df["Order ID"].nunique()
total_customers = filtered_df["Customer ID"].nunique()

average_order_value = (
    total_sales / total_orders if total_orders else 0
)

profit_margin = (
    total_profit / total_sales * 100
    if total_sales else 0
)

col1, col2, col3 = st.columns(3)

col1.metric(
    "💰 Total Sales",
    f"${total_sales:,.2f}"
)

col2.metric(
    "📈 Total Profit",
    f"${total_profit:,.2f}"
)

col3.metric(
    "🛒 Total Orders",
    f"{total_orders:,}"
)

col4, col5, col6 = st.columns(3)

col4.metric(
    "👥 Customers",
    f"{total_customers:,}"
)

col5.metric(
    "🧾 Average Order Value",
    f"${average_order_value:,.2f}"
)

col6.metric(
    "📊 Profit Margin",
    f"{profit_margin:.2f}%"
)

st.divider()
# =====================================================
# 10. SALES AND PROFIT ANALYSIS
# =====================================================

st.subheader("📈 Sales & Profit Analysis")

col1, col2 = st.columns(2)


# CATEGORY SALES PIE CHART

with col1:

    category_sales = (
        filtered_df.groupby(
            "Category",
            as_index=False
        )["Sales"].sum()
    )

    fig1 = px.pie(
        category_sales,
        names="Category",
        values="Sales",
        hole=0.55,
        title="Sales Distribution by Category",
        color_discrete_sequence=DARK_COLORS
    )

    fig1.update_traces(
        textinfo="label+percent",
        textposition="inside",
        marker=dict(
            line=dict(
                color="#0B1120",
                width=3
            )
        )
    )

    fig1 = apply_dark_theme(fig1)

    st.plotly_chart(
        fig1,
        use_container_width=True,
        key="category_pie"
    )


# SEGMENT PROFIT BAR CHART

with col2:

    segment_profit = (
        filtered_df.groupby(
            "Segment",
            as_index=False
        )["Profit"].sum()
    )

    fig2 = px.bar(
        segment_profit,
        x="Segment",
        y="Profit",
        color="Segment",
        title="Profit by Customer Segment",
        text_auto=".2s",
        color_discrete_sequence=DARK_COLORS
    )

    fig2.update_traces(
        marker_line_width=0,
        textposition="outside"
    )

    fig2 = apply_dark_theme(fig2)

    st.plotly_chart(
        fig2,
        use_container_width=True,
        key="segment_profit"
    )


# =====================================================
# 11. REGIONAL PERFORMANCE
# =====================================================

st.divider()

st.subheader("🌍 Regional Sales Performance")

region_data = (
    filtered_df.groupby(
        "Region",
        as_index=False
    )[["Sales", "Profit"]].sum()
)

fig3 = px.bar(
    region_data,
    x="Region",
    y=["Sales", "Profit"],
    barmode="group",
    title="Sales vs Profit by Region",
    color_discrete_map={
        "Sales": "#2DD4BF",
        "Profit": "#F59E0B"
    }
)

fig3 = apply_dark_theme(fig3)

st.plotly_chart(
    fig3,
    use_container_width=True,
    key="regional_performance"
)


# =====================================================
# 12. MONTHLY SALES TREND
# =====================================================

st.divider()

st.subheader("📅 Monthly Sales Trend")

monthly_df = filtered_df.copy()

monthly_df["Month"] = (
    monthly_df["Order Date"]
    .dt.to_period("M")
    .astype(str)
)

monthly_sales = (
    monthly_df.groupby(
        "Month",
        as_index=False
    )["Sales"].sum()
)

monthly_sales = monthly_sales.sort_values("Month")

fig4 = px.line(
    monthly_sales,
    x="Month",
    y="Sales",
    markers=True,
    title="Monthly Sales Growth",
    color_discrete_sequence=["#2DD4BF"]
)

fig4.update_traces(
    line=dict(width=4),
    marker=dict(
        size=9,
        color="#38BDF8"
    ),
    fill="tozeroy",
    fillcolor="rgba(45,212,191,0.10)"
)

fig4 = apply_dark_theme(fig4)

st.plotly_chart(
    fig4,
    use_container_width=True,
    key="monthly_sales"
)


# =====================================================
# 13. TOP 10 PRODUCTS
# =====================================================

st.divider()

st.subheader("🏆 Top 10 Best-Selling Products")

top_products = (
    filtered_df.groupby(
        "Product Name",
        as_index=False
    )
    .agg({
        "Sales": "sum",
        "Profit": "sum"
    })
    .sort_values(
        by="Sales",
        ascending=False
    )
    .head(10)
    .sort_values(
        by="Sales",
        ascending=True
    )
)

fig5 = px.bar(
    top_products,
    x="Sales",
    y="Product Name",
    orientation="h",
    color="Profit",
    color_continuous_scale=[
        "#164E63",
        "#0D9488",
        "#2DD4BF",
        "#F59E0B"
    ],
    text_auto=".2s",
    title="Top 10 Products by Sales"
)

fig5.update_layout(
    height=600,
    coloraxis_colorbar=dict(
        title="Profit"
    )
)

fig5.update_traces(
    marker_line_width=0
)

fig5 = apply_dark_theme(fig5)

st.plotly_chart(
    fig5,
    use_container_width=True,
    key="top_products"
)
# =====================================================
# 14. CUSTOMER ANALYSIS
# =====================================================

st.divider()

st.subheader("👥 Customer Analysis")

customer_data = (
    filtered_df.groupby(
        "Customer Name",
        as_index=False
    )
    .agg({
        "Sales": "sum",
        "Profit": "sum",
        "Order ID": "nunique"
    })
    .rename(columns={
        "Order ID": "Total Orders"
    })
)

# Sort customers by sales for the table

customer_summary = customer_data.sort_values(
    "Sales",
    ascending=False
).reset_index(drop=True)

top_customers = (
    customer_summary
    .head(10)
    .sort_values("Sales", ascending=True)
)

col1, col2 = st.columns(2)


# TOP 10 CUSTOMERS BY SALES

with col1:

    fig_customer_sales = px.bar(
        top_customers,
        x="Sales",
        y="Customer Name",
        orientation="h",
        color="Sales",
        color_continuous_scale=[
            "#164E63",
            "#0D9488",
            "#2DD4BF",
            "#5EEAD4"
        ],
        text_auto=".2s",
        title="Top 10 Customers by Sales"
    )

    fig_customer_sales.update_traces(
        textposition="outside",
        marker_line_width=0
    )

    fig_customer_sales = apply_dark_theme(
        fig_customer_sales
    )

    fig_customer_sales.update_layout(
        height=550,
        coloraxis_colorbar=dict(
            title="Sales ($)"
        )
    )

    st.plotly_chart(
        fig_customer_sales,
        use_container_width=True,
        key="top_customers_sales"
    )


# CUSTOMER SALES VS PROFIT

with col2:

    fig_customer_profit = px.scatter(
        customer_data,
        x="Sales",
        y="Profit",
        size="Total Orders",
        color="Profit",
        hover_name="Customer Name",
        color_continuous_scale=[
            "#312E81",
            "#6366F1",
            "#38BDF8",
            "#2DD4BF"
        ],
        title="Customer Sales vs Profit"
    )

    fig_customer_profit.update_traces(
        marker=dict(
            line=dict(
                color="#F1F5F9",
                width=0.5
            ),
            opacity=0.85
        )
    )

    fig_customer_profit = apply_dark_theme(
        fig_customer_profit
    )

    fig_customer_profit.update_layout(
        height=550,
        coloraxis_colorbar=dict(
            title="Profit ($)"
        )
    )

    st.plotly_chart(
        fig_customer_profit,
        use_container_width=True,
        key="customer_profit_scatter"
    )


# =====================================================
# 15. CUSTOMER PERFORMANCE TABLE
# =====================================================

st.divider()

st.markdown("### 📋 Customer Performance Details")

table_html = """
<!DOCTYPE html>
<html>
<head>
<style>
body {
    background-color: #0B1120;
    font-family: Arial, sans-serif;
    margin: 0;
    padding: 5px;
}

table {
    width: 100%;
    border-collapse: collapse;
    background-color: #111C30;
    color: #F1F5F9;
    border-radius: 10px;
    overflow: hidden;
}

th {
    background-color: #0F766E;
    color: white;
    padding: 14px;
    text-align: left;
    font-size: 14px;
}

td {
    padding: 12px 14px;
    border-bottom: 1px solid #263B55;
    font-size: 14px;
}

tr:nth-child(even) {
    background-color: #17243A;
}

tr:hover {
    background-color: #263B55;
}

.number {
    text-align: right;
    font-variant-numeric: tabular-nums;
}
</style>
</head>
<body>

<table>
<thead>
<tr>
    <th>Customer Name</th>
    <th style="text-align:right;">Total Sales</th>
    <th style="text-align:right;">Total Profit</th>
    <th style="text-align:right;">Total Orders</th>
</tr>
</thead>
<tbody>
"""

for _, row in customer_summary.head(20).iterrows():

    customer_name = html.escape(
        str(row["Customer Name"])
    )

    table_html += f"""
<tr>
    <td>{customer_name}</td>
    <td class="number">${row['Sales']:,.2f}</td>
    <td class="number">${row['Profit']:,.2f}</td>
    <td class="number">{row['Total Orders']}</td>
</tr>
"""

table_html += """
</tbody>
</table>
</body>
</html>
"""

components.html(
    table_html,
    height=750,
    scrolling=True
)
# =====================================================
# 16. DISCOUNT IMPACT ANALYSIS
# =====================================================

st.divider()

st.subheader("💸 Discount Impact Analysis")

discount_analysis = (
    filtered_df.groupby(
        "Discount",
        as_index=False
    )
    .agg(
        Average_Profit=("Profit", "mean"),
        Total_Sales=("Sales", "sum"),
        Total_Orders=("Order ID", "nunique")
    )
    .sort_values("Discount")
)

fig6 = px.bar(
    discount_analysis,
    x="Discount",
    y="Average_Profit",
    color="Average_Profit",
    color_continuous_scale=[
        "#EF4444",
        "#F59E0B",
        "#2DD4BF"
    ],
    text_auto=".2f",
    hover_data=[
        "Total_Sales",
        "Total_Orders"
    ],
    title="Average Profit at Different Discount Levels"
)

fig6.add_hline(
    y=0,
    line_dash="dash",
    line_color="#F59E0B"
)

fig6 = apply_dark_theme(fig6)

st.plotly_chart(
    fig6,
    use_container_width=True,
    key="discount_impact"
)

lowest_profit_discount = discount_analysis.loc[
    discount_analysis["Average_Profit"].idxmin()
]

st.markdown(
    f"""
    <div style="
        background-color:#172235;
        color:#E2E8F0;
        padding:16px;
        border-radius:10px;
        border-left:4px solid #F59E0B;
        margin-top:10px;
    ">
        <span style="color:#F59E0B;font-weight:bold;">
            DISCOUNT INSIGHT
        </span>
        <p style="margin-bottom:0;">
            Discount level
            {lowest_profit_discount['Discount']:.0%}
            has the lowest average profit of
            ${lowest_profit_discount['Average_Profit']:,.2f}.
        </p>
    </div>
    """,
    unsafe_allow_html=True
)


# =====================================================
# 17. SHIPPING PERFORMANCE ANALYSIS
# =====================================================

st.divider()

st.subheader("🚚 Shipping Performance Analysis")

shipping_df = filtered_df.copy()

shipping_df["Ship Date"] = pd.to_datetime(
    shipping_df["Ship Date"],
    errors="coerce"
)

shipping_df["Delivery Days"] = (
    shipping_df["Ship Date"] -
    shipping_df["Order Date"]
).dt.days

shipping_analysis = (
    shipping_df.groupby(
        "Ship Mode",
        as_index=False
    )
    .agg(
        Total_Sales=("Sales", "sum"),
        Total_Profit=("Profit", "sum"),
        Average_Delivery_Days=("Delivery Days", "mean"),
        Total_Orders=("Order ID", "nunique")
    )
)

col1, col2 = st.columns(2)

with col1:

    fig7 = px.bar(
        shipping_analysis,
        x="Ship Mode",
        y="Total_Sales",
        color="Ship Mode",
        text_auto=".2s",
        title="Sales by Shipping Mode",
        color_discrete_sequence=DARK_COLORS
    )

    fig7 = apply_dark_theme(fig7)

    st.plotly_chart(
        fig7,
        use_container_width=True,
        key="shipping_sales"
    )


with col2:

    fig8 = px.bar(
        shipping_analysis,
        x="Ship Mode",
        y="Average_Delivery_Days",
        color="Ship Mode",
        text_auto=".2f",
        title="Average Delivery Days",
        color_discrete_sequence=DARK_COLORS
    )

    fig8 = apply_dark_theme(fig8)

    st.plotly_chart(
        fig8,
        use_container_width=True,
        key="shipping_delivery"
    )


# SHIPPING PERFORMANCE DARK TABLE

st.markdown("### 📋 Shipping Performance Details")

shipping_table_html = """
<style>
.shipping-table {
    width: 100%;
    border-collapse: collapse;
    background-color: #172235;
    color: #E2E8F0;
    border-radius: 10px;
    overflow: hidden;
    font-family: Arial, sans-serif;
}

.shipping-table th {
    background-color: #0F766E;
    color: white;
    padding: 14px;
    text-align: left;
    font-size: 14px;
}

.shipping-table td {
    padding: 13px;
    border-bottom: 1px solid #334155;
    color: #E2E8F0;
    font-size: 13px;
}

.shipping-table tr:nth-child(even) {
    background-color: #1E293B;
}

.shipping-table tr:hover {
    background-color: #334155;
}
</style>

<table class="shipping-table">
<tr>
<th>Ship Mode</th>
<th>Total Sales</th>
<th>Total Profit</th>
<th>Avg Delivery Days</th>
<th>Total Orders</th>
</tr>
"""

for _, row in shipping_analysis.iterrows():

    shipping_table_html += f"""
    <tr>
    <td>{html.escape(str(row['Ship Mode']))}</td>
    <td>${row['Total_Sales']:,.2f}</td>
    <td>${row['Total_Profit']:,.2f}</td>
    <td>{row['Average_Delivery_Days']:.2f}</td>
    <td>{int(row['Total_Orders'])}</td>
    </tr>
    """

shipping_table_html += "</table>"

components.html(
    shipping_table_html,
    height=300,
    scrolling=True
)


# =====================================================
# 18. AUTOMATIC BUSINESS INSIGHTS
# =====================================================

st.divider()

st.subheader("💡 Automatic Business Insights")

category_performance = (
    filtered_df.groupby("Category")["Sales"].sum()
)

region_performance = (
    filtered_df.groupby("Region")["Sales"].sum()
)

product_performance = (
    filtered_df.groupby("Product Name")["Sales"].sum()
)

most_selling_category = category_performance.idxmax()

best_region = region_performance.idxmax()

best_product = product_performance.idxmax()

most_profitable_category = (
    filtered_df.groupby("Category")["Profit"].sum().idxmax()
)

total_sales = filtered_df["Sales"].sum()

total_profit = filtered_df["Profit"].sum()

profit_margin = (
    (total_profit / total_sales) * 100
    if total_sales != 0
    else 0
)

insights = [
    f"The {most_selling_category} category generated the highest sales.",
    f"The {best_region} region contributed the highest sales.",
    f"{best_product} is the best-selling product.",
    f"The {most_profitable_category} category generated the highest profit.",
    f"The overall profit margin is {profit_margin:.2f}%."
]

for insight in insights:

    st.markdown(
        f"""
        <div style="
            background:#172235;
            padding:15px;
            border-radius:10px;
            border-left:4px solid #2DD4BF;
            margin-bottom:10px;
            color:#E2E8F0;
        ">
            {html.escape(insight)}
        </div>
        """,
        unsafe_allow_html=True
    )


# =====================================================
# 19. BUSINESS RECOMMENDATIONS
# =====================================================

st.divider()

st.subheader("🎯 Business Recommendations")

recommendations = [
    "Focus on high-performing product categories to increase revenue.",
    "Improve marketing strategies in regions with lower sales.",
    "Monitor discount levels to avoid unnecessary profit losses.",
    "Promote profitable products to improve overall business performance.",
    "Review shipping performance to improve delivery efficiency.",
    "Analyse customer purchasing patterns to improve customer retention."
]

for recommendation in recommendations:

    st.markdown(
        f"""
        <div style="
            background:#1E293B;
            padding:14px;
            border-radius:10px;
            margin-bottom:9px;
            color:#E2E8F0;
        ">
            <span style="color:#2DD4BF;">✔</span>
            {html.escape(recommendation)}
        </div>
        """,
        unsafe_allow_html=True
    )


# =====================================================
# 20. DOWNLOAD FILTERED DATA
# =====================================================

st.divider()

st.subheader("📥 Download Your Analysis Data")

csv_data = filtered_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Filtered Sales Data",
    data=csv_data,
    file_name="retail_sales_analysis.csv",
    mime="text/csv",
    use_container_width=True
)


# =====================================================
# 21. FOOTER
# =====================================================

st.divider()

st.markdown(
    """
    <div style="
        text-align:center;
        padding:20px;
        color:#94A3B8;
    ">
        <h4 style="color:#2DD4BF;">
            Retail Sales Performance Analysis
        </h4>
        <p>
            Interactive  Dashboard
        </p>
        
    </div>
    """,
    unsafe_allow_html=True
)