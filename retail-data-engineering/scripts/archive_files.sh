#!/usr/bin/env bash
set -euo pipefail

ACCOUNT="${AZURE_STORAGE_ACCOUNT:?Set AZURE_STORAGE_ACCOUNT}"

echo "Starting Blob copy from retail-raw to retail-archive..."
az storage blob copy start-batch \
  --account-name "$ACCOUNT" \
  --source-container retail-raw \
  --destination-container retail-archive \
  --auth-mode login

echo "Archive copy requests submitted."
echo "For production use, archive only the successfully processed batch,"
echo "verify copy completion, and avoid copying the entire raw container each run."
