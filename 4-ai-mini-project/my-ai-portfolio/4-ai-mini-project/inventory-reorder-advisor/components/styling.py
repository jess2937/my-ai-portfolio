"""Glassmorphism CSS styling, INR formatting, and reusable UI components."""

from __future__ import annotations

import html
from typing import TYPE_CHECKING

import pandas as pd
import streamlit as st

if TYPE_CHECKING:
    from core.calculations import InventoryKPIs


def format_inr(amount: float) -> str:
    """Format a numeric amount in Indian Rupee (INR) comma grouping."""
    negative = amount < 0
    val = abs(float(amount))
    integer_part, decimal_part = f"{val:.2f}".split(".")
    if len(integer_part) > 3:
        last_three = integer_part[-3:]
        rest = integer_part[:-3]
        groups: list[str] = []
        while len(rest) > 2:
            groups.append(rest[-2:])
            rest = rest[:-2]
        if rest:
            groups.append(rest)
        formatted_int = ",".join(reversed(groups)) + "," + last_three
    else:
        formatted_int = integer_part
    prefix = "-₹" if negative else "₹"
    return f"{prefix}{formatted_int}.{decimal_part}"


def inject_glassmorphism_css() -> None:
    """Inject custom glassmorphism theme CSS into the Streamlit application."""
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

        :root {
            --bg-primary: #080D1B;
            --bg-secondary: #101A30;
            --accent-primary: #7C83FF;
            --accent-secondary: #38BDF8;
            --success: #34D399;
            --warning: #FBBF24;
            --danger: #FB7185;
            --text-primary: #F8FAFC;
            --text-muted: #94A3B8;
            --glass-bg: rgba(16, 26, 48, 0.58);
            --glass-border: rgba(255, 255, 255, 0.12);
        }

        html, body, [class*="css"] {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            color: var(--text-primary);
        }

        .stApp {
            background:
                radial-gradient(circle at 12% 14%, rgba(124, 131, 255, 0.18) 0%, transparent 38%),
                radial-gradient(circle at 86% 18%, rgba(56, 189, 248, 0.15) 0%, transparent 36%),
                radial-gradient(circle at 55% 88%, rgba(124, 131, 255, 0.10) 0%, transparent 42%),
                linear-gradient(155deg, #080D1B 0%, #0D1528 52%, #080D1B 100%);
            background-attachment: fixed;
            color: var(--text-primary);
        }

        /* Main container spacing */
        .block-container {
            padding-top: 1.5rem;
            padding-bottom: 3rem;
            max-width: 1380px;
        }

        /* Sidebar Glassmorphism */
        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, rgba(16, 26, 48, 0.88) 0%, rgba(8, 13, 27, 0.94) 100%);
            backdrop-filter: blur(18px);
            -webkit-backdrop-filter: blur(18px);
            border-right: 1px solid rgba(255, 255, 255, 0.10);
        }

        section[data-testid="stSidebar"] .stRadio > div {
            gap: 0.35rem;
        }

        section[data-testid="stSidebar"] label[data-baseweb="radio"] {
            background: rgba(255, 255, 255, 0.03);
            border: 1px solid rgba(255, 255, 255, 0.06);
            border-radius: 10px;
            padding: 0.45rem 0.75rem;
            transition: all 0.2s ease;
        }

        section[data-testid="stSidebar"] label[data-baseweb="radio"]:hover {
            background: rgba(124, 131, 255, 0.14);
            border-color: rgba(124, 131, 255, 0.38);
            transform: translateX(2px);
        }

        /* Glass card containers */
        .glass-hero {
            background: linear-gradient(135deg, rgba(124, 131, 255, 0.16) 0%, rgba(16, 26, 48, 0.72) 55%, rgba(56, 189, 248, 0.14) 100%);
            backdrop-filter: blur(16px);
            -webkit-backdrop-filter: blur(16px);
            border: 1px solid rgba(255, 255, 255, 0.14);
            border-radius: 20px;
            padding: 1.5rem 1.75rem;
            box-shadow: 0 18px 42px rgba(2, 6, 23, 0.55), inset 0 1px 0 rgba(255, 255, 255, 0.12);
            margin-bottom: 1.25rem;
        }

        .glass-hero-badge {
            display: inline-block;
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            color: #38BDF8;
            background: rgba(56, 189, 248, 0.14);
            border: 1px solid rgba(56, 189, 248, 0.32);
            padding: 0.22rem 0.7rem;
            border-radius: 999px;
            margin-bottom: 0.65rem;
        }

        .glass-hero h1 {
            margin: 0 0 0.35rem 0;
            font-size: 1.85rem;
            font-weight: 800;
            letter-spacing: -0.02em;
            background: linear-gradient(90deg, #F8FAFC 0%, #C7D2FE 55%, #7DD3FC 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }

        .glass-hero p {
            margin: 0;
            color: #CBD5E1;
            font-size: 0.95rem;
            line-height: 1.55;
        }

        .status-pill-row {
            display: flex;
            flex-wrap: wrap;
            gap: 0.6rem;
            margin-top: 1rem;
        }

        .status-pill {
            display: inline-flex;
            align-items: center;
            gap: 0.4rem;
            font-size: 0.78rem;
            font-weight: 600;
            padding: 0.35rem 0.8rem;
            border-radius: 999px;
            background: rgba(15, 23, 42, 0.65);
            border: 1px solid rgba(255, 255, 255, 0.12);
            color: #E2E8F0;
        }

        /* KPI Grid */
        .kpi-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(195px, 1fr));
            gap: 1rem;
            margin-bottom: 1.25rem;
        }

        .kpi-card {
            background: rgba(16, 26, 48, 0.58);
            backdrop-filter: blur(14px);
            -webkit-backdrop-filter: blur(14px);
            border: 1px solid rgba(255, 255, 255, 0.12);
            border-radius: 16px;
            padding: 1.1rem 1.2rem;
            box-shadow: 0 10px 28px rgba(2, 6, 23, 0.42), inset 0 1px 0 rgba(255, 255, 255, 0.08);
            transition: transform 0.22s ease, border-color 0.22s ease, box-shadow 0.22s ease;
            position: relative;
            overflow: hidden;
        }

        .kpi-card:hover {
            transform: translateY(-3px);
            border-color: rgba(124, 131, 255, 0.42);
            box-shadow: 0 16px 34px rgba(2, 6, 23, 0.55), 0 0 22px rgba(124, 131, 255, 0.16);
        }

        .kpi-top {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 0.55rem;
        }

        .kpi-label {
            font-size: 0.78rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: #94A3B8;
        }

        .kpi-icon {
            font-size: 1.15rem;
            width: 32px;
            height: 32px;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            border-radius: 10px;
            background: rgba(255, 255, 255, 0.06);
            border: 1px solid rgba(255, 255, 255, 0.09);
        }

        .kpi-value {
            font-size: 1.65rem;
            font-weight: 800;
            color: #F8FAFC;
            line-height: 1.15;
            margin-bottom: 0.3rem;
        }

        .kpi-sub {
            font-size: 0.78rem;
            color: #94A3B8;
        }

        /* Generic Glass Panel */
        .glass-panel {
            background: rgba(16, 26, 48, 0.56);
            backdrop-filter: blur(14px);
            -webkit-backdrop-filter: blur(14px);
            border: 1px solid rgba(255, 255, 255, 0.11);
            border-radius: 16px;
            padding: 1.15rem 1.35rem;
            box-shadow: 0 10px 28px rgba(2, 6, 23, 0.38);
            margin-bottom: 1rem;
        }

        .glass-panel-title {
            font-size: 1rem;
            font-weight: 700;
            color: #F8FAFC;
            margin-bottom: 0.45rem;
        }

        .glass-panel-body {
            font-size: 0.92rem;
            color: #CBD5E1;
            line-height: 1.6;
        }

        /* Urgency Badges */
        .badge {
            display: inline-block;
            padding: 0.2rem 0.6rem;
            border-radius: 999px;
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.04em;
            text-transform: uppercase;
        }
        .badge-critical {
            background: rgba(251, 113, 133, 0.18);
            color: #FDA4AF;
            border: 1px solid rgba(251, 113, 133, 0.45);
        }
        .badge-high {
            background: rgba(251, 191, 36, 0.16);
            color: #FCD34D;
            border: 1px solid rgba(251, 191, 36, 0.42);
        }
        .badge-normal {
            background: rgba(52, 211, 153, 0.16);
            color: #6EE7B7;
            border: 1px solid rgba(52, 211, 153, 0.40);
        }
        .badge-review {
            background: rgba(56, 189, 248, 0.16);
            color: #7DD3FC;
            border: 1px solid rgba(56, 189, 248, 0.40);
        }
        .badge-draft {
            background: rgba(124, 131, 255, 0.18);
            color: #C7D2FE;
            border: 1px solid rgba(124, 131, 255, 0.45);
        }

        /* Buttons & Inputs */
        .stButton > button, .stDownloadButton > button {
            background: linear-gradient(135deg, rgba(124, 131, 255, 0.26) 0%, rgba(56, 189, 248, 0.20) 100%);
            border: 1px solid rgba(124, 131, 255, 0.42);
            color: #F8FAFC;
            border-radius: 12px;
            font-weight: 600;
            transition: all 0.2s ease;
        }

        .stButton > button:hover, .stDownloadButton > button:hover {
            background: linear-gradient(135deg, rgba(124, 131, 255, 0.42) 0%, rgba(56, 189, 248, 0.34) 100%);
            border-color: rgba(56, 189, 248, 0.72);
            box-shadow: 0 6px 20px rgba(124, 131, 255, 0.25);
            transform: translateY(-1px);
        }

        /* File uploader & expanders */
        [data-testid="stFileUploader"] {
            background: rgba(16, 26, 48, 0.50);
            border: 1px dashed rgba(124, 131, 255, 0.45);
            border-radius: 14px;
            padding: 0.75rem;
        }

        div[data-testid="stExpander"] {
            background: rgba(16, 26, 48, 0.52);
            backdrop-filter: blur(12px);
            border: 1px solid rgba(255, 255, 255, 0.11);
            border-radius: 14px;
        }

        /* Dataframes */
        div[data-testid="stDataFrame"] {
            border: 1px solid rgba(255, 255, 255, 0.12);
            border-radius: 14px;
            overflow: hidden;
        }

        @media (max-width: 768px) {
            .glass-hero {
                padding: 1.1rem 1.1rem;
            }
            .glass-hero h1 {
                font-size: 1.4rem;
            }
            .kpi-grid {
                grid-template-columns: repeat(2, 1fr);
            }
        }
        @media (max-width: 480px) {
            .kpi-grid {
                grid-template-columns: 1fr;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_hero_banner(
    dataset_status: str,
    analysis_status: str,
    ai_status: str,
) -> None:
    """Render the top glassmorphism welcome banner with live status pills."""
    st.markdown(
        f"""
        <div class="glass-hero">
            <div class="glass-hero-badge">AI-13 · Inventory Intelligence</div>
            <h1>Inventory Reorder Advisor</h1>
            <p>
                Deterministic Pandas replenishment analytics paired with Groq-drafted
                supplier purchase requests. Every quantity, duration, and INR cost is
                computed by Python — never guessed by AI.
            </p>
            <div class="status-pill-row">
                <span class="status-pill">📦 Dataset: {html.escape(dataset_status)}</span>
                <span class="status-pill">⚙️ Analysis: {html.escape(analysis_status)}</span>
                <span class="status-pill">🤖 Groq AI: {html.escape(ai_status)}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_cards(kpis: InventoryKPIs) -> None:
    """Render five primary glassmorphism KPI cards."""
    avg_days_str = (
        f"{kpis.avg_days_remaining_positive_demand:.1f} days avg cover"
        if kpis.avg_days_remaining_positive_demand is not None
        else "No positive-demand items"
    )
    cards = [
        (
            "Total SKUs",
            f"{kpis.total_skus}",
            f"{kpis.valid_skus} valid · {kpis.data_error_count} errors",
            "📦",
            "#7C83FF",
        ),
        (
            "Reorder Required",
            f"{kpis.products_requiring_reorder}",
            f"{kpis.total_reorder_units:,} units across {kpis.safety_stock_days}d buffer",
            "🔁",
            "#FBBF24",
        ),
        (
            "Critical Stock Items",
            f"{kpis.critical_count}",
            f"{kpis.high_count} high · {kpis.manual_review_count} manual review",
            "🚨",
            "#FB7185",
        ),
        (
            "Suppliers Involved",
            f"{kpis.suppliers_requiring_requests} / {kpis.total_suppliers}",
            "Suppliers needing purchase orders",
            "🏭",
            "#38BDF8",
        ),
        (
            "Est. Reorder Spend",
            format_inr(kpis.total_estimated_reorder_cost),
            avg_days_str,
            "💰",
            "#34D399",
        ),
    ]

    card_html = ['<div class="kpi-grid">']
    for label, value, sub, icon, accent in cards:
        card_html.append(
            f"""
            <div class="kpi-card" style="border-top: 2px solid {accent};">
                <div class="kpi-top">
                    <span class="kpi-label">{html.escape(label)}</span>
                    <span class="kpi-icon" style="color: {accent};">{icon}</span>
                </div>
                <div class="kpi-value">{html.escape(value)}</div>
                <div class="kpi-sub">{html.escape(sub)}</div>
            </div>
            """
        )
    card_html.append("</div>")
    st.markdown("".join(card_html), unsafe_allow_html=True)


def render_glass_panel(title: str, body_html: str) -> None:
    """Render a styled glassmorphism content container."""
    st.markdown(
        f"""
        <div class="glass-panel">
            <div class="glass-panel-title">{html.escape(title)}</div>
            <div class="glass-panel-body">{body_html}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def style_inventory_table(df: pd.DataFrame) -> pd.io.formats.style.Styler:
    """Format inventory table columns and highlight urgency levels with clear colors."""
    display_cols = [
        "sku",
        "product_name",
        "supplier",
        "stock_on_hand",
        "avg_daily_sales",
        "days_remaining_display",
        "lead_time_days",
        "reorder_quantity",
        "unit_cost",
        "estimated_reorder_cost",
        "urgency",
    ]
    available = [c for c in display_cols if c in df.columns]
    view_df = df[available].rename(
        columns={
            "sku": "SKU",
            "product_name": "Product Name",
            "supplier": "Supplier",
            "stock_on_hand": "Current Stock",
            "avg_daily_sales": "Avg Daily Sales",
            "days_remaining_display": "Days Remaining",
            "lead_time_days": "Lead Time (d)",
            "reorder_quantity": "Reorder Qty",
            "unit_cost": "Unit Cost (INR)",
            "estimated_reorder_cost": "Est. Reorder Cost (INR)",
            "urgency": "Urgency",
        }
    )

    def _urgency_style(val: object) -> str:
        s = str(val)
        if s == "CRITICAL":
            return "background-color: rgba(251, 113, 133, 0.28); color: #FECDD3; font-weight: 700;"
        if s == "HIGH":
            return "background-color: rgba(251, 191, 36, 0.24); color: #FDE68A; font-weight: 700;"
        if s == "NORMAL":
            return "background-color: rgba(52, 211, 153, 0.20); color: #A7F3D0; font-weight: 600;"
        if s == "MANUAL REVIEW":
            return "background-color: rgba(56, 189, 248, 0.22); color: #BAE6FD; font-weight: 600;"
        if s == "DATA ERROR":
            return "background-color: rgba(244, 63, 94, 0.35); color: #FFE4E6; font-weight: 700;"
        return ""

    styler = view_df.style
    if "Urgency" in view_df.columns:
        styler = styler.map(_urgency_style, subset=["Urgency"])

    fmt_map: dict[str, str] = {}
    if "Current Stock" in view_df.columns:
        fmt_map["Current Stock"] = "{:,.1f}"
    if "Avg Daily Sales" in view_df.columns:
        fmt_map["Avg Daily Sales"] = "{:,.2f}"
    if "Lead Time (d)" in view_df.columns:
        fmt_map["Lead Time (d)"] = "{:,.0f}"
    if "Reorder Qty" in view_df.columns:
        fmt_map["Reorder Qty"] = "{:,d}"
    if "Unit Cost (INR)" in view_df.columns:
        fmt_map["Unit Cost (INR)"] = "₹{:,.2f}"
    if "Est. Reorder Cost (INR)" in view_df.columns:
        fmt_map["Est. Reorder Cost (INR)"] = "₹{:,.2f}"

    if fmt_map:
        styler = styler.format(fmt_map, na_rep="—")
    return styler
