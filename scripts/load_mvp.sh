#!/usr/bin/env bash
# From repo root, with UV installed and .env configured.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
uv sync
uv run python -m ingestion.gen_inventory
uv run python -m ingestion.gen_invoices
uv run python -m ingestion.load --truncate-inventory
