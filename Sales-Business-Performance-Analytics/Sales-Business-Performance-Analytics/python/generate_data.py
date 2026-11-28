"""
generate_data.py
================
Creates the SYNTHETIC retail dataset used in this project.

IMPORTANT: Every record produced here is randomly generated (fixed seed = 42).
It does NOT represent a real company, real customers, or real transactions.
Names of products, cities and customers are fictional or generic.

Outputs (written to <project_root>/data/):
    customers.csv, products.csv, orders.csv, order_items.csv

The raw files intentionally contain realistic data-quality problems
(duplicates, missing values, inconsistent text, invalid dates, orphan keys,
outliers) so that the cleaning step in `data_cleaning.py` has real work to do.

Run from the project root:
    python python/generate_data.py
"""

from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"

N_CUSTOMERS = 2000
START_DATE = pd.Timestamp("2022-01-01")
END_DATE = pd.Timestamp("2024-12-31")

# --------------------------------------------------------------------------
# Reference data
# --------------------------------------------------------------------------
# sub_category -> (category, price_low, price_high, cost_ratio, n_products,
#                  purchase_weight, qty_max, discount_profile)
SUBCATS = {
    "Phones":      ("Technology",      8000, 90000, 0.80, 10, 1.0, 2, "low"),
    "Laptops":     ("Technology",     35000, 120000, 0.84, 8, 0.7, 2, "low"),
    "Accessories": ("Technology",       500,  6000, 0.55, 12, 2.0, 4, "mid"),
    "Monitors":    ("Technology",      7000, 35000, 0.78, 6, 0.8, 2, "mid"),
    "Chairs":      ("Furniture",       3000, 25000, 0.72, 9, 1.0, 3, "high"),
    "Tables":      ("Furniture",       5000, 40000, 0.80, 8, 0.8, 2, "high"),
    "Bookcases":   ("Furniture",       4000, 20000, 0.82, 6, 0.6, 2, "high"),
    "Furnishings": ("Furniture",        300,  5000, 0.55, 8, 1.4, 4, "mid"),
    "Paper":       ("Office Supplies",  100,   900, 0.50, 8, 3.0, 10, "low"),
    "Binders":     ("Office Supplies",   80,   600, 0.55, 8, 2.5, 10, "mid"),
    "Storage":     ("Office Supplies",  400,  4000, 0.62, 8, 1.5, 5, "mid"),
    "Art":         ("Office Supplies",  100,  1500, 0.50, 6, 1.2, 6, "low"),
    "Labels":      ("Office Supplies",   50,   400, 0.45, 5, 1.2, 8, "low"),
}

PRODUCT_ADJ = ["Nova", "Apex", "Orion", "Zenith", "Prime", "Vertex", "Aura", "Lumen",
               "Titan", "Echo", "Pulse", "Summit", "Atlas", "Vista", "Core", "Sigma"]
SINGULAR = {
    "Phones": "Phone", "Laptops": "Laptop", "Accessories": "Accessory Kit",
    "Monitors": "Monitor", "Chairs": "Chair", "Tables": "Table",
    "Bookcases": "Bookcase", "Furnishings": "Furnishing Set", "Paper": "Paper Pack",
    "Binders": "Binder", "Storage": "Storage Box", "Art": "Art Set", "Labels": "Label Roll",
}

REGIONS = {
    # region: (share of customers, {state: [cities]}, spend multiplier, extra discount)
    "West":    (0.30, {"Maharashtra": ["Mumbai", "Pune", "Nagpur"],
                       "Gujarat": ["Ahmedabad", "Surat"],
                       "Rajasthan": ["Jaipur", "Jodhpur"]}, 1.10, 0.00),
    "North":   (0.25, {"Delhi": ["New Delhi"],
                       "Punjab": ["Ludhiana", "Amritsar"],
                       "Haryana": ["Gurugram", "Faridabad"],
                       "Uttar Pradesh": ["Lucknow", "Noida"]}, 1.00, 0.00),
    "South":   (0.25, {"Tamil Nadu": ["Chennai", "Coimbatore"],
                       "Karnataka": ["Bengaluru", "Mysuru"],
                       "Kerala": ["Kochi"],
                       "Telangana": ["Hyderabad"]}, 1.05, 0.00),
    "East":    (0.13, {"West Bengal": ["Kolkata"],
                       "Odisha": ["Bhubaneswar"],
                       "Bihar": ["Patna"]}, 0.90, 0.02),
    "Central": (0.07, {"Madhya Pradesh": ["Bhopal", "Indore"],
                       "Chhattisgarh": ["Raipur"]}, 0.85, 0.06),
}

SEGMENTS = {"Consumer": 0.52, "Corporate": 0.30, "Home Office": 0.18}
SEGMENT_QTY_MULT = {"Consumer": 1.0, "Corporate": 1.35, "Home Office": 1.1}

PAYMENT = {"Credit Card": 0.36, "Debit Card": 0.22, "UPI": 0.22,
           "Net Banking": 0.12, "Cash on Delivery": 0.08}
SHIP_MODES = {"Standard": 0.58, "Second Class": 0.20, "First Class": 0.15, "Same Day": 0.07}
SHIP_DAYS = {"Standard": (4, 7), "Second Class": (3, 5), "First Class": (2, 3), "Same Day": (0, 1)}

DISCOUNT_PROFILES = {
    "low":  ([0, 0.05, 0.10, 0.15, 0.20], [0.55, 0.20, 0.15, 0.07, 0.03]),
    "mid":  ([0, 0.05, 0.10, 0.15, 0.20, 0.30], [0.40, 0.18, 0.17, 0.12, 0.09, 0.04]),
    "high": ([0, 0.10, 0.20, 0.30, 0.40, 0.50], [0.20, 0.17, 0.23, 0.20, 0.12, 0.08]),
}

# Monthly seasonality (index 0 = Jan). Peaks around festive season (Oct-Dec).
SEASONALITY = np.array([0.85, 0.82, 0.95, 0.95, 1.00, 0.92, 0.90, 0.95, 1.05, 1.20, 1.40, 1.45])

FIRST = ["Aarav", "Vivaan", "Aditya", "Arjun", "Rohan", "Karan", "Ishaan", "Rahul", "Amit", "Vikram",
         "Ananya", "Diya", "Priya", "Sneha", "Neha", "Pooja", "Kavya", "Meera", "Riya", "Sanjana",
         "Farhan", "Imran", "Zoya", "Ayesha", "Harpreet", "Gurpreet", "Lakshmi", "Suresh", "Ramesh", "Deepa"]
LAST = ["Sharma", "Verma", "Iyer", "Nair", "Reddy", "Patel", "Shah", "Khan", "Singh", "Gupta",
        "Das", "Bose", "Mehta", "Joshi", "Kulkarni", "Menon", "Pillai", "Rao", "Chopra", "Malhotra"]


def weighted_choice(rng, mapping, size=None):
    keys = list(mapping.keys())
    p = np.array(list(mapping.values()), dtype=float)
    return rng.choice(keys, size=size, p=p / p.sum())


# --------------------------------------------------------------------------
# Clean "truth" tables
# --------------------------------------------------------------------------
def build_products(rng):
    rows, pid = [], 1
    for sub, (cat, lo, hi, cost_ratio, n, *_rest) in SUBCATS.items():
        prices = np.sort(np.exp(rng.uniform(np.log(lo), np.log(hi), n)))
        for price in prices:
            price = round(float(price), -1) if price > 200 else round(float(price), 0)
            ratio = float(np.clip(rng.normal(cost_ratio, 0.04), 0.35, 0.92))
            rows.append({
                "product_id": f"P{pid:04d}",
                "product_name": f"{rng.choice(PRODUCT_ADJ)} {SINGULAR[sub]} {rng.integers(100, 999)}",
                "category": cat,
                "sub_category": sub,
                "unit_cost": round(price * ratio, 2),
                "list_price": float(price),
            })
            pid += 1
    return pd.DataFrame(rows)


def build_customers(rng):
    regions = list(REGIONS.keys())
    reg_p = np.array([REGIONS[r][0] for r in regions])
    rows = []
    # sign-ups are spread over 2021-2024 with more recent sign-ups (business growth)
    span_days = (END_DATE - pd.Timestamp("2021-01-01")).days
    for i in range(1, N_CUSTOMERS + 1):
        region = rng.choice(regions, p=reg_p / reg_p.sum())
        state = rng.choice(list(REGIONS[region][1].keys()))
        city = rng.choice(REGIONS[region][1][state])
        signup = pd.Timestamp("2021-01-01") + pd.Timedelta(days=int(span_days * rng.beta(1.3, 1.0)))
        rows.append({
            "customer_id": f"C{i:05d}",
            "customer_name": f"{rng.choice(FIRST)} {rng.choice(LAST)}",
            "segment": weighted_choice(rng, SEGMENTS),
            "region": region,
            "state": state,
            "city": city,
            "signup_date": signup.date().isoformat(),
        })
    cust = pd.DataFrame(rows)
    # Individual purchasing propensity (heterogeneous: some customers buy far more often)
    cust["_propensity"] = rng.gamma(shape=0.9, scale=1.0, size=len(cust))
    return cust


def build_orders_and_items(rng, customers, products):
    prod = products.set_index("product_id")
    sub_w = {s: v[5] for s, v in SUBCATS.items()}
    prod_w = products["sub_category"].map(sub_w).to_numpy(dtype=float)
    # within a sub-category, cheaper products sell somewhat more often
    prod_w = prod_w / products["list_price"].pow(0.15).to_numpy()
    prod_w = prod_w / prod_w.sum()
    pids = products["product_id"].to_numpy()

    cust_signup = pd.to_datetime(customers["signup_date"]).to_numpy()
    cust_ids = customers["customer_id"].to_numpy()
    cust_prop = customers["_propensity"].to_numpy()
    cust_seg = customers["segment"].to_numpy()
    cust_reg = customers["region"].to_numpy()

    orders, items = [], []
    oid, iid = 1, 1
    months = pd.period_range(START_DATE, END_DATE, freq="M")
    for m_idx, period in enumerate(months):
        trend = 1.0 + 0.020 * m_idx          # ~2% compounding-ish monthly growth in order volume
        n_orders = int(430 * trend * SEASONALITY[period.month - 1] * rng.normal(1.0, 0.04))
        month_start, month_end = period.start_time, period.end_time.normalize()
        active = cust_signup <= np.datetime64(month_end)
        w = np.where(active, cust_prop, 0.0)
        w = w / w.sum()
        chosen = rng.choice(len(cust_ids), size=n_orders, p=w)
        for ci in chosen:
            day_offset = int(rng.integers(0, (month_end - month_start).days + 1))
            odate = max(month_start + pd.Timedelta(days=day_offset),
                        pd.Timestamp(cust_signup[ci]))
            ship_mode = weighted_choice(rng, SHIP_MODES)
            lo, hi = SHIP_DAYS[ship_mode]
            sdate = odate + pd.Timedelta(days=int(rng.integers(lo, hi + 1)))
            seg, reg = cust_seg[ci], cust_reg[ci]
            n_lines = int(min(1 + rng.geometric(0.55) - 1 + (1 if seg == "Corporate" else 0), 6))
            n_lines = max(n_lines, 1)
            line_products = rng.choice(pids, size=n_lines, replace=False, p=prod_w)
            order_has_tech = False
            for pid in line_products:
                p = prod.loc[pid]
                sub = p["sub_category"]
                _, _, _, _, _, _, qmax, dprof = SUBCATS[sub]
                disc_vals, disc_p = DISCOUNT_PROFILES[dprof]
                disc = float(rng.choice(disc_vals, p=disc_p))
                disc += REGIONS[reg][3] * (rng.random() < 0.6)     # region-specific extra discounting
                if period.month in (10, 11, 12) and rng.random() < 0.35:
                    disc += 0.05                                     # festive-season promotions
                disc = round(min(disc, 0.60), 2)
                base_q = rng.integers(1, qmax + 1)
                qty = int(max(1, round(base_q * SEGMENT_QTY_MULT[seg] * REGIONS[reg][2]
                                       * (1 + 0.8 * disc))))
                qty = int(min(qty, qmax * 2))
                price = round(float(p["list_price"]) * rng.normal(1.0, 0.015), 2)
                items.append({
                    "order_item_id": f"OI{iid:06d}",
                    "order_id": f"O{oid:06d}",
                    "product_id": pid,
                    "quantity": qty,
                    "unit_price": price,
                    "discount": disc,
                })
                iid += 1
                order_has_tech |= p["category"] == "Technology"
            # status: returns slightly more likely for technology baskets
            r = rng.random()
            p_ret = 0.05 + (0.03 if order_has_tech else 0.0)
            p_can = 0.04
            status = "Returned" if r < p_ret else ("Cancelled" if r < p_ret + p_can else "Completed")
            orders.append({
                "order_id": f"O{oid:06d}",
                "customer_id": cust_ids[ci],
                "order_date": odate.date().isoformat(),
                "ship_date": sdate.date().isoformat(),
                "ship_mode": ship_mode,
                "payment_method": weighted_choice(rng, PAYMENT),
                "order_status": status,
            })
            oid += 1
    return pd.DataFrame(orders), pd.DataFrame(items)


# --------------------------------------------------------------------------
# Inject realistic data-quality issues into the RAW files
# --------------------------------------------------------------------------
def inject_issues(rng, customers, products, orders, items):
    customers, products = customers.copy(), products.copy()
    orders, items = orders.copy(), items.copy()

    # ---- customers ----
    idx = rng.choice(customers.index, 40, replace=False)
    customers.loc[idx, "city"] = np.nan                                   # missing city
    idx = rng.choice(customers.index, 25, replace=False)
    customers.loc[idx, "signup_date"] = np.nan                            # missing signup date
    idx = rng.choice(customers.index, 120, replace=False)
    customers.loc[idx, "segment"] = customers.loc[idx, "segment"].map(
        lambda s: rng.choice([s.lower(), s.upper(), f" {s} ", s]))        # inconsistent text
    idx = rng.choice(customers.index, 60, replace=False)
    customers.loc[idx, "region"] = customers.loc[idx, "region"].str.lower()
    customers = pd.concat([customers, customers.sample(15, random_state=SEED)], ignore_index=True)  # duplicates

    # ---- products ----
    idx = rng.choice(products.index, 6, replace=False)
    products.loc[idx, "unit_cost"] = -products.loc[idx, "unit_cost"]       # sign errors
    idx = rng.choice(products.index, 8, replace=False)
    products.loc[idx, "category"] = products.loc[idx, "category"].str.upper()
    idx = rng.choice(products.index, 5, replace=False)
    products.loc[idx, "sub_category"] = np.nan                            # missing sub-category
    products = pd.concat([products, products.sample(3, random_state=SEED)], ignore_index=True)

    # ---- orders ----
    n = len(orders)
    idx = rng.choice(orders.index, int(0.02 * n), replace=False)
    orders.loc[idx, "payment_method"] = np.nan                            # missing payment method
    idx = rng.choice(orders.index, 60, replace=False)
    orders.loc[idx, "ship_date"] = (pd.to_datetime(orders.loc[idx, "order_date"])
                                    - pd.Timedelta(days=3)).dt.date.astype(str)   # ship before order
    idx = rng.choice(orders.index, 150, replace=False)
    orders.loc[idx, "order_status"] = orders.loc[idx, "order_status"].map(
        lambda s: rng.choice([s.lower(), s.upper(), s]))                  # inconsistent status text
    idx = rng.choice(orders.index, 200, replace=False)
    orders.loc[idx, "order_date"] = pd.to_datetime(orders.loc[idx, "order_date"]).dt.strftime("%d-%b-%Y")  # mixed date format
    idx = rng.choice(orders.index, 12, replace=False)
    orders.loc[idx, "customer_id"] = [f"C9{i:04d}" for i in range(12)]    # orphan customer ids
    orders = pd.concat([orders, orders.sample(40, random_state=SEED)], ignore_index=True)  # duplicates

    # ---- order_items ----
    n = len(items)
    idx = rng.choice(items.index, int(0.015 * n), replace=False)
    items.loc[idx, "discount"] = np.nan                                   # missing discount
    idx = rng.choice(items.index, 25, replace=False)
    items.loc[idx, "quantity"] = rng.choice([250, 300, 500, 999], 25)      # extreme quantity (typos)
    idx = rng.choice(items.index, 20, replace=False)
    items.loc[idx, "quantity"] = rng.choice([0, -1, -2], 20)               # zero / negative quantity
    idx = rng.choice(items.index, 30, replace=False)
    items.loc[idx, "discount"] = rng.choice([20, 15, 10, 30], 30)          # discount typed as a percentage
    idx = rng.choice(items.index, 10, replace=False)
    items.loc[idx, "discount"] = rng.choice([-0.1, 1.5, 2.0], 10)          # impossible discount
    idx = rng.choice(items.index, 25, replace=False)
    items.loc[idx, "unit_price"] = (items.loc[idx, "unit_price"] * rng.choice([10, 0.01], 25)).round(2)  # price outliers
    idx = rng.choice(items.index, 15, replace=False)
    items.loc[idx, "product_id"] = [f"P9{i:03d}" for i in range(15)]       # orphan product ids
    idx = rng.choice(items.index, 10, replace=False)
    items.loc[idx, "order_id"] = [f"O9{i:05d}" for i in range(10)]         # orphan order ids
    items = pd.concat([items, items.sample(60, random_state=SEED)], ignore_index=True)  # duplicates

    # shuffle row order a little so duplicates are not adjacent
    customers = customers.sample(frac=1, random_state=SEED).reset_index(drop=True)
    products = products.sample(frac=1, random_state=SEED).reset_index(drop=True)
    orders = orders.sample(frac=1, random_state=SEED).reset_index(drop=True)
    items = items.sample(frac=1, random_state=SEED).reset_index(drop=True)
    return customers, products, orders, items


def main():
    rng = np.random.default_rng(SEED)
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    products = build_products(rng)
    customers = build_customers(rng)
    orders, items = build_orders_and_items(rng, customers, products)

    customers_raw, products_raw, orders_raw, items_raw = inject_issues(
        rng, customers.drop(columns="_propensity"), products, orders, items)

    customers_raw.to_csv(DATA_DIR / "customers.csv", index=False)
    products_raw.to_csv(DATA_DIR / "products.csv", index=False)
    orders_raw.to_csv(DATA_DIR / "orders.csv", index=False)
    items_raw.to_csv(DATA_DIR / "order_items.csv", index=False)

    print("Synthetic raw data written to", DATA_DIR)
    for name, df in [("customers", customers_raw), ("products", products_raw),
                     ("orders", orders_raw), ("order_items", items_raw)]:
        print(f"  {name:12s} {len(df):>7,} rows x {df.shape[1]} cols")


if __name__ == "__main__":
    main()
