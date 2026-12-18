"""Inventory Reorder Advisor (AI-13) — Main Streamlit Application."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime
from typing import Any

import pandas as pd
import streamlit as st

from components.charts import (
    chart_stock_distribution,
    chart_supplier_expenditure,
    chart_supplier_reorder_quantities,
    chart_top_urgent_products,
    chart_urgency_distribution,
)
from components.styling import (
    format_inr,
    inject_glassmorphism_css,
    render_glass_panel,
    render_hero_banner,
    render_kpi_cards,
    style_inventory_table,
)
from config.settings import (
    APP_TITLE,
    DEFAULT_SAFETY_STOCK_DAYS,
    MAX_SAFETY_STOCK_DAYS,
    MIN_SAFETY_STOCK_DAYS,
    SAMPLE_CSV_PATH,
    SUPPORTED_GROQ_MODELS,
    get_groq_api_key,
    get_groq_model,
)
from core.inventory import (
    InventoryAnalysis,
    analyze_inventory_source,
    filter_inventory_df,
    recalculate_from_validated,
)
from services.groq_service import GroqInventoryAdvisor

st.set_page_config(
    page_title=APP_TITLE,
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_glassmorphism_css()


def _init_session_state() -> None:
    """Initialize required Streamlit session state keys."""
    defaults: dict[str, Any] = {
        "safety_stock_days": DEFAULT_SAFETY_STOCK_DAYS,
        "dataset_name": None,
        "dataset_bytes": None,
        "dataset_hash": None,
        "analysis": None,
        "last_analysis_time": None,
        "ai_summary_result": None,
        "supplier_email_drafts": {},
        "selected_model": get_groq_model(),
        "reset_counter": 0,
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


def _clear_ai_cache() -> None:
    """Clear stale AI summaries and supplier email drafts."""
    st.session_state["ai_summary_result"] = None
    st.session_state["supplier_email_drafts"] = {}


def _load_dataset_bytes(raw_bytes: bytes, source_name: str) -> None:
    """Validate and analyze a CSV byte payload, updating session state."""
    new_hash = hashlib.sha256(raw_bytes).hexdigest()
    dataset_changed = new_hash != st.session_state.get("dataset_hash")

    st.session_state["dataset_bytes"] = raw_bytes
    st.session_state["dataset_name"] = source_name
    st.session_state["dataset_hash"] = new_hash

    analysis = analyze_inventory_source(
        raw_bytes, safety_stock_days=int(st.session_state["safety_stock_days"])
    )
    st.session_state["analysis"] = analysis
    st.session_state["last_analysis_time"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    if dataset_changed:
        _clear_ai_cache()


def _load_sample_dataset() -> None:
    """Load the built-in synthetic sample dataset from data/inventory.csv."""
    if SAMPLE_CSV_PATH.exists():
        _load_dataset_bytes(SAMPLE_CSV_PATH.read_bytes(), "data/inventory.csv (Sample)")


def _reset_all() -> None:
    """Reset uploaded dataset, filters, and AI results back to clean initial state."""
    st.session_state["dataset_name"] = None
    st.session_state["dataset_bytes"] = None
    st.session_state["dataset_hash"] = None
    st.session_state["analysis"] = None
    st.session_state["last_analysis_time"] = None
    st.session_state["safety_stock_days"] = DEFAULT_SAFETY_STOCK_DAYS
    st.session_state["reset_counter"] = int(st.session_state.get("reset_counter", 0)) + 1
    _clear_ai_cache()


def _recalculate_current() -> None:
    """Recalculate metrics using current validated data and safety buffer."""
    analysis: InventoryAnalysis | None = st.session_state.get("analysis")
    if analysis is not None and not analysis.validation.is_fatal:
        updated = recalculate_from_validated(
            analysis.validation,
            safety_stock_days=int(st.session_state["safety_stock_days"]),
        )
        st.session_state["analysis"] = updated
        st.session_state["last_analysis_time"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        _clear_ai_cache()


def _render_validation_banners(analysis: InventoryAnalysis) -> None:
    """Show understandable validation errors or row-level data quality warnings."""
    val = analysis.validation
    if val.is_fatal:
        for err in val.fatal_errors:
            st.error(f"CSV Validation Error: {err}")
        return

    if val.warnings:
        st.warning(
            "Data Quality Notice — Invalid records are preserved for transparency and "
            "excluded from automated reorder recommendations:\n\n"
            + "\n".join(f"- {w}" for w in val.warnings)
        )
        if val.row_issues:
            with st.expander(
                f"Inspect {len(val.row_issues)} Flagged Data Quality Record(s)",
                expanded=False,
            ):
                st.dataframe(
                    pd.DataFrame(val.row_issues),
                    use_container_width=True,
                    hide_index=True,
                )


def _render_sidebar() -> str:
    """Render sidebar navigation, calculation controls, and AI configuration status."""
    with st.sidebar:
        st.markdown(
            """
            <div style="display:flex;align-items:center;gap:0.65rem;padding:0.4rem 0 0.8rem 0;">
                <div style="font-size:1.6rem;background:rgba(124,131,255,0.18);
                            border:1px solid rgba(124,131,255,0.4);border-radius:12px;
                            width:42px;height:42px;display:flex;align-items:center;justify-content:center;">
                    📦
                </div>
                <div>
                    <div style="font-weight:800;font-size:1.05rem;color:#F8FAFC;line-height:1.15;">
                        Reorder Advisor
                    </div>
                    <div style="font-size:0.75rem;color:#94A3B8;">
                        AI-13 · Replenishment Suite
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        page = st.radio(
            "Navigation",
            options=[
                "Dashboard",
                "Inventory",
                "Reorder Analysis",
                "AI Purchase Requests",
                "Reports & Downloads",
                "About Project",
            ],
            label_visibility="collapsed",
        )

        st.divider()
        st.markdown("#### Replenishment Parameters")
        new_buffer = st.slider(
            "Safety Stock Buffer (Days)",
            min_value=MIN_SAFETY_STOCK_DAYS,
            max_value=MAX_SAFETY_STOCK_DAYS,
            value=int(st.session_state["safety_stock_days"]),
            help=(
                "Configurable application assumption (default: 3 days). "
                "Added to supplier lead time when calculating reorder quantity."
            ),
        )
        if new_buffer != st.session_state["safety_stock_days"]:
            st.session_state["safety_stock_days"] = new_buffer
            _recalculate_current()

        col_a, col_b = st.columns(2)
        with col_a:
            if st.button("🔄 Recalculate", use_container_width=True):
                _recalculate_current()
                st.toast("Inventory metrics recalculated.", icon="✅")
        with col_b:
            if st.button("🧹 Reset", use_container_width=True):
                _reset_all()
                st.rerun()

        st.divider()
        st.markdown("#### Groq AI Settings")
        model_options = list(SUPPORTED_GROQ_MODELS)
        current_model = st.session_state.get("selected_model", SUPPORTED_GROQ_MODELS[0])
        if current_model not in model_options:
            model_options.insert(0, current_model)

        selected_model = st.selectbox(
            "Groq Model",
            options=model_options,
            index=model_options.index(current_model),
            help="Configured Groq production model used for summary and email wording.",
        )
        if selected_model != st.session_state["selected_model"]:
            st.session_state["selected_model"] = selected_model
            _clear_ai_cache()

        api_present = get_groq_api_key() is not None
        if api_present:
            st.success("GROQ_API_KEY detected (via Secrets/.env)")
        else:
            st.info(
                "GROQ_API_KEY not configured. AI actions will use clearly labeled "
                "deterministic template fallbacks until a key is set."
            )

    return page


def _render_dashboard_page(analysis: InventoryAnalysis | None) -> None:
    """Render main Dashboard with CSV uploader, status, KPI cards, and Plotly charts."""
    col_upload, col_sample = st.columns([3, 1])
    with col_upload:
        uploaded_file = st.file_uploader(
            "Upload Inventory CSV (mandatory columns: sku, product_name, supplier, stock_on_hand, avg_daily_sales, lead_time_days, unit_cost)",
            type=["csv"],
            key=f"csv_uploader_{st.session_state['reset_counter']}",
        )
        if uploaded_file is not None:
            raw = uploaded_file.getvalue()
            file_hash = hashlib.sha256(raw).hexdigest()
            if file_hash != st.session_state.get("dataset_hash"):
                _load_dataset_bytes(raw, uploaded_file.name)
                analysis = st.session_state.get("analysis")

    with col_sample:
        st.markdown("<div style='height: 1.65rem;'></div>", unsafe_allow_html=True)
        if st.button("📂 Load Sample CSV (75 SKUs)", use_container_width=True):
            _load_sample_dataset()
            st.rerun()

    if analysis is None:
        render_glass_panel(
            "Get Started",
            "Upload your inventory CSV above or click <b>Load Sample CSV (75 SKUs)</b> "
            "to run validation, Pandas replenishment calculations, interactive charts, "
            "and supplier-wise Groq purchase request drafts.",
        )
        return

    _render_validation_banners(analysis)
    if analysis.validation.is_fatal or analysis.kpis is None:
        return

    render_kpi_cards(analysis.kpis)

    st.markdown("### Visual Analytics")
    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(
            chart_urgency_distribution(analysis.calculated_df),
            use_container_width=True,
        )
    with c2:
        st.plotly_chart(
            chart_stock_distribution(analysis.calculated_df),
            use_container_width=True,
        )

    c3, c4 = st.columns(2)
    with c3:
        st.plotly_chart(
            chart_supplier_reorder_quantities(analysis.calculated_df),
            use_container_width=True,
        )
    with c4:
        st.plotly_chart(
            chart_supplier_expenditure(analysis.calculated_df),
            use_container_width=True,
        )

    st.plotly_chart(
        chart_top_urgent_products(analysis.calculated_df),
        use_container_width=True,
    )


def _render_inventory_page(analysis: InventoryAnalysis | None) -> None:
    """Render searchable, filterable Inventory preview and validated CSV download."""
    if analysis is None or analysis.validation.is_fatal:
        st.info("Upload a valid inventory CSV or load the sample dataset on the Dashboard first.")
        return

    _render_validation_banners(analysis)
    df = analysis.calculated_df

    st.markdown("### Filter & Explore Inventory")
    f1, f2, f3, f4 = st.columns([2, 1.4, 1.4, 1.4])
    with f1:
        search_q = st.text_input(
            "Search SKU or Product Name",
            placeholder="e.g. SKU-1001 or Charger",
        )
    with f2:
        suppliers = sorted(df["supplier"].dropna().unique().tolist())
        selected_suppliers = st.multiselect("Supplier", options=suppliers)
    with f3:
        urgencies = ["CRITICAL", "HIGH", "NORMAL", "MANUAL REVIEW", "DATA ERROR"]
        present_urgencies = [u for u in urgencies if u in df["urgency"].unique()]
        selected_urgencies = st.multiselect("Urgency", options=present_urgencies)
    with f4:
        stock_filter = st.selectbox(
            "Stock Level",
            options=[
                "All",
                "Reorder Required",
                "Out of Stock (<= 0)",
                "Healthy Stock",
                "Zero Demand / Manual Review",
                "Data Errors",
            ],
        )

    filtered_df = filter_inventory_df(
        df,
        search_query=search_q,
        suppliers=selected_suppliers,
        urgencies=selected_urgencies,
        stock_filter=stock_filter,
    ).sort_values(by=["urgency_rank", "days_of_stock_remaining", "sku"], na_position="last")

    st.caption(f"Showing {len(filtered_df)} of {len(df)} total records.")
    st.dataframe(
        style_inventory_table(filtered_df),
        use_container_width=True,
        hide_index=True,
        height=480,
    )

    valid_only_df = df[df["is_valid_record"]].drop(
        columns=["is_valid_record", "validation_issue", "urgency_rank", "manual_review_required"],
        errors="ignore",
    )
    st.download_button(
        label="⬇️ Download Validated Inventory CSV",
        data=valid_only_df.to_csv(index=False).encode("utf-8"),
        file_name="validated_inventory.csv",
        mime="text/csv",
    )


def _render_reorder_analysis_page(analysis: InventoryAnalysis | None) -> None:
    """Render flagged reorder items, supplier grouping, and manual-review records."""
    if analysis is None or analysis.validation.is_fatal or analysis.kpis is None:
        st.info("Upload a valid inventory CSV or load the sample dataset on the Dashboard first.")
        return

    kpis = analysis.kpis
    df = analysis.calculated_df

    render_glass_panel(
        "Deterministic Calculation Rules (Pandas)",
        f"• <b>Days Remaining</b> = Stock on Hand ÷ Average Daily Sales (zero sales → <i>No current demand</i>)<br>"
        f"• <b>Reorder Flag</b> = Days Remaining &lt; Lead Time Days<br>"
        f"• <b>Reorder Quantity</b> = ceil(max(0, (Lead Time + <b>{kpis.safety_stock_days}d</b> safety buffer) × Avg Daily Sales − Stock on Hand))<br>"
        f"• <b>Urgency</b>: <b>CRITICAL</b> (stock ≤ 0 or days ≤ 0.5 × lead time), "
        f"<b>HIGH</b> (days &lt; lead time), <b>NORMAL</b> (days ≥ lead time)",
    )

    reorder_df = df[df["needs_reorder"]].sort_values(
        by=["urgency_rank", "days_of_stock_remaining", "sku"]
    )

    st.markdown(f"### Flagged Reorder Items ({len(reorder_df)} SKUs)")
    if reorder_df.empty:
        st.success("All valid positive-demand products currently meet or exceed lead-time stock coverage.")
    else:
        st.dataframe(
            style_inventory_table(reorder_df),
            use_container_width=True,
            hide_index=True,
        )

    st.markdown("### Supplier-wise Reorder Grouping")
    if not analysis.supplier_groups:
        st.info("No suppliers require purchase requests for the current dataset and buffer.")
    else:
        summary_rows = [
            {
                "Supplier": name,
                "Items to Reorder": grp["item_count"],
                "Critical Items": grp["critical_count"],
                "Total Units": grp["total_reorder_units"],
                "Max Lead Time (Days)": grp["max_lead_time_days"],
                "Estimated Cost (INR)": format_inr(grp["total_estimated_cost"]),
            }
            for name, grp in analysis.supplier_groups.items()
        ]
        st.dataframe(
            pd.DataFrame(summary_rows),
            use_container_width=True,
            hide_index=True,
        )

        for supplier_name, grp in analysis.supplier_groups.items():
            with st.expander(
                f"🏭 {supplier_name} — {grp['item_count']} item(s) | "
                f"{grp['total_reorder_units']} units | {format_inr(grp['total_estimated_cost'])}"
            ):
                st.dataframe(
                    pd.DataFrame(grp["items"]),
                    use_container_width=True,
                    hide_index=True,
                )

    manual_df = df[df["urgency"] == "MANUAL REVIEW"]
    error_df = df[~df["is_valid_record"]]
    if not manual_df.empty or not error_df.empty:
        st.markdown("### Manual Review & Data Quality Exceptions")
        if not manual_df.empty:
            with st.expander(
                f"🔎 Zero-Demand Items Requiring Manual Review ({len(manual_df)})"
            ):
                st.dataframe(
                    style_inventory_table(manual_df),
                    use_container_width=True,
                    hide_index=True,
                )
        if not error_df.empty:
            with st.expander(
                f"⚠️ Data Error Records Excluded from Reorders ({len(error_df)})"
            ):
                st.dataframe(
                    error_df[
                        ["sku", "product_name", "supplier", "stock_on_hand", "validation_issue"]
                    ],
                    use_container_width=True,
                    hide_index=True,
                )


def _render_ai_requests_page(analysis: InventoryAnalysis | None) -> None:
    """Render AI Priority Summary and Supplier-wise Purchase Request Drafts."""
    if analysis is None or analysis.validation.is_fatal or analysis.kpis is None:
        st.info("Upload a valid inventory CSV or load the sample dataset on the Dashboard first.")
        return

    render_glass_panel(
        "Responsible AI Safeguards",
        "• <b>Drafts Only:</b> Generated emails are drafts requiring store manager review and are never sent automatically.<br>"
        "• <b>Exact Math:</b> All quantities, unit costs, and INR totals are injected from Pandas — the LLM writes wording only.<br>"
        "• <b>Data Minimization & Isolation:</b> The full CSV is never sent to Groq; each supplier email receives only that supplier's flagged items.",
    )

    advisor = GroqInventoryAdvisor(model_name=st.session_state["selected_model"])
    kpis = analysis.kpis
    supplier_groups = analysis.supplier_groups

    top_urgent_df = analysis.calculated_df[analysis.calculated_df["needs_reorder"]].sort_values(
        by=["urgency_rank", "days_of_stock_remaining", "sku"]
    )
    top_urgent_items = [
        {
            "sku": str(r["sku"]),
            "product_name": str(r["product_name"]),
            "supplier": str(r["supplier"]),
            "urgency": str(r["urgency"]),
            "days_of_stock_remaining": round(float(r["days_of_stock_remaining"]), 1),
            "lead_time_days": int(round(float(r["lead_time_days"]))),
            "reorder_quantity": int(r["reorder_quantity"]),
            "estimated_reorder_cost": round(float(r["estimated_reorder_cost"]), 2),
        }
        for _, r in top_urgent_df.head(15).iterrows()
    ]

    col_btn1, col_btn2 = st.columns(2)
    with col_btn1:
        if st.button("✨ Generate AI Priority Summary", use_container_width=True):
            with st.spinner("Generating priority summary via Groq..."):
                summary_res = advisor.generate_priority_summary(
                    kpis=kpis,
                    supplier_groups=supplier_groups,
                    top_urgent_items=top_urgent_items,
                )
                st.session_state["ai_summary_result"] = summary_res

    with col_btn2:
        if st.button("✉️ Generate Supplier Purchase Emails", use_container_width=True):
            if not supplier_groups:
                st.info("No suppliers require reorder emails right now.")
            else:
                drafts = {}
                all_reorder_skus_by_supplier = {
                    sup: {item["sku"] for item in grp["items"]}
                    for sup, grp in supplier_groups.items()
                }
                with st.spinner(
                    f"Generating {len(supplier_groups)} supplier purchase request draft(s)..."
                ):
                    for sup_name, grp in supplier_groups.items():
                        other_skus: set[str] = set()
                        for other_sup, skus in all_reorder_skus_by_supplier.items():
                            if other_sup != sup_name:
                                other_skus.update(skus)
                        drafts[sup_name] = advisor.generate_supplier_email(
                            supplier_group=grp,
                            other_supplier_skus=other_skus,
                        )
                st.session_state["supplier_email_drafts"] = drafts

    # Render Priority Summary
    summary_res = st.session_state.get("ai_summary_result")
    if summary_res is not None:
        st.markdown("### Executive Priority Summary")
        if summary_res.error_message:
            st.warning(summary_res.error_message)
        if summary_res.source == "groq_api":
            st.caption(f"Source: Groq API (`{summary_res.model_used}`)")
        else:
            st.caption("Source: Deterministic Template Fallback (Not AI-generated)")
        st.markdown(summary_res.summary_text)

    # Render Supplier Emails
    drafts = st.session_state.get("supplier_email_drafts", {})
    if drafts:
        st.markdown(f"### Supplier Purchase Request Drafts ({len(drafts)} Suppliers)")
        for idx, (sup_name, draft) in enumerate(drafts.items(), start=1):
            source_label = (
                f"Groq AI ({draft.model_used})"
                if draft.source == "groq_api"
                else "Deterministic Fallback"
            )
            verified_label = "Pandas Verified" if draft.verified_against_pandas else "Check Required"
            with st.expander(
                f"📧 {sup_name} — {draft.line_item_count} items · "
                f"{draft.total_units} units · {format_inr(draft.total_cost_inr)} "
                f"[{source_label} | {verified_label}]",
                expanded=(idx == 1),
            ):
                if draft.error_message:
                    st.warning(draft.error_message)

                st.markdown(
                    '<span class="badge badge-draft">DRAFT — REQUIRES HUMAN REVIEW BEFORE SENDING</span>',
                    unsafe_allow_html=True,
                )
                st.markdown(f"**Subject:** `{draft.subject}`")

                copy_payload = f"Subject: {draft.subject}\n\n{draft.body}"
                st.markdown("**Copy-Ready Draft (click top-right copy icon):**")
                st.code(copy_payload, language="text")

                c_dl1, c_dl2 = st.columns(2)
                safe_name = sup_name.lower().replace(" ", "_").replace("&", "and")
                with c_dl1:
                    st.download_button(
                        label=f"⬇️ Download {sup_name} Draft (.txt)",
                        data=copy_payload.encode("utf-8"),
                        file_name=f"purchase_request_{safe_name}.txt",
                        mime="text/plain",
                        key=f"dl_txt_{idx}_{safe_name}",
                    )
                with c_dl2:
                    json_payload = json.dumps(
                        {
                            "supplier": draft.supplier,
                            "subject": draft.subject,
                            "body": draft.body,
                        },
                        indent=2,
                        ensure_ascii=False,
                    )
                    st.download_button(
                        label=f"⬇️ Download {sup_name} JSON",
                        data=json_payload.encode("utf-8"),
                        file_name=f"purchase_request_{safe_name}.json",
                        mime="application/json",
                        key=f"dl_json_{idx}_{safe_name}",
                    )

                with st.expander("Verification & Structured JSON Payload"):
                    for note in draft.verification_notes:
                        st.write(f"✓ {note}")
                    st.json(
                        {
                            "supplier": draft.supplier,
                            "subject": draft.subject,
                            "body": draft.body,
                        }
                    )


def _render_reports_page(analysis: InventoryAnalysis | None) -> None:
    """Render downloadable CSV and email draft bundle exports."""
    if analysis is None or analysis.validation.is_fatal:
        st.info("Upload a valid inventory CSV or load the sample dataset on the Dashboard first.")
        return

    st.markdown("### Export Reports & Drafts")
    c1, c2 = st.columns(2)

    with c1:
        render_glass_panel(
            "Flagged Reorder Report (CSV)",
            f"Contains <b>{len(analysis.reorder_export_df)}</b> SKU(s) requiring replenishment "
            "with exact Pandas-calculated reorder quantities, INR costs, and urgency levels.",
        )
        st.download_button(
            label="⬇️ Download Reorder List CSV",
            data=analysis.reorder_export_df.to_csv(index=False).encode("utf-8"),
            file_name="inventory_reorder_report.csv",
            mime="text/csv",
            use_container_width=True,
        )

    with c2:
        render_glass_panel(
            "Complete Calculated Inventory (CSV)",
            f"Contains all <b>{len(analysis.calculated_df)}</b> record(s) including urgency classifications, "
            "manual review items, and any flagged validation issues.",
        )
        st.download_button(
            label="⬇️ Download Full Analyzed Inventory CSV",
            data=analysis.calculated_df.to_csv(index=False).encode("utf-8"),
            file_name="full_analyzed_inventory.csv",
            mime="text/csv",
            use_container_width=True,
        )

    drafts = st.session_state.get("supplier_email_drafts", {})
    if drafts:
        st.markdown("### Export Generated Supplier Drafts")
        bundle = [
            {
                "supplier": d.supplier,
                "subject": d.subject,
                "body": d.body,
                "source": d.source,
                "verified_against_pandas": d.verified_against_pandas,
                "is_draft": d.is_draft,
            }
            for d in drafts.values()
        ]
        st.download_button(
            label="⬇️ Download All Supplier Email Drafts (.json)",
            data=json.dumps(bundle, indent=2, ensure_ascii=False).encode("utf-8"),
            file_name="supplier_purchase_requests.json",
            mime="application/json",
        )
    else:
        st.caption(
            "Tip: Generate supplier emails on the **AI Purchase Requests** page to enable bulk JSON draft download here."
        )


def _render_about_page() -> None:
    """Render project overview, assumptions, and architecture notes."""
    render_glass_panel(
        "About Inventory Reorder Advisor (AI-13)",
        """
        <b>Objective:</b> Identify low-stock inventory items deterministically using Pandas,
        calculate exact replenishment quantities and INR expenditure, and draft supplier-specific
        purchase request emails via the Groq API.<br><br>
        <b>Key Engineering Principles:</b><br>
        • <b>Zero LLM Math:</b> All days-remaining, reorder flags, reorder quantities, and INR totals
          are computed strictly in Python/Pandas and injected deterministically into every email.<br>
        • <b>Safety Buffer Assumption:</b> The default <b>3-day safety stock buffer</b> is a configurable
          application assumption (not mandated in the AI-13 brief) and can be adjusted in the sidebar.<br>
        • <b>Groq Model:</b> Configured default is <code>llama-3.3-70b-versatile</code>.<br>
        • <b>Responsible AI:</b> Drafts require human approval, never send automatically, and enforce
          strict supplier data isolation.
        """,
    )


def main() -> None:
    _init_session_state()

    # Load sample dataset automatically on first visit for immediate end-to-end usability
    if st.session_state["analysis"] is None and st.session_state["reset_counter"] == 0:
        _load_sample_dataset()

    page = _render_sidebar()
    analysis: InventoryAnalysis | None = st.session_state.get("analysis")

    dataset_status = st.session_state.get("dataset_name") or "No CSV loaded"
    analysis_status = (
        f"Updated {st.session_state['last_analysis_time']}"
        if st.session_state.get("last_analysis_time")
        else "Pending dataset"
    )
    ai_status = (
        f"Ready ({st.session_state['selected_model']})"
        if get_groq_api_key()
        else "Fallback Mode (No Key)"
    )

    render_hero_banner(
        dataset_status=dataset_status,
        analysis_status=analysis_status,
        ai_status=ai_status,
    )

    if page == "Dashboard":
        _render_dashboard_page(analysis)
    elif page == "Inventory":
        _render_inventory_page(analysis)
    elif page == "Reorder Analysis":
        _render_reorder_analysis_page(analysis)
    elif page == "AI Purchase Requests":
        _render_ai_requests_page(analysis)
    elif page == "Reports & Downloads":
        _render_reports_page(analysis)
    elif page == "About Project":
        _render_about_page()


if __name__ == "__main__":
    main()
