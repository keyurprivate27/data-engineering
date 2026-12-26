#!/usr/bin/env bash
set -euo pipefail

ACCOUNT="${AZURE_STORAGE_ACCOUNT:?Set AZURE_STORAGE_ACCOUNT}"
PROJECT="/opt/retail-data-engineering"
LOCAL_DIR="$PROJECT/data/raw"

mkdir -p "$LOCAL_DIR"
az login --identity >/dev/null 2>&1 || true

echo "Downloading retail-raw container..."
az storage blob download-batch \
  --account-name "$ACCOUNT" \
  --source retail-raw \
  --destination "$LOCAL_DIR" \
  --auth-mode login

echo "Download complete:"
find "$LOCAL_DIR" -type f -name "*.csv" -print
