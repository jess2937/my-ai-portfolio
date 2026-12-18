# 1. Prompt Templates — Before & After Improvements

> **Honesty Note:** Live API latency/output comparisons depend on an active LLM key (`GROQ_API_KEY`). Below, each prompt pair documents the exact structural defects fixed and the verified validation/contract outcomes where tested programmatically.

---

## Template 1: Supplier Purchase Request Email (JSON + Exact Math Separation)
- **Original Weak Prompt (`prompts/improvement_v1.txt`):**
  > *"Write a professional purchase request email to {supplier_name} to reorder the following low-stock products. Products: {items_summary}. Return valid JSON only with keys: 'supplier', 'subject', 'body'."*
- **Improved Prompt (`prompts/improvement_v2.txt`):**
  Adds explicit procurement role, single-supplier isolation rule, anti-hallucination constraints (no invented prices/discounts/dates), `{{ORDER_TABLE}}` placeholder separation so Python injects Pandas-calculated INR totals, and a 5-part email structure.
- **Measured / Observed Result:**
  Enables automated schema validation (`parse_and_validate_email_json`) and deterministic mathematical verification (`inject_and_verify_supplier_numbers`), verified in `tests/test_ai.py::test_tc17`.

---

## Template 2: Executive Inventory Priority Summary
- **Original Weak Prompt:**
  > *"Look at our inventory CSV and tell me what we should buy today and how much it costs."*
- **Improved Prompt (`prompts/priority_summary.txt`):**
  Feeds pre-calculated KPI JSON and top 15 urgent items only (never the raw CSV), explicitly forbids LLM recalculation, and requires 4 structured sections: Immediate Attention Items, Supplier Coordination, Prioritization Sequence, and Key Inventory Risks.
- **Measured / Observed Result:**
  Eliminates CSV token bloat and prevents LLM arithmetic errors by restricting the prompt to Pandas-verified metrics (`build_priority_summary_payload`).

---

## Template 3: Meeting Notes to Action Items Extractor
- **Original Weak Prompt:**
  > *"Summarize these meeting notes and list tasks."*
- **Improved Prompt:**
  > *"Extract all action items from the meeting notes below as a JSON array. Each object must contain `owner` (use `'Unassigned'` if missing), `task`, `due_date` (use `'TBD'` if unstated), and `priority` (`High`/`Medium`/`Low`). Do not invent deadlines or owners not mentioned in the source text. Notes: {notes}"*
- **Measured / Observed Result:**
  Standardizes output into machine-parseable JSON with explicit `'Unassigned'`/`'TBD'` fallbacks instead of guessed dates. *(Needs live LLM run to score across sample transcripts.)*

---

## Template 4: Code Reviewer for Python Functions
- **Original Weak Prompt:**
  > *"Check if my Python function is good."*
- **Improved Prompt:**
  > *"Review the Python function below for: (1) edge-case bugs (zero/negative/empty inputs), (2) type safety and error handling, and (3) readability. Cite exact line numbers or expressions when reporting an issue, and provide a minimal diff fix only if a bug exists. Code: {code}"*
- **Measured / Observed Result:**
  Prevents vague praise by requiring line-level evidence and edge-case analysis. *(Needs live LLM run to benchmark across student submissions.)*

---

## Template 5: Fixed-Document FAQ Assistant
- **Original Weak Prompt:**
  > *"Answer customer questions about our return policy."*
- **Improved Prompt:**
  > *"Answer the user's question using ONLY the policy excerpt below. If the excerpt does not explicitly state the answer, reply exactly: 'This information is not covered in the provided policy document.' Quote the relevant policy clause in one sentence. Policy: {policy_text} Question: {question}"*
- **Measured / Observed Result:**
  Establishes a deterministic refusal condition for out-of-scope questions to curb policy hallucinations. *(Needs live LLM run to measure refusal precision.)*
