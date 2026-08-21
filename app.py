import os
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Ledger System", layout="wide")

st.title("Ledger System")
#st.caption("Powered by Gemini Structured Extraction & Python Financial Engine (PKR)")


@st.cache_data
def load_data():
    """Loads processed ledger data from candidate file paths."""
    candidate_paths = [
        "data/processed_educational_ledger.csv",
        "processed_educational_ledger.csv",
        "data/processed_school_ledger.csv",
        "processed_school_ledger.csv",
    ]
    for path in candidate_paths:
        if os.path.exists(path):
            try:
                return pd.read_csv(path)
            except Exception:
                continue
    return None


df = load_data()

if df is None:
    st.error(
        "Processed data file not found. Please run `python main.py` first in your terminal to generate the ledger CSV!"
    )
else:
    # Key Financial Summary Metrics
    total_credits = df["Credit_Amount"].sum()
    total_debits = df["Debit_Amount"].sum()
    net_balance = df["Running_Balance"].iloc[-1] if not df.empty else 0.0

    col1, col2, col3 = st.columns(3)
    col1.metric(label="Total Credits (+)", value=f"Rs. {total_credits:,.2f}")
    col2.metric(label="Total Debits (-)", value=f"Rs. {total_debits:,.2f}")
    col3.metric(
        label="Net Balance Remaining",
        value=f"Rs. {net_balance:,.2f}",
        delta="Surplus" if net_balance >= 0 else "Deficit",
    )

    st.divider()

    # Controls Header: Category Filter & Download Button Side-by-Side
    st.subheader("Transaction Ledger")

    filter_col, download_col = st.columns([3, 1])

    with filter_col:
        categories = sorted(df["category"].dropna().unique()) if "category" in df.columns else []
        category_filter = st.multiselect("Filter by Category", options=categories)

    filtered_df = df.copy()
    if category_filter:
        filtered_df = filtered_df[filtered_df["category"].isin(category_filter)]

    with download_col:
        st.write("##")  # Alignment spacing
        st.download_button(
            label="📥 Download CSV",
            data=filtered_df.to_csv(index=False).encode("utf-8"),
            file_name="processed_school_ledger.csv",
            mime="text/csv",
            type="primary",
            width="stretch",
        )

    # Table View Columns
    display_cols = [
        "log_id",
        "date",
        "description",
        "category",
        "transaction_type",
        "Credit_Amount",
        "Debit_Amount",
        "Running_Balance",
    ]

    # Ensure all target columns exist before rendering
    existing_cols = [col for col in display_cols if col in filtered_df.columns]

    st.dataframe(
        filtered_df[existing_cols].style.format(
            {
                "Credit_Amount": "Rs. {:,.2f}",
                "Debit_Amount": "Rs. {:,.2f}",
                "Running_Balance": "Rs. {:,.2f}",
            }
        ),
        width="stretch",
    )