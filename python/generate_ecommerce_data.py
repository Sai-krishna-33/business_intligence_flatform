"""Generate a realistic synthetic e-commerce dataset for the BI portfolio project.

This script creates seven raw CSV datasets required for downstream data cleaning,
SQL ingestion, and business analysis:

- customers.csv
- products.csv
- orders.csv
- order_items.csv
- payments.csv
- shipping.csv
- returns.csv

The dataset is designed to support a final-year Business Intelligence project
with strong portfolio value and realistic relationships.
"""

from __future__ import annotations

import math
import random
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd
from faker import Faker


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"

# Synthetic data sizes
CUSTOMER_COUNT = 10_000
PRODUCT_COUNT = 2_000
ORDER_COUNT = 50_000
TARGET_ORDER_ITEMS = 120_000
RETURN_COUNT = 5_000

# Seed for reproducibility
RANDOM_SEED = 42
np.random.seed(RANDOM_SEED)
random.seed(RANDOM_SEED)
FAKE = Faker("en_US")


def ensure_output_directory() -> None:
    """Create the raw data directory if it does not exist."""
    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)


def get_customer_records() -> pd.DataFrame:
    """Create synthetic customer records with realistic profile fields."""
    gender_choices = ["Male", "Female"]
    cities = [
        ("New York", "NY"), ("Los Angeles", "CA"), ("Chicago", "IL"),
        ("Houston", "TX"), ("Phoenix", "AZ"), ("Philadelphia", "PA"),
        ("San Antonio", "TX"), ("Dallas", "TX"), ("Seattle", "WA"),
        ("Boston", "MA"), ("Atlanta", "GA"), ("Miami", "FL"),
        ("Denver", "CO"), ("Austin", "TX"), ("San Diego", "CA")
    ]

    customer_rows: List[Dict[str, object]] = []

    for customer_id in range(1, CUSTOMER_COUNT + 1):
        first_name = FAKE.first_name()
        last_name = FAKE.last_name()
        gender = random.choice(gender_choices)
        age = random.randint(18, 75)
        email = FAKE.email()
        phone = FAKE.phone_number()[:14]
        city, state = random.choice(cities)
        country = "United States"
        registration_date = FAKE.date_between(start_date="-5y", end_date="today")

        customer_rows.append(
            {
                "customer_id": customer_id,
                "first_name": first_name,
                "last_name": last_name,
                "gender": gender,
                "age": age,
                "email": email,
                "phone": phone,
                "city": city,
                "state": state,
                "country": country,
                "registration_date": registration_date,
            }
        )

    return pd.DataFrame(customer_rows)


def get_product_records() -> pd.DataFrame:
    """Create a catalog of 2,000 retail products with pricing and category data."""
    categories = {
        "Electronics": ["Laptops", "Smartphones", "Headphones", "Smartwatches"],
        "Apparel": ["T-Shirts", "Jeans", "Jackets", "Sneakers"],
        "Home & Kitchen": ["Blenders", "Coffee Makers", "Cookware", "Lighting"],
        "Beauty": ["Skincare", "Perfume", "Haircare", "Makeup"],
        "Sports": ["Fitness Gear", "Cycling", "Camping", "Yoga"],
        "Books": ["Fiction", "Self Help", "Technology", "Business"],
        "Furniture": ["Office Chairs", "Tables", "Storage", "Beds"],
        "Grocery": ["Snacks", "Beverages", "Organic", "Pantry"],
    }

    brands = {
        "Electronics": ["Apple", "Samsung", "Sony", "Dell", "HP"],
        "Apparel": ["Nike", "Adidas", "Puma", "Levi's", "Zara"],
        "Home & Kitchen": ["Philips", "Cuisinart", "Hamilton Beach", "IKEA"],
        "Beauty": ["L'Oréal", "Maybelline", "The Body Shop", "Nivea"],
        "Sports": ["Under Armour", "Columbia", "The North Face", "Reebok"],
        "Books": ["Penguin", "HarperCollins", "McGraw-Hill", "Oxford"],
        "Furniture": ["IKEA", "Home Depot", "Ashley", "Herman Miller"],
        "Grocery": ["Kellogg's", "Nestlé", "Coca-Cola", "General Mills"],
    }

    product_rows: List[Dict[str, object]] = []

    for product_id in range(1, PRODUCT_COUNT + 1):
        category = random.choice(list(categories.keys()))
        sub_category = random.choice(categories[category])
        brand = random.choice(brands[category])
        base_name = f"{brand} {sub_category}"
        cost_price = round(random.uniform(8, 450), 2)
        margin = random.uniform(0.25, 0.9)
        selling_price = round(cost_price * (1 + margin), 2)

        product_rows.append(
            {
                "product_id": product_id,
                "product_name": base_name,
                "category": category,
                "sub_category": sub_category,
                "brand": brand,
                "cost_price": cost_price,
                "selling_price": selling_price,
            }
        )

    return pd.DataFrame(product_rows)


def get_order_records(customers_df: pd.DataFrame) -> pd.DataFrame:
    """Create order-level records linked to existing customers."""
    customer_ids = customers_df["customer_id"].tolist()
    order_statuses = ["Completed", "Processing", "Shipped", "Cancelled"]
    order_rows: List[Dict[str, object]] = []

    for order_id in range(1, ORDER_COUNT + 1):
        customer_id = random.choice(customer_ids)
        order_date = FAKE.date_between(start_date="-3y", end_date="today")
        order_status = random.choices(
            order_statuses,
            weights=[0.78, 0.12, 0.08, 0.02],
            k=1,
        )[0]

        order_rows.append(
            {
                "order_id": order_id,
                "customer_id": customer_id,
                "order_date": order_date,
                "order_status": order_status,
            }
        )

    return pd.DataFrame(order_rows)


def get_order_item_records(
    orders_df: pd.DataFrame,
    products_df: pd.DataFrame,
    target_items: int,
) -> pd.DataFrame:
    """Generate item-level records for each order with consistent totals.

    The generator uses a base of 2 items per order and then adds one extra
    item to a random selection of orders until the target total item count is
    met. This keeps the dataset realistic while exactly satisfying the
    portfolio requirements.
    """
    order_ids = orders_df["order_id"].tolist()
    product_ids = products_df["product_id"].tolist()
    selling_prices = products_df.set_index("product_id")["selling_price"]

    order_item_rows: List[Dict[str, object]] = []
    order_item_id = 1

    if target_items < len(order_ids):
        raise ValueError("target_items must be at least the number of orders.")

    base_item_count = 2
    extra_items_needed = target_items - (len(order_ids) * base_item_count)

    item_counts = [base_item_count] * len(order_ids)
    extra_order_indices = random.sample(range(len(order_ids)), extra_items_needed)

    for index in extra_order_indices:
        item_counts[index] += 1

    for order_id, items_for_order in zip(order_ids, item_counts):
        selected_products = random.sample(product_ids, items_for_order)

        for product_id in selected_products:
            quantity = random.randint(1, 4)
            unit_price = round(float(selling_prices.loc[product_id]), 2)
            discount = round(random.uniform(0, 0.18), 4)
            total_amount = round(quantity * unit_price * (1 - discount), 2)

            order_item_rows.append(
                {
                    "order_item_id": order_item_id,
                    "order_id": order_id,
                    "product_id": product_id,
                    "quantity": quantity,
                    "unit_price": unit_price,
                    "discount": discount,
                    "total_amount": total_amount,
                }
            )
            order_item_id += 1

    return pd.DataFrame(order_item_rows)


def get_payment_records(orders_df: pd.DataFrame) -> pd.DataFrame:
    """Create payment records for each order with randomized payment methods and statuses."""
    payment_rows: List[Dict[str, object]] = []
    payment_methods = ["Credit Card", "Debit Card", "UPI", "Net Banking", "Wallet"]
    payment_statuses = ["Paid", "Pending", "Failed"]

    for payment_id, order_id in enumerate(orders_df["order_id"].tolist(), start=1):
        payment_method = random.choice(payment_methods)
        payment_status = random.choices(
            payment_statuses,
            weights=[0.88, 0.07, 0.05],
            k=1,
        )[0]
        payment_date = FAKE.date_between(start_date="-3y", end_date="today")

        payment_rows.append(
            {
                "payment_id": payment_id,
                "order_id": order_id,
                "payment_method": payment_method,
                "payment_status": payment_status,
                "payment_date": payment_date,
            }
        )

    return pd.DataFrame(payment_rows)


def get_shipping_records(orders_df: pd.DataFrame) -> pd.DataFrame:
    """Create shipping details for each order, including speed and delivery timing."""
    shipping_rows: List[Dict[str, object]] = []
    shipping_modes = ["Standard", "Express", "Same Day", "Next Day"]
    shipping_costs = [4.99, 8.99, 12.99, 19.99]

    for shipping_id, order_id in enumerate(orders_df["order_id"].tolist(), start=1):
        order_date = pd.to_datetime(orders_df.loc[orders_df["order_id"] == order_id, "order_date"].iloc[0])
        shipping_mode = random.choices(
            shipping_modes,
            weights=[0.55, 0.25, 0.15, 0.05],
            k=1,
        )[0]
        shipping_cost = round(random.choice(shipping_costs), 2)
        ship_date = order_date + pd.Timedelta(days=random.randint(1, 4))
        delivery_date = ship_date + pd.Timedelta(days=random.randint(1, 6))

        shipping_rows.append(
            {
                "shipping_id": shipping_id,
                "order_id": order_id,
                "shipping_mode": shipping_mode,
                "shipping_cost": shipping_cost,
                "ship_date": ship_date.strftime("%Y-%m-%d"),
                "delivery_date": delivery_date.strftime("%Y-%m-%d"),
            }
        )

    return pd.DataFrame(shipping_rows)


def get_return_records(orders_df: pd.DataFrame, order_items_df: pd.DataFrame) -> pd.DataFrame:
    """Create a realistic return dataset linked to a subset of orders."""
    return_reasons = [
        "Damaged Product",
        "Wrong Item",
        "Late Delivery",
        "Quality Issues",
        "Size Issues",
        "Changed Mind",
    ]

    selected_orders = random.sample(orders_df["order_id"].tolist(), RETURN_COUNT)
    return_rows: List[Dict[str, object]] = []

    order_item_totals = order_items_df.groupby("order_id")["total_amount"].sum().to_dict()

    for return_id, order_id in enumerate(selected_orders, start=1):
        order_date = pd.to_datetime(orders_df.loc[orders_df["order_id"] == order_id, "order_date"].iloc[0])
        return_reason = random.choice(return_reasons)
        return_date = order_date + pd.Timedelta(days=random.randint(3, 18))
        refund_amount = round(float(order_item_totals.get(order_id, 0)) * random.uniform(0.4, 0.95), 2)

        return_rows.append(
            {
                "return_id": return_id,
                "order_id": order_id,
                "return_reason": return_reason,
                "return_date": return_date.strftime("%Y-%m-%d"),
                "refund_amount": refund_amount,
            }
        )

    return pd.DataFrame(return_rows)


def save_dataframe(df: pd.DataFrame, filename: str) -> None:
    """Save a dataframe to the raw data directory as a CSV file."""
    output_path = RAW_DATA_DIR / filename
    df.to_csv(output_path, index=False)
    print(f"Saved: {output_path} | rows: {len(df)}")


def build_dataset() -> None:
    """Create the full synthetic dataset and export all raw CSV files."""
    ensure_output_directory()

    customers_df = get_customer_records()
    products_df = get_product_records()
    orders_df = get_order_records(customers_df)
    order_items_df = get_order_item_records(orders_df, products_df, TARGET_ORDER_ITEMS)
    payments_df = get_payment_records(orders_df)
    shipping_df = get_shipping_records(orders_df)
    returns_df = get_return_records(orders_df, order_items_df)

    save_dataframe(customers_df, "customers.csv")
    save_dataframe(products_df, "products.csv")
    save_dataframe(orders_df, "orders.csv")
    save_dataframe(order_items_df, "order_items.csv")
    save_dataframe(payments_df, "payments.csv")
    save_dataframe(shipping_df, "shipping.csv")
    save_dataframe(returns_df, "returns.csv")

    print("\nSynthetic dataset generation complete.")
    print(f"Files stored in: {RAW_DATA_DIR}")


if __name__ == "__main__":
    build_dataset()
