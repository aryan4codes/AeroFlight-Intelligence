#!/usr/bin/env python3
"""
PUT NDJSON + PDFs to Snowflake stages and COPY INTO RAW_INVENTORY.

Run from repo root: python -m ingestion.load
Requires .env and RSA key per .env.example.
"""

from __future__ import annotations

import argparse
import os

try:
    from ingestion.snowflake_session import get_session
    from ingestion.mvp_config import INVOICE_DIR, OUTPUT_DIR
except ImportError:
    from snowflake_session import get_session
    from mvp_config import INVOICE_DIR, OUTPUT_DIR


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--ndjson",
        default=os.path.join(OUTPUT_DIR, "inventory.ndjson"),
        help="Local path to inventory NDJSON",
    )
    parser.add_argument(
        "--pdf-dir",
        default=INVOICE_DIR,
        help="Directory of PDFs to upload",
    )
    parser.add_argument(
        "--truncate-inventory",
        action="store_true",
        help="DELETE FROM RAW_INVENTORY before COPY (idempotent reload)",
    )
    args = parser.parse_args()

    session = get_session()
    try:
        if args.truncate_inventory:
            session.sql("DELETE FROM AEROFREIGHT.RAW.RAW_INVENTORY").collect()

        stage_data = "@AEROFREIGHT.RAW.DATA"
        stage_docs = "@AEROFREIGHT.RAW.DOCS"

        abs_ndjson = os.path.abspath(args.ndjson)
        if not os.path.isfile(abs_ndjson):
            raise FileNotFoundError(f"Missing {abs_ndjson}; run gen_inventory.py first")
        session.file.put(f"file://{abs_ndjson}", stage_data, auto_compress=False, overwrite=True)

        copy_sql = f"""
        COPY INTO AEROFREIGHT.RAW.RAW_INVENTORY (RAW_ID, RAW_TEXT, INGESTED_AT)
        FROM (
          SELECT
            $1:raw_id::STRING,
            $1:raw_text::STRING,
            TRY_TO_TIMESTAMP_NTZ($1:ingested_at::STRING)
          FROM {stage_data}
        )
        FILES = ('inventory.ndjson')
        FILE_FORMAT = (FORMAT_NAME => AEROFREIGHT.RAW.NDJSON_FORMAT)
        ON_ERROR = 'ABORT_STATEMENT'
        """
        session.sql(copy_sql).collect()

        pdf_dir = os.path.abspath(args.pdf_dir)
        if os.path.isdir(pdf_dir):
            for name in sorted(os.listdir(pdf_dir)):
                if not name.lower().endswith(".pdf"):
                    continue
                local = os.path.join(pdf_dir, name)
                session.file.put(f"file://{local}", stage_docs, auto_compress=False, overwrite=True)

        print("COPY INTO RAW_INVENTORY complete; PDFs PUT to @DOCS.")
    finally:
        session.close()


if __name__ == "__main__":
    main()
