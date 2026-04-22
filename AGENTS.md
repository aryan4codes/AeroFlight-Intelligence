# Agentic Architecture: The AeroFreight Intelligent Pipeline (Full-Stack Edition)

To address the AeroFreight crisis, the system is architected as a multi-agent collective operating within the Snowflake Data Cloud, and is exposed via a custom full-stack React application.

---

## 0. Repository and local tooling

- **Python package manager:** [uv](https://docs.astral.sh/uv/). Dependencies are declared in `pyproject.toml` and pinned in `uv.lock`. Do not use `pip install -r requirements.txt` for this repo.
- **Typical commands** (from repo root, with `.env` configured):
  - `uv sync` — create/update `.venv` and install dependencies.
  - `uv run python -m ingestion.gen_inventory` / `gen_invoices` / `load` — synthetic data and Snowflake load (MVP).
- **Snowflake** remains the system of record for pipeline data (stages, tables, Cortex). The Ambassador layer (Next.js + Python API) is optional for the resume MVP; ingestion is Snowpark + SQL only.

---

## 1. The Enrichment Agent (**The "Clerk"**)

- **Tech Stack:**  
  Snowpark Python + Snowflake Cortex (`COMPLETE`, `CLASSIFY`)
- **Role:**  
  Monitors the `RAW_INVENTORY` table. When new, messy descriptions appear, it triggers an LLM-based reasoning chain to extract **Color, Material, Size,** and **Category**.
- **Autonomy Level:**  
  **High** — autonomously formats outputs into Snowflake `VARIANT` (JSON) types.

---

## 2. The Document Intelligence Agent (**The "Auditor"**)

- **Tech Stack:**  
  Snowflake Directory Tables + Cortex `PARSE_DOCUMENT`
- **Role:**  
  Listens to an internal Snowflake Stage. As PDFs land, it extracts structured financial data (**Tax, Total Amount, Currency**).
- **Autonomy Level:**  
  **Medium** — flags low-confidence documents for review in a `PENDING_AUDIT` table.

---

## 3. The Governance & Cost Warden (**The "Manager"**)

- **Tech Stack:**  
  Snowflake Alerts + `ACCOUNT_USAGE` Views
- **Role:**  
  Monitors token consumption. If the cost-per-row exceeds a threshold, it switches the LLM model (e.g., from `mistral-large` to `snowflake-arctic`) to optimize spend.

---

## 4. The External Interface (**The "Ambassador"**)

- **Tech Stack:**  
  Next.js (Frontend) + Python (Backend on Render) + Snowflake SQL API
- **Role:**  
  Replaces "Streamlit in Snowflake" with a custom-branded portal. This allows executives to:
  - Query the enriched data
  - View agent "health" metrics in real-time via REST API calls to Snowflake