# 3. Productivity Samples & Verification Notes

## Sample 1: Inventory Executive Summary
> **Summary (Verified against `data/inventory.csv` Pandas output):**
> Out of 75 synthetic SKUs across 6 suppliers, 30 items require replenishment under a 3-day safety stock buffer (9 CRITICAL, 21 HIGH), totaling 1,044 units and ₹7,18,482.00 in estimated spend. Two SKUs (`SKU-1012` and `SKU-1036`) have zero daily sales and are held for manual review rather than automated ordering.

- **Verification Note:** Checked every count (`75`, `30`, `9`, `21`, `2`), unit sum (`1,044`), and INR total (`₹7,18,482.00`) against `core/inventory.py` test execution output.

---

## Sample 2: Professional Supplier Purchase Request Email Draft
> **Subject:** Purchase Request - Inventory Replenishment (Apex Electronics Pvt Ltd)  
>
> Dear Apex Electronics Pvt Ltd Sales & Dispatch Team,  
>
> We are preparing a replenishment order for 5 inventory item(s) currently below our lead-time stock threshold (up to 10 days lead time).  
>
> - `[SKU-1009]` 1080p Full HD Webcam — Order Qty: 20 units @ ₹1,850.00 = ₹37,000.00  
> - `[SKU-1002]` USB-C 65W Fast Charger — Order Qty: 37 units @ ₹1,299.00 = ₹48,063.00  
> - `[SKU-1001]` Wireless Optical Mouse M220 — Order Qty: 40 units @ ₹649.00 = ₹25,960.00  
> - `[SKU-1004]` 27-inch IPS LED Monitor — Order Qty: 16 units @ ₹14,500.00 = ₹2,32,000.00  
> - `[SKU-1006]` Bluetooth Noise Cancelling Headset — Order Qty: 14 units @ ₹3,200.00 = ₹44,800.00  
>
> **Total:** 127 units | **₹3,87,823.00**  
>
> Please confirm stock availability, dispatch timeline, and proforma invoice details.  
> *[DRAFT — REQUIRES HUMAN REVIEW BEFORE SENDING]*

- **Verification Note:** Verified that `20 + 37 + 40 + 16 + 14 = 127` units and `37000 + 48063 + 25960 + 232000 + 44800 = ₹3,87,823.00`, and confirmed zero SKUs from any other supplier appear.

---

## Sample 3: Slide Presentation Outline (AI-13 Project Demo)
1. **Slide 1 — Title & Problem:** Inventory stockout challenges and manual reorder errors.
2. **Slide 2 — Solution Architecture:** Pandas for deterministic math + Groq (`llama-3.3-70b-versatile`) for prose only.
3. **Slide 3 — Validation & Edge Cases:** Handling empty CSVs, negative stock (`DATA ERROR`), and zero sales (`No current demand`).
4. **Slide 4 — Calculation Engine:** Days remaining, urgency tiers, and configurable 3-day safety buffer.
5. **Slide 5 — Live Dashboard & AI Workflow:** Glassmorphism UI, Plotly charts, and supplier-isolated JSON email drafts.
6. **Slide 6 — Testing & Responsible AI:** 21 pytest cases, prompt V1→V2 separation, and human-in-the-loop safeguards.

- **Verification Note:** Verified that every metric, model name (`llama-3.3-70b-versatile`), and test count (`21`) in the outline matches the actual codebase and `documentation/test-log.md`.
