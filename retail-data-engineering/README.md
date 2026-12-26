# Retail Sales Data Engineering Capstone

End-to-end student project using Azure Blob Storage, Airflow (BashOperator only),
standalone Python scripts, Databricks PySpark, and Snowflake.

## Architecture

Raw CSVs in Azure Blob → Airflow on Azure VM → Bash scripts/Python validation →
Databricks Job (PySpark transform) → processed CSV in Blob → VM downloads output →
Python Snowflake loader → Snowflake analytics → Power BI.

## Folder layout

```text
retail-data-engineering/
├── dags/retail_sales_pipeline.py
├── scripts/
│   ├── download_from_blob.sh
│   ├── validate_files.py
│   ├── run_validation.sh
│   ├── trigger_databricks.py
│   ├── run_databricks.sh
│   ├── download_processed.sh
│   ├── load_to_snowflake.py
│   ├── run_snowflake_load.sh
│   └── archive_files.sh
├── databricks/retail_sales_transformation.py
├── sql/snowflake_setup.sql
├── data/raw/{customers,products,stores,sales}/
├── data/processed/retail_sales/
├── .env.example
├── requirements.txt
└── README.md
```

## Prerequisites

- Azure VM with Airflow installed and running.
- Azure CLI installed on VM; VM system-assigned managed identity enabled.
- Storage account access granted to VM identity (Storage Blob Data Contributor).
- Azure Blob container `retail-raw` with four CSV folders/files.
- Databricks workspace, configured storage access, and a Databricks Job using the notebook/script.
- Snowflake account, warehouse, database/schema and a role with table insert permissions.
- Python packages installed in the same environment used by Airflow.

## 1. Prepare datasets

Create these CSVs and upload to Blob:

- `customers/customers.csv`: customer_id, customer_name, city, registration_date
- `products/products.csv`: product_id, product_name, category, cost_price, selling_price
- `stores/stores.csv`: store_id, store_name, city
- `sales/sales.csv`: order_id, order_date, customer_id, product_id, store_id, quantity

Generate at least 500–1,000 sales records for the student project. Dates should span several weeks/months.
Sample CSVs are not included; students should create their own business datasets.

## 2. Azure Blob setup

Create containers:
- `retail-raw`
- `retail-processed`
- `retail-archive`

Expected raw blob paths:
- `customers/customers.csv`
- `products/products.csv`
- `stores/stores.csv`
- `sales/sales.csv`

Enable system-assigned managed identity on the VM and assign Storage Blob Data Contributor at the storage account or container scope.

On VM:
```bash
az login --identity
az storage container list --account-name YOUR_STORAGE_ACCOUNT --auth-mode login -o table
```

## 3. Install dependencies

Use the same virtual environment that Airflow uses:
```bash
pip install -r requirements.txt
```

Set environment variables for the Airflow task runtime. Do not commit real secrets:
```bash
export AZURE_STORAGE_ACCOUNT="your-storage-account"
export DATABRICKS_HOST="https://your-workspace-host"
export DATABRICKS_TOKEN="your-token"
export DATABRICKS_JOB_ID="123456"
export SNOWFLAKE_ACCOUNT="your-account-identifier"
export SNOWFLAKE_USER="your-user"
export SNOWFLAKE_PASSWORD="your-password"
export SNOWFLAKE_WAREHOUSE="your-warehouse"
```

For class use, Airflow Connections or a secrets backend is preferable to shell profile exports.
Ensure the Airflow scheduler/worker/task process can access the variables and uses the correct Python interpreter.

## 4. Configure project path

Default path in code is `/opt/retail-data-engineering`.
Unzip/copy the project there and ensure the Airflow execution user owns it:
```bash
sudo mkdir -p /opt/retail-data-engineering
sudo chown -R airflow:airflow /opt/retail-data-engineering
```
Replace `airflow` with the actual Linux account running Airflow if different.

## 5. Run scripts manually first

```bash
bash scripts/download_from_blob.sh
bash scripts/run_validation.sh
bash scripts/run_databricks.sh
bash scripts/download_processed.sh
bash scripts/run_snowflake_load.sh
```

Manual test assumes scripts are run from project root. Some scripts use the fixed project path `/opt/retail-data-engineering`; update `PROJECT` if installing elsewhere.

## 6. Databricks Job setup

1. Import `databricks/retail_sales_transformation.py` as a notebook or adapt it into a notebook.
2. Configure Blob/ADLS access inside Databricks independently from VM managed identity.
3. Set notebook parameters for input paths and processed output path.
4. Create a Databricks Job to run the notebook.
5. Set `DATABRICKS_JOB_ID` on the VM.
6. The job must write CSV output to `retail-processed/retail_sales/` (Spark creates part files in an output directory).

The VM script calls Jobs API `run-now` and polls until terminal state. Add a suitable timeout for your environment.

## 7. Snowflake setup

Run `sql/snowflake_setup.sql` in Snowflake. Adjust warehouse, role and grants for your account.
The Python loader downloads processed CSV part files into `data/processed/retail_sales/` and appends rows to `STG_SALES`.

**Important:** This starter loader is append-only and is not idempotent. A retry after a successful load can duplicate rows. For a production-style extension, add batch IDs and use a staging table plus `MERGE` keyed by `ORDER_ID`.

## 8. Airflow

Copy `dags/retail_sales_pipeline.py` to the Airflow DAG folder or configure the DAG folder to this project's `dags` directory.

```bash
airflow dags list
airflow dags list-import-errors
airflow dags trigger retail_sales_analytics_pipeline
```

The DAG uses only `BashOperator`. Python code is invoked through shell scripts or directly via `python3`.

## 9. Business SQL

Example questions:
- Revenue and profit by store
- Top products
- Monthly sales trend
- Top customers
- Profit by category

See `sql/snowflake_setup.sql` for setup. Create reporting views/queries after loading.

## Security and cost

- Never commit tokens/passwords to source code or Git.
- Use VM managed identity for Blob access.
- Use least-privilege Snowflake roles.
- Terminate Databricks compute after use.
- Suspend Snowflake warehouse after use.
- Azure VM, storage, ADF/Databricks/Snowflake services can incur charges; check current account pricing/free entitlements.
