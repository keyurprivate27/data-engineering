#!/usr/bin/env bash
set -euo pipefail
PROJECT="/opt/retail-data-engineering"
python3 "$PROJECT/scripts/load_to_snowflake.py"
