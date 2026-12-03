import streamlit as st
import pandas as pd
import plotly.express as px

# Page Configuration
st.set_page_config(page_title="Retail Sales Dashboard", layout="wide")
st.title("📊 Retail Sales & Profit Analytics Dashboard")
st.markdown("Interactive dashboard built using Python and Streamlit to analyze retail sales, profit, and customer segments.")

# Load Dataset (Replace the filename below with your exact CSV filename)
@st.cache_data
def load_data():
    df = pd.read_csv("cleaned_retail_orders.csv")
    return df

try:
    df = load_data()

    # Sidebar Filters
    st.sidebar.header("Filter Data")
    region = st.sidebar.multiselect(
        "Select Region:",
        options=df["region"].unique(),
        default=df["region"].unique()
    )
    segment = st.sidebar.multiselect(
        "Select Customer Segment:",
        options=df["segment"].unique(),
        default=df["segment"].unique()
    )

    # Filter Dataframe
    filtered_df = df[(df["region"].isin(region)) & (df["segment"].isin(segment))]

    # Key Performance Indicators (KPIs)
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Revenue", f"${filtered_df['total_sales'].sum():,.0f}")
    col2.metric("Total Profit", f"${filtered_df['profit'].sum():,.0f}")
    col3.metric("Total Quantity", f"{filtered_df['quantity'].sum():,}")
    col4.metric("Total Orders", f"{filtered_df['order_id'].nunique():,}")

    st.markdown("---")

    # Charts Section
    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        sales_by_cat = filtered_df.groupby("category", as_index=False)["total_sales"].sum()
        fig1 = px.bar(
            sales_by_cat,
            x="category",
            y="total_sales",
            title="Total Sales by Category",
            color="category",
            text_auto=".2s"
        )
        st.plotly_chart(fig1, use_container_width=True)

    with chart_col2:
        profit_by_subcat = (
            filtered_df.groupby("sub_category", as_index=False)["profit"]
            .sum()
            .sort_values(by="profit", ascending=False)
            .head(10)
        )
        fig2 = px.bar(
            profit_by_subcat,
            x="profit",
            y="sub_category",
            orientation="h",
            title="Top 10 Sub-Categories by Profit",
            color="profit",
            color_continuous_scale="Blues"
        )
        st.plotly_chart(fig2, use_container_width=True)

except Exception as e:
    st.error(f"Error loading data: {e}. Please verify your CSV filename and column names.")
