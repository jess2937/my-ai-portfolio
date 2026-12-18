# Final Project Audit — AI-13: Inventory Reorder Advisor

This audit records the verified completion status of every requirement in the T.I.M.E. AI-13 assignment and 10-phase development specification.

| # | Requirement | Status | Verification Evidence |
|---|---|---|---|
| 1 | Streamlit entry point `app.py` + `requirements.txt` | **COMPLETED** | `app.py` and `requirements.txt` created; `streamlit run app.py` returned HTTP 200. |
| 2 | Synthetic dataset `data/inventory.csv` (>= 70 rows, exact 7 columns) | **COMPLETED** | `data/inventory.csv` contains 75 unique SKUs across 6 suppliers with INR unit costs; verified by `test_tc01`. |
| 3 | CSV upload (`st.file_uploader`), preview (`st.dataframe`), & CSV validation | **COMPLETED** | `core/validation.py` checks empty files, encoding, missing/wrong headers, duplicate SKUs, missing values, invalid numerics, negative stock/sales/cost, and invalid lead times; verified by `test_tc01`–`test_tc12`. |
| 4 | Deterministic Pandas calculation engine (zero LLM math) | **COMPLETED** | `core/calculations.py` computes `days_of_stock_remaining`, `needs_reorder`, ceil `reorder_quantity` (3-day configurable buffer), INR costs, KPIs, and urgency tiers; verified by `test_tc04`–`test_tc10`. |
| 5 | Zero-sales ("No current demand") & negative-stock data error handling | **COMPLETED** | Zero-sales items marked `MANUAL REVIEW` with 0 reorder qty; negative-stock rows preserved as `DATA ERROR` and excluded from reorder totals (`test_tc04`, `test_tc05`, `test_tc05b`). |
| 6 | Glassmorphism UI, 6 sidebar sections, 5 KPI cards, 5 Plotly charts, styled table | **COMPLETED** | Implemented in `components/styling.py`, `components/charts.py`, and `app.py`; all 6 pages navigated cleanly in `test_tc18` (`AppTest`). |
| 7 | Interactive filters, safety buffer slider, recalculate, reset, copy & CSV downloads | **COMPLETED** | Implemented in `app.py` and `core/inventory.py`; filter logic verified in `test_tc13`, session state & UI controls exercised in `test_tc18`. |
| 8 | Groq API integration (`st.secrets` / `.env`, JSON output, Python number injection) | **COMPLETED (CODE & MOCKED)** / **NEEDS MANUAL VERIFICATION (LIVE KEY)** | Implemented in `services/groq_service.py` and `config/settings.py`; JSON parsing, error handling, supplier isolation, and Pandas injection verified via mocks in `test_tc14`–`test_tc17`. Live `api.groq.com` call requires configuring `GROQ_API_KEY`. |
| 9 | Automated pytest suite (>= 10 cases) + honest `documentation/test-log.md` | **COMPLETED** | 21 / 21 `pytest` tests passed (`pytest -v`); results and unverified live-key status recorded honestly in `documentation/test-log.md`. |
| 10 | Two prompt versions (`improvement_v1.txt`, `improvement_v2.txt`) + `improvement-report.md` | **COMPLETED (STRUCTURAL)** / **NEEDS MANUAL VERIFICATION (LIVE A/B)** | Both prompt files saved in `prompts/`; structural comparison and honest live-API gap documented in `documentation/improvement-report.md`. |
| 11 | Responsible AI safeguards & `documentation/responsible-ai.md` | **COMPLETED** | Draft-only labels, no auto-send, minimal data transmission, supplier isolation checks, and documentation in `documentation/responsible-ai.md`. |
| 12 | Security hygiene (no hardcoded keys, `.gitignore`, `.env.example`, `secrets.toml.example`) | **COMPLETED** | Verified no secrets in source; `.env` and `.streamlit/secrets.toml` excluded in `.gitignore`. |
| 13 | Complete `README.md` & `my-ai-portfolio/` GitHub portfolio structure | **COMPLETED** | `README.md` and `my-ai-portfolio/` created with placeholders for personal details and deployment URLs. |
| 14 | Live Streamlit Community Cloud deployment & live URL | **NEEDS MANUAL VERIFICATION** | Deployment instructions provided in `README.md`; actual GitHub push and Streamlit Cloud deploy must be performed by the user with their account and `GROQ_API_KEY`. |
