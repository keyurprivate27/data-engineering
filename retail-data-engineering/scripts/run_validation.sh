#!/usr/bin/env bash
set -euo pipefail
PROJECT="/opt/retail-data-engineering"
echo "Running Python data validation..."
python3 "$PROJECT/scripts/validate_files.py"
echo "Validation succeeded."
