# Test Log — Inventory Reorder Advisor (AI-13)

- **Test Execution Date:** 2026-12-17
- **Test Runner:** `pytest -v` (Python 3.13.5, pytest 9.2.0)
- **Automated Test Summary:** **21 / 21 PASSED** in 4.74s
- **Live Server Boot Check:** `streamlit run app.py --server.headless true --server.port 8509` returned **HTTP 200**
- **Live Groq API Status:** **UNVERIFIED** in this environment because `GROQ_API_KEY` was not configured (`GROQ_API_KEY present: False`). All AI parsing, JSON validation, supplier isolation, error handling, and fallback tests ran against deterministic unit tests and mocked Groq clients. Live API evaluation should be run once a valid `GROQ_API_KEY` is placed in `.env` or `.streamlit/secrets.toml`.

---

## Automated Test Results

| Test ID | Pytest Function | Description | Expected Result | Actual Result | Status |
|---|---|---|---|---|---|
| TC-01 | `test_tc01_valid_sample_inventory_csv` | Validate `data/inventory.csv` (>= 70 unique SKUs, mandatory columns) | Loads without fatal error; 75 valid unique SKUs | Loaded 75/75 valid unique SKUs, 0 errors | **PASS** |
| TC-02 | `test_tc02_missing_mandatory_columns` | Upload CSV missing `avg_daily_sales`, `lead_time_days`, `unit_cost` | Fatal validation error listing missing columns | `is_fatal=True`; clear missing-column message | **PASS** |
| TC-02B | `test_tc02b_incorrect_column_names` | Upload CSV with `item_code` instead of `sku` | Fatal error identifying missing `sku` and unrecognized `item_code` | `is_fatal=True`; reported both `sku` and `item_code` | **PASS** |
| TC-03 | `test_tc03_empty_csv` | Upload 0-byte empty CSV | Fatal error indicating empty CSV | `is_fatal=True`; clear empty-file error | **PASS** |
| TC-03B | `test_tc03b_header_only_csv` | Upload CSV with headers only (0 data rows) | Fatal error indicating zero inventory rows | `is_fatal=True`; zero-rows error returned | **PASS** |
| TC-04 | `test_tc04_zero_average_daily_sales` | Product with `avg_daily_sales = 0` | No division by zero; `"No current demand"`; `needs_reorder=False`; `MANUAL REVIEW` | `days_of_stock_remaining=NaN`, `"No current demand"`, `reorder_quantity=0`, `MANUAL REVIEW` | **PASS** |
| TC-05 | `test_tc05_negative_stock_flagged_not_discarded` | Record with `stock_on_hand = -5` alongside valid record | Preserved in DataFrame (`total_rows=2`) with `is_valid_record=False` and clear issue text | Preserved (`total_rows=2`), `valid_rows=1`, `invalid_rows=1`, flagged `"Negative stock"` | **PASS** |
| TC-05B | `test_tc05b_negative_stock_excluded_from_reorders` | Negative stock item in calculation pipeline | `needs_reorder=False`, `reorder_quantity=0`, `DATA ERROR`, excluded from supplier groups | Excluded from supplier groups and reorder totals; `products_requiring_reorder=1` | **PASS** |
| TC-06 | `test_tc06_duplicate_sku_detected` | Two rows sharing `SKU-DUP` | Both rows flagged with duplicate SKU warning without silent deletion | `total_rows=2`, `invalid_rows=2`, duplicate warning emitted | **PASS** |
| TC-07 | `test_tc07_insufficient_stock_reorder_calculation_and_urgency` | `CRITICAL` (`stock=5, sales=2.5, lead=6`) & `HIGH` (`stock=12, sales=3.0, lead=6`) with 3d buffer | `SKU-CRIT`: `CRITICAL`, qty `18`, cost `1809.0`; `SKU-HIGH`: `HIGH`, qty `15`, cost `3000.0`; total `4809.0` | Exact match: `CRITICAL`/`HIGH`, qty `18`/`15`, total `4809.0` | **PASS** |
| TC-08 | `test_tc08_sufficient_stock_normal_no_reorder` | Items with `days_remaining >= lead_time_days` | `NORMAL`, `needs_reorder=False`, `reorder_quantity=0`, empty supplier groups | Exact match (`NORMAL`, `0` reorder units, `{}` groups) | **PASS** |
| TC-09 | `test_tc09_multiple_products_same_supplier_grouped` | Two flagged SKUs + 1 healthy SKU for `Kaveri Co` | Single supplier group with 2 items, 22 units, ₹1,600.00 | Exact match (`item_count=2`, `total_reorder_units=22`, `total_estimated_cost=1600.0`) | **PASS** |
| TC-10 | `test_tc10_multiple_suppliers_and_csv_export` | Multiple suppliers with mixed reorder needs + buffer change | Isolated groups for Alpha & Beta only; export has 2 rows; buffer=5 increases units | Exact match across groups, export, and dynamic buffer recalculation | **PASS** |
| TC-11 | `test_tc11_invalid_numeric_and_missing_values` | Non-numeric `"abc"`, missing product name, negative sales, `0` lead time, negative cost | All row-level errors detected and reported per field | All 5 error categories captured in `row_issues` | **PASS** |
| TC-12 | `test_tc12_invalid_binary_encoding` | Binary UTF-16/null-byte payload uploaded as CSV | Fatal encoding error without unhandled crash | `is_fatal=True` with clear encoding error message | **PASS** |
| TC-13 | `test_tc13_filtering_helpers` | Combined search, supplier, urgency, and stock-level filter | Returns matching SKU `SKU-101` only | Returned 1 matching row (`SKU-101`) | **PASS** |
| TC-14 | `test_tc14_missing_api_key_uses_labeled_fallback` | Priority summary and email generation with empty `GROQ_API_KEY` | Clearly labeled deterministic fallback + accurate error message | Returned `source="deterministic_fallback"` with exact Pandas figures | **PASS** |
| TC-15 | `test_tc15_invalid_ai_json_and_missing_fields_handling` | Malformed JSON, missing `body` key, and wrong supplier name | Rejected cleanly with descriptive error messages | All 3 invalid payloads rejected cleanly | **PASS** |
| TC-16 | `test_tc16_ai_api_failure_falls_back_cleanly` | Mocked Groq client raising `RuntimeError` | Graceful fallback with surfaced error reason and Pandas-verified draft | Returned `deterministic_fallback`, `verified_against_pandas=True`, surfaced error | **PASS** |
| TC-17 | `test_tc17_valid_ai_json_injects_exact_pandas_figures_and_isolates_suppliers` | Valid mocked Groq JSON with `{{ORDER_TABLE}}` + cross-supplier leak test | Injects exact Pandas quantities/costs; detects foreign SKU leak | `source="groq_api"`, `verified=True` when clean; `verified=False` on leak | **PASS** |
| TC-18 | `test_tc18_streamlit_app_end_to_end_smoke` | Streamlit `AppTest` boot, sample load, all 6 pages, summary & email button clicks | Zero exceptions; 75 SKUs loaded; 6 supplier drafts generated | All 6 pages navigated cleanly; 6 drafts generated with 0 exceptions | **PASS** |

---

## Live Groq Integration Verification Checklist (Pending API Key)
Once `GROQ_API_KEY` is configured locally or in Streamlit Community Cloud Secrets:
1. Open the **AI Purchase Requests** page.
2. Click **Generate AI Priority Summary** and confirm `Source: Groq API (llama-3.3-70b-versatile)` appears.
3. Click **Generate Supplier Purchase Emails** and confirm each of the 6 supplier expanders shows `[Groq AI (llama-3.3-70b-versatile) | Pandas Verified]`.
