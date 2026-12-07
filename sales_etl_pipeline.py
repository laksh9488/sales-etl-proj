import glob
import logging
import os
import pandas as pd

# Setup folders
os.makedirs("output_data", exist_ok=True)
os.makedirs("logs", exist_ok=True)

# 1. Setup Logging (PDF Requirement: Maintain processing logs)
logging.basicConfig(
    filename="logs/pipeline.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

def standardize_schema(df, source_file):
    """Different column names-a ore standard format-ku maathum"""
    rename_map = {
        "OrderID": "order_id",
        "Date": "order_date",
        "Customer": "customer_name",
        "Item": "product",
        "SalesAmount": "amount",
    }
    df = df.rename(columns=rename_map)
    df["source_file"] = os.path.basename(source_file)
    return df[["order_id", "order_date", "customer_name", "product", "amount", "source_file"]]

def clean_and_validate(df):
    """Data clean panni Valid vs Invalid records pirikkum"""
    # Remove duplicate order_id
    before_dedup = len(df)
    df = df.drop_duplicates(subset=["order_id"], keep="first").copy()
    logging.info(f"Removed {before_dedup - len(df)} duplicate records.")

    # Standardize customer_name (trim spaces & Title Case)
    df["customer_name"] = df["customer_name"].fillna("").astype(str).str.strip().str.title()

    # Standardize amount (remove ₹, $, commas and convert to float)
    df["amount_clean"] = (
        df["amount"].astype(str).str.replace(r"[₹$,]", "", regex=True).str.strip()
    )
    df["amount_clean"] = pd.to_numeric(df["amount_clean"], errors="coerce")

    # Standardize date format (YYYY-MM-DD)
    df["order_date_clean"] = pd.to_datetime(df["order_date"], errors="coerce", format="mixed")

    # Business Validation Rules
    # Rule 1: order_id, order_date, customer_name missing-a irukka koodadhu
    # Rule 2: amount_clean > 0-a irukkanum
    invalid_mask = (
        df["order_id"].isna()
        | (df["order_id"].astype(str).str.strip() == "")
        | df["order_date_clean"].isna()
        | (df["customer_name"] == "")
        | df["amount_clean"].isna()
        | (df["amount_clean"] <= 0)
    )

    invalid_df = df[invalid_mask].copy()
    valid_df = df[~invalid_mask].copy()

    # Format clean columns
    valid_df["order_date"] = valid_df["order_date_clean"].dt.strftime("%Y-%m-%d")
    valid_df["amount"] = valid_df["amount_clean"]
    valid_df = valid_df[["order_id", "order_date", "customer_name", "product", "amount", "source_file"]]

    return valid_df, invalid_df

def run_pipeline():
    logging.info("Starting Automated Sales Data Processing Pipeline...")
    all_files = glob.glob("input_data/*.csv") + glob.glob("input_data/*.xlsx")

    if not all_files:
        print("No input files found in input_data/ folder.")
        logging.warning("No input files found.")
        return

    dataframes = []
    for file in all_files:
        try:
            logging.info(f"Reading file: {file}")
            if file.endswith(".csv"):
                temp_df = pd.read_csv(file)
            else:
                temp_df = pd.read_excel(file)

            standardized_df = standardize_schema(temp_df, file)
            dataframes.append(standardized_df)
        except Exception as e:
            logging.error(f"Failed to process {file}: {e}")
            print(f"Error reading {file}: {e}")

    combined_df = pd.concat(dataframes, ignore_index=True)
    valid_sales, rejected_sales = clean_and_validate(combined_df)

    # Save Clean Data & Rejected Records
    valid_sales.to_csv("output_data/clean_sales_data.csv", index=False)
    rejected_sales.to_csv("output_data/rejected_records_report.csv", index=False)

    # Generate Daily Sales Summary (PDF Requirement)
    daily_summary = (
        valid_sales.groupby("order_date", as_index=False)
        .agg(
            total_orders=("order_id", "count"),
            total_revenue=("amount", "sum"),
            avg_order_value=("amount", "mean"),
        )
    )
    daily_summary.to_csv("output_data/daily_sales_summary.csv", index=False)

    logging.info(f"Pipeline completed! Valid: {len(valid_sales)}, Rejected: {len(rejected_sales)}")
    print("Pipeline run successful!")
    print(f"Valid records saved: {len(valid_sales)} -> output_data/clean_sales_data.csv")
    print(f"Rejected records saved: {len(rejected_sales)} -> output_data/rejected_records_report.csv")
    print("Daily summary saved -> output_data/daily_sales_summary.csv")

if __name__ == "__main__":
    run_pipeline()