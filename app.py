import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

st.set_page_config(
    page_title="Auto BI Dashboard Generator",
    layout="wide",
)

# --------------------------
# THEME STYLING (Netflix)
# --------------------------
st.markdown("""
<style>
body {
    background-color: #141414;
    color: white;
}
.block-container {
    padding-top: 2rem;
}
div[data-testid="stMetric"] {
    background-color: #1F1F1F;
    padding: 15px;
    border-radius: 10px;
}
</style>
""", unsafe_allow_html=True)

st.title("🎬 Auto BI Dashboard Generator")
st.markdown("Upload your dataset and generate instant interactive dashboard.")

# --------------------------
# FILE UPLOAD
# --------------------------
uploaded_file = st.file_uploader("Upload CSV or Excel File", type=["csv", "xlsx"])

if uploaded_file:

    if uploaded_file.name.endswith(".csv"):
        df = pd.read_csv(uploaded_file)
    else:
        df = pd.read_excel(uploaded_file)

    st.success("Dataset Loaded Successfully")

    # --------------------------
    # DATA CLEANING
    # --------------------------
    df = df.drop_duplicates()

    # Detect date columns
    date_cols = []
    for col in df.columns:
        try:
            df[col] = pd.to_datetime(df[col])
            date_cols.append(col)
        except:
            pass

    # Detect numeric columns
    numeric_cols = df.select_dtypes(include=np.number).columns.tolist()

    # Detect categorical columns
    categorical_cols = df.select_dtypes(include="object").columns.tolist()

    # --------------------------
    # SIDEBAR FILTERS (SLICERS)
    # --------------------------
    st.sidebar.header("🔎 Filters")

    filtered_df = df.copy()

    for col in categorical_cols:
        unique_vals = df[col].dropna().unique()
        selected = st.sidebar.multiselect(f"Select {col}", unique_vals, default=unique_vals)
        filtered_df = filtered_df[filtered_df[col].isin(selected)]

    for col in numeric_cols:
        min_val = float(df[col].min())
        max_val = float(df[col].max())
        selected_range = st.sidebar.slider(
            f"{col} Range",
            min_val,
            max_val,
            (min_val, max_val)
        )
        filtered_df = filtered_df[
            (filtered_df[col] >= selected_range[0]) &
            (filtered_df[col] <= selected_range[1])
        ]

    # --------------------------
    # KPI SECTION
    # --------------------------
    st.markdown("## 📊 Key Metrics")

    col1, col2, col3, col4 = st.columns(4)

    total_rows = len(filtered_df)

    col1.metric("Total Records", total_rows)

    if numeric_cols:
        col2.metric("Total Sum", round(filtered_df[numeric_cols[0]].sum(), 2))
        col3.metric("Average", round(filtered_df[numeric_cols[0]].mean(), 2))
        col4.metric("Max Value", round(filtered_df[numeric_cols[0]].max(), 2))

    # --------------------------
    # CHARTS SECTION
    # --------------------------
    st.markdown("## 📈 Trend Analysis")

    if date_cols and numeric_cols:
        date_col = date_cols[0]
        numeric_col = numeric_cols[0]

        trend_data = filtered_df.groupby(date_col)[numeric_col].sum().reset_index()

        fig = px.line(
            trend_data,
            x=date_col,
            y=numeric_col,
            title="Time Trend",
            template="plotly_dark"
        )
        st.plotly_chart(fig, use_container_width=True)

    # --------------------------
    # CATEGORY DISTRIBUTION
    # --------------------------
    st.markdown("## 📊 Category Distribution")

    if categorical_cols and numeric_cols:
        cat_col = categorical_cols[0]
        numeric_col = numeric_cols[0]

        dist_data = filtered_df.groupby(cat_col)[numeric_col].sum().reset_index()

        fig2 = px.bar(
            dist_data,
            x=cat_col,
            y=numeric_col,
            title="Category Performance",
            template="plotly_dark"
        )
        st.plotly_chart(fig2, use_container_width=True)

    # --------------------------
    # DATA PREVIEW
    # --------------------------
    st.markdown("## 📄 Filtered Data Preview")
    st.dataframe(filtered_df)

    # --------------------------
    # DOWNLOAD FILTERED DATA
    # --------------------------
    csv = filtered_df.to_csv(index=False).encode('utf-8')
    st.download_button(
        "Download Filtered Data",
        csv,
        "filtered_data.csv",
        "text/csv"
    )
