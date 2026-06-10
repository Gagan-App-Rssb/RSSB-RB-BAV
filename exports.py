"""
exports.py — Excel / CSV generation utilities.
"""

import io
import pandas as pd
from datetime import datetime


def df_to_excel_bytes(df: pd.DataFrame, sheet_name: str = "Sheet1") -> bytes:
    """Convert DataFrame to Excel bytes for st.download_button."""
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name=sheet_name)
    return buf.getvalue()


def df_to_csv_bytes(df: pd.DataFrame) -> bytes:
    return df.to_csv(index=False).encode("utf-8")


def make_material_template() -> bytes:
    """Blank Excel template for material import."""
    cols = ["Material Code", "Material Name", "Category", "Unit",
            "Opening Stock", "Purchase Price", "Selling Price", "Reorder Level"]
    sample = pd.DataFrame([{
        "Material Code": "MAT001",
        "Material Name": "Sample Item",
        "Category": "General",
        "Unit": "PCS",
        "Opening Stock": 100,
        "Purchase Price": 50.0,
        "Selling Price": 75.0,
        "Reorder Level": 20
    }], columns=cols)
    return df_to_excel_bytes(sample, "Materials")


def make_transaction_template() -> bytes:
    """Blank Excel template for transaction import."""
    cols = ["Date", "Material Code", "Transaction Type", "Quantity", "Unit Price", "Remarks"]
    sample = pd.DataFrame([{
        "Date": datetime.today().strftime("%Y-%m-%d"),
        "Material Code": "MAT001",
        "Transaction Type": "Purchase",
        "Quantity": 50,
        "Unit Price": 50.0,
        "Remarks": "Initial purchase"
    }], columns=cols)
    return df_to_excel_bytes(sample, "Transactions")


def build_stock_report(stock_df: pd.DataFrame, txn_df: pd.DataFrame,
                       from_date: str, to_date: str) -> pd.DataFrame:
    """Build stock report with opening / closing stock per material."""
    if stock_df.empty:
        return pd.DataFrame()

    rows = []
    for _, mat in stock_df.iterrows():
        mid = mat["id"]
        sub = txn_df[
            (txn_df["material_id"] == mid) &
            (txn_df["txn_date"] >= from_date) &
            (txn_df["txn_date"] <= to_date)
        ]
        purchases   = sub[sub["txn_type"] == "Purchase"]["quantity"].sum()
        sales       = sub[sub["txn_type"] == "Sale"]["quantity"].sum()
        adjustments = sub[sub["txn_type"] == "Adjustment"]["quantity"].sum()
        closing     = mat["opening_stock"] + purchases - sales + adjustments
        rows.append({
            "Material Code":  mat["material_code"],
            "Material Name":  mat["material_name"],
            "Opening Stock":  mat["opening_stock"],
            "Purchases":      purchases,
            "Sales":          sales,
            "Adjustments":    adjustments,
            "Closing Stock":  closing,
        })
    return pd.DataFrame(rows)
