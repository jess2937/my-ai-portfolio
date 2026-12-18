# Sample Input & Output — Inventory Reorder Advisor (AI-13)

All outputs below were generated directly by running `core/inventory.py` and `services/groq_service.py` on `data/inventory.csv` with the default `safety_stock_days = 3`.

---

## 1. Sample Input (`data/inventory.csv` — Excerpt for `Apex Electronics Pvt Ltd`)

```csv
sku,product_name,supplier,stock_on_hand,avg_daily_sales,lead_time_days,unit_cost
SKU-1001,Wireless Optical Mouse M220,Apex Electronics Pvt Ltd,12,6.5,5,649.00
SKU-1002,USB-C 65W Fast Charger,Apex Electronics Pvt Ltd,8,5.0,6,1299.00
SKU-1004,27-inch IPS LED Monitor,Apex Electronics Pvt Ltd,4,1.5,10,14500.00
SKU-1006,Bluetooth Noise Cancelling Headset,Apex Electronics Pvt Ltd,14,2.8,7,3200.00
SKU-1009,1080p Full HD Webcam,Apex Electronics Pvt Ltd,0,2.2,6,1850.00
SKU-1012,Ergonomic Vertical Mouse Pro,Apex Electronics Pvt Ltd,19,0.0,6,1450.00
```

---

## 2. Pandas-Calculated Dataset Summary (`data/inventory.csv`, 75 SKUs)

- **Total SKUs:** 75 (75 valid, 0 data errors)
- **Products Requiring Reorder:** 30 (`9` CRITICAL, `21` HIGH)
- **Healthy (`NORMAL`) Items:** 43
- **Zero-Demand (`MANUAL REVIEW`) Items:** 2 (`SKU-1012`, `SKU-1036` — displayed as `"No current demand"`, not auto-reordered)
- **Suppliers Requiring Purchase Requests:** 6
- **Total Reorder Units:** 1,044
- **Total Estimated Reorder Expenditure:** `₹7,18,482.00`
- **Average Days Remaining (positive-demand items):** `10.1 days`

---

## 3. Sample Supplier Group JSON (`Apex Electronics Pvt Ltd`)

```json
{
  "supplier": "Apex Electronics Pvt Ltd",
  "item_count": 5,
  "critical_count": 4,
  "total_reorder_units": 127,
  "total_estimated_cost": 387823.0,
  "max_lead_time_days": 10,
  "items": [
    {
      "sku": "SKU-1009",
      "product_name": "1080p Full HD Webcam",
      "stock_on_hand": 0.0,
      "avg_daily_sales": 2.2,
      "days_of_stock_remaining": 0.0,
      "lead_time_days": 6,
      "reorder_quantity": 20,
      "unit_cost": 1850.0,
      "estimated_reorder_cost": 37000.0,
      "urgency": "CRITICAL"
    },
    {
      "sku": "SKU-1002",
      "product_name": "USB-C 65W Fast Charger",
      "stock_on_hand": 8.0,
      "avg_daily_sales": 5.0,
      "days_of_stock_remaining": 1.6,
      "lead_time_days": 6,
      "reorder_quantity": 37,
      "unit_cost": 1299.0,
      "estimated_reorder_cost": 48063.0,
      "urgency": "CRITICAL"
    },
    {
      "sku": "SKU-1001",
      "product_name": "Wireless Optical Mouse M220",
      "stock_on_hand": 12.0,
      "avg_daily_sales": 6.5,
      "days_of_stock_remaining": 1.8,
      "lead_time_days": 5,
      "reorder_quantity": 40,
      "unit_cost": 649.0,
      "estimated_reorder_cost": 25960.0,
      "urgency": "CRITICAL"
    },
    {
      "sku": "SKU-1004",
      "product_name": "27-inch IPS LED Monitor",
      "stock_on_hand": 4.0,
      "avg_daily_sales": 1.5,
      "days_of_stock_remaining": 2.7,
      "lead_time_days": 10,
      "reorder_quantity": 16,
      "unit_cost": 14500.0,
      "estimated_reorder_cost": 232000.0,
      "urgency": "CRITICAL"
    },
    {
      "sku": "SKU-1006",
      "product_name": "Bluetooth Noise Cancelling Headset",
      "stock_on_hand": 14.0,
      "avg_daily_sales": 2.8,
      "days_of_stock_remaining": 5.0,
      "lead_time_days": 7,
      "reorder_quantity": 14,
      "unit_cost": 3200.0,
      "estimated_reorder_cost": 44800.0,
      "urgency": "HIGH"
    }
  ]
}
```

---

## 4. Sample Output Email Draft (Deterministic Template Fallback Capture)

> Note: Captured offline without a live `GROQ_API_KEY`. When `GROQ_API_KEY` is configured, Groq (`llama-3.3-70b-versatile`) writes the greeting, context, and closing wording while Python injects the exact `VERIFIED ORDER SCHEDULE` block below.

```text
Subject: Purchase Request - Inventory Replenishment (Apex Electronics Pvt Ltd)

Dear Apex Electronics Pvt Ltd Sales & Dispatch Team,

We are preparing a replenishment order for 5 inventory item(s) currently below our lead-time stock threshold (up to 10 days lead time).

VERIFIED ORDER SCHEDULE (Calculated by Python/Pandas):
--------------------------------------------------------------------------
1. [SKU-1009] 1080p Full HD Webcam | Urgency: CRITICAL | Order Qty: 20 units | Unit Cost: ₹1,850.00 | Line Total: ₹37,000.00 | Lead Time: 6d
2. [SKU-1002] USB-C 65W Fast Charger | Urgency: CRITICAL | Order Qty: 37 units | Unit Cost: ₹1,299.00 | Line Total: ₹48,063.00 | Lead Time: 6d
3. [SKU-1001] Wireless Optical Mouse M220 | Urgency: CRITICAL | Order Qty: 40 units | Unit Cost: ₹649.00 | Line Total: ₹25,960.00 | Lead Time: 5d
4. [SKU-1004] 27-inch IPS LED Monitor | Urgency: CRITICAL | Order Qty: 16 units | Unit Cost: ₹14,500.00 | Line Total: ₹2,32,000.00 | Lead Time: 10d
5. [SKU-1006] Bluetooth Noise Cancelling Headset | Urgency: HIGH | Order Qty: 14 units | Unit Cost: ₹3,200.00 | Line Total: ₹44,800.00 | Lead Time: 7d
--------------------------------------------------------------------------
Total Line Items: 5 | Total Units: 127 | Total Estimated Cost: ₹3,87,823.00

Please confirm stock availability, expected dispatch schedule, and proforma invoice details at your earliest convenience.

Regards,
Store Procurement Team
[DRAFT — DETERMINISTIC TEMPLATE FALLBACK — REQUIRES HUMAN REVIEW]
```
