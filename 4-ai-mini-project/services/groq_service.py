"""Groq API client, prompt loading, strict JSON validation, and deterministic fallbacks."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional

from groq import (
    APIConnectionError,
    APIError,
    APIStatusError,
    AuthenticationError,
    Groq,
    RateLimitError,
)

from components.styling import format_inr
from config.settings import PROMPTS_DIR, get_groq_api_key, get_groq_model
from core.calculations import InventoryKPIs


@dataclass
class PrioritySummaryResult:
    """Result container for AI Priority Summary generation."""

    success: bool
    summary_text: str
    source: str  # "groq_api" | "deterministic_fallback" | "error"
    model_used: str
    error_message: str = ""


@dataclass
class SupplierEmailDraft:
    """Validated supplier purchase request email draft."""

    supplier: str
    subject: str
    body: str
    source: str  # "groq_api" | "deterministic_fallback"
    model_used: str
    verified_against_pandas: bool
    is_draft: bool = True
    error_message: str = ""
    line_item_count: int = 0
    total_units: int = 0
    total_cost_inr: float = 0.0
    verification_notes: list[str] = field(default_factory=list)


def load_prompt_template(filename: str) -> str:
    """Load a prompt template from the prompts/ directory."""
    path = Path(PROMPTS_DIR) / filename
    if not path.exists():
        raise FileNotFoundError(f"Prompt template not found: {path}")
    return path.read_text(encoding="utf-8")


def _strip_code_fences(raw_text: str) -> str:
    """Extract JSON content if wrapped in markdown code fences."""
    cleaned = raw_text.strip()
    fence_match = re.search(r"```(?:json)?\s*(\{.*\})\s*```", cleaned, flags=re.DOTALL)
    if fence_match:
        return fence_match.group(1).strip()
    return cleaned


def parse_and_validate_email_json(
    raw_response: str,
    expected_supplier: str,
) -> tuple[Optional[dict[str, str]], str]:
    """
    Parse and validate Groq email JSON against required fields:
    {"supplier": str, "subject": str, "body": str}.
    Returns (parsed_dict, error_message).
    """
    if not raw_response or not raw_response.strip():
        return None, "AI returned an empty response."

    cleaned = _strip_code_fences(raw_response)
    try:
        payload = json.loads(cleaned)
    except json.JSONDecodeError:
        # Attempt to locate outermost JSON object if extra prose surrounded it
        brace_match = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
        if not brace_match:
            return None, "AI output was not valid JSON."
        try:
            payload = json.loads(brace_match.group(0))
        except json.JSONDecodeError as exc:
            return None, f"AI returned malformed JSON: {exc}"

    if not isinstance(payload, dict):
        return None, "AI JSON output must be a JSON object."

    required_keys = ("supplier", "subject", "body")
    missing = [k for k in required_keys if k not in payload]
    if missing:
        return None, f"AI JSON response missing required field(s): {', '.join(missing)}."

    supplier_val = str(payload.get("supplier", "")).strip()
    subject_val = str(payload.get("subject", "")).strip()
    body_val = str(payload.get("body", "")).strip()

    if not subject_val:
        return None, "AI JSON response contained an empty 'subject' field."
    if not body_val:
        return None, "AI JSON response contained an empty 'body' field."

    # Enforce expected supplier identity regardless of minor casing differences
    if supplier_val and supplier_val.lower() != expected_supplier.lower():
        return (
            None,
            f"AI supplier mismatch: expected '{expected_supplier}', got '{supplier_val}'.",
        )

    return {
        "supplier": expected_supplier,
        "subject": subject_val,
        "body": body_val,
    }, ""


def build_verified_order_schedule(supplier_group: dict[str, Any]) -> str:
    """
    Deterministically build the itemized purchase order table and totals
    exclusively from Pandas-calculated values.
    """
    lines = [
        "VERIFIED ORDER SCHEDULE (Calculated by Python/Pandas):",
        "-" * 74,
    ]
    for idx, item in enumerate(supplier_group["items"], start=1):
        lines.append(
            f"{idx}. [{item['sku']}] {item['product_name']} | "
            f"Urgency: {item['urgency']} | "
            f"Order Qty: {item['reorder_quantity']} units | "
            f"Unit Cost: {format_inr(item['unit_cost'])} | "
            f"Line Total: {format_inr(item['estimated_reorder_cost'])} | "
            f"Lead Time: {item['lead_time_days']}d"
        )
    lines.append("-" * 74)
    lines.append(
        f"Total Line Items: {supplier_group['item_count']} | "
        f"Total Units: {supplier_group['total_reorder_units']} | "
        f"Total Estimated Cost: {format_inr(supplier_group['total_estimated_cost'])}"
    )
    return "\n".join(lines)


def inject_and_verify_supplier_numbers(
    ai_body: str,
    supplier_group: dict[str, Any],
    other_supplier_skus: Optional[set[str]] = None,
) -> tuple[str, bool, list[str]]:
    """
    Insert Pandas-calculated order schedule into AI email wording and verify
    that exact SKUs, quantities, costs, and totals are present without cross-supplier leaks.
    """
    schedule_block = build_verified_order_schedule(supplier_group)
    if "{{ORDER_TABLE}}" in ai_body:
        final_body = ai_body.replace("{{ORDER_TABLE}}", f"\n{schedule_block}\n")
    else:
        final_body = f"{ai_body.rstrip()}\n\n{schedule_block}"

    notes: list[str] = []
    verified = True

    # Verify every expected SKU, exact reorder quantity, and formatted total appears in final_body
    for item in supplier_group["items"]:
        if item["sku"] not in final_body:
            verified = False
            notes.append(f"Missing SKU {item['sku']} in final email body.")
        if f"Order Qty: {item['reorder_quantity']} units" not in final_body:
            verified = False
            notes.append(f"Missing exact reorder quantity for {item['sku']}.")

    expected_total_str = format_inr(supplier_group["total_estimated_cost"])
    if expected_total_str not in final_body:
        verified = False
        notes.append("Missing verified total estimated cost.")

    # Responsible AI check: confirm no other supplier's SKUs leaked into this draft
    if other_supplier_skus:
        leaked = [sku for sku in other_supplier_skus if sku and sku in final_body]
        if leaked:
            verified = False
            notes.append(
                f"Cross-supplier SKU leak detected: {', '.join(sorted(leaked))}"
            )

    if verified:
        notes.append(
            "All SKUs, reorder quantities, unit costs, and totals verified against Pandas."
        )
        notes.append("Supplier isolation check passed (no foreign SKUs present).")

    return final_body, verified, notes


def build_priority_summary_payload(
    kpis: InventoryKPIs,
    supplier_groups: dict[str, dict[str, Any]],
    top_urgent_items: list[dict[str, Any]],
) -> dict[str, Any]:
    """
    Construct minimal, pre-calculated summary JSON for Groq without sending the full CSV.
    """
    supplier_overview = [
        {
            "supplier": name,
            "items_to_reorder": grp["item_count"],
            "critical_items": grp["critical_count"],
            "total_units": grp["total_reorder_units"],
            "total_cost_inr": grp["total_estimated_cost"],
            "max_lead_time_days": grp["max_lead_time_days"],
        }
        for name, grp in supplier_groups.items()
    ]

    return {
        "kpis": {
            "total_skus": kpis.total_skus,
            "valid_skus": kpis.valid_skus,
            "data_error_count": kpis.data_error_count,
            "manual_review_zero_demand_count": kpis.manual_review_count,
            "products_requiring_reorder": kpis.products_requiring_reorder,
            "critical_count": kpis.critical_count,
            "high_count": kpis.high_count,
            "suppliers_requiring_requests": kpis.suppliers_requiring_requests,
            "total_reorder_units": kpis.total_reorder_units,
            "total_estimated_reorder_cost_inr": kpis.total_estimated_reorder_cost,
            "safety_stock_buffer_days": kpis.safety_stock_days,
        },
        "suppliers_needing_orders": supplier_overview,
        "top_urgent_products": top_urgent_items[:15],
    }


def _classify_groq_exception(exc: Exception) -> str:
    """Translate Groq SDK exceptions into clear user-facing error messages."""
    if isinstance(exc, AuthenticationError):
        return "Groq API authentication failed. Please verify GROQ_API_KEY in .env or Streamlit Secrets."
    if isinstance(exc, RateLimitError):
        return "Groq API rate limit reached. Please wait briefly and try again, or review the deterministic fallback."
    if isinstance(exc, APIConnectionError):
        return "Unable to reach Groq API due to a network/connection error."
    if isinstance(exc, APIStatusError):
        status = getattr(exc, "status_code", "unknown")
        return f"Groq API returned HTTP status {status}. Check model availability or quota."
    if isinstance(exc, APIError):
        return f"Groq API error: {exc}"
    return f"Unexpected AI service error: {exc}"


def build_deterministic_priority_fallback(
    kpis: InventoryKPIs,
    supplier_groups: dict[str, dict[str, Any]],
    top_urgent_items: list[dict[str, Any]],
) -> str:
    """Template-based deterministic summary used ONLY when Groq API fails or is unconfigured."""
    lines = [
        "**[Deterministic Template Fallback — Not AI-Generated]**",
        "",
        f"- **Inventory Snapshot:** {kpis.products_requiring_reorder} of {kpis.valid_skus} valid SKUs "
        f"require reordering ({kpis.critical_count} CRITICAL, {kpis.high_count} HIGH), "
        f"totaling **{kpis.total_reorder_units:,} units** and **{format_inr(kpis.total_estimated_reorder_cost)}**.",
    ]
    if kpis.manual_review_count > 0:
        lines.append(
            f"- **Manual Review Items:** {kpis.manual_review_count} SKU(s) have zero daily sales "
            "and require manual review before ordering."
        )
    if kpis.data_error_count > 0:
        lines.append(
            f"- **Data Quality Alert:** {kpis.data_error_count} record(s) have validation errors "
            "(e.g., negative stock) and were excluded from reorder recommendations."
        )
    if top_urgent_items:
        lines.append("")
        lines.append("**Top Immediate Attention Items:**")
        for item in top_urgent_items[:5]:
            lines.append(
                f"- `{item['sku']}` ({item['product_name']}) — {item['urgency']} | "
                f"{item['days_of_stock_remaining']}d left vs {item['lead_time_days']}d lead time | "
                f"Order {item['reorder_quantity']} units ({format_inr(item['estimated_reorder_cost'])})"
            )
    if supplier_groups:
        lines.append("")
        lines.append("**Suppliers Requiring Purchase Requests:**")
        for name, grp in supplier_groups.items():
            lines.append(
                f"- **{name}:** {grp['item_count']} item(s), {grp['total_reorder_units']} units, "
                f"{format_inr(grp['total_estimated_cost'])}"
            )
    return "\n".join(lines)


def build_deterministic_email_fallback(
    supplier_group: dict[str, Any],
    error_reason: str = "",
) -> SupplierEmailDraft:
    """Deterministic purchase request draft used when Groq API is unavailable or returns invalid output."""
    supplier = supplier_group["supplier"]
    schedule_block = build_verified_order_schedule(supplier_group)
    subject = f"Purchase Request - Inventory Replenishment ({supplier})"
    body = (
        f"Dear {supplier} Sales & Dispatch Team,\n\n"
        f"We are preparing a replenishment order for {supplier_group['item_count']} inventory item(s) "
        f"currently below our lead-time stock threshold (up to {supplier_group['max_lead_time_days']} days lead time).\n\n"
        f"{schedule_block}\n\n"
        "Please confirm stock availability, expected dispatch schedule, and proforma invoice details at your earliest convenience.\n\n"
        "Regards,\n"
        "Store Procurement Team\n"
        "[DRAFT — DETERMINISTIC TEMPLATE FALLBACK — REQUIRES HUMAN REVIEW]"
    )
    return SupplierEmailDraft(
        supplier=supplier,
        subject=subject,
        body=body,
        source="deterministic_fallback",
        model_used="none (template fallback)",
        verified_against_pandas=True,
        is_draft=True,
        error_message=error_reason,
        line_item_count=supplier_group["item_count"],
        total_units=supplier_group["total_reorder_units"],
        total_cost_inr=supplier_group["total_estimated_cost"],
        verification_notes=[
            "Generated using deterministic Python template fallback.",
            "All quantities and INR totals match Pandas calculations.",
        ],
    )


class GroqInventoryAdvisor:
    """Service wrapper for Groq priority summary and supplier email draft generation."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        model_name: Optional[str] = None,
        client: Optional[Any] = None,
    ) -> None:
        self.api_key = api_key if api_key is not None else get_groq_api_key()
        self.model_name = model_name or get_groq_model()
        self._client = client

    @property
    def is_configured(self) -> bool:
        return bool(self.api_key) or self._client is not None

    def _get_client(self) -> Any:
        if self._client is not None:
            return self._client
        if not self.api_key:
            raise ValueError(
                "GROQ_API_KEY is not configured. Add it to .env locally or Streamlit Secrets in deployment."
            )
        self._client = Groq(api_key=self.api_key, timeout=30.0)
        return self._client

    def generate_priority_summary(
        self,
        kpis: InventoryKPIs,
        supplier_groups: dict[str, dict[str, Any]],
        top_urgent_items: list[dict[str, Any]],
    ) -> PrioritySummaryResult:
        """Generate an executive priority summary from pre-calculated KPIs via Groq."""
        if kpis.products_requiring_reorder == 0:
            return PrioritySummaryResult(
                success=True,
                summary_text=(
                    "No products currently have days of stock remaining below their supplier lead time. "
                    "No urgent replenishment orders are required at this safety buffer."
                ),
                source="deterministic_fallback",
                model_used=self.model_name,
            )

        payload = build_priority_summary_payload(kpis, supplier_groups, top_urgent_items)

        if not self.is_configured:
            err = (
                "GROQ_API_KEY is not configured. Set it in .env (local) or "
                "Streamlit Secrets (cloud) to enable live Groq AI generation."
            )
            return PrioritySummaryResult(
                success=False,
                summary_text=build_deterministic_priority_fallback(
                    kpis, supplier_groups, top_urgent_items
                ),
                source="deterministic_fallback",
                model_used=self.model_name,
                error_message=err,
            )

        try:
            template = load_prompt_template("priority_summary.txt")
            prompt = template.format(
                summary_payload_json=json.dumps(payload, indent=2)
            )
            client = self._get_client()
            response = client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are a concise, factual retail inventory advisor. "
                            "Never compute or modify numbers; rely strictly on the provided JSON."
                        ),
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=0.2,
                max_tokens=700,
            )
            content = ""
            if response and getattr(response, "choices", None):
                content = (response.choices[0].message.content or "").strip()

            if not content:
                return PrioritySummaryResult(
                    success=False,
                    summary_text=build_deterministic_priority_fallback(
                        kpis, supplier_groups, top_urgent_items
                    ),
                    source="deterministic_fallback",
                    model_used=self.model_name,
                    error_message="Groq returned an empty priority summary response.",
                )

            return PrioritySummaryResult(
                success=True,
                summary_text=content,
                source="groq_api",
                model_used=self.model_name,
            )
        except Exception as exc:
            err = _classify_groq_exception(exc)
            return PrioritySummaryResult(
                success=False,
                summary_text=build_deterministic_priority_fallback(
                    kpis, supplier_groups, top_urgent_items
                ),
                source="deterministic_fallback",
                model_used=self.model_name,
                error_message=err,
            )

    def generate_supplier_email(
        self,
        supplier_group: dict[str, Any],
        other_supplier_skus: Optional[set[str]] = None,
        prompt_template_name: str = "supplier_email.txt",
    ) -> SupplierEmailDraft:
        """
        Generate a supplier-specific purchase request draft via Groq JSON mode,
        then insert and verify exact Pandas-calculated quantities and INR totals.
        """
        supplier_name = supplier_group["supplier"]

        if not self.is_configured:
            err = (
                "GROQ_API_KEY is not configured. Showing clearly labeled deterministic template fallback."
            )
            return build_deterministic_email_fallback(supplier_group, error_reason=err)

        # Send ONLY minimal read-only item context for this single supplier
        minimal_items = [
            {
                "sku": item["sku"],
                "product_name": item["product_name"],
                "urgency": item["urgency"],
                "days_of_stock_remaining": item["days_of_stock_remaining"],
                "lead_time_days": item["lead_time_days"],
                "reorder_quantity": item["reorder_quantity"],
            }
            for item in supplier_group["items"]
        ]

        try:
            template = load_prompt_template(prompt_template_name)
            if prompt_template_name == "improvement_v1.txt":
                items_summary = "\n".join(
                    f"- {it['sku']} | {it['product_name']} | Qty: {it['reorder_quantity']} | "
                    f"Unit Cost: {format_inr(it['unit_cost'])} | Total: {format_inr(it['estimated_reorder_cost'])}"
                    for it in supplier_group["items"]
                )
                prompt = template.format(
                    supplier_name=supplier_name,
                    items_summary=items_summary,
                )
            else:
                prompt = template.format(
                    supplier_name=supplier_name,
                    item_count=supplier_group["item_count"],
                    critical_count=supplier_group["critical_count"],
                    max_lead_time_days=supplier_group["max_lead_time_days"],
                    items_context_json=json.dumps(minimal_items, indent=2),
                )

            client = self._get_client()
            response = client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are a procurement email assistant. Output valid JSON only "
                            "matching the schema {\"supplier\": ..., \"subject\": ..., \"body\": ...}. "
                            "Never alter numbers or mention other suppliers."
                        ),
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=0.2,
                max_tokens=700,
                response_format={"type": "json_object"},
            )

            raw_content = ""
            if response and getattr(response, "choices", None):
                raw_content = (response.choices[0].message.content or "").strip()

            parsed, validation_err = parse_and_validate_email_json(
                raw_content, expected_supplier=supplier_name
            )
            if parsed is None:
                return build_deterministic_email_fallback(
                    supplier_group, error_reason=validation_err
                )

            final_body, verified, notes = inject_and_verify_supplier_numbers(
                ai_body=parsed["body"],
                supplier_group=supplier_group,
                other_supplier_skus=other_supplier_skus,
            )

            return SupplierEmailDraft(
                supplier=supplier_name,
                subject=parsed["subject"],
                body=final_body,
                source="groq_api",
                model_used=self.model_name,
                verified_against_pandas=verified,
                is_draft=True,
                error_message="",
                line_item_count=supplier_group["item_count"],
                total_units=supplier_group["total_reorder_units"],
                total_cost_inr=supplier_group["total_estimated_cost"],
                verification_notes=notes,
            )
        except Exception as exc:
            err = _classify_groq_exception(exc)
            return build_deterministic_email_fallback(supplier_group, error_reason=err)
