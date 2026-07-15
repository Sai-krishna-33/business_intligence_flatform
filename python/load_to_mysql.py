"""Load the cleaned e-commerce datasets into MySQL.

The script performs the database bootstrap workflow for the BI project:
1. Connect to MySQL.
2. Create the `ecommerce_bi` database if it does not already exist.
3. Execute all SQL scripts from the `sql/` directory.
4. Load cleaned CSV files from `data/cleaned/` into the target tables.
5. Validate the row counts and print a completion summary.
"""

from __future__ import annotations

import getpass
import logging
import os
from pathlib import Path
from typing import Dict

import mysql.connector
import pandas as pd
from mysql.connector import Error as MySQLError


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SQL_DIR = PROJECT_ROOT / "sql"
CLEANED_DIR = PROJECT_ROOT / "data" / "cleaned"
REPORT_PATH = PROJECT_ROOT / "reports" / "database_setup_report.md"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


def get_mysql_password() -> str:
    """Read the MySQL password from the environment or prompt securely.

    Returns:
        The MySQL password string.
    """
    password = os.getenv("MYSQL_PASSWORD")
    if password:
        return password

    logger.info("Enter your MySQL password when prompted.")
    return getpass.getpass("MySQL Password: ")


def build_mysql_config() -> Dict[str, object]:
    """Build the MySQL connection configuration from environment variables."""
    host = os.getenv("MYSQL_HOST", "localhost")
    port = int(os.getenv("MYSQL_PORT", "3306"))
    user = os.getenv("MYSQL_USER", "root")
    password = get_mysql_password()

    return {
        "host": host,
        "port": port,
        "user": user,
        "password": password,
        "autocommit": True,
    }


def get_connection() -> mysql.connector.MySQLConnection:
    """Open and return a MySQL connection using local default values."""
    config = build_mysql_config()
    logger.info("Connecting to MySQL...")

    try:
        connection = mysql.connector.connect(**config)
        logger.info("Connection Successful.")
        return connection
    except MySQLError as exc:
        if exc.errno == 1045:
            logger.error(
                "Invalid MySQL username or password. Please try again."
            )
        else:
            logger.error("MySQL connection failed: %s", exc)
        raise
    except Exception as exc:
        logger.error("Unexpected connection failure: %s", exc)
        raise


def execute_sql_file(cursor, file_path: Path) -> None:
    """Execute a single SQL script onto the live MySQL connection."""
    logger.info("Executing SQL file: %s", file_path.name)
    script = file_path.read_text(encoding="utf-8")
    statements = [
        statement.strip()
        for statement in script.split(";")
        if statement.strip()
    ]

    for statement in statements:
        cursor.execute(statement)


def prepare_database(connection: mysql.connector.MySQLConnection) -> None:
    """Create the database and execute the schema setup files."""
    cursor = connection.cursor()
    logger.info("Creating Database...")

    try:
        execute_sql_file(cursor, SQL_DIR / "create_database.sql")
        execute_sql_file(cursor, SQL_DIR / "create_tables.sql")
        execute_sql_file(cursor, SQL_DIR / "constraints.sql")
        execute_sql_file(cursor, SQL_DIR / "indexes.sql")
        execute_sql_file(cursor, SQL_DIR / "business_views.sql")
        logger.info("Database schema and views are ready.")
    finally:
        cursor.close()


def load_csv_to_mysql(
    connection: mysql.connector.MySQLConnection,
    table_name: str,
    csv_path: Path,
) -> None:
    """Insert CSV rows into a MySQL table using batched executemany inserts."""
    logger.info("Loading %s...", table_name)
    df = pd.read_csv(csv_path)

    # Normalize any generated empty column names
    if any(col is None or str(col).strip() == "" for col in df.columns):
        df = df.rename(columns=lambda x: str(x).strip())

    columns = list(df.columns)
    placeholders = ", ".join(["%s"] * len(columns))
    column_sql = ", ".join(columns)
    insert_sql = (
        f"INSERT INTO {table_name} ({column_sql}) VALUES ({placeholders})"
    )

    cursor = connection.cursor()
    try:
        chunk_size = 5000
        for start in range(0, len(df), chunk_size):
            chunk = df.iloc[start:start + chunk_size]
            rows = [tuple(row) for row in chunk.to_numpy()]
            cursor.executemany(insert_sql, rows)
            logger.info("Inserted chunk %s-%s into %s", start + 1, min(start + chunk_size, len(df)), table_name)
    finally:
        cursor.close()


def load_all_datasets(connection: mysql.connector.MySQLConnection) -> None:
    """Load every cleaned dataset into the target database in dependency order."""
    load_csv_to_mysql(connection, "customers", CLEANED_DIR / "customers.csv")
    load_csv_to_mysql(connection, "products", CLEANED_DIR / "products.csv")
    load_csv_to_mysql(connection, "orders", CLEANED_DIR / "orders.csv")
    load_csv_to_mysql(connection, "order_items", CLEANED_DIR / "order_items.csv")
    load_csv_to_mysql(connection, "payments", CLEANED_DIR / "payments.csv")
    load_csv_to_mysql(connection, "shipping", CLEANED_DIR / "shipping.csv")
    load_csv_to_mysql(connection, "returns", CLEANED_DIR / "returns.csv")


def validate_row_counts(connection: mysql.connector.MySQLConnection) -> Dict[str, int]:
    """Return row counts for each target table after import."""
    cursor = connection.cursor()
    tables = [
        "customers",
        "products",
        "orders",
        "order_items",
        "payments",
        "shipping",
        "returns",
    ]

    summary: Dict[str, int] = {}
    try:
        for table in tables:
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            count = cursor.fetchone()[0]
            summary[table] = int(count)
            logger.info("%s : %s", table, count)
    finally:
        cursor.close()

    return summary


def generate_database_report(summary: Dict[str, int]) -> None:
    """Save a database setup summary report in markdown format."""
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)

    lines = [
        "# Database Setup Report",
        "",
        "## Database Schema",
        "The database `ecommerce_bi` contains the core e-commerce tables required for the BI platform.",
        "",
        "## Table Relationships",
        "- `customers` -> `orders` (1:N)",
        "- `products` -> `order_items` (1:N)",
        "- `orders` -> `order_items`, `payments`, `shipping`, `returns` (1:N)",
        "",
        "## Keys",
        "- Primary keys on all seven tables",
        "- Foreign keys for customer/order/product linkage",
        "- Unique constraints on email and phone in customers",
        "",
        "## Constraints",
        "- Positive quantity, price, discount, and refund checks",
        "- Delivery date validation for shipping",
        "",
        "## Indexes",
        "- customer_id, order_id, product_id, order_date, category, payment_status, shipping_mode",
        "",
        "## Views",
        "- `vw_sales_summary`",
        "- `vw_customer_summary`",
        "- `vw_product_summary`",
        "- `vw_region_sales`",
        "- `vw_monthly_sales`",
        "- `vw_payment_summary`",
        "",
        "## Record Counts",
    ]

    for table, count in summary.items():
        lines.append(f"- `{table}` : {count}")

    REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")
    logger.info("Database report saved to %s", REPORT_PATH)


def main() -> None:
    """Run the complete MySQL bootstrap workflow."""
    connection = None

    try:
        connection = get_connection()
        cursor = connection.cursor()
        logger.info("Creating database if it does not exist...")
        cursor.execute("CREATE DATABASE IF NOT EXISTS ecommerce_bi")
        cursor.execute("USE ecommerce_bi")
        cursor.close()

        logger.info("Creating Tables...")
        prepare_database(connection)

        logger.info("Loading customers...")
        load_all_datasets(connection)

        logger.info("Creating Views...")
        summary = validate_row_counts(connection)
        generate_database_report(summary)
        logger.info("Database Successfully Created.")
    except MySQLError as exc:
        logger.error("Database loading failed: %s", exc)
        raise
    except Exception as exc:
        logger.error("Unexpected failure during database setup: %s", exc)
        raise
    finally:
        if connection is not None and connection.is_connected():
            logger.info("Closing MySQL connection.")
            connection.close()


if __name__ == "__main__":
    main()
