# Problem Statement: The AeroFreight "Dark Data" & Logistics Crisis

## 1. Business Context

AeroFreight Global is a Tier-1 logistics provider managing over **50,000 SKU movements daily** across decentralized third-party vendors. While the physical supply chain is highly optimized, the digital supply chain is encountering significant challenges.

## 2. The "Dark Data" Problem

Approximately **35%** of incoming data is considered *"Dark Data"*—that is, unstructured or semi-structured information that traditional SQL pipelines cannot handle, such as:

- **Messy Vendor Metadata:**  
  Product descriptions like  
  > _"Vibrant crimson silk-feel polyester, size L, water-resistant, SKU-99-A"_  
  which break standard CASE statement categorization.

- **Unstructured PDF Invoices:**  
  Shipping manifests and tax documents stored as binary blobs in Snowflake Stages, currently requiring manual data entry.

## 3. Financial Impact

- **Misclassification Costs:**  
  $2.4M/year due to warehouse binning errors.

- **Audit Delays:**  
  40+ hours per week spent by data clerks manually correcting "Uncategorized" rows.

- **Lost Opportunities:**  
  Inability to perform real-time carbon footprint or material-type analysis due to missing structured fields.

## 4. Project Objectives (*The "Agentic" Solution*)

Establish an **Autonomous Data Intelligence Hub on Snowflake** that moves beyond "Extract-Transform-Load" (ETL) into a new paradigm: **Extract-Reason-Act (ERA)**

- **Autonomous Enrichment:**  
  Use Snowflake Cortex LLMs to transform messy strings into structured JSON with **95%+ accuracy**.

- **Document Intelligence:**  
  Automatically parse PDF manifests using Snowflake Document AI or Cortex Parse.

- **Declarative Orchestration:**  
  Implement Dynamic Tables to ensure <1-minute data lag between AI reasoning and business availability.

- **Semantic Observability:**  
  Deploy a Cortex Analyst interface enabling non-technical managers to query "AI-repaired" data using natural language.

## 5. Success Metrics

- **Reduce** "Uncategorized" inventory from 35% to **<2%**
- **Extract automatically** at least **5 key fields** (*Cost, Tax, Vendor, Weight, Date*) from PDF blobs
- **Eliminate manual SQL** for executive reporting via Semantic Search

---

## MVP (Snowflake trial, resume-sized)

Data volume defaults: **~250** messy inventory rows, **~15** PDF invoices (`ingestion/mvp_config.py`). All storage is **Snowflake only** (no Supabase).

### 1. Snowflake setup

1. Create a key-pair service user and assign role `AEROFREIGHT_ENG` (see comments in `sql/bootstrap/00_account.sql`).
2. Run SQL in order (Worksheet or SnowSQL), as `ACCOUNTADMIN` then as `AEROFREIGHT_ENG`:
   - `sql/bootstrap/00_account.sql`
   - `sql/bootstrap/02_raw_layer.sql`
   - `sql/bootstrap/03_agents.sql`
3. Optional: `sql/bootstrap/04_invoice_parsed_view.sql` if Cortex `PARSE_DOCUMENT` is enabled on your account.

### 2. Local env

Copy `.env.example` → `.env`, set `SNOWFLAKE_*` and path to your **unencrypted** RSA private key (`.p8`).

### 3. Generate and load

Install [uv](https://docs.astral.sh/uv/), then from the repo root:

```bash
uv sync
uv run python -m ingestion.gen_inventory
uv run python -m ingestion.gen_invoices
uv run python -m ingestion.load --truncate-inventory
```

Or: `chmod +x scripts/load_mvp.sh && ./scripts/load_mvp.sh` (runs `uv sync` then the same steps).

Python dependencies live in [`pyproject.toml`](pyproject.toml); lockfile is [`uv.lock`](uv.lock).

### 4. Cortex enrichment (small batch, saves credits)

In a worksheet, run `sql/optional_enrich_inventory.sql` (enriches up to **30** new rows per run using `AGENTS.CONFIG.MODEL_NAME`, default `snowflake-arctic`).

### 5. Gold dynamic table

Run `models/enriched_inventory_gold.sql` after enrichment so `GOLD.ENRICHED_INVENTORY_GOLD` refreshes with `TARGET_LAG = '1 minute'`.

### Sanity checks

```sql
SELECT COUNT(*) FROM AEROFREIGHT.RAW.RAW_INVENTORY;
LIST @AEROFREIGHT.RAW.DOCS;
SELECT COUNT(*) FROM AEROFREIGHT.AGENTS.ENRICHED_INVENTORY_RAW;
SELECT * FROM TABLE(INFORMATION_SCHEMA.DYNAMIC_TABLE_REFRESH_HISTORY('GOLD.ENRICHED_INVENTORY_GOLD')) LIMIT 5;
```