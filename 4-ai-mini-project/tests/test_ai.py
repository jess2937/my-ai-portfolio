"""Tests for Groq AI service validation, supplier isolation, error handling, and fallbacks."""

from __future__ import annotations

import json
from types import SimpleNamespace

from core.inventory import analyze_inventory_source
from services.groq_service import (
    GroqInventoryAdvisor,
    inject_and_verify_supplier_numbers,
    parse_and_validate_email_json,
)


def _mock_groq_client(content: str | None = None, raise_exc: Exception | None = None):
    """Create a minimal mock matching Groq's client.chat.completions.create interface."""

    class _Completions:
        def create(self, **kwargs):  # noqa: ANN003
            if raise_exc is not None:
                raise raise_exc
            msg = SimpleNamespace(content=content)
            choice = SimpleNamespace(message=msg)
            return SimpleNamespace(choices=[choice])

    return SimpleNamespace(chat=SimpleNamespace(completions=_Completions()))


def test_tc14_missing_api_key_uses_labeled_fallback(monkeypatch) -> None:
    """TC-14: Missing GROQ_API_KEY returns clearly labeled deterministic fallback without crashing."""
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    advisor = GroqInventoryAdvisor(api_key="")

    csv_bytes = (
        b"sku,product_name,supplier,stock_on_hand,avg_daily_sales,lead_time_days,unit_cost\n"
        b"SKU-1,Mouse,Apex,2,2.0,5,500\n"
    )
    analysis = analyze_inventory_source(csv_bytes, safety_stock_days=3)
    assert analysis.kpis is not None

    summary = advisor.generate_priority_summary(
        analysis.kpis,
        analysis.supplier_groups,
        analysis.supplier_groups["Apex"]["items"],
    )
    assert summary.success is False
    assert summary.source == "deterministic_fallback"
    assert "not configured" in summary.error_message.lower()
    assert "Deterministic Template Fallback" in summary.summary_text

    draft = advisor.generate_supplier_email(analysis.supplier_groups["Apex"])
    assert draft.source == "deterministic_fallback"
    assert draft.verified_against_pandas is True
    assert "SKU-1" in draft.body
    assert "Order Qty: 14 units" in draft.body


def test_tc15_invalid_ai_json_and_missing_fields_handling() -> None:
    """TC-15: Malformed JSON, missing keys, and supplier mismatch are rejected safely."""
    parsed, err = parse_and_validate_email_json("not json at all", "Apex")
    assert parsed is None
    assert "not valid json" in err.lower()

    parsed2, err2 = parse_and_validate_email_json(
        json.dumps({"supplier": "Apex", "subject": "Hi"}), "Apex"
    )
    assert parsed2 is None
    assert "body" in err2.lower()

    parsed3, err3 = parse_and_validate_email_json(
        json.dumps({"supplier": "Wrong Supplier", "subject": "Hi", "body": "Body"}),
        "Apex",
    )
    assert parsed3 is None
    assert "mismatch" in err3.lower()


def test_tc16_ai_api_failure_falls_back_cleanly() -> None:
    """TC-16: Network/API exception during Groq call triggers labeled fallback with error message."""
    csv_bytes = (
        b"sku,product_name,supplier,stock_on_hand,avg_daily_sales,lead_time_days,unit_cost\n"
        b"SKU-1,Mouse,Apex,2,2.0,5,500\n"
    )
    analysis = analyze_inventory_source(csv_bytes, safety_stock_days=3)
    failing_client = _mock_groq_client(raise_exc=RuntimeError("Simulated Groq timeout"))
    advisor = GroqInventoryAdvisor(api_key="dummy-test-key", client=failing_client)

    draft = advisor.generate_supplier_email(analysis.supplier_groups["Apex"])
    assert draft.source == "deterministic_fallback"
    assert "Simulated Groq timeout" in draft.error_message
    assert draft.verified_against_pandas is True


def test_tc17_valid_ai_json_injects_exact_pandas_figures_and_isolates_suppliers() -> None:
    """TC-17: Valid mocked Groq JSON receives exact Pandas numbers and detects cross-supplier leaks."""
    csv_bytes = (
        b"sku,product_name,supplier,stock_on_hand,avg_daily_sales,lead_time_days,unit_cost\n"
        b"SKU-A1,Mouse,Apex,2,2.0,5,500\n"
        b"SKU-B1,Paper,Bharat,2,2.0,5,200\n"
    )
    analysis = analyze_inventory_source(csv_bytes, safety_stock_days=3)
    apex_grp = analysis.supplier_groups["Apex"]

    mock_json = json.dumps(
        {
            "supplier": "Apex",
            "subject": "Purchase Request - Inventory Replenishment (Apex)",
            "body": "Dear Apex Team,\n\nPlease fulfill:\n{{ORDER_TABLE}}\nRegards,\nProcurement",
        }
    )
    advisor = GroqInventoryAdvisor(
        api_key="dummy-test-key", client=_mock_groq_client(content=mock_json)
    )
    draft = advisor.generate_supplier_email(
        apex_grp, other_supplier_skus={"SKU-B1"}
    )
    assert draft.source == "groq_api"
    assert draft.verified_against_pandas is True
    assert "SKU-A1" in draft.body
    assert "Order Qty: 14 units" in draft.body
    assert "₹7,000.00" in draft.body
    assert "SKU-B1" not in draft.body

    # Also verify cross-supplier leak detection triggers verified=False
    _, verified_leak, notes = inject_and_verify_supplier_numbers(
        "Hello, also include SKU-B1 please.\n{{ORDER_TABLE}}",
        apex_grp,
        other_supplier_skus={"SKU-B1"},
    )
    assert verified_leak is False
    assert any("leak" in n.lower() for n in notes)
