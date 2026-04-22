# Implementation Roadmap: AeroFreight Intelligence Hub

This guide provides a step-by-step technical workflow to solve the "Dark Data" crisis using the Snowflake Agentic stack.

---

## Phase 1: Synthetic Data Generation (_The "Mess"_)

**Goal:** Simulate real-world data issues for development and testing.

- **Scripting:** Write a Python script using the [Faker](https://faker.readthedocs.io/en/master/) library.
- **Product Metadata:** Generate ~5,000 rows of "Bad Data"–mix colors, sizes, and materials into a single messy string.
- **Example:**  
  _"Vibrant crimson silk-feel polyester, size L, water-resistant, SKU-99-A"_
- **Invoice Simulation:** Use [FPDF](https://pyfpdf.github.io/) or [ReportLab](https://www.reportlab.com/) to create random PDF invoices (random vendor names, tax, totals).
- **Upload:** Use `PUT` commands in [SnowSQL](https://docs.snowflake.com/en/user-guide/snowsql) to upload these files to an internal stage (e.g. `@AEROFREIGHT_STAGE`).

---

## Phase 2: Snowflake Infrastructure Setup

**Goal:** Prepare Snowflake for agentic processing.

- **Storage:** Create a _Directory Table_ attached to your stage for PDF tracking.
- **Raw Layer:** Create table `RAW_INVENTORY` with a single `VARIANT` or `STRING` column to hold messy metadata.
- **Network Access:** _(Optional)_ For external LLMs, configure [External Network Access](https://docs.snowflake.com/en/user-guide/security-network-policies).

---

## Phase 3: Building the Enrichment Agent (Cortex)

**Goal:** Use AI to reason over messy product descriptions.

- **Prompt Engineering:**  
  Example prompt:  
  ```
  Extract JSON: {color, material, category, size} from this text. Return ONLY valid JSON.
  ```
- **Snowpark Function:**  
  Create a Python UDF in Snowflake that:
  - Accepts messy product text as input.
  - Calls `snowflake.cortex.complete('llama3-70b', prompt)`.
  - Returns a `VARIANT` (JSON) object.
- **Testing:**  
  ```sql
  SELECT enrich_metadata(raw_text) FROM raw_inventory LIMIT 10;
  ```

---

## Phase 4: Document Intelligence (Cortex Parse)

**Goal:** Automatically extract structure from incoming PDF invoices.

- **Parsing Logic:** Use `SNOWFLAKE.CORTEX.PARSE_DOCUMENT`.
- **Querying PDFs:**  
  Create a view to flatten document parser output:
  ```sql
  SELECT 
      relative_path AS file_name,
      SNOWFLAKE.CORTEX.PARSE_DOCUMENT(@stage, relative_path, 'layout') AS parsed_content
  FROM directory(@stage);
  ```
- **Extraction:** Use `GET` or `JSON_EXTRACT_PATH_TEXT` to pull out fields like `Total_Tax` or `Vendor_Name`.

---

## Phase 5: Declarative Orchestration (Dynamic Tables)

**Goal:** Streamline data flow—no manual scheduling.

- **Create Gold Table:**  
  Define a Dynamic Table (e.g. `ENRICHED_INVENTORY_GOLD`).
- **Transformation:**  
  In `AS SELECT`, include both Enrichment Agent output and Document Auditor fields.
- **Target Lag:**  
  Set `TARGET_LAG = '1 minute'` to enable near-real-time updates.

---

## Phase 6: Full-Stack Deployment (_The Interface_)

**Goal:** Expose enriched, agentic data to the business.

- **Backend (Render or similar):**
  - Deploy a Python API.
  - Connect via [Snowflake SQL REST API](https://docs.snowflake.com/en/developer-guide/sql-api/intro).
  - Expose endpoints such as `get_agent_stats` and `ask_ambassador`.
- **Frontend (Next.js):**
  - Connect "Ambassador" chat to a backend route that invokes `SNOWFLAKE.CORTEX.COMPLETE` for natural language questions.
  

---