# Prompt Engineering & Improvement Report — Inventory Reorder Advisor (AI-13)

## 1. Objective
Compare the baseline supplier purchase request prompt (`prompts/improvement_v1.txt`) against the engineered prompt (`prompts/improvement_v2.txt`, also adopted in `prompts/supplier_email.txt`) using the same deterministic supplier reorder inputs.

---

## 2. Prompt Versions Compared

### Version 1 — `prompts/improvement_v1.txt` (Baseline)
- **Characteristics:** Short, open-ended instruction asking Groq to write a purchase request email and return JSON (`supplier`, `subject`, `body`) given raw formatted product lines (`SKU | Name | Qty | Unit Cost | Total`).
- **Observed Design Weaknesses:**
  1. Supplies financial figures inside free-form prose instructions without separating AI wording from Python-computed numbers, allowing the LLM to paraphrase, round, or alter unit costs/totals inside the email body.
  2. Lacks explicit rules prohibiting invented discounts, tax rates, or delivery dates.
  3. Lacks supplier-isolation instructions or expected lead-time context.
  4. Does not enforce a clean greeting, dispatch-confirmation call to action, or draft disclaimer structure.

### Version 2 — `prompts/improvement_v2.txt` (Improved)
- **Key Changes Made:**
  1. **Explicit Role & Context:** Injects `supplier_name`, `item_count`, `critical_count`, and `max_lead_time_days`.
  2. **Strict Anti-Hallucination Guardrails:** Explicit rules forbidding invented prices, tax rates, discounts, SKUs, or delivery dates, and forbidding references to other suppliers.
  3. **Deterministic Separation (`{{ORDER_TABLE}}`):** Instructs Groq to write professional procurement prose only and place the `{{ORDER_TABLE}}` token on its own line so Python (`inject_and_verify_supplier_numbers`) inserts the exact Pandas-calculated line items and INR totals.
  4. **Structured Read-Only Context:** Passes minimal JSON context (excluding unit costs/totals from the prose generator so the LLM cannot mis-sum them).
  5. **Concise Structural Checklist:** Requires greeting, urgency/lead-time context, `{{ORDER_TABLE}}`, dispatch/invoice confirmation request, and closing.

---

## 3. Evaluation & Honesty Statement

> **Verification Scope Note:** Because no `GROQ_API_KEY` was available in the development environment during this build, **live Groq API A/B generation outputs were NOT executed** and are **not fabricated here**. Below is the verified structural & code-level evaluation, plus the exact live re-test protocol to run once a key is provided.

| Criterion | Version 1 (`improvement_v1.txt`) | Version 2 (`improvement_v2.txt`) | Evidence / Basis |
|---|---|---|---|
| **Clarity & Structure** | Basic; relies on model defaults for sections | Explicit 5-part structure (greeting, context, schedule token, confirmation request, closing) | Verified in prompt templates |
| **Factual / Financial Reliability** | Vulnerable to LLM retyping/rounding numbers in prose | Enforces `{{ORDER_TABLE}}` injection + Python verbatim verification (`inject_and_verify_supplier_numbers`) | Verified via `test_tc17` |
| **Supplier Isolation** | No explicit cross-supplier prohibition | Explicit rule + automated `other_supplier_skus` check | Verified via `test_tc17` |
| **Completeness of Procurement Context** | Omits critical-item count and max lead time | Supplies `item_count`, `critical_count`, `max_lead_time_days` | Verified in `services/groq_service.py` |
| **Live Groq Output Quality (Clarity / Tone / Relevance)** | **Pending live API key** | **Pending live API key** | Needs live run with `GROQ_API_KEY` |

---

## 4. Honest Assessment & Next Verification Step
- **Did the architectural prompt improvement help?**
  - **Yes, structurally and deterministically:** Moving from V1 to V2 eliminated the risk of the LLM modifying or mis-summing INR prices in the email body because V2 delegates all numerical rendering to `{{ORDER_TABLE}}` and Python verification.
  - **Honest gap:** Live stylistic quality differences (tone, conciseness, and JSON adherence across all 6 suppliers from `llama-3.3-70b-versatile`) remain **unverified against the live Groq endpoint** until `GROQ_API_KEY` is supplied.
- **How to run the live A/B comparison once `GROQ_API_KEY` is set:**
  ```bash
  python -c "from core.inventory import analyze_inventory_source; from services.groq_service import GroqInventoryAdvisor; res = analyze_inventory_source('data/inventory.csv'); adv = GroqInventoryAdvisor(); grp = res.supplier_groups['Apex Electronics Pvt Ltd']; print('--- V1 ---'); print(adv.generate_supplier_email(grp, prompt_template_name='improvement_v1.txt').body); print('--- V2 ---'); print(adv.generate_supplier_email(grp, prompt_template_name='improvement_v2.txt').body)"
  ```
