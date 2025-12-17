import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Advanced E-Commerce Analytics", layout="wide")

@st.cache_data
def load_data():
    df = pd.read_csv("ecommerce_data_advanced.csv", parse_dates=["OrderDate"])
    df["Month"] = df["OrderDate"].dt.to_period("M").astype(str)
    return df

df = load_data()

# Sidebar Filters
st.sidebar.title("🎛 Filters")

date_range = st.sidebar.date_input(
    "Date Range",
    [df["OrderDate"].min(), df["OrderDate"].max()]
)

region = st.sidebar.multiselect("Region", df["Region"].unique(), df["Region"].unique())
category = st.sidebar.multiselect("Category", df["Category"].unique(), df["Category"].unique())
segment = st.sidebar.multiselect("Segment", df["Segment"].unique(), df["Segment"].unique())
customer_type = st.sidebar.multiselect("Customer Type", df["CustomerType"].unique(), df["CustomerType"].unique())

filtered_df = df[
    (df["OrderDate"] >= pd.to_datetime(date_range[0])) &
    (df["OrderDate"] <= pd.to_datetime(date_range[1])) &
    (df["Region"].isin(region)) &
    (df["Category"].isin(category)) &
    (df["Segment"].isin(segment)) &
    (df["CustomerType"].isin(customer_type))
]

# KPIs
revenue = filtered_df["Sales"].sum()
profit = filtered_df["Profit"].sum()
orders = filtered_df["OrderID"].nunique()
customers = filtered_df["CustomerID"].nunique()
aov = revenue / orders if orders else 0
profit_margin = (profit / revenue) * 100 if revenue else 0
repeat_rate = (filtered_df[filtered_df["CustomerType"]=="Repeat"]["CustomerID"].nunique() / customers * 100) if customers else 0
avg_discount = filtered_df["Discount"].mean() * 100

st.title("🛒 Advanced E-Commerce Analytics Platform")

k1, k2, k3, k4, k5, k6, k7 = st.columns(7)
k1.metric("Revenue", f"₹{revenue:,.0f}")
k2.metric("Profit", f"₹{profit:,.0f}")
k3.metric("Orders", orders)
k4.metric("Customers", customers)
k5.metric("AOV", f"₹{aov:,.0f}")
k6.metric("Profit Margin", f"{profit_margin:.2f}%")
k7.metric("Repeat Customer %", f"{repeat_rate:.1f}%")

st.divider()

# Monthly Trend
st.subheader("📈 Monthly Revenue Trend")
monthly = filtered_df.groupby("Month")["Sales"].sum().reset_index()
st.plotly_chart(px.line(monthly, x="Month", y="Sales", markers=True), use_container_width=True)

# Category & Segment Heatmap
st.subheader("🔥 Category × Segment Revenue")
heatmap = pd.pivot_table(filtered_df, values="Sales", index="Category", columns="Segment", aggfunc="sum")
st.plotly_chart(px.imshow(heatmap, text_auto=True), use_container_width=True)

# Discount Analysis
st.subheader("💸 Discount vs Profit Impact")
st.plotly_chart(
    px.scatter(filtered_df, x="Discount", y="Profit", size="Sales", color="Category"),
    use_container_width=True
)

# Top Customers
st.subheader("👤 Top Customers by Revenue")
top_customers = filtered_df.groupby("CustomerID")["Sales"].sum().sort_values(ascending=False).head(10).reset_index()
st.plotly_chart(px.bar(top_customers, x="Sales", y="CustomerID", orientation="h"), use_container_width=True)

# Product Profitability
st.subheader("📦 Product Profitability")
product_profit = filtered_df.groupby("Product")[["Sales","Profit"]].sum().reset_index()
st.plotly_chart(px.scatter(product_profit, x="Sales", y="Profit", text="Product"), use_container_width=True)

# Data Table
st.subheader("📄 Transaction Data")
st.dataframe(filtered_df, use_container_width=True)

# Download
st.download_button(
    "⬇ Download Filtered Data",
    filtered_df.to_csv(index=False).encode("utf-8"),
    "ecommerce_advanced_data.csv",
    "text/csv"
)
