# Responsible AI & Risk Mitigation — Inventory Reorder Advisor (AI-13)

## 1. Overview
The **Inventory Reorder Advisor** separates **deterministic numerical computation** (handled exclusively by Python and Pandas) from **natural-language drafting** (handled by the Groq LLM). This architecture directly mitigates hallucination, financial miscalculation, and data leakage risks.

---

## 2. Identified AI Risks & Mitigations

### A. AI Hallucinations (Quantities, SKUs, and Costs)
- **Risk:** Large Language Models can invent product SKUs, alter reorder quantities, miscalculate sums, or fabricate delivery terms and unit prices.
- **Technical Safeguard Implemented:**
  - All stock coverage (`Days of Stock Remaining`), reorder flags, ceil-rounded reorder quantities, line-item INR costs, and supplier totals are calculated deterministically in `core/calculations.py` via Pandas.
  - `prompts/improvement_v2.txt` and `prompts/supplier_email.txt` explicitly forbid the model from modifying numbers and instruct it to insert a `{{ORDER_TABLE}}` placeholder.
  - `services/groq_service.py` (`inject_and_verify_supplier_numbers`) injects the Python-computed `VERIFIED ORDER SCHEDULE` block directly from Pandas and verifies verbatim that every SKU, exact reorder quantity, and total INR cost matches the Pandas output.

### B. Data Privacy & Over-Exposure Risks
- **Risk:** Uploading an entire inventory CSV (containing supplier pricing, margin clues, or confidential SKU catalogs) into a third-party LLM prompt increases data exposure and token cost.
- **Technical Safeguard Implemented:**
  - The full CSV is **never** sent to Groq.
  - For the priority summary (`build_priority_summary_payload`), only aggregate KPIs, per-supplier totals, and the top 15 urgent items are transmitted.
  - Users are explicitly advised never to upload real personal or confidential business datasets (the bundled `data/inventory.csv` contains 75 synthetic records).

### C. Cross-Supplier Information Leakage
- **Risk:** Generating all supplier emails in a single LLM call could cause Supplier A's prices or low-stock items to leak into Supplier B's email.
- **Technical Safeguard Implemented:**
  - `group_reorders_by_supplier()` isolates each supplier's flagged items into separate dictionaries.
  - `GroqInventoryAdvisor.generate_supplier_email()` invokes Groq separately per supplier with only that supplier's items.
  - `inject_and_verify_supplier_numbers()` runs an automated cross-supplier SKU leak check (`other_supplier_skus`) and marks `verified_against_pandas = False` if any foreign SKU appears.

### D. Financial Calculation & Edge-Case Risks
- **Risk:** Zero-demand items (`avg_daily_sales = 0`) could cause division-by-zero errors or wasteful automatic reorders; negative stock records (`stock_on_hand < 0`) could distort reorder spend.
- **Technical Safeguard Implemented:**
  - Zero-demand records are displayed as `"No current demand"`, assigned `MANUAL REVIEW`, and excluded from automated reorder quantities.
  - Negative stock and invalid records are flagged as `DATA ERROR`, preserved in the UI for transparency, and blocked from entering reorder totals or supplier emails.

### E. Autonomous Action & Human Verification Requirements
- **Risk:** Unreviewed AI-drafted purchase orders could cause incorrect procurement commitments.
- **Technical Safeguard Implemented:**
  - The application has **no email-sending integration** (`smtplib`/SendGrid/etc. are intentionally absent).
  - Every generated email is prominently labeled **`DRAFT — REQUIRES HUMAN REVIEW BEFORE SENDING`** and requires a store manager to inspect, copy/download, and approve it externally.

### F. Credential Security & Service Reliability
- **Risk:** Hardcoded API keys in Git repositories or silent AI failures misleading users.
- **Technical Safeguard Implemented:**
  - `GROQ_API_KEY` is read exclusively from `st.secrets` or `.env` (`config/settings.py`), with `.env` and `.streamlit/secrets.toml` excluded via `.gitignore`.
  - API authentication errors, rate limits, network failures, empty responses, and malformed JSON are caught and displayed clearly in the UI. When fallback templates are shown, they are explicitly labeled **`Deterministic Template Fallback (Not AI-generated)`**.

---

## 3. Assumptions & Limitations
- **3-Day Safety Stock Buffer:** The default `3` days of safety stock is a configurable application assumption (not specified in the AI-13 assignment brief) and can be adjusted from `0` to `30` days in the sidebar.
- **Static Demand Model:** `avg_daily_sales` is treated as a constant daily rate; seasonality, promotional spikes, and minimum order quantities (MOQ) are outside the current CSV schema.
- **Live AI Dependency:** Live natural-language generation requires a valid `GROQ_API_KEY` and outbound HTTPS access to `api.groq.com`.
