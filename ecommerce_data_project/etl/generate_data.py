"""
generate_data.py
-----------------
Generates a realistic synthetic ecommerce dataset using pandas & numpy.
Produces 5 raw CSV files in ../data/raw/:
    customers.csv
    products.csv
    orders.csv
    order_items.csv
    payments.csv

Run:
    python generate_data.py
"""

import os
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

np.random.seed(42)

OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "raw")
os.makedirs(OUT_DIR, exist_ok=True)

# -----------------------------------------------------------------
# 1. CUSTOMERS
# -----------------------------------------------------------------
N_CUSTOMERS = 2000

first_names = ["Aarav", "Vivaan", "Ishaan", "Rohan", "Kabir", "Ananya", "Diya",
               "Saanvi", "Meera", "Priya", "James", "Emma", "Liam", "Olivia",
               "Noah", "Ava", "Sophia", "Mason", "Isabella", "Lucas"]
last_names = ["Sharma", "Verma", "Gupta", "Iyer", "Nair", "Khan", "Patel",
              "Reddy", "Smith", "Johnson", "Brown", "Davis", "Wilson", "Clark",
              "Anderson", "Taylor", "Thomas", "Moore", "Jackson", "Martin"]
cities = [("Mumbai", "India"), ("Delhi", "India"), ("Bengaluru", "India"),
          ("Pune", "India"), ("Hyderabad", "India"), ("New York", "USA"),
          ("Chicago", "USA"), ("San Francisco", "USA"), ("London", "UK"),
          ("Manchester", "UK"), ("Toronto", "Canada"), ("Sydney", "Australia")]
segments = ["Consumer", "Corporate", "Home Office"]

signup_start = datetime(2022, 1, 1)
signup_end = datetime(2026, 6, 30)

customers = []
for cid in range(1, N_CUSTOMERS + 1):
    fn = np.random.choice(first_names)
    ln = np.random.choice(last_names)
    city, country = cities[np.random.randint(len(cities))]
    signup_date = signup_start + timedelta(
        days=int(np.random.randint(0, (signup_end - signup_start).days))
    )
    customers.append({
        "customer_id": cid,
        "first_name": fn,
        "last_name": ln,
        "email": f"{fn.lower()}.{ln.lower()}{cid}@example.com",
        "city": city,
        "country": country,
        "segment": np.random.choice(segments, p=[0.6, 0.3, 0.1]),
        "signup_date": signup_date.date().isoformat(),
    })

customers_df = pd.DataFrame(customers)
customers_df.to_csv(os.path.join(OUT_DIR, "customers.csv"), index=False)

# -----------------------------------------------------------------
# 2. PRODUCTS
# -----------------------------------------------------------------
categories = {
    "Electronics": ["Headphones", "Smartphone", "Laptop", "Smartwatch", "Tablet", "Camera"],
    "Fashion": ["T-Shirt", "Jeans", "Jacket", "Sneakers", "Dress", "Backpack"],
    "Home & Kitchen": ["Blender", "Cookware Set", "Vacuum Cleaner", "Air Fryer", "Bedsheet Set"],
    "Beauty": ["Face Cream", "Perfume", "Shampoo", "Lipstick", "Sunscreen"],
    "Sports": ["Yoga Mat", "Dumbbells", "Running Shoes", "Cycling Helmet", "Football"],
    "Books": ["Fiction Novel", "Cookbook", "Self-Help Book", "Biography", "Comic Book"],
}

products = []
pid = 1
for cat, items in categories.items():
    for item in items:
        for variant in range(1, np.random.randint(3, 6)):
            base_price = {
                "Electronics": np.random.uniform(40, 1200),
                "Fashion": np.random.uniform(10, 150),
                "Home & Kitchen": np.random.uniform(15, 300),
                "Beauty": np.random.uniform(5, 80),
                "Sports": np.random.uniform(10, 250),
                "Books": np.random.uniform(5, 40),
            }[cat]
            cost = base_price * np.random.uniform(0.45, 0.7)
            products.append({
                "product_id": pid,
                "product_name": f"{item} - Variant {variant}",
                "category": cat,
                "unit_price": round(base_price, 2),
                "unit_cost": round(cost, 2),
                "supplier_id": np.random.randint(1, 25),
            })
            pid += 1

products_df = pd.DataFrame(products)
products_df.to_csv(os.path.join(OUT_DIR, "products.csv"), index=False)

# -----------------------------------------------------------------
# 3. ORDERS + 4. ORDER_ITEMS
# -----------------------------------------------------------------
N_ORDERS = 12000
order_start = datetime(2024, 1, 1)
order_end = datetime(2026, 6, 30)
statuses = ["Completed", "Completed", "Completed", "Completed", "Cancelled", "Returned", "Pending"]
channels = ["Web", "Mobile App", "Marketplace"]

orders = []
order_items = []
item_id = 1

for oid in range(1, N_ORDERS + 1):
    cust_id = int(np.random.randint(1, N_CUSTOMERS + 1))
    order_date = order_start + timedelta(
        seconds=int(np.random.randint(0, int((order_end - order_start).total_seconds())))
    )
    status = np.random.choice(statuses)
    channel = np.random.choice(channels, p=[0.5, 0.4, 0.1])

    n_items = np.random.choice([1, 2, 3, 4, 5], p=[0.4, 0.3, 0.15, 0.1, 0.05])
    chosen_products = np.random.choice(products_df["product_id"], size=n_items, replace=False)

    order_total = 0.0
    for prod_id in chosen_products:
        prod_row = products_df.loc[products_df.product_id == prod_id].iloc[0]
        qty = int(np.random.randint(1, 4))
        discount_pct = np.random.choice([0, 0, 0, 5, 10, 15, 20], p=[0.5,0.1,0.1,0.1,0.1,0.05,0.05])
        line_price = round(prod_row.unit_price * qty * (1 - discount_pct / 100), 2)
        order_total += line_price
        order_items.append({
            "order_item_id": item_id,
            "order_id": oid,
            "product_id": int(prod_id),
            "quantity": qty,
            "discount_pct": discount_pct,
            "line_total": line_price,
        })
        item_id += 1

    orders.append({
        "order_id": oid,
        "customer_id": cust_id,
        "order_date": order_date.isoformat(sep=" "),
        "status": status,
        "channel": channel,
        "order_total": round(order_total, 2),
    })

orders_df = pd.DataFrame(orders)
order_items_df = pd.DataFrame(order_items)

orders_df.to_csv(os.path.join(OUT_DIR, "orders.csv"), index=False)
order_items_df.to_csv(os.path.join(OUT_DIR, "order_items.csv"), index=False)

# -----------------------------------------------------------------
# 5. PAYMENTS
# -----------------------------------------------------------------
payment_methods = ["Credit Card", "Debit Card", "UPI", "PayPal", "Net Banking", "Cash on Delivery"]

payments = []
pay_id = 1
for _, row in orders_df.iterrows():
    if row["status"] in ("Completed", "Returned"):
        payments.append({
            "payment_id": pay_id,
            "order_id": row["order_id"],
            "payment_method": np.random.choice(payment_methods),
            "amount": row["order_total"],
            "payment_date": row["order_date"],
            "payment_status": "Success" if row["status"] != "Returned" else "Refunded",
        })
        pay_id += 1

payments_df = pd.DataFrame(payments)
payments_df.to_csv(os.path.join(OUT_DIR, "payments.csv"), index=False)

print("Synthetic data generated:")
print(f"  customers.csv   -> {len(customers_df):,} rows")
print(f"  products.csv    -> {len(products_df):,} rows")
print(f"  orders.csv      -> {len(orders_df):,} rows")
print(f"  order_items.csv -> {len(order_items_df):,} rows")
print(f"  payments.csv    -> {len(payments_df):,} rows")
