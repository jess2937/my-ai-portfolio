# Inventory Reorder Advisor (AI-13)

> **Live Application Link:** `[Placeholder — Add your Streamlit Community Cloud URL after deployment]`  
> **GitHub Repository Link:** `[Placeholder — Add your GitHub repository URL]`

---

## 1. Problem Statement
Store managers reviewing raw CSV inventory spreadsheets often struggle to spot imminent stockouts across dozens of SKUs, compute accurate safety-buffered order quantities, group low-stock items by supplier, and draft clear supplier purchase requests without manual copy-paste errors.

## 2. Project Objective
Build a functional **Inventory Reorder Advisor** (T.I.M.E. Generative AI Assignment AI-13) that:
1. Validates uploaded inventory CSVs and handles edge cases (zero daily demand, negative stock, duplicate SKUs, missing columns).
2. Computes days of stock remaining, reorder flags, safety-buffered reorder quantities, urgency tiers, and INR expenditure deterministically using **Pandas**.
3. Uses the **Groq API** strictly for natural-language executive priority summaries and supplier-specific purchase request email wording—while Python injects and verifies every quantity, unit price, and total cost.

---

## 3. Dataset Source & Generation Method
- **File:** `data/inventory.csv`
- **Records:** 75 unique synthetic SKUs across 6 suppliers (`Apex Electronics Pvt Ltd`, `Bharat Office Supplies`, `Deccan FMCG Distributors`, `Kaveri Packaging Co`, `Narmada Home Appliances`, `Vindhya Hardware & Tools`).
- **Mandatory Columns:** `sku`, `product_name`, `supplier`, `stock_on_hand`, `avg_daily_sales`, `lead_time_days`, `unit_cost` (INR).
- **Generation Method:** Synthetic retail/warehouse catalog crafted to avoid confidential business data while demonstrating depleted (`0` stock), `CRITICAL`, `HIGH`, `NORMAL`, and zero-demand (`avg_daily_sales = 0`) scenarios.

---

## 4. Technology Stack
- **UI Framework:** Streamlit (`streamlit>=1.38.0`) + custom HTML/CSS Glassmorphism theme
- **Data & Math Engine:** Pandas (`pandas>=2.2.0`) & NumPy
- **LLM Integration:** Groq Python SDK (`groq>=0.11.0`)
- **Visualizations:** Plotly (`plotly>=5.24.0`)
- **Configuration & Secrets:** `python-dotenv`, `.streamlit/secrets.toml`
- **Testing:** `pytest` (including `streamlit.testing.v1.AppTest`)

---

## 5. Application Architecture
```text
ai-project/
├── app.py                        # Streamlit entry point & 6-page workflow
├── requirements.txt              # Python dependencies
├── .env.example                  # Environment variable template (no secrets)
├── .gitignore                    # Excludes .env, secrets.toml, caches
├── config/
│   └── settings.py               # Constants, palette, secure Groq key/model loader
├── core/
│   ├── validation.py             # CSV decoding, schema checks, row-level data errors
│   ├── calculations.py           # Deterministic Pandas formulas, KPIs, supplier grouping
│   └── inventory.py              # Validation + calculation + filtering pipeline
├── services/
│   └── groq_service.py           # Groq client, JSON validation, fallback & math verification
├── prompts/
│   ├── priority_summary.txt      # Executive priority summary prompt
│   ├── supplier_email.txt        # Active production email prompt
│   ├── improvement_v1.txt        # Baseline prompt (Version 1)
│   └── improvement_v2.txt        # Engineered prompt (Version 2)
├── components/
│   ├── styling.py                # Glassmorphism CSS, KPI cards, INR formatter, table styler
│   └── charts.py                 # 5 interactive Plotly charts
├── data/
│   └── inventory.csv             # 75-SKU synthetic dataset
├── tests/
│   ├── test_validation.py        # Schema, encoding, negative stock, duplicate SKU tests
│   ├── test_inventory.py         # Formulas, zero sales, urgency, grouping, filters
│   ├── test_ai.py                # Fallback, JSON validation, supplier isolation tests
│   └── test_app_smoke.py         # End-to-end Streamlit AppTest smoke test
└── documentation/
    ├── test-log.md               # Honest pytest & startup test record
    ├── improvement-report.md     # Prompt V1 vs V2 comparison report
    ├── responsible-ai.md         # Hallucination, privacy, and human-in-the-loop controls
    ├── sample-input-output.md    # Verified sample inputs, JSON, and email output
    └── final-audit.md            # AI-13 compliance audit checklist
```

---

## 6. Installation & Environment Setup

### Prerequisites
- Python 3.10+ (tested on Python 3.13.5)
- A Groq API key from [Groq Console](https://console.groq.com/keys)

### Local Installation
```bash
git clone <your-repo-url>
cd ai-project
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate
pip install -r requirements.txt
```

### Groq API Configuration
1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```
2. Edit `.env` and add your key:
   ```env
   GROQ_API_KEY=your_actual_groq_api_key
   GROQ_MODEL=llama-3.3-70b-versatile
   ```
   *(Alternatively, for local Streamlit secrets, copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`.)*
3. **Never commit `.env` or `.streamlit/secrets.toml` to Git.** Both are excluded in `.gitignore`.

---

## 7. Running the Application
```bash
streamlit run app.py
```
To run the automated test suite:
```bash
pytest -v
```

---

## 8. Application Features & Calculation Logic
- **CSV Upload & Validation:** Uses `st.file_uploader` and `st.dataframe` preview; detects empty files, encoding issues, missing/incorrect columns, duplicate SKUs, missing values, non-numeric entries, negative stock, negative sales, invalid lead times, and negative unit costs without silently discarding invalid rows.
- **Deterministic Pandas Engine:**
  - `Days of Stock Remaining = stock_on_hand / avg_daily_sales` (`0` daily sales → `"No current demand"`, flagged `MANUAL REVIEW`, excluded from auto-reorder).
  - `Reorder Flag`: `Days of Stock Remaining < Lead Time Days`.
  - `Reorder Quantity = ceil(max(0, ((lead_time_days + safety_stock_days) * avg_daily_sales) - stock_on_hand))`.
  - **Safety Stock Assumption:** Default `3` days is a configurable application assumption (adjustable `0–30` days in the sidebar), not fixed by the AI-13 brief.
  - **Urgency Tiers:** `CRITICAL` (stock ≤ 0 or days ≤ 0.5 × lead time), `HIGH` (days < lead time), `NORMAL` (days ≥ lead time), `MANUAL REVIEW` (zero demand), `DATA ERROR` (invalid record).
- **Interactive Analytics & Filters:** 5 KPI cards, 5 interactive Plotly charts, search by SKU/product, supplier/urgency/stock-level filters, copy-ready email drafts, and CSV/JSON exports.

---

## 9. AI Workflow, Model & Prompts Used
- **Groq Model Identifier:** `llama-3.3-70b-versatile` (configurable; `llama-3.1-8b-instant` also selectable).
- **Workflow:**
  1. Pandas computes all metrics and groups flagged items by supplier.
  2. **Priority Summary (`prompts/priority_summary.txt`):** Receives only aggregated KPI JSON and top 15 urgent items—never the full CSV.
  3. **Supplier Emails (`prompts/supplier_email.txt`):** Calls Groq separately per supplier using JSON mode (`{"supplier", "subject", "body"}`) with `{{ORDER_TABLE}}` placeholder.
  4. Python inserts the Pandas-calculated `VERIFIED ORDER SCHEDULE` block and verifies every SKU, reorder quantity, INR cost, and supplier isolation check.
  5. If `GROQ_API_KEY` is missing or an API/JSON error occurs, a clearly labeled deterministic template fallback is shown.

---

## 10. Sample Input & Output, Test Results & Prompt Improvement
- **Sample Input & Output:** See [`documentation/sample-input-output.md`](documentation/sample-input-output.md).
- **Test Results:** **21 / 21 automated `pytest` cases PASSED** (`documentation/test-log.md`) and `streamlit run app.py` booted with **HTTP 200**. Live `api.groq.com` calls remain **UNVERIFIED** locally until a `GROQ_API_KEY` is configured.
- **Prompt Improvement & Retesting:** See [`documentation/improvement-report.md`](documentation/improvement-report.md) comparing `prompts/improvement_v1.txt` vs `prompts/improvement_v2.txt`.

---

## 11. Responsible AI Safeguards
- All generated emails are labeled **`DRAFT — REQUIRES HUMAN REVIEW BEFORE SENDING`** and cannot be sent automatically.
- Full CSVs are never sent to Groq; each supplier email call is strictly isolated to that supplier's items.
- Zero-demand and negative-stock records cannot trigger automated purchase orders.
- Full details: [`documentation/responsible-ai.md`](documentation/responsible-ai.md).

---

## 12. Streamlit Community Cloud Deployment Instructions
1. Push this repository (ensuring `.env` and `.streamlit/secrets.toml` are **not** committed) to GitHub.
2. Sign in to [share.streamlit.io](https://share.streamlit.io) and click **New app**.
3. Select your GitHub repository, branch (`main`), and main file path: **`app.py`**.
4. Open **Advanced settings → Secrets** and add:
   ```toml
   GROQ_API_KEY = "your_actual_groq_api_key"
   GROQ_MODEL = "llama-3.3-70b-versatile"
   ```
5. Click **Deploy**, test end-to-end with the built-in `data/inventory.csv` sample dataset, and update the **Live Application Link** at the top of this README.
