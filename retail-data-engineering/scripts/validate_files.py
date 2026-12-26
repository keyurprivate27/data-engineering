import os
import pandas as pd

BASE = "/opt/retail-data-engineering/data/raw"

REQUIRED_FILES = {
    "customers": ["customer_id", "customer_name", "city", "registration_date"],
    "products": ["product_id", "product_name", "category", "cost_price", "selling_price"],
    "stores": ["store_id", "store_name", "city"],
    "sales": ["order_id", "order_date", "customer_id", "product_id", "store_id", "quantity"],
}

def validate_data():
    datasets = {}

    for folder, required_columns in REQUIRED_FILES.items():
        file_path = os.path.join(BASE, folder, f"{folder}.csv")
        if not os.path.isfile(file_path):
            raise FileNotFoundError(f"Required file not found: {file_path}")

        df = pd.read_csv(file_path)
        if df.empty:
            raise ValueError(f"{folder} dataset is empty")

        missing_columns = set(required_columns) - set(df.columns)
        if missing_columns:
            raise ValueError(f"{folder} missing columns: {sorted(missing_columns)}")

        datasets[folder] = df
        print(f"{folder}: {len(df)} rows")

    sales = datasets["sales"]
    if sales["order_id"].isnull().any():
        raise ValueError("Sales contains null order_id")
    if sales["order_id"].duplicated().any():
        raise ValueError("Sales contains duplicate order_id")
    if sales["quantity"].isnull().any() or (sales["quantity"] <= 0).any():
        raise ValueError("Sales contains missing or invalid quantity")

    known_customers = set(datasets["customers"]["customer_id"].dropna())
    known_products = set(datasets["products"]["product_id"].dropna())
    known_stores = set(datasets["stores"]["store_id"].dropna())

    if not sales["customer_id"].isin(known_customers).all():
        raise ValueError("Sales contains unknown customer_id")
    if not sales["product_id"].isin(known_products).all():
        raise ValueError("Sales contains unknown product_id")
    if not sales["store_id"].isin(known_stores).all():
        raise ValueError("Sales contains unknown store_id")

    print("All validation checks passed!")

if __name__ == "__main__":
    validate_data()
