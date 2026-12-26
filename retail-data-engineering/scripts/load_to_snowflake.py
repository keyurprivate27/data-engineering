import glob
import os
import pandas as pd
import snowflake.connector
from snowflake.connector.pandas_tools import write_pandas

PROJECT = "/opt/retail-data-engineering"
DATA_DIR = f"{PROJECT}/data/processed/retail_sales"

EXPECTED_COLUMNS = [
    "ORDER_ID", "ORDER_DATE", "CUSTOMER_ID", "CUSTOMER_NAME",
    "CUSTOMER_CITY", "PRODUCT_ID", "PRODUCT_NAME", "CATEGORY",
    "STORE_ID", "STORE_NAME", "STORE_CITY", "QUANTITY",
    "COST_PRICE", "SELLING_PRICE", "REVENUE", "PROFIT",
]

def load_data():
    files = glob.glob(os.path.join(DATA_DIR, "*.csv"))
    files = [f for f in files if os.path.basename(f).startswith("part-")]

    if not files:
        raise FileNotFoundError(f"No Spark CSV part files found in {DATA_DIR}")

    df = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
    df.columns = [str(c).strip().upper() for c in df.columns]

    missing = set(EXPECTED_COLUMNS) - set(df.columns)
    if missing:
        raise ValueError(f"Processed data missing columns: {sorted(missing)}")

    df = df[EXPECTED_COLUMNS]
    if df.empty:
        raise ValueError("Processed dataset is empty")

    conn = snowflake.connector.connect(
        account=os.environ["SNOWFLAKE_ACCOUNT"],
        user=os.environ["SNOWFLAKE_USER"],
        password=os.environ["SNOWFLAKE_PASSWORD"],
        warehouse=os.environ["SNOWFLAKE_WAREHOUSE"],
        database="RETAIL_DB",
        schema="STAGING",
    )

    try:
        success, chunks, rows, output = write_pandas(
            conn,
            df,
            table_name="STG_SALES",
            database="RETAIL_DB",
            schema="STAGING",
            auto_create_table=False,
            quote_identifiers=False,
        )
        if not success:
            raise RuntimeError(f"Snowflake write_pandas failed: {output}")
        print(f"Snowflake load complete: {rows} rows in {chunks} chunk(s)")
    finally:
        conn.close()

if __name__ == "__main__":
    load_data()
