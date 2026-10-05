"""
generate_data.py
-----------------
One-off script to generate a synthetic Sample-Superstore-style CSV.

This mimics the schema of the well-known Kaggle "Sample Superstore" dataset,
so the rest of the app (which reads by column name) works identically whether
you use this synthetic file or swap in the real Kaggle CSV later.

Run once: python generate_data.py
"""

import numpy as np
import pandas as pd

np.random.seed(42)

N = 4000

regions = ["East", "West", "Central", "South"]
region_states = {
    "East": ["New York", "Pennsylvania", "New Jersey", "Massachusetts", "Virginia"],
    "West": ["California", "Washington", "Oregon", "Arizona", "Colorado"],
    "Central": ["Texas", "Illinois", "Michigan", "Ohio", "Wisconsin"],
    "South": ["Florida", "Georgia", "North Carolina", "Tennessee", "Alabama"],
}

categories = {
    "Furniture": ["Bookcases", "Chairs", "Tables", "Furnishings"],
    "Office Supplies": ["Storage", "Art", "Binders", "Paper", "Labels", "Envelopes"],
    "Technology": ["Phones", "Machines", "Accessories", "Copiers"],
}

segments = ["Consumer", "Corporate", "Home Office"]
ship_modes = ["Standard Class", "Second Class", "First Class", "Same Day"]

product_adjectives = ["Premium", "Standard", "Deluxe", "Basic", "Pro", "Executive", "Compact", "Classic"]
product_nouns = ["Chair", "Desk", "Cabinet", "Binder", "Marker Set", "Phone Stand", "Monitor Arm",
                  "Notebook", "Envelope Pack", "Printer", "Scanner", "Label Maker", "Shelf", "Table Lamp"]

n_customers = 800
customer_ids = [f"CUST-{i:05d}" for i in range(1, n_customers + 1)]
first_names = ["James", "Mary", "Robert", "Patricia", "John", "Jennifer", "Michael", "Linda",
               "David", "Elizabeth", "William", "Barbara", "Richard", "Susan", "Joseph", "Jessica"]
last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis",
              "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson", "Thomas"]
customer_names = {cid: f"{np.random.choice(first_names)} {np.random.choice(last_names)}" for cid in customer_ids}

start_date = pd.Timestamp("2021-01-01")
end_date = pd.Timestamp("2024-12-31")
date_range_days = (end_date - start_date).days

rows = []
for i in range(1, N + 1):
    order_id = f"ORD-{i:06d}"
    order_date = start_date + pd.Timedelta(days=int(np.random.randint(0, date_range_days)))
    ship_days = np.random.choice([1, 2, 3, 4, 5, 7], p=[0.15, 0.25, 0.25, 0.15, 0.1, 0.1])
    ship_date = order_date + pd.Timedelta(days=int(ship_days))

    region = np.random.choice(regions)
    state = np.random.choice(region_states[region])
    category = np.random.choice(list(categories.keys()), p=[0.2, 0.55, 0.25])
    sub_category = np.random.choice(categories[category])

    product_name = f"{np.random.choice(product_adjectives)} {sub_category[:-1] if sub_category.endswith('s') else sub_category} {np.random.choice(product_nouns)}"
    product_id = f"PRD-{category[:3].upper()}-{np.random.randint(1000, 9999)}"

    customer_id = np.random.choice(customer_ids)
    segment = np.random.choice(segments, p=[0.5, 0.3, 0.2])
    ship_mode = np.random.choice(ship_modes, p=[0.6, 0.2, 0.15, 0.05])

    quantity = np.random.randint(1, 10)

    base_price = {
        "Furniture": np.random.uniform(50, 800),
        "Office Supplies": np.random.uniform(5, 150),
        "Technology": np.random.uniform(50, 1500),
    }[category]

    discount = np.random.choice([0, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5], p=[0.35, 0.2, 0.15, 0.15, 0.08, 0.05, 0.02])
    sales = round(base_price * quantity * (1 - discount * 0.3), 2)

    margin_rate = {
        "Furniture": np.random.uniform(-0.05, 0.20),
        "Office Supplies": np.random.uniform(0.05, 0.35),
        "Technology": np.random.uniform(-0.1, 0.30),
    }[category]
    profit = round(sales * margin_rate, 2)

    rows.append({
        "Row ID": i,
        "Order ID": order_id,
        "Order Date": order_date.strftime("%Y-%m-%d"),
        "Ship Date": ship_date.strftime("%Y-%m-%d"),
        "Ship Mode": ship_mode,
        "Customer ID": customer_id,
        "Customer Name": customer_names[customer_id],
        "Segment": segment,
        "Region": region,
        "State": state,
        "City": state,  # simplified: not modeling separate city list
        "Category": category,
        "Sub-Category": sub_category,
        "Product ID": product_id,
        "Product Name": product_name,
        "Sales": sales,
        "Quantity": quantity,
        "Discount": discount,
        "Profit": profit,
    })

df = pd.DataFrame(rows)

# Introduce a few realistic messiness artifacts for the cleaning pipeline to handle
dup_rows = df.sample(15, random_state=1)
df = pd.concat([df, dup_rows], ignore_index=True)

missing_idx = df.sample(frac=0.01, random_state=2).index
df.loc[missing_idx, "Postal Code"] = np.nan  # noqa (column doesn't exist yet, added below)

df["Postal Code"] = np.random.randint(10000, 99999, size=len(df))
df.loc[missing_idx, "Postal Code"] = np.nan

out_path = "data/SampleSuperstore.csv"
df.to_csv(out_path, index=False)
print(f"Generated {len(df)} rows -> {out_path}")
