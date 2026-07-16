"""
transform.py
------------
Reads raw CSVs from ../data/raw/, cleans & enriches them with pandas/numpy,
and writes analysis-ready CSVs to ../data/processed/.

This is the "T" in the ELT/ETL pipeline. Load.py then pushes these
cleaned tables into MySQL.

Run:
    python transform.py
"""

import os
import numpy as np
import pandas as pd

BASE = os.path.dirname(__file__)
RAW_DIR = os.path.join(BASE, "..", "data", "raw")
PROC_DIR = os.path.join(BASE, "..", "data", "processed")
os.makedirs(PROC_DIR, exist_ok=True)


def load_raw():
    customers = pd.read_csv(os.path.join(RAW_DIR, "customers.csv"), parse_dates=["signup_date"])
    products = pd.read_csv(os.path.join(RAW_DIR, "products.csv"))
    orders = pd.read_csv(os.path.join(RAW_DIR, "orders.csv"), parse_dates=["order_date"])
    order_items = pd.read_csv(os.path.join(RAW_DIR, "order_items.csv"))
    payments = pd.read_csv(os.path.join(RAW_DIR, "payments.csv"), parse_dates=["payment_date"])
    return customers, products, orders, order_items, payments


def clean_customers(df: pd.DataFrame) -> pd.DataFrame:
    df = df.drop_duplicates(subset="customer_id").copy()
    df["email"] = df["email"].str.lower().str.strip()
    df["full_name"] = df["first_name"].str.strip() + " " + df["last_name"].str.strip()
    df["tenure_days"] = (pd.Timestamp.today().normalize() - df["signup_date"]).dt.days
    return df


def clean_products(df: pd.DataFrame) -> pd.DataFrame:
    df = df.drop_duplicates(subset="product_id").copy()
    df["margin_pct"] = np.where(
        df["unit_price"] > 0,
        (df["unit_price"] - df["unit_cost"]) / df["unit_price"] * 100,
        np.nan,
    ).round(2)
    return df


def clean_orders(df: pd.DataFrame) -> pd.DataFrame:
    df = df.drop_duplicates(subset="order_id").copy()
    df = df[df["order_total"] >= 0]
    df["order_year"] = df["order_date"].dt.year
    df["order_month"] = df["order_date"].dt.month
    df["order_quarter"] = df["order_date"].dt.quarter
    df["day_of_week"] = df["order_date"].dt.day_name()
    df["is_weekend"] = df["day_of_week"].isin(["Saturday", "Sunday"]).astype(int)
    return df


def build_order_items(order_items: pd.DataFrame, products: pd.DataFrame) -> pd.DataFrame:
    df = order_items.merge(products[["product_id", "unit_cost", "category"]], on="product_id", how="left")
    df["item_cost"] = df["unit_cost"] * df["quantity"]
    df["item_profit"] = (df["line_total"] - df["item_cost"]).round(2)
    return df.drop(columns=["unit_cost"])


def build_customer_metrics(orders: pd.DataFrame, customers: pd.DataFrame) -> pd.DataFrame:
    """RFM-style aggregate metrics per customer."""
    completed = orders[orders["status"] == "Completed"]
    agg = completed.groupby("customer_id").agg(
        total_orders=("order_id", "count"),
        total_spent=("order_total", "sum"),
        avg_order_value=("order_total", "mean"),
        last_order_date=("order_date", "max"),
        first_order_date=("order_date", "min"),
    ).reset_index()

    snapshot_date = orders["order_date"].max()
    agg["recency_days"] = (snapshot_date - agg["last_order_date"]).dt.days
    agg["avg_order_value"] = agg["avg_order_value"].round(2)
    agg["total_spent"] = agg["total_spent"].round(2)

    # simple RFM scoring (1-4, 4 = best) via quartiles
    agg["r_score"] = pd.qcut(agg["recency_days"], 4, labels=[4, 3, 2, 1]).astype(int)
    agg["f_score"] = pd.qcut(agg["total_orders"].rank(method="first"), 4, labels=[1, 2, 3, 4]).astype(int)
    agg["m_score"] = pd.qcut(agg["total_spent"], 4, labels=[1, 2, 3, 4]).astype(int)
    agg["rfm_score"] = agg["r_score"].astype(str) + agg["f_score"].astype(str) + agg["m_score"].astype(str)

    return agg.merge(customers[["customer_id", "full_name", "segment", "country"]], on="customer_id", how="left")


def main():
    customers, products, orders, order_items, payments = load_raw()

    customers_clean = clean_customers(customers)
    products_clean = clean_products(products)
    orders_clean = clean_orders(orders)
    order_items_clean = build_order_items(order_items, products_clean)
    customer_metrics = build_customer_metrics(orders_clean, customers_clean)

    customers_clean.to_csv(os.path.join(PROC_DIR, "dim_customers.csv"), index=False)
    products_clean.to_csv(os.path.join(PROC_DIR, "dim_products.csv"), index=False)
    orders_clean.to_csv(os.path.join(PROC_DIR, "fact_orders.csv"), index=False)
    order_items_clean.to_csv(os.path.join(PROC_DIR, "fact_order_items.csv"), index=False)
    payments.to_csv(os.path.join(PROC_DIR, "fact_payments.csv"), index=False)
    customer_metrics.to_csv(os.path.join(PROC_DIR, "customer_rfm_metrics.csv"), index=False)

    print("Transform complete. Processed files written to:", PROC_DIR)
    print(f"  dim_customers.csv          -> {len(customers_clean):,} rows")
    print(f"  dim_products.csv           -> {len(products_clean):,} rows")
    print(f"  fact_orders.csv            -> {len(orders_clean):,} rows")
    print(f"  fact_order_items.csv       -> {len(order_items_clean):,} rows")
    print(f"  fact_payments.csv          -> {len(payments):,} rows")
    print(f"  customer_rfm_metrics.csv   -> {len(customer_metrics):,} rows")


if __name__ == "__main__":
    main()
