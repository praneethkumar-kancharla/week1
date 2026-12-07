"""
Expense Data Cleaning & Exploratory Analysis
Run: python expense_analysis.py
Dependencies: pandas, numpy, matplotlib
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

DATA_FILE = Path(__file__).with_name("expenses.csv")
OUTPUT_DIR = Path(__file__).parent

def clean_expenses(data: pd.DataFrame) -> pd.DataFrame:
    """Return a cleaned copy; original input DataFrame is not modified."""
    required = {"expense_id", "date", "category", "amount", "payment_method", "description"}
    missing_columns = required - set(data.columns)
    if missing_columns:
        raise ValueError(f"Missing required columns: {sorted(missing_columns)}")

    cleaned = data.copy()
    cleaned = cleaned.drop_duplicates()  # remove fully repeated records
    cleaned["amount"] = pd.to_numeric(cleaned["amount"], errors="coerce")
    cleaned["date"] = pd.to_datetime(cleaned["date"], errors="coerce")

    # Invalid negative expenses are excluded; zero is a valid boundary value.
    cleaned = cleaned[cleaned["amount"].isna() | (cleaned["amount"] >= 0)].copy()

    # Keep the first occurrence of each ID to resolve repeated identifiers.
    cleaned = cleaned.drop_duplicates(subset="expense_id", keep="first")

    if cleaned["amount"].notna().any():
        cleaned["amount"] = cleaned["amount"].fillna(cleaned["amount"].median())
    else:
        cleaned["amount"] = cleaned["amount"].fillna(0)

    cleaned["category"] = cleaned["category"].fillna("Unknown").astype(str).str.strip()
    cleaned.loc[cleaned["category"].eq(""), "category"] = "Unknown"
    cleaned["payment_method"] = cleaned["payment_method"].fillna("Unknown")
    cleaned["description"] = cleaned["description"].fillna("No description")

    if cleaned["date"].notna().any():
        most_common_date = cleaned["date"].mode().iloc[0]
        cleaned["date"] = cleaned["date"].fillna(most_common_date)
    else:
        cleaned["date"] = cleaned["date"].fillna(pd.Timestamp("2000-01-01"))

    cleaned["amount"] = cleaned["amount"].astype(float)
    cleaned["date"] = cleaned["date"].dt.strftime("%Y-%m-%d")
    return cleaned.reset_index(drop=True)

def create_analysis(cleaned: pd.DataFrame, output_dir: Path = OUTPUT_DIR) -> pd.DataFrame:
    totals = (cleaned.groupby("category", as_index=False)["amount"]
              .sum().sort_values("amount", ascending=False))
    totals.to_csv(output_dir / "category_totals.csv", index=False)

    plt.figure(figsize=(9, 5))
    plt.bar(totals["category"], totals["amount"])
    plt.title("Total Expenses by Category")
    plt.xlabel("Expense Category")
    plt.ylabel("Total Amount (₹)")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    plt.savefig(output_dir / "category_expenses.png", dpi=150)
    plt.close()
    return totals

def main():
    if not DATA_FILE.exists():
        raise FileNotFoundError(f"Dataset not found: {DATA_FILE}")
    original = pd.read_csv(DATA_FILE)
    cleaned = clean_expenses(original)
    cleaned.to_csv(OUTPUT_DIR / "clean.csv", index=False)
    totals = create_analysis(cleaned)
    print("Original records:", len(original))
    print("Cleaned records:", len(cleaned))
    print("\nCategory-wise totals:")
    print(totals.to_string(index=False))
    print("\nCreated clean.csv, category_totals.csv and category_expenses.png")

if __name__ == "__main__":
    main()
