import streamlit as st
import pandas as pd
import plotly.express as px
from io import BytesIO

st.set_page_config(page_title="CSV Cleaner & Visualizer", page_icon="📊", layout="wide")

st.title("📊 CSV Data Cleaner & Visualizer")
st.markdown("Upload any CSV file to clean, explore, and visualize your data in seconds.")

uploaded_file = st.file_uploader("Choose a CSV file", type=["csv"])

if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)

    st.subheader("🔍 Data Preview")
    st.dataframe(df.head(20), use_container_width=True)

    col1, col2, col3 = st.columns(3)
    col1.metric("Rows", len(df))
    col2.metric("Columns", len(df.columns))
    col3.metric("Missing Values", int(df.isnull().sum().sum()))

    st.subheader("🛠️ Cleaning Options")
    clean_col1, clean_col2 = st.columns(2)

    with clean_col1:
        remove_duplicates = st.checkbox("Remove duplicate rows", value=True)
        fill_missing = st.checkbox("Fill missing numeric values with median", value=True)

    with clean_col2:
        drop_all_missing = st.checkbox("Drop columns with >80% missing values", value=False)
        strip_spaces = st.checkbox("Strip spaces from text columns", value=True)

    if st.button("✨ Clean Data"):
        if remove_duplicates:
            before = len(df)
            df = df.drop_duplicates()
            st.success(f"Removed {before - len(df)} duplicate rows")

        if drop_all_missing:
            threshold = len(df) * 0.2
            df = df.dropna(thresh=threshold, axis=1)

        if fill_missing:
            numeric_cols = df.select_dtypes(include=["number"]).columns
            for col in numeric_cols:
                df[col] = df[col].fillna(df[col].median())
            text_cols = df.select_dtypes(include=["object"]).columns
            for col in text_cols:
                df[col] = df[col].fillna("Unknown")

        if strip_spaces:
            text_cols = df.select_dtypes(include=["object"]).columns
            for col in text_cols:
                df[col] = df[col].astype(str).str.strip()

        st.subheader("📋 Cleaned Data Preview")
        st.dataframe(df.head(20), use_container_width=True)

        csv_buffer = BytesIO()
        df.to_csv(csv_buffer, index=False)
        st.download_button(
            label="📥 Download Cleaned CSV",
            data=csv_buffer.getvalue(),
            file_name="cleaned_data.csv",
            mime="text/csv",
        )

    st.subheader("📈 Visualization")
    numeric_columns = df.select_dtypes(include=["number"]).columns.tolist()
    all_columns = df.columns.tolist()

    if numeric_columns:
        viz_col1, viz_col2 = st.columns(2)
        with viz_col1:
            x_axis = st.selectbox("X Axis", all_columns, key="x")
        with viz_col2:
            y_axis = st.selectbox("Y Axis", numeric_columns, key="y")

        chart_type = st.selectbox("Chart Type", ["Bar", "Scatter", "Line", "Box"])

        if chart_type == "Bar":
            fig = px.bar(df, x=x_axis, y=y_axis, title=f"{y_axis} by {x_axis}")
        elif chart_type == "Scatter":
            fig = px.scatter(df, x=x_axis, y=y_axis, title=f"{y_axis} vs {x_axis}")
        elif chart_type == "Line":
            fig = px.line(df, x=x_axis, y=y_axis, title=f"{y_axis} over {x_axis}")
        else:
            fig = px.box(df, x=x_axis, y=y_axis, title=f"{y_axis} distribution by {x_axis}")

        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No numeric columns found for visualization.")

else:
    st.info("👆 Upload a CSV file to get started. Try a sample dataset from Kaggle or your own spreadsheet.")
