import streamlit as st
import pandas as pd
import plotly.express as px

# Page Config
st.set_page_config(
    page_title="Executive Retail Analytics",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Clean Colors, Smaller KPI Fonts & Sleek Sidebar
st.markdown("""
<style>
    /* Main Background */
    .stApp {
        background-color: #0b0f19;
        color: #e2e8f0;
    }
    /* Sidebar Background & Text */
    section[data-testid="stSidebar"] {
        background-color: #111827 !important;
        border-right: 1px solid #1f2937;
    }
    section[data-testid="stSidebar"] * {
        color: #f1f5f9 !important;
    }
    /* Sidebar Multiselect Tags (Changed from Red/Pink to Sleek Blue) */
    span[data-baseweb="tag"] {
        background-color: #2563eb !important;
        color: #ffffff !important;
        border-radius: 6px !important;
    }
    /* KPI Metric Cards & Smaller Number Font */
    div[data-testid="metric-container"] {
        background: linear-gradient(135deg, #161e2e 0%, #111827 100%);
        border: 1px solid #2d3748;
        padding: 14px 16px;
        border-radius: 10px;
        box-shadow: 0 4px 10px rgba(0, 0, 0, 0.25);
    }
    div[data-testid="metric-container"] label {
        color: #94a3b8 !important;
        font-size: 13px !important;
        font-weight: 600 !important;
    }
    div[data-testid="metric-container"] div[data-testid="stMetricValue"] {
        color: #38bdf8 !important;
        font-size: 21px !important;
        font-weight: 700 !important;
    }
    /* Top Header Banner */
    .header-banner {
        background: linear-gradient(90deg, #1d4ed8 0%, #0284c7 50%, #0d9488 100%);
        padding: 16px 22px;
        border-radius: 10px;
        color: #ffffff;
        margin-bottom: 16px;
    }
</style>
""", unsafe_allow_html=True)

# Top Banner
st.markdown("""
<div class="header-banner">
   <h1 style="margin:0; font-size:24px;">📈 End-to-End Retail Sales & Profit Data Analytics</h1>
    <p style="margin:4px 0 0 0; font-size:13px; opacity:0.9;">Interactive Business Intelligence App • Upload your own CSV/Excel or explore live retail insights</p>
</div>
""", unsafe_allow_html=True)

# Sidebar
st.sidebar.header("📂 1. Data Source")
uploaded_file = st.sidebar.file_uploader("Upload CSV or Excel", type=["csv", "xlsx"])

@st.cache_data
def load_default_data():
    df = pd.read_csv("cleaned_retail_orders.csv")
    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")
    return df

try:
    if uploaded_file is not None:
        df = pd.read_csv(uploaded_file) if uploaded_file.name.endswith(".csv") else pd.read_excel(uploaded_file)
        df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")
        st.sidebar.success("✅ Custom file active!")
    else:
        df = load_default_data()
        st.sidebar.info("ℹ️ Default Retail Dataset")

    # Auto-detect columns
    loc_col = next((c for c in ["region", "state", "city", "country"] if c in df.columns), None)
    seg_col = next((c for c in ["segment", "ship_mode", "category"] if c in df.columns), None)
    sales_col = next((c for c in ["total_sales", "sales", "revenue", "amount"] if c in df.columns), None)
    profit_col = next((c for c in ["profit", "net_profit", "margin"] if c in df.columns), None)
    qty_col = next((c for c in ["quantity", "qty", "units"] if c in df.columns), None)
    order_col = next((c for c in ["order_id", "id", "invoice_id"] if c in df.columns), None)
    date_col = next((c for c in ["order_date", "date", "ship_date"] if c in df.columns), None)

    st.sidebar.header("🎛️ 2. Dynamic Filters")
    filtered_df = df.copy()

    if loc_col:
        all_locs = sorted(df[loc_col].dropna().unique().tolist())
        selected_loc = st.sidebar.multiselect(
            f"Filter by {loc_col.title()}",
            options=all_locs,
            default=all_locs[:5] if len(all_locs) > 10 else all_locs
        )
        if selected_loc:
            filtered_df = filtered_df[filtered_df[loc_col].isin(selected_loc)]

    if seg_col:
        all_segs = sorted(df[seg_col].dropna().unique().tolist())
        selected_seg = st.sidebar.multiselect(
            f"Filter by {seg_col.title()}",
            options=all_segs,
            default=all_segs
        )
        if selected_seg:
            filtered_df = filtered_df[filtered_df[seg_col].isin(selected_seg)]

    # Calculate KPIs
    total_rev = filtered_df[sales_col].sum() if sales_col else 0
    total_prof = filtered_df[profit_col].sum() if profit_col else 0
    profit_margin = (total_prof / total_rev * 100) if total_rev > 0 else 0
    total_qty = filtered_df[qty_col].sum() if qty_col else 0
    total_ord = filtered_df[order_col].nunique() if order_col else len(filtered_df)

    # KPI Cards Row (In ₹ Rupees & Compact Font)
    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("💰 Total Revenue", f"₹{total_rev:,.0f}")
    k2.metric("📈 Net Profit", f"₹{total_prof:,.0f}")
    k3.metric("🎯 Profit Margin", f"{profit_margin:.1f}%")
    k4.metric("📦 Units Sold", f"{total_qty:,.0f}")
    k5.metric("🧾 Total Orders", f"{total_ord:,}")

    st.markdown("<div style='margin-top: 10px;'></div>", unsafe_allow_html=True)

    # Tabs
    tab1, tab2, tab3 = st.tabs(["📊 Executive Overview", "📈 Trends & Segments", "📋 Data Explorer & Export"])

    with tab1:
        c1, c2 = st.columns(2)
        with c1:
            if "category" in filtered_df.columns and sales_col:
                cat_df = filtered_df.groupby("category", as_index=False)[sales_col].sum()
                fig1 = px.bar(
                    cat_df, x="category", y=sales_col, color="category",
                    title="Revenue by Product Category (₹)", text_auto=".2s",
                    template="plotly_dark", color_discrete_sequence=["#38bdf8", "#818cf8", "#2dd4bf"]
                )
                fig1.update_layout(
                    height=310,
                    bargap=0.45,
                    showlegend=False,
                    margin=dict(t=40, b=20, l=20, r=20),
                    plot_bgcolor="rgba(0,0,0,0)",
                    paper_bgcolor="rgba(0,0,0,0)"
                )
                st.plotly_chart(fig1, use_container_width=True)

        with c2:
            if "sub_category" in filtered_df.columns and profit_col:
                sub_df = filtered_df.groupby("sub_category", as_index=False)[profit_col].sum().sort_values(by=profit_col, ascending=True).tail(8)
                fig2 = px.bar(
                    sub_df, x=profit_col, y="sub_category", orientation="h",
                    title="Top 8 Profitable Sub-Categories (₹)",
                    template="plotly_dark", color=profit_col, color_continuous_scale="Teal"
                )
                fig2.update_layout(
                    height=310,
                    bargap=0.35,
                    margin=dict(t=40, b=20, l=20, r=20),
                    plot_bgcolor="rgba(0,0,0,0)",
                    paper_bgcolor="rgba(0,0,0,0)"
                )
                st.plotly_chart(fig2, use_container_width=True)

    with tab2:
        t1, t2 = st.columns(2)
        with t1:
            if date_col and sales_col:
                temp_df = filtered_df.copy()
                temp_df[date_col] = pd.to_datetime(temp_df[date_col], errors="coerce")
                temp_df = temp_df.dropna(subset=[date_col])
                temp_df["month_year"] = temp_df[date_col].dt.to_period("M").astype(str)
                trend_df = temp_df.groupby("month_year", as_index=False)[sales_col].sum().sort_values("month_year")
                fig3 = px.area(
                    trend_df, x="month_year", y=sales_col,
                    title="Monthly Revenue Trend (₹)", template="plotly_dark",
                    color_discrete_sequence=["#38bdf8"]
                )
                fig3.update_layout(
                    height=310,
                    margin=dict(t=40, b=20, l=20, r=20),
                    plot_bgcolor="rgba(0,0,0,0)",
                    paper_bgcolor="rgba(0,0,0,0)"
                )
                st.plotly_chart(fig3, use_container_width=True)

        with t2:
            if "ship_mode" in filtered_df.columns and sales_col:
                ship_df = filtered_df.groupby("ship_mode", as_index=False)[sales_col].sum()
                fig4 = px.pie(
                    ship_df, names="ship_mode", values=sales_col, hole=0.5,
                    title="Revenue Share by Shipping Mode", template="plotly_dark",
                    color_discrete_sequence=["#38bdf8", "#818cf8", "#2dd4bf", "#f472b6"]
                )
                fig4.update_layout(
                    height=310,
                    margin=dict(t=40, b=20, l=20, r=20),
                    plot_bgcolor="rgba(0,0,0,0)",
                    paper_bgcolor="rgba(0,0,0,0)"
                )
                st.plotly_chart(fig4, use_container_width=True)

    with tab3:
        st.subheader("Filtered Dataset Preview")
        st.dataframe(filtered_df.head(100), use_container_width=True)
        csv_bytes = filtered_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="⬇️ Download Filtered Report (CSV)",
            data=csv_bytes,
            file_name="executive_retail_report.csv",
            mime="text/csv"
        )

except Exception as e:
    st.error(f"Error loading data: {e}")
