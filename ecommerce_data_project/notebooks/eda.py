"""
eda.py
------
Quick exploratory data analysis over the processed ecommerce tables.
Generates summary stats + a handful of PNG charts in notebooks/charts/.

Run:
    python eda.py
"""

import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

BASE = os.path.dirname(__file__)
PROC_DIR = os.path.join(BASE, "..", "data", "processed")
CHART_DIR = os.path.join(BASE, "charts")
os.makedirs(CHART_DIR, exist_ok=True)

orders = pd.read_csv(os.path.join(PROC_DIR, "fact_orders.csv"), parse_dates=["order_date"])
items = pd.read_csv(os.path.join(PROC_DIR, "fact_order_items.csv"))
products = pd.read_csv(os.path.join(PROC_DIR, "dim_products.csv"))
customers = pd.read_csv(os.path.join(PROC_DIR, "dim_customers.csv"))
rfm = pd.read_csv(os.path.join(PROC_DIR, "customer_rfm_metrics.csv"))

completed = orders[orders["status"] == "Completed"].copy()

# 1. Monthly revenue trend
monthly = completed.set_index("order_date").resample("ME")["order_total"].sum()
plt.figure(figsize=(10, 5))
monthly.plot(kind="line", marker="o")
plt.title("Monthly Revenue Trend")
plt.ylabel("Revenue")
plt.xlabel("Month")
plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, "monthly_revenue_trend.png"))
plt.close()

# 2. Revenue by category
items_cat = items.merge(products[["product_id", "category"]], on="product_id", how="left", suffixes=("", "_p"))
cat_col = "category" if "category" in items.columns else "category_p"
rev_by_cat = items.groupby("category")["line_total"].sum().sort_values(ascending=False)
plt.figure(figsize=(9, 5))
rev_by_cat.plot(kind="bar", color="teal")
plt.title("Revenue by Product Category")
plt.ylabel("Revenue")
plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, "revenue_by_category.png"))
plt.close()

# 3. Order status breakdown
status_counts = orders["status"].value_counts()
plt.figure(figsize=(6, 6))
status_counts.plot(kind="pie", autopct="%1.1f%%")
plt.title("Order Status Breakdown")
plt.ylabel("")
plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, "order_status_breakdown.png"))
plt.close()

# 4. Customer RFM segment distribution (based on m_score)
plt.figure(figsize=(7, 5))
rfm["m_score"].value_counts().sort_index().plot(kind="bar", color="coral")
plt.title("Customers by Monetary Score (1=Low, 4=High)")
plt.xlabel("Monetary Score")
plt.ylabel("Number of Customers")
plt.tight_layout()
plt.savefig(os.path.join(CHART_DIR, "customer_monetary_score.png"))
plt.close()

# Print quick summary stats
print("=== Summary Statistics ===")
print(f"Total customers:        {len(customers):,}")
print(f"Total products:         {len(products):,}")
print(f"Total orders:           {len(orders):,}")
print(f"Completed orders:       {len(completed):,}")
print(f"Total revenue:          {completed['order_total'].sum():,.2f}")
print(f"Average order value:    {completed['order_total'].mean():,.2f}")
print(f"Charts saved to:        {CHART_DIR}")
