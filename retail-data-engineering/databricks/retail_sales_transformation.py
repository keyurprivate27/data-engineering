# Databricks notebook starter.
# Import/adapt this file as a notebook and set the storage paths for your workspace.
# Databricks storage authentication must be configured independently from the Azure VM.

from pyspark.sql.functions import col, round, to_date

RAW_BASE = "abfss://retail-raw@YOUR_STORAGE_ACCOUNT.dfs.core.windows.net"
PROCESSED_BASE = "abfss://retail-processed@YOUR_STORAGE_ACCOUNT.dfs.core.windows.net"

sales = spark.read.option("header", True).option("inferSchema", True).csv(
    f"{RAW_BASE}/sales/sales.csv"
)
products = spark.read.option("header", True).option("inferSchema", True).csv(
    f"{RAW_BASE}/products/products.csv"
)
customers = spark.read.option("header", True).option("inferSchema", True).csv(
    f"{RAW_BASE}/customers/customers.csv"
)
stores = spark.read.option("header", True).option("inferSchema", True).csv(
    f"{RAW_BASE}/stores/stores.csv"
)

sales = sales.dropDuplicates(["order_id"]).filter(
    col("order_id").isNotNull() & (col("quantity") > 0)
)

retail = (
    sales.join(products, "product_id")
    .join(customers, "customer_id")
    .join(stores, "store_id")
)

retail = retail.withColumn("order_date", to_date(col("order_date")))
retail = retail.withColumn(
    "revenue", round(col("quantity") * col("selling_price"), 2)
)
retail = retail.withColumn(
    "profit",
    round(col("quantity") * (col("selling_price") - col("cost_price")), 2)
)

# Select/rename output columns to match Snowflake STG_SALES schema.
output = retail.select(
    col("order_id").alias("ORDER_ID"),
    col("order_date").alias("ORDER_DATE"),
    col("customer_id").alias("CUSTOMER_ID"),
    col("customer_name").alias("CUSTOMER_NAME"),
    col("city").alias("CUSTOMER_CITY"),
    col("product_id").alias("PRODUCT_ID"),
    col("product_name").alias("PRODUCT_NAME"),
    col("category").alias("CATEGORY"),
    col("store_id").alias("STORE_ID"),
    col("store_name").alias("STORE_NAME"),
    col("stores.city").alias("STORE_CITY"),
    col("quantity").alias("QUANTITY"),
    col("cost_price").alias("COST_PRICE"),
    col("selling_price").alias("SELLING_PRICE"),
    col("revenue").alias("REVENUE"),
    col("profit").alias("PROFIT"),
)

# Spark writes part files under this output directory, not one named CSV file.
output.coalesce(1).write.mode("overwrite").option("header", True).csv(
    f"{PROCESSED_BASE}/retail_sales"
)

# Optional columnar output for student exercise.
output.write.mode("overwrite").parquet(
    f"{PROCESSED_BASE}/retail_sales_parquet"
)

print("Retail transformation completed.")
print(f"Output records: {output.count()}")
