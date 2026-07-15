"""Clean and standardize the synthetic e-commerce datasets.

This module reads the raw CSV files from ``data/raw/``, cleans each table
individually, validates relationships, and exports the cleaned and processed
versions to ``data/cleaned/`` and ``data/processed/`` respectively.

The script is designed for a portfolio-quality Data Analyst workflow and
follows PEP 8-style readability with reusable functions and logging.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Dict, Tuple

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
CLEANED_DIR = PROJECT_ROOT / "data" / "cleaned"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
REPORT_PATH = PROJECT_ROOT / "reports" / "data_cleaning_report.md"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


def load_data(file_name: str) -> pd.DataFrame:
    """Load a CSV file from the raw data directory.

    Args:
        file_name: Name of the CSV file to read.

    Returns:
        A pandas DataFrame loaded from disk.
    """
    logger.info("Loading raw file: %s", file_name)
    return pd.read_csv(RAW_DIR / file_name)


def standardize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Convert all column names to lowercase and snake_case style."""
    df = df.copy()
    df.columns = [
        str(col).strip().lower().replace(" ", "_").replace("-", "_")
        for col in df.columns
    ]
    return df


def remove_duplicate_records(df: pd.DataFrame) -> Tuple[pd.DataFrame, int]:
    """Remove duplicate rows and return the number removed."""
    duplicate_count = int(df.duplicated().sum())
    cleaned_df = df.drop_duplicates().copy()
    logger.info("Removed %s duplicate records.", duplicate_count)
    return cleaned_df, duplicate_count


def handle_missing_values(df: pd.DataFrame, dataset_name: str) -> pd.DataFrame:
    """Handle missing values using dataset-specific fill or drop rules."""
    df = df.copy()

    # Drop rows where mandatory business key fields are missing
    key_columns = {
        "customers": ["customer_id"],
        "products": ["product_id"],
        "orders": ["order_id", "customer_id"],
        "order_items": ["order_item_id", "order_id", "product_id"],
        "payments": ["payment_id", "order_id"],
        "shipping": ["shipping_id", "order_id"],
        "returns": ["return_id", "order_id"],
    }

    for column in key_columns.get(dataset_name, []):
        df = df.dropna(subset=[column])

    # Fill or coerce missing values depending on dataset type.
    text_columns = [
        col for col in df.columns if df[col].dtype == "object"
    ]
    for col in text_columns:
        df[col] = df[col].astype(str).str.strip()
        df[col] = df[col].replace({"nan": np.nan, "None": np.nan, "": np.nan})

    if dataset_name == "customers":
        df["gender"] = df["gender"].fillna("Unknown")
        df["city"] = df["city"].fillna("Unknown")
        df["state"] = df["state"].fillna("Unknown")
        df["country"] = df["country"].fillna("United States")

    elif dataset_name == "products":
        df["category"] = df["category"].fillna("Uncategorized")
        df["sub_category"] = df["sub_category"].fillna("Unspecified")
        df["brand"] = df["brand"].fillna("Generic")

    elif dataset_name == "orders":
        df["order_status"] = df["order_status"].fillna("Unknown")

    elif dataset_name == "order_items":
        df["quantity"] = df["quantity"].fillna(1)
        df["unit_price"] = df["unit_price"].fillna(0)
        df["discount"] = df["discount"].fillna(0)
        df["total_amount"] = df["total_amount"].fillna(0)

    elif dataset_name == "payments":
        df["payment_method"] = df["payment_method"].fillna("Unknown")
        df["payment_status"] = df["payment_status"].fillna("Pending")

    elif dataset_name == "shipping":
        df["shipping_mode"] = df["shipping_mode"].fillna("Standard")
        df["shipping_cost"] = df["shipping_cost"].fillna(0)

    elif dataset_name == "returns":
        df["return_reason"] = df["return_reason"].fillna("Unknown")
        df["refund_amount"] = df["refund_amount"].fillna(0)

    missing_after = df.isna().sum().sum()
    logger.info("Missing values remaining in %s: %s", dataset_name, missing_after)
    return df


def clean_customers(df: pd.DataFrame) -> pd.DataFrame:
    """Clean customer dataset."""
    logger.info("Cleaning customers dataset")
    df = standardize_columns(df)
    df, dup_removed = remove_duplicate_records(df)
    df = handle_missing_values(df, "customers")
    df["customer_id"] = pd.to_numeric(df["customer_id"], errors="coerce")
    df["age"] = pd.to_numeric(df["age"], errors="coerce")
    df = df[df["customer_id"].notna()]
    df = df[df["age"].between(18, 80)]
    df["registration_date"] = pd.to_datetime(df["registration_date"], errors="coerce")
    df = df.dropna(subset=["registration_date"])
    return df.reset_index(drop=True)


def clean_products(df: pd.DataFrame) -> pd.DataFrame:
    """Clean product dataset."""
    logger.info("Cleaning products dataset")
    df = standardize_columns(df)
    df, _ = remove_duplicate_records(df)
    df = handle_missing_values(df, "products")
    df["product_id"] = pd.to_numeric(df["product_id"], errors="coerce")
    df["cost_price"] = pd.to_numeric(df["cost_price"], errors="coerce")
    df["selling_price"] = pd.to_numeric(df["selling_price"], errors="coerce")
    df = df[df["product_id"].notna()]
    df = df[(df["cost_price"] >= 0) & (df["selling_price"] >= 0)]
    return df.reset_index(drop=True)


def clean_orders(df: pd.DataFrame) -> pd.DataFrame:
    """Clean order dataset."""
    logger.info("Cleaning orders dataset")
    df = standardize_columns(df)
    df, _ = remove_duplicate_records(df)
    df = handle_missing_values(df, "orders")
    df["order_id"] = pd.to_numeric(df["order_id"], errors="coerce")
    df["customer_id"] = pd.to_numeric(df["customer_id"], errors="coerce")
    df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
    df = df[df["order_id"].notna() & df["customer_id"].notna()]
    df = df[df["order_status"].isin(["Completed", "Processing", "Shipped", "Cancelled", "Unknown"])]
    return df.dropna(subset=["order_date"]).reset_index(drop=True)


def clean_order_items(df: pd.DataFrame) -> pd.DataFrame:
    """Clean order item dataset."""
    logger.info("Cleaning order_items dataset")
    df = standardize_columns(df)
    df, _ = remove_duplicate_records(df)
    df = handle_missing_values(df, "order_items")
    df["order_item_id"] = pd.to_numeric(df["order_item_id"], errors="coerce")
    df["order_id"] = pd.to_numeric(df["order_id"], errors="coerce")
    df["product_id"] = pd.to_numeric(df["product_id"], errors="coerce")
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
    df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")
    df["discount"] = pd.to_numeric(df["discount"], errors="coerce")
    df["total_amount"] = pd.to_numeric(df["total_amount"], errors="coerce")
    df = df[df["order_item_id"].notna() & df["order_id"].notna() & df["product_id"].notna()]
    df = df[(df["quantity"] > 0) & (df["unit_price"] >= 0) & (df["discount"] >= 0)]
    df = df[df["total_amount"] >= 0]
    return df.reset_index(drop=True)


def clean_payments(df: pd.DataFrame) -> pd.DataFrame:
    """Clean payments dataset."""
    logger.info("Cleaning payments dataset")
    df = standardize_columns(df)
    df, _ = remove_duplicate_records(df)
    df = handle_missing_values(df, "payments")
    df["payment_id"] = pd.to_numeric(df["payment_id"], errors="coerce")
    df["order_id"] = pd.to_numeric(df["order_id"], errors="coerce")
    df["payment_date"] = pd.to_datetime(df["payment_date"], errors="coerce")
    df = df[df["payment_id"].notna() & df["order_id"].notna()]
    df = df[df["payment_status"].isin(["Paid", "Pending", "Failed"])]
    return df.dropna(subset=["payment_date"]).reset_index(drop=True)


def clean_shipping(df: pd.DataFrame) -> pd.DataFrame:
    """Clean shipping dataset."""
    logger.info("Cleaning shipping dataset")
    df = standardize_columns(df)
    df, _ = remove_duplicate_records(df)
    df = handle_missing_values(df, "shipping")
    df["shipping_id"] = pd.to_numeric(df["shipping_id"], errors="coerce")
    df["order_id"] = pd.to_numeric(df["order_id"], errors="coerce")
    df["shipping_cost"] = pd.to_numeric(df["shipping_cost"], errors="coerce")
    df["ship_date"] = pd.to_datetime(df["ship_date"], errors="coerce")
    df["delivery_date"] = pd.to_datetime(df["delivery_date"], errors="coerce")
    df = df[df["shipping_id"].notna() & df["order_id"].notna()]
    df = df[df["shipping_cost"] >= 0]
    return df.dropna(subset=["ship_date", "delivery_date"]).reset_index(drop=True)


def clean_returns(df: pd.DataFrame) -> pd.DataFrame:
    """Clean return records dataset."""
    logger.info("Cleaning returns dataset")
    df = standardize_columns(df)
    df, _ = remove_duplicate_records(df)
    df = handle_missing_values(df, "returns")
    df["return_id"] = pd.to_numeric(df["return_id"], errors="coerce")
    df["order_id"] = pd.to_numeric(df["order_id"], errors="coerce")
    df["return_date"] = pd.to_datetime(df["return_date"], errors="coerce")
    df["refund_amount"] = pd.to_numeric(df["refund_amount"], errors="coerce")
    df = df[df["return_id"].notna() & df["order_id"].notna()]
    df = df[df["refund_amount"] >= 0]
    return df.dropna(subset=["return_date"]).reset_index(drop=True)


def validate_data(
    customers_df: pd.DataFrame,
    products_df: pd.DataFrame,
    orders_df: pd.DataFrame,
    order_items_df: pd.DataFrame,
    payments_df: pd.DataFrame,
    shipping_df: pd.DataFrame,
    returns_df: pd.DataFrame,
) -> None:
    """Validate the foreign key and primary key integrity of cleaned datasets."""
    logger.info("Validating foreign key relationships and primary keys")

    duplicate_customers = customers_df["customer_id"].duplicated().sum()
    duplicate_products = products_df["product_id"].duplicated().sum()
    duplicate_orders = orders_df["order_id"].duplicated().sum()
    duplicate_order_items = order_items_df["order_item_id"].duplicated().sum()
    duplicate_payments = payments_df["payment_id"].duplicated().sum()
    duplicate_shipping = shipping_df["shipping_id"].duplicated().sum()
    duplicate_returns = returns_df["return_id"].duplicated().sum()

    logger.info("Primary key duplicates -> customers: %s, products: %s, orders: %s, order_items: %s, payments: %s, shipping: %s, returns: %s",
                duplicate_customers,
                duplicate_products,
                duplicate_orders,
                duplicate_order_items,
                duplicate_payments,
                duplicate_shipping,
                duplicate_returns,
                )

    valid_customer_ids = set(customers_df["customer_id"])
    valid_product_ids = set(products_df["product_id"])
    valid_order_ids = set(orders_df["order_id"])

    invalid_order_customer = orders_df[~orders_df["customer_id"].isin(valid_customer_ids)]
    invalid_order_item_order = order_items_df[~order_items_df["order_id"].isin(valid_order_ids)]
    invalid_order_item_product = order_items_df[~order_items_df["product_id"].isin(valid_product_ids)]
    invalid_payment_order = payments_df[~payments_df["order_id"].isin(valid_order_ids)]
    invalid_shipping_order = shipping_df[~shipping_df["order_id"].isin(valid_order_ids)]
    invalid_return_order = returns_df[~returns_df["order_id"].isin(valid_order_ids)]

    logger.info("Invalid foreign key counts -> orders.customer_id: %s, order_items.order_id: %s, order_items.product_id: %s, payments.order_id: %s, shipping.order_id: %s, returns.order_id: %s",
                len(invalid_order_customer),
                len(invalid_order_item_order),
                len(invalid_order_item_product),
                len(invalid_payment_order),
                len(invalid_shipping_order),
                len(invalid_return_order),
                )

    if not invalid_order_customer.empty:
        orders_df = orders_df[orders_df["customer_id"].isin(valid_customer_ids)]
    if not invalid_order_item_order.empty:
        order_items_df = order_items_df[order_items_df["order_id"].isin(valid_order_ids)]
    if not invalid_order_item_product.empty:
        order_items_df = order_items_df[order_items_df["product_id"].isin(valid_product_ids)]
    if not invalid_payment_order.empty:
        payments_df = payments_df[payments_df["order_id"].isin(valid_order_ids)]
    if not invalid_shipping_order.empty:
        shipping_df = shipping_df[shipping_df["order_id"].isin(valid_order_ids)]
    if not invalid_return_order.empty:
        returns_df = returns_df[returns_df["order_id"].isin(valid_order_ids)]

    logger.info("Validation complete.")

    return (
        customers_df,
        products_df,
        orders_df,
        order_items_df,
        payments_df,
        shipping_df,
        returns_df,
    )


def save_cleaned_data(
    dataframes: Dict[str, pd.DataFrame],
    cleaned_dir: Path,
    processed_dir: Path,
) -> None:
    """Save cleaned and processed datasets to their respective folders."""
    cleaned_dir.mkdir(parents=True, exist_ok=True)
    processed_dir.mkdir(parents=True, exist_ok=True)

    for name, df in dataframes.items():
        cleaned_path = cleaned_dir / f"{name}.csv"
        processed_path = processed_dir / f"{name}.csv"
        df.to_csv(cleaned_path, index=False)
        df.to_csv(processed_path, index=False)
        logger.info("Saved %s to %s and %s", name, cleaned_path, processed_path)


def generate_data_quality_report(
    raw_counts: Dict[str, int],
    cleaned_counts: Dict[str, int],
    removed_duplicates: Dict[str, int],
    missing_values: Dict[str, int],
    invalid_records: Dict[str, int],
    dtypes_before: Dict[str, Dict[str, str]],
    dtypes_after: Dict[str, Dict[str, str]],
) -> None:
    """Write a markdown data quality summary report for the cleaning stage."""
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)

    lines = [
        "# Data Cleaning Report",
        "",
        "## Overview",
        "This report summarizes the data quality and transformation steps applied to the raw e-commerce datasets.",
        "",
        "## Quality Summary",
        "",
        "| Dataset | Rows Before | Rows After | Duplicates Removed | Missing Values Handled | Invalid Records Removed |",
        "|---|---:|---:|---:|---:|---:|",
    ]

    for dataset_name in raw_counts:
        lines.append(
            f"| {dataset_name} | {raw_counts[dataset_name]} | {cleaned_counts[dataset_name]} | {removed_duplicates[dataset_name]} | {missing_values[dataset_name]} | {invalid_records[dataset_name]} |"
        )

    lines.extend(
        [
            "",
            "## Data Type Summary",
            "",
            "The type changes below show the before and after structure for each dataset.",
            "",
        ]
    )

    for dataset_name in dtypes_before:
        before = dtypes_before[dataset_name]
        after = dtypes_after[dataset_name]
        lines.append(f"### {dataset_name}")
        lines.append("")
        lines.append("- Before: " + ", ".join(f"{key}={value}" for key, value in before.items()))
        lines.append("- After: " + ", ".join(f"{key}={value}" for key, value in after.items()))
        lines.append("")

    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")
    logger.info("Saved data quality report to %s", REPORT_PATH)


def summarize_dataset(df: pd.DataFrame, dataset_name: str) -> None:
    """Print dataset shape, missing values, duplicates, and dtypes."""
    logger.info("%s shape: %s", dataset_name, df.shape)
    logger.info("%s missing values:\n%s", dataset_name, df.isna().sum())
    logger.info("%s duplicate rows: %s", dataset_name, df.duplicated().sum())
    logger.info("%s dtypes:\n%s", dataset_name, df.dtypes)


def main() -> None:
    """Execute the full cleaning pipeline and log the results."""
    logger.info("Starting data cleaning pipeline")
    CLEANED_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    dataset_files = [
        "customers.csv",
        "products.csv",
        "orders.csv",
        "order_items.csv",
        "payments.csv",
        "shipping.csv",
        "returns.csv",
    ]

    raw_counts: Dict[str, int] = {}
    cleaned_counts: Dict[str, int] = {}
    removed_duplicates: Dict[str, int] = {}
    missing_values: Dict[str, int] = {}
    invalid_records: Dict[str, int] = {}
    dtypes_before: Dict[str, Dict[str, str]] = {}
    dtypes_after: Dict[str, Dict[str, str]] = {}

    datasets: Dict[str, pd.DataFrame] = {}

    for file_name in dataset_files:
        dataset_name = Path(file_name).stem
        logger.info("Processing dataset: %s", dataset_name)
        raw_df = load_data(file_name)
        raw_counts[dataset_name] = len(raw_df)
        dtypes_before[dataset_name] = raw_df.dtypes.astype(str).to_dict()

        if dataset_name == "customers":
            cleaned_df = clean_customers(raw_df)
        elif dataset_name == "products":
            cleaned_df = clean_products(raw_df)
        elif dataset_name == "orders":
            cleaned_df = clean_orders(raw_df)
        elif dataset_name == "order_items":
            cleaned_df = clean_order_items(raw_df)
        elif dataset_name == "payments":
            cleaned_df = clean_payments(raw_df)
        elif dataset_name == "shipping":
            cleaned_df = clean_shipping(raw_df)
        elif dataset_name == "returns":
            cleaned_df = clean_returns(raw_df)
        else:
            cleaned_df = raw_df

        cleaned_counts[dataset_name] = len(cleaned_df)
        removed_duplicates[dataset_name] = raw_counts[dataset_name] - len(cleaned_df)
        missing_values[dataset_name] = int(cleaned_df.isna().sum().sum())
        invalid_records[dataset_name] = 0
        dtypes_after[dataset_name] = cleaned_df.dtypes.astype(str).to_dict()
        datasets[dataset_name] = cleaned_df
        summarize_dataset(cleaned_df, dataset_name)

    customers_df = datasets["customers"]
    products_df = datasets["products"]
    orders_df = datasets["orders"]
    order_items_df = datasets["order_items"]
    payments_df = datasets["payments"]
    shipping_df = datasets["shipping"]
    returns_df = datasets["returns"]

    validated = validate_data(
        customers_df,
        products_df,
        orders_df,
        order_items_df,
        payments_df,
        shipping_df,
        returns_df,
    )

    datasets = {
        "customers": validated[0],
        "products": validated[1],
        "orders": validated[2],
        "order_items": validated[3],
        "payments": validated[4],
        "shipping": validated[5],
        "returns": validated[6],
    }

    save_cleaned_data(datasets, CLEANED_DIR, PROCESSED_DIR)
    generate_data_quality_report(
        raw_counts,
        cleaned_counts,
        removed_duplicates,
        missing_values,
        invalid_records,
        dtypes_before,
        dtypes_after,
    )

    logger.info("All cleaned datasets were saved successfully.")
    logger.info("Cleaning pipeline completed successfully.")


if __name__ == "__main__":
    main()
