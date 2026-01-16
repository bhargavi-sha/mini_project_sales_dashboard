import streamlit as st
import duckdb
import pandas as pd

# Connect to DuckDB
con = duckdb.connect("dev.duckdb")

st.set_page_config(page_title="Live Sales Dashboard", layout="wide")

st.title("📊 Live Sales Dashboard")

# Load table from dbt model
df = con.execute("SELECT * FROM my_first_dbt_model").df()

# Filters
st.sidebar.header("Filters")
selected_customer = st.sidebar.selectbox("Select Customer", ["All"] + list(df["customer_name"].unique()))
selected_date = st.sidebar.date_input("Filter by Date", value=None)

filtered_df = df.copy()

if selected_customer != "All":
    filtered_df = filtered_df[filtered_df["customer_name"] == selected_customer]

if selected_date:
    filtered_df = filtered_df[filtered_df["date"] == pd.to_datetime(selected_date)]

# KPI CARDS
total_sales = filtered_df["amount"].sum()
num_orders = len(filtered_df)
avg_sale = round(filtered_df["amount"].mean(), 2)

kpi1, kpi2, kpi3 = st.columns(3)

kpi1.metric("💰 Total Sales", f"₹{total_sales}")
kpi2.metric("📦 Total Orders", num_orders)
kpi3.metric("📊 Average Sale", f"₹{avg_sale}")

# Raw Data Table
st.subheader("📄 Raw Sales Data")
st.dataframe(filtered_df, use_container_width=True)

# Chart 1: Total Sales by Customer
st.subheader("💵 Total Sales by Customer")
chart_customer = con.execute("""
    SELECT customer_name, SUM(amount) AS total_sales
    FROM my_first_dbt_model
    GROUP BY customer_name
""").df()

st.bar_chart(chart_customer, x="customer_name", y="total_sales")

# Chart 2: Daily Sales Trend
st.subheader("📅 Daily Sales Trend")
chart_daily = con.execute("""
    SELECT date, SUM(amount) AS total_sales
    FROM my_first_dbt_model
    GROUP BY date
    ORDER BY date
""").df()

st.line_chart(chart_daily, x="date", y="total_sales")

# Chart 3: Sales Distribution Pie Chart
st.subheader("🥧 Sales Contribution by Customer")
fig = chart_customer.set_index("customer_name")
st.pyplot(fig.plot.pie(y="total_sales", autopct="%1.1f%%", legend=False).figure)
