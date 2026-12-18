# 5. Reflection — Generative AI Mini-Project & Portfolio

## What AI & Automation Did Well
- Rapidly scaffolding clean modular Python layers (`core/`, `services/`, `components/`, `config/`) with clear separation of concerns.
- Structuring prompt constraints (`{{ORDER_TABLE}}` placeholder + JSON schema) so natural-language generation could be cleanly combined with deterministic Python checks.
- Writing thorough edge-case `pytest` unit tests covering empty CSVs, binary encoding errors, negative stock, duplicate SKUs, and zero daily demand.

## Where AI Fell Short / Needed Guardrails
- **Numerical Reliability:** LLMs must never be trusted to sum order totals or calculate days of stock remaining; delegating every calculation to Pandas and injecting a `VERIFIED ORDER SCHEDULE` from Python was essential.
- **Environment & Runtime Assumptions:** Relative file paths in `AppTest.from_file("app.py")` failed on first run because Streamlit resolves paths relative to `tests/`, demonstrating why actually running the test suite is non-negotiable.
- **Live Credential Dependency:** Without a live `GROQ_API_KEY`, live LLM style/quality cannot be verified automatically—requiring honest reporting and explicit fallback labeling instead of assuming live outputs.

## What Was Learned
- **Architecture beats prompt-only fixes:** Separating math (Pandas) from prose (Groq) solves financial hallucination far more reliably than asking an LLM to "be careful with math."
- **Transparency over silent filtering:** Preserving negative-stock and zero-sales records with explicit `DATA ERROR` and `MANUAL REVIEW` statuses prevents silent inventory blind spots.

## What Will Be Done Differently in Future Projects
- Add a live integration test script gated by `GROQ_API_KEY` early in the workflow so prompt A/B comparisons can be scored on real model completions immediately.
- Include supplier contact metadata (email address, minimum order quantity) as optional CSV columns when extending beyond the AI-13 base schema.
