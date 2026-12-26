#!/usr/bin/env bash
set -euo pipefail

ACCOUNT="${AZURE_STORAGE_ACCOUNT:?Set AZURE_STORAGE_ACCOUNT}"
PROJECT="/opt/retail-data-engineering"
DEST="$PROJECT/data/processed/retail_sales"

mkdir -p "$DEST"

# Databricks Spark CSV output is a directory containing part-*.csv files.
# This downloads all CSV blobs under the retail_sales/ prefix.
az storage blob download-batch \
  --account-name "$ACCOUNT" \
  --source retail-processed \
  --pattern "retail_sales/*.csv" \
  --destination "$DEST" \
  --auth-mode login

echo "Processed files downloaded to $DEST"
find "$DEST" -type f -name "*.csv" -print
