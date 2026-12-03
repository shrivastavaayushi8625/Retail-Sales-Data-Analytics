import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Retail Sales Dashboard", layout="wide")
st.title("📊 Interactive Retail Sales & Profit Analytics Dashboard")
st.markdown("Upload your own retail CSV/Excel dataset from the sidebar to analyze your data, or explore the default dataset below.")

# Sidebar: File Uploader for Users
st.sidebar.header("1. Upload Your Dataset")
uploaded_file = st.sidebar.file_uploader("Upload CSV or Excel file", type=["csv", "xlsx"])

@st.cache_data
def load_default_data():
    df = pd.read_csv("cleaned_retail_orders.csv")
    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")
    return df

try:
    # Check if user uploaded a file; otherwise use default dataset
    if uploaded_file is not None:
        if uploaded_file.name.endswith(".csv"):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)
        df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")
        st.sidebar.success("✅ Custom dataset loaded!")
    else:
        df = load_default_data()
        st.sidebar.info("ℹ️ Showing default retail dataset.")

    # Auto-detect columns so any similar dataset works smoothly
    loc_col = next((c for c in ["region", "state", "city", "country"] if c in df.columns), None)
    seg_col = next((c for c in ["segment", "ship_mode", "category"] if c in df.columns), None)
    sales_col = next((c for c in ["total_sales", "sales", "revenue", "amount"] if c in df.columns), None)
    profit_col = next((c for c in ["profit", "net_profit", "margin"] if c in df.columns), None)
    qty_col = next((c for c in ["quantity", "qty", "units"] if c in df.columns), None)
    order_col = next((c for c in ["order_id", "id", "invoice_id"] if c in df.columns), None)

    # Sidebar Filters
    st.sidebar.header("2. Filter Data")
    filtered_df = df.copy()

    if loc_col:
        selected_loc = st.sidebar.multiselect(
            f"Select {loc_col.title()}:",
            options=df[loc_col].dropna().unique(),
            default=df[loc_col].dropna().unique()
        )
        filtered_df = filtered_df[filtered_df[loc_col].isin(selected_loc)]

    if seg_col:
        selected_seg = st.sidebar.multiselect(
            f"Select {seg_col.title()}:",
            options=df[seg_col].dropna().unique(),
            default=df[seg_col].dropna().unique()
        )
        filtered_df = filtered_df[filtered_df[seg_col].isin(selected_seg)]

    # Dynamic KPIs
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Revenue", f"${filtered_df[sales_col].sum():,.0f}" if sales_col else "N/A")
    col2.metric("Total Profit", f"${filtered_df[profit_col].sum():,.0f}" if profit_col else "N/A")
    col3.metric("Total Quantity", f"{filtered_df[qty_col].sum():,}" if qty_col else "N/A")
    col4.metric("Total Orders", f"{filtered_df[order_col].nunique():,}" if order_col else f"{len(filtered_df):,}")

    st.markdown("---")

    # Charts Section
    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        if "category" in filtered_df.columns and sales_col:
            sales_by_cat = filtered_df.groupby("category", as_index=False)[sales_col].sum()
            fig1 = px.bar(
                sales_by_cat,
                x="category",
                y=sales_col,
                title="Total Sales by Category",
                color="category",
                text_auto=".2s"
            )
            st.plotly_chart(fig1, use_container_width=True)

    with chart_col2:
        if "sub_category" in filtered_df.columns and profit_col:
            profit_by_subcat = (
                filtered_df.groupby("sub_category", as_index=False)[profit_col]
                .sum()
                .sort_values(by=profit_col, ascending=False)
                .head(10)
            )
            fig2 = px.bar(
                profit_by_subcat,
                x=profit_col,
                y="sub_category",
                orientation="h",
                title="Top 10 Sub-Categories by Profit",
                color=profit_col,
                color_continuous_scale="Blues"
            )
            st.plotly_chart(fig2, use_container_width=True)

    # Show Data Preview & Download Filtered Data
    with st.expander("📄 View & Download Filtered Data"):
        st.dataframe(filtered_df.head(50), use_container_width=True)
        csv_data = filtered_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="⬇️ Download Filtered CSV",
            data=csv_data,
            file_name="filtered_retail_data.csv",
            mime="text/csv"
        )

except Exception as e:
    st.error(f"Error processing file: {e}")
    st.info("Tip: Make sure your file has columns like Category, Sub-Category, Sales, Profit, Quantity, etc.")
