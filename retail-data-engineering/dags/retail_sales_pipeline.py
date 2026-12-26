from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator

PROJECT = "/opt/retail-data-engineering"
SCRIPTS = f"{PROJECT}/scripts"

default_args = {
    "owner": "retail-data-team",
    "retries": 2,
    "retry_delay": timedelta(minutes=2),
}

with DAG(
    dag_id="retail_sales_analytics_pipeline",
    default_args=default_args,
    description="Retail sales pipeline: Azure Blob, VM scripts, Databricks, Snowflake",
    start_date=datetime(2026, 12, 26),
    schedule="0 2 * * *",
    catchup=False,
    max_active_runs=1,
    tags=["retail", "azure", "databricks", "snowflake"],
) as dag:

    download_raw = BashOperator(
        task_id="download_raw_data",
        bash_command=f"bash {SCRIPTS}/download_from_blob.sh",
    )

    validate = BashOperator(
        task_id="validate_raw_data",
        bash_command=f"bash {SCRIPTS}/run_validation.sh",
    )

    run_databricks = BashOperator(
        task_id="run_databricks_etl",
        bash_command=f"bash {SCRIPTS}/run_databricks.sh",
        execution_timeout=timedelta(hours=2),
    )

    download_processed = BashOperator(
        task_id="download_processed_data",
        bash_command=f"bash {SCRIPTS}/download_processed.sh",
    )

    load_snowflake = BashOperator(
        task_id="load_snowflake",
        bash_command=f"bash {SCRIPTS}/run_snowflake_load.sh",
    )

    archive = BashOperator(
        task_id="archive_source_data",
        bash_command=f"bash {SCRIPTS}/archive_files.sh",
    )

    download_raw >> validate >> run_databricks
    run_databricks >> download_processed >> load_snowflake >> archive
