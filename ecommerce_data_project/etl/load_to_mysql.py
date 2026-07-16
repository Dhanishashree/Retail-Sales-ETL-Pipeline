"""
load_to_mysql.py
-----------------
Loads the cleaned/processed CSVs into the MySQL `ecommerce_dw` database
created by ../sql/schema.sql.

Setup:
    1. Create a .env file (see .env.example) or edit DB_CONFIG below.
    2. Run:  mysql -u root -p < ../sql/schema.sql
    3. Run:  python load_to_mysql.py

Requires: pandas, sqlalchemy, pymysql  (see requirements.txt)
"""

import os
import pandas as pd
from sqlalchemy import create_engine

# ---------------------------------------------------------------
# DB CONNECTION CONFIG — edit these or set as environment variables
# ---------------------------------------------------------------
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": os.getenv("DB_PORT", "3306"),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", "your_password"),
    "database": os.getenv("DB_NAME", "ecommerce_dw"),
}

CONN_STR = (
    f"mysql+pymysql://{DB_CONFIG['user']}:{DB_CONFIG['password']}"
    f"@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
)

BASE = os.path.dirname(__file__)
PROC_DIR = os.path.join(BASE, "..", "data", "processed")

# Order matters: dims first, then facts, respecting foreign keys
TABLE_LOAD_ORDER = [
    ("dim_customers.csv", "dim_customers"),
    ("dim_products.csv", "dim_products"),
    ("fact_orders.csv", "fact_orders"),
    ("fact_order_items.csv", "fact_order_items"),
    ("fact_payments.csv", "fact_payments"),
]

# Columns that exist in the processed CSVs but NOT in the schema
# (engineered analysis columns) — dropped before loading to keep schema clean.
DROP_COLUMNS = {
    "dim_customers": ["full_name", "tenure_days"],
    "dim_products": ["margin_pct"],
    "fact_orders": ["order_year", "order_month", "order_quarter", "day_of_week", "is_weekend"],
    "fact_order_items": ["category", "item_cost", "item_profit"],
}


def main():
    engine = create_engine(CONN_STR)

    with engine.begin() as conn:
        for filename, table in TABLE_LOAD_ORDER:
            path = os.path.join(PROC_DIR, filename)
            df = pd.read_csv(path)

            drop_cols = [c for c in DROP_COLUMNS.get(table, []) if c in df.columns]
            if drop_cols:
                df = df.drop(columns=drop_cols)

            df.to_sql(table, con=conn, if_exists="append", index=False, chunksize=2000)
            print(f"Loaded {len(df):,} rows -> {table}")

    print("\nAll tables loaded into MySQL database:", DB_CONFIG["database"])


if __name__ == "__main__":
    main()
