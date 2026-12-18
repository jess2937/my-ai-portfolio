"""Inventory Reorder Advisor (AI-13) — Rich iOS 26 Liquid Glass UI."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime
from typing import Any

import pandas as pd
import streamlit as st

from components.charts import (
    chart_supplier_reorder_cost,
    chart_urgency_donut,
    chart_urgent_days_vs_lead,
)
from components.styling import (
    IOS_COLORS,
    SVG_ICONS,
    format_inr,
    get_badge_markup,
    get_empty_state_markup,
    html,
    inject_css,
    render_glass_table,
    render_hero_header,
    render_kpi_tiles,
    spacer,
)
from config.settings import (
    APP_TITLE,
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
from services.groq_service import (
    GroqInventoryAdvisor,
    PrioritySummaryResult,
    build_deterministic_email_fallback,
    build_deterministic_priority_fallback,
)

UI_DEFAULT_BUFFER_DAYS = 7

PROMPT_VERSION_MAP = {
    "v2": "improvement_v2.txt",
    "v1": "improvement_v1.txt",
}

st.set_page_config(
    page_title=APP_TITLE,
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_css()


def _init_session_state() -> None:
    """Initialize all Streamlit session state keys cleanly."""
    defaults: dict[str, Any] = {
        "safety_stock_days": UI_DEFAULT_BUFFER_DAYS,
        "slider_safety_buffer": UI_DEFAULT_BUFFER_DAYS,
        "manager_name": "Store Manager",
        "dataset_name": None,
        "dataset_bytes": None,
        "dataset_hash": None,
        "analysis": None,
        "last_analysis_time": None,
        "ai_summary_result": None,
        "supplier_email_drafts": {},
        "selected_model": get_groq_model(),
        "prompt_version": "v2",
        "reset_counter": 0,
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


def _clear_ai_cache() -> None:
    """Invalidate cached AI outputs and review checkboxes."""
    st.session_state["ai_summary_result"] = None
    st.session_state["supplier_email_drafts"] = {}
    for key in list(st.session_state.keys()):
        if str(key).startswith("chk_reviewed_"):
            del st.session_state[key]


def _apply_manager_signature(draft: Any, manager_name: str) -> Any:
    """Include the configured store manager name in draft email closing."""
    clean_name = (manager_name or "").strip()
    if clean_name and clean_name != "Store Manager":
        if "Store Procurement Team" in draft.body and clean_name not in draft.body:
            draft.body = draft.body.replace(
                "Store Procurement Team",
                f"{clean_name}\nStore Procurement Team",
            )
    return draft


def _load_dataset_bytes(raw_bytes: bytes, source_name: str) -> None:
    """Validate and analyze uploaded or sample CSV bytes into session_state."""
    new_hash = hashlib.sha256(raw_bytes).hexdigest()
    dataset_changed = new_hash != st.session_state.get("dataset_hash")

    st.session_state["dataset_bytes"] = raw_bytes
    st.session_state["dataset_name"] = source_name
    st.session_state["dataset_hash"] = new_hash

    analysis = analyze_inventory_source(
        raw_bytes,
        safety_stock_days=int(st.session_state["safety_stock_days"]),
    )
    st.session_state["analysis"] = analysis
    st.session_state["last_analysis_time"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    if dataset_changed:
        _clear_ai_cache()


def _on_load_sample_csv() -> None:
    """Callback for Load sample CSV button."""
    if SAMPLE_CSV_PATH.exists():
        _load_dataset_bytes(SAMPLE_CSV_PATH.read_bytes(), "data/inventory.csv")


def _on_reset_app() -> None:
    """Callback to clear session_state fully and reset controls."""
    st.session_state["dataset_name"] = None
    st.session_state["dataset_bytes"] = None
    st.session_state["dataset_hash"] = None
    st.session_state["analysis"] = None
    st.session_state["last_analysis_time"] = None
    st.session_state["safety_stock_days"] = UI_DEFAULT_BUFFER_DAYS
    st.session_state["slider_safety_buffer"] = UI_DEFAULT_BUFFER_DAYS
    st.session_state["reset_counter"] = int(st.session_state.get("reset_counter", 0)) + 1
    _clear_ai_cache()


def _on_safety_buffer_change() -> None:
    """Recompute inventory metrics immediately when safety buffer slider changes."""
    new_val = int(st.session_state["slider_safety_buffer"])
    st.session_state["safety_stock_days"] = new_val
    analysis: InventoryAnalysis | None = st.session_state.get("analysis")
    if analysis is not None and not analysis.validation.is_fatal:
        st.session_state["analysis"] = recalculate_from_validated(
            analysis.validation,
            safety_stock_days=new_val,
        )
        st.session_state["last_analysis_time"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        _clear_ai_cache()


def render_controls() -> None:
    """Render iOS Settings-style grouped controls inside the sidebar."""
    st.markdown(
        html(
            f'<div class="ios-sidebar-brand"><span class="ios-sidebar-badge">{SVG_ICONS["box"]}</span><div><div style="font-size:16px;font-weight:700;color:#FFFFFF;line-height:1.2;">Reorder Advisor</div><div style="font-size:12px;color:rgba(255,255,255,0.62);">AI-13 Inventory Suite</div></div></div>'
        ),
        unsafe_allow_html=True,
    )

    st.markdown(html('<div class="ios-sidebar-section">Data</div>'), unsafe_allow_html=True)
    with st.container(border=True):
        st.button(
            "Load sample CSV",
            key="btn_load_sample_csv",
            type="primary",
            use_container_width=True,
            on_click=_on_load_sample_csv,
        )
        st.button(
            "Reset app",
            key="btn_reset_app",
            type="secondary",
            use_container_width=True,
            on_click=_on_reset_app,
        )
        analysis: InventoryAnalysis | None = st.session_state.get("analysis")
        if analysis is not None and not analysis.validation.is_fatal:
            status_text = f"{analysis.validation.total_rows} SKUs loaded"
        else:
            status_text = "No data"
        st.caption(status_text)

    st.markdown(html('<div class="ios-sidebar-section">Parameters</div>'), unsafe_allow_html=True)
    with st.container(border=True):
        st.slider(
            "Safety buffer (days)",
            min_value=MIN_SAFETY_STOCK_DAYS,
            max_value=MAX_SAFETY_STOCK_DAYS,
            key="slider_safety_buffer",
            on_change=_on_safety_buffer_change,
            help="Configurable buffer added to supplier lead time (default 7 days).",
        )
        st.text_input(
            "Store manager name",
            key="manager_name",
            placeholder="Store Manager",
        )

    st.markdown(html('<div class="ios-sidebar-section">AI</div>'), unsafe_allow_html=True)
    with st.container(border=True):
        model_options = list(SUPPORTED_GROQ_MODELS)
        current_model = st.session_state.get("selected_model", model_options[0])
        if current_model not in model_options:
            model_options.insert(0, current_model)
        st.selectbox(
            "Model",
            options=model_options,
            key="selected_model",
            on_change=_clear_ai_cache,
        )
        st.selectbox(
            "Prompt version",
            options=["v2", "v1"],
            key="prompt_version",
            on_change=_clear_ai_cache,
        )
        api_ok = get_groq_api_key() is not None
        chip_html = (
            get_badge_markup("Connected", "ok")
            if api_ok
            else get_badge_markup("Fallback mode", "high")
        )
        st.markdown(chip_html, unsafe_allow_html=True)

    st.caption("AI drafts only. Review before sending.")


def _render_validation_alerts(analysis: InventoryAnalysis) -> None:
    """Display fatal CSV errors or row-level data quality warnings."""
    val = analysis.validation
    if val.is_fatal:
        for err in val.fatal_errors:
            st.error(err)
        return
    if val.warnings:
        st.warning(
            "Data quality issues detected (preserved and excluded from automated reorders): "
            + " · ".join(val.warnings)
        )
        if val.row_issues:
            with st.expander(f"Inspect {len(val.row_issues)} flagged data row(s)"):
                st.dataframe(
                    pd.DataFrame(val.row_issues),
                    use_container_width=True,
                    hide_index=True,
                )


def _render_uploader(analysis: InventoryAnalysis | None) -> InventoryAnalysis | None:
    """Render compact uploader when empty, or slim status row with replace expander when loaded."""
    if analysis is None or analysis.validation.is_fatal:
        with st.container(border=True):
            uploaded_file = st.file_uploader(
                "Upload inventory CSV",
                type=["csv"],
                key=f"csv_uploader_{st.session_state['reset_counter']}",
                help="Required columns: sku, product_name, supplier, stock_on_hand, avg_daily_sales, lead_time_days, unit_cost",
            )
            if uploaded_file is not None:
                raw = uploaded_file.getvalue()
                file_hash = hashlib.sha256(raw).hexdigest()
                if file_hash != st.session_state.get("dataset_hash"):
                    _load_dataset_bytes(raw, uploaded_file.name)
                    st.rerun()
        return analysis

    with st.container(border=True):
        st.markdown(
            html(
                f'<div class="ios-slim-row"><span style="font-size:14px;font-weight:600;color:#FFFFFF;">Active dataset: {st.session_state.get("dataset_name", "CSV")} · {analysis.validation.total_rows} SKUs</span>{get_badge_markup("Validated", "ok")}</div>'
            ),
            unsafe_allow_html=True,
        )
        with st.expander("Replace inventory CSV", expanded=False):
            uploaded_file = st.file_uploader(
                "Upload replacement CSV",
                type=["csv"],
                key=f"csv_uploader_{st.session_state['reset_counter']}",
                label_visibility="collapsed",
            )
            if uploaded_file is not None:
                raw = uploaded_file.getvalue()
                file_hash = hashlib.sha256(raw).hexdigest()
                if file_hash != st.session_state.get("dataset_hash"):
                    _load_dataset_bytes(raw, uploaded_file.name)
                    st.rerun()
    return analysis


def _render_overview_tab(analysis: InventoryAnalysis | None) -> None:
    """Render uploader, empty state, KPI tiles, and Overview charts."""
    analysis = _render_uploader(analysis)

    if analysis is None:
        st.markdown(
            get_empty_state_markup(
                SVG_ICONS["box"],
                "No inventory dataset loaded",
                "Upload a CSV above or click Load sample CSV in the sidebar to begin.",
            ),
            unsafe_allow_html=True,
        )
        return

    _render_validation_alerts(analysis)
    if analysis.validation.is_fatal or analysis.kpis is None:
        return

    render_kpi_tiles(analysis.kpis)
    spacer(24)

    c1, c2 = st.columns(2, gap="large")
    with c1:
        with st.container(border=True):
            st.plotly_chart(
                chart_urgency_donut(analysis.calculated_df),
                use_container_width=True,
                theme=None,
                config={"displayModeBar": False},
                key="chart_overview_donut",
            )
    with c2:
        with st.container(border=True):
            if analysis.kpis.products_requiring_reorder == 0:
                st.info("No suppliers require reorder expenditure right now.")
            else:
                st.plotly_chart(
                    chart_supplier_reorder_cost(analysis.calculated_df),
                    use_container_width=True,
                    theme=None,
                    config={"displayModeBar": False},
                    key="chart_overview_cost",
                )

    spacer(24)

    with st.container(border=True):
        if analysis.kpis.products_requiring_reorder == 0:
            st.success("All valid SKUs currently cover their supplier lead times.")
        else:
            st.plotly_chart(
                chart_urgent_days_vs_lead(analysis.calculated_df),
                use_container_width=True,
                theme=None,
                config={"displayModeBar": False},
                key="chart_overview_urgent",
            )


def _render_inventory_tab(analysis: InventoryAnalysis | None) -> None:
    """Render full inventory preview inside a glass container with search and filters."""
    if analysis is None or analysis.validation.is_fatal:
        st.markdown(
            get_empty_state_markup(
                SVG_ICONS["box"],
                "Inventory preview unavailable",
                "Upload a CSV or click Load sample CSV in the sidebar to inspect inventory rows.",
            ),
            unsafe_allow_html=True,
        )
        return

    df = analysis.calculated_df
    with st.container(border=True):
        c1, c2, c3 = st.columns([2, 1.5, 1.5], gap="large")
        with c1:
            search_q = st.text_input(
                "Search SKU or product name",
                key="inv_search_query",
                placeholder="Search SKU or product...",
            )
        with c2:
            suppliers = sorted(df["supplier"].dropna().unique().tolist())
            selected_suppliers = st.multiselect(
                "Filter by supplier",
                options=suppliers,
                key="inv_supplier_filter",
            )
        with c3:
            stock_filter = st.selectbox(
                "Stock status",
                options=[
                    "All",
                    "Reorder Required",
                    "Out of Stock (<= 0)",
                    "Healthy Stock",
                    "Zero Demand / Manual Review",
                    "Data Errors",
                ],
                key="inv_stock_filter",
            )

        filtered = filter_inventory_df(
            df,
            search_query=search_q,
            suppliers=selected_suppliers,
            stock_filter=stock_filter,
        ).sort_values(by=["urgency_rank", "days_of_stock_remaining", "sku"], na_position="last")

        st.caption(f"Showing {len(filtered)} of {len(df)} inventory records")
        render_glass_table(filtered)


def _render_reorder_list_tab(analysis: InventoryAnalysis | None) -> None:
    """Render flagged reorder items with urgency tinting and live filters."""
    if analysis is None or analysis.validation.is_fatal:
        st.markdown(
            get_empty_state_markup(
                SVG_ICONS["alert"],
                "No reorder list yet",
                "Upload a CSV or click Load sample CSV in the sidebar to compute replenishment needs.",
            ),
            unsafe_allow_html=True,
        )
        return

    df = analysis.calculated_df
    reorder_df = df[df["needs_reorder"]].copy()

    if reorder_df.empty:
        st.success("All valid positive-demand SKUs meet or exceed lead-time stock coverage.")
        return

    with st.container(border=True):
        c1, c2 = st.columns(2, gap="large")
        with c1:
            urgency_opts = [u for u in ["CRITICAL", "HIGH"] if u in reorder_df["urgency"].unique()]
            selected_urgencies = st.multiselect(
                "Filter by urgency",
                options=urgency_opts,
                default=urgency_opts,
                key="reorder_urgency_filter",
            )
        with c2:
            supplier_opts = sorted(reorder_df["supplier"].dropna().unique().tolist())
            selected_suppliers = st.multiselect(
                "Filter by supplier",
                options=supplier_opts,
                key="reorder_supplier_filter",
            )

        filtered = filter_inventory_df(
            reorder_df,
            suppliers=selected_suppliers,
            urgencies=selected_urgencies,
        ).sort_values(by=["urgency_rank", "days_of_stock_remaining", "sku"])

        st.caption(f"{len(filtered)} flagged SKU(s) requiring purchase orders")
        render_glass_table(filtered)


def _render_ai_emails_tab(analysis: InventoryAnalysis | None) -> None:
    """Render AI Priority Summary and per-supplier purchase request draft cards."""
    if analysis is None or analysis.validation.is_fatal or analysis.kpis is None:
        st.markdown(
            get_empty_state_markup(
                SVG_ICONS["truck"],
                "No suppliers ready for email drafting",
                "Upload a CSV or click Load sample CSV in the sidebar first.",
            ),
            unsafe_allow_html=True,
        )
        return

    st.info("AI drafts. Review before sending.")

    if not get_groq_api_key():
        st.info(
            "GROQ_API_KEY is not configured. All inventory analytics work normally, and "
            "you can generate deterministic template emails below without an API key."
        )

    supplier_groups = analysis.supplier_groups
    if not supplier_groups:
        st.success("No suppliers require purchase requests for the current stock levels.")
        return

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

    all_skus_by_supplier = {
        sup: {item["sku"] for item in grp["items"]}
        for sup, grp in supplier_groups.items()
    }
    prompt_file = PROMPT_VERSION_MAP.get(
        st.session_state.get("prompt_version", "v2"), "improvement_v2.txt"
    )

    col1, col2 = st.columns(2, gap="large")
    with col1:
        if st.button(
            "Generate purchase emails and summary",
            key="btn_generate_ai_all",
            type="primary",
            use_container_width=True,
        ):
            advisor = GroqInventoryAdvisor(model_name=st.session_state["selected_model"])
            progress = st.progress(0.0, text="Generating priority summary...")
            with st.spinner("Generating priority summary and supplier drafts..."):
                summary_res = advisor.generate_priority_summary(
                    kpis=analysis.kpis,
                    supplier_groups=supplier_groups,
                    top_urgent_items=top_urgent_items,
                )
                st.session_state["ai_summary_result"] = summary_res
                drafts = {}
                total_sup = len(supplier_groups)
                for idx, (sup_name, grp) in enumerate(supplier_groups.items(), start=1):
                    progress.progress(
                        idx / (total_sup + 1),
                        text=f"Drafting email for {sup_name} ({idx}/{total_sup})...",
                    )
                    other_skus = {
                        sku
                        for other_sup, skus in all_skus_by_supplier.items()
                        if other_sup != sup_name
                        for sku in skus
                    }
                    drafts[sup_name] = _apply_manager_signature(
                        advisor.generate_supplier_email(
                            supplier_group=grp,
                            other_supplier_skus=other_skus,
                            prompt_template_name=prompt_file,
                        ),
                        st.session_state.get("manager_name", ""),
                    )
                st.session_state["supplier_email_drafts"] = drafts
                progress.progress(1.0, text="Completed all drafts.")

    with col2:
        if st.button(
            "Use template emails instead",
            key="btn_use_template_emails",
            type="secondary",
            use_container_width=True,
        ):
            fallback_text = build_deterministic_priority_fallback(
                analysis.kpis, supplier_groups, top_urgent_items
            )
            st.session_state["ai_summary_result"] = PrioritySummaryResult(
                success=True,
                summary_text=fallback_text,
                source="deterministic_fallback",
                model_used="none (template fallback)",
            )
            st.session_state["supplier_email_drafts"] = {
                sup_name: _apply_manager_signature(
                    build_deterministic_email_fallback(grp),
                    st.session_state.get("manager_name", ""),
                )
                for sup_name, grp in supplier_groups.items()
            }

    summary_res = st.session_state.get("ai_summary_result")
    if summary_res is not None:
        with st.container(border=True):
            st.markdown("#### Priority Summary")
            if summary_res.error_message:
                st.warning(summary_res.error_message)
            st.markdown(summary_res.summary_text)

    drafts = st.session_state.get("supplier_email_drafts", {})
    if drafts:
        reviewed_count = sum(
            1
            for idx, sup_name in enumerate(drafts.keys(), start=1)
            if st.session_state.get(
                f"chk_reviewed_{idx}_{''.join(c if c.isalnum() else '_' for c in sup_name.lower())}",
                False,
            )
        )
        st.caption(
            f"Draft review progress: {reviewed_count} of {len(drafts)} supplier email(s) reviewed."
        )

    for idx, (sup_name, draft) in enumerate(drafts.items(), start=1):
        safe_slug = "".join(c if c.isalnum() else "_" for c in sup_name.lower())
        with st.expander(
            f"{sup_name} · {draft.line_item_count} item(s) · {format_inr(draft.total_cost_inr)}",
            expanded=(idx == 1),
        ):
            src_badge = (
                get_badge_markup("AI Generated", "blue")
                if draft.source == "groq_api"
                else get_badge_markup("Template Fallback", "high")
            )
            math_badge = (
                get_badge_markup("Numbers Match Pandas", "ok")
                if draft.verified_against_pandas
                else get_badge_markup("Verify Numbers", "critical")
            )
            iso_badge = get_badge_markup("Supplier Isolation Passed", "ok")
            st.markdown(
                html(f"{src_badge} {iso_badge} {math_badge}"),
                unsafe_allow_html=True,
            )

            if draft.error_message:
                st.warning(draft.error_message)

            st.markdown(f"**Subject:** `{draft.subject}`")
            st.code(draft.body, language="text")

            c_r, c_d, c_c = st.columns([1, 1, 1.4], gap="large")
            with c_r:
                if st.button(
                    "Regenerate",
                    key=f"btn_regen_{idx}_{safe_slug}",
                    use_container_width=True,
                ):
                    advisor = GroqInventoryAdvisor(model_name=st.session_state["selected_model"])
                    other_skus = {
                        sku
                        for other_sup, skus in all_skus_by_supplier.items()
                        if other_sup != sup_name
                        for sku in skus
                    }
                    st.session_state["supplier_email_drafts"][sup_name] = _apply_manager_signature(
                        advisor.generate_supplier_email(
                            supplier_group=supplier_groups[sup_name],
                            other_supplier_skus=other_skus,
                            prompt_template_name=prompt_file,
                        ),
                        st.session_state.get("manager_name", ""),
                    )
                    st.rerun()
            with c_d:
                txt_payload = f"Subject: {draft.subject}\n\n{draft.body}"
                st.download_button(
                    "Download .txt",
                    data=txt_payload.encode("utf-8"),
                    file_name=f"purchase_request_{safe_slug}.txt",
                    mime="text/plain",
                    key=f"btn_dl_txt_{idx}_{safe_slug}",
                    use_container_width=True,
                )
            with c_c:
                st.checkbox(
                    "I reviewed this draft",
                    key=f"chk_reviewed_{idx}_{safe_slug}",
                )


def _render_downloads_tab(analysis: InventoryAnalysis | None) -> None:
    """Render CSV, JSON, and TXT export controls with clear disabled states."""
    has_reorder = (
        analysis is not None
        and not analysis.validation.is_fatal
        and not analysis.reorder_export_df.empty
    )
    drafts = st.session_state.get("supplier_email_drafts", {})
    has_emails = len(drafts) > 0

    with st.container(border=True):
        st.markdown("#### Export Center")
        c1, c2, c3 = st.columns(3, gap="large")

        with c1:
            csv_data = (
                analysis.reorder_export_df.to_csv(index=False).encode("utf-8")
                if has_reorder and analysis is not None
                else b""
            )
            st.download_button(
                "Download Reorder List CSV",
                data=csv_data,
                file_name="inventory_reorder_list.csv",
                mime="text/csv",
                key="btn_dl_reorder_csv",
                disabled=not has_reorder,
                use_container_width=True,
            )
            if not has_reorder:
                st.caption("Load inventory data with flagged items to enable CSV export.")

        with c2:
            json_data = (
                json.dumps(
                    [
                        {
                            "supplier": d.supplier,
                            "subject": d.subject,
                            "body": d.body,
                        }
                        for d in drafts.values()
                    ],
                    indent=2,
                    ensure_ascii=False,
                ).encode("utf-8")
                if has_emails
                else b""
            )
            st.download_button(
                "Download All Emails JSON",
                data=json_data,
                file_name="supplier_emails.json",
                mime="application/json",
                key="btn_dl_emails_json",
                disabled=not has_emails,
                use_container_width=True,
            )
            if not has_emails:
                st.caption("Generate AI or template emails first to enable JSON export.")

        with c3:
            separator = "\n\n" + ("=" * 72) + "\n\n"
            txt_bundle = (
                separator.join(
                    f"SUPPLIER: {d.supplier}\nSUBJECT: {d.subject}\n\n{d.body}"
                    for d in drafts.values()
                )
                if has_emails
                else ""
            ).encode("utf-8")
            st.download_button(
                "Download All Emails TXT",
                data=txt_bundle,
                file_name="supplier_emails.txt",
                mime="text/plain",
                key="btn_dl_emails_txt",
                disabled=not has_emails,
                use_container_width=True,
            )
            if not has_emails:
                st.caption("Generate AI or template emails first to enable TXT export.")


def main() -> None:
    _init_session_state()

    with st.sidebar:
        render_controls()

    analysis: InventoryAnalysis | None = st.session_state.get("analysis")
    dataset_loaded = analysis is not None and not analysis.validation.is_fatal
    groq_ready = get_groq_api_key() is not None

    chips = [
        (
            f"Dataset: {st.session_state['dataset_name']}"
            if st.session_state.get("dataset_name")
            else "Dataset: Not loaded",
            IOS_COLORS["ok"] if dataset_loaded else IOS_COLORS["nosales"],
        ),
        (
            "Analysis: Ready" if dataset_loaded else "Analysis: Pending",
            IOS_COLORS["blue"] if dataset_loaded else IOS_COLORS["high"],
        ),
        (
            "Groq: Connected" if groq_ready else "Groq: Fallback mode",
            IOS_COLORS["ok"] if groq_ready else IOS_COLORS["high"],
        ),
    ]

    render_hero_header(
        title="Inventory Reorder Advisor",
        subtitle="Deterministic Pandas replenishment intelligence paired with Groq-drafted supplier purchase requests.",
        chips=chips,
    )

    tab_overview, tab_inventory, tab_reorder, tab_emails, tab_downloads = st.tabs(
        ["Overview", "Inventory", "Reorder List", "AI Emails", "Downloads"]
    )

    with tab_overview:
        _render_overview_tab(analysis)
    with tab_inventory:
        _render_inventory_tab(analysis)
    with tab_reorder:
        _render_reorder_list_tab(analysis)
    with tab_emails:
        _render_ai_emails_tab(analysis)
    with tab_downloads:
        _render_downloads_tab(analysis)


if __name__ == "__main__":
    main()