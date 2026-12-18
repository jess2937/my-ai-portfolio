"""Interactive Plotly visualizations styled for the glassmorphism dashboard."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

URGENCY_COLORS = {
    "CRITICAL": "#FB7185",
    "HIGH": "#FBBF24",
    "NORMAL": "#34D399",
    "MANUAL REVIEW": "#38BDF8",
    "DATA ERROR": "#F43F5E",
}

_LAYOUT_DEFAULTS = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(16, 26, 48, 0.32)",
    font=dict(color="#E2E8F0", family="Inter, sans-serif", size=12),
    margin=dict(l=16, r=16, t=46, b=16),
    hoverlabel=dict(bgcolor="#101A30", bordercolor="#7C83FF", font_color="#F8FAFC"),
)


def _apply_dark_theme(fig: go.Figure, title: str) -> go.Figure:
    fig.update_layout(
        **_LAYOUT_DEFAULTS,
        title=dict(text=title, font=dict(size=15, color="#F8FAFC")),
    )
    fig.update_xaxes(
        gridcolor="rgba(255,255,255,0.07)",
        zerolinecolor="rgba(255,255,255,0.12)",
    )
    fig.update_yaxes(
        gridcolor="rgba(255,255,255,0.07)",
        zerolinecolor="rgba(255,255,255,0.12)",
    )
    return fig


def chart_urgency_distribution(df: pd.DataFrame) -> go.Figure:
    """Donut chart of SKU counts across urgency classifications."""
    counts = (
        df["urgency"]
        .value_counts()
        .rename_axis("Urgency")
        .reset_index(name="Count")
    )
    fig = px.pie(
        counts,
        names="Urgency",
        values="Count",
        hole=0.56,
        color="Urgency",
        color_discrete_map=URGENCY_COLORS,
    )
    fig.update_traces(
        textposition="inside",
        textinfo="percent+label",
        marker=dict(line=dict(color="#080D1B", width=2)),
    )
    return _apply_dark_theme(fig, "Urgency Distribution")


def chart_stock_distribution(df: pd.DataFrame) -> go.Figure:
    """Histogram of days of stock remaining for positive-demand valid SKUs."""
    valid_pos = df[(df["is_valid_record"]) & (df["avg_daily_sales"] > 0)].copy()
    if valid_pos.empty:
        fig = go.Figure()
        fig.add_annotation(
            text="No positive-demand items available",
            showarrow=False,
            font=dict(color="#94A3B8", size=14),
        )
        return _apply_dark_theme(fig, "Inventory Stock Coverage Distribution")

    fig = px.histogram(
        valid_pos,
        x="days_of_stock_remaining",
        color="urgency",
        nbins=20,
        color_discrete_map=URGENCY_COLORS,
        labels={
            "days_of_stock_remaining": "Days of Stock Remaining",
            "urgency": "Urgency",
        },
    )
    fig.update_layout(barmode="stack", yaxis_title="Number of SKUs")
    return _apply_dark_theme(fig, "Stock Coverage Distribution (Days Remaining)")


def chart_supplier_reorder_quantities(df: pd.DataFrame) -> go.Figure:
    """Bar chart of total reorder units grouped by supplier."""
    reorder_df = df[df["needs_reorder"]]
    if reorder_df.empty:
        fig = go.Figure()
        fig.add_annotation(
            text="No items currently require reordering",
            showarrow=False,
            font=dict(color="#34D399", size=14),
        )
        return _apply_dark_theme(fig, "Supplier-wise Reorder Quantities")

    agg = (
        reorder_df.groupby("supplier", as_index=False)["reorder_quantity"]
        .sum()
        .sort_values("reorder_quantity", ascending=True)
    )
    fig = px.bar(
        agg,
        x="reorder_quantity",
        y="supplier",
        orientation="h",
        text="reorder_quantity",
        color="reorder_quantity",
        color_continuous_scale=["#38BDF8", "#7C83FF"],
        labels={"reorder_quantity": "Total Units to Reorder", "supplier": "Supplier"},
    )
    fig.update_traces(textposition="outside")
    fig.update_layout(coloraxis_showscale=False)
    return _apply_dark_theme(fig, "Supplier-wise Reorder Quantities (Units)")


def chart_supplier_expenditure(df: pd.DataFrame) -> go.Figure:
    """Bar chart of estimated reorder expenditure (INR) per supplier."""
    reorder_df = df[df["needs_reorder"]]
    if reorder_df.empty:
        fig = go.Figure()
        fig.add_annotation(
            text="No reorder expenditure required",
            showarrow=False,
            font=dict(color="#34D399", size=14),
        )
        return _apply_dark_theme(fig, "Supplier-wise Estimated Expenditure (INR)")

    agg = (
        reorder_df.groupby("supplier", as_index=False)["estimated_reorder_cost"]
        .sum()
        .sort_values("estimated_reorder_cost", ascending=False)
    )
    fig = px.bar(
        agg,
        x="supplier",
        y="estimated_reorder_cost",
        text=agg["estimated_reorder_cost"].map(lambda v: f"₹{v:,.0f}"),
        color="estimated_reorder_cost",
        color_continuous_scale=["#34D399", "#38BDF8", "#7C83FF"],
        labels={
            "supplier": "Supplier",
            "estimated_reorder_cost": "Estimated Cost (INR)",
        },
    )
    fig.update_traces(textposition="outside")
    fig.update_layout(coloraxis_showscale=False)
    return _apply_dark_theme(fig, "Supplier-wise Estimated Reorder Expenditure (INR)")


def chart_top_urgent_products(df: pd.DataFrame, top_n: int = 12) -> go.Figure:
    """Horizontal bar chart of the most urgent products ranked by lowest days remaining."""
    urgent = df[df["needs_reorder"]].copy()
    if urgent.empty:
        fig = go.Figure()
        fig.add_annotation(
            text="All valid products have sufficient stock coverage",
            showarrow=False,
            font=dict(color="#34D399", size=14),
        )
        return _apply_dark_theme(fig, "Top Products Requiring Urgent Attention")

    urgent = urgent.sort_values(
        by=["urgency_rank", "days_of_stock_remaining", "estimated_reorder_cost"],
        ascending=[True, True, False],
    ).head(top_n)
    urgent["label"] = urgent["sku"] + " · " + urgent["product_name"].str.slice(0, 26)
    urgent = urgent.iloc[::-1]  # reverse for horizontal bar top-down order

    fig = px.bar(
        urgent,
        x="days_of_stock_remaining",
        y="label",
        orientation="h",
        color="urgency",
        color_discrete_map=URGENCY_COLORS,
        hover_data={
            "supplier": True,
            "lead_time_days": True,
            "reorder_quantity": True,
            "estimated_reorder_cost": ":.2f",
        },
        labels={
            "days_of_stock_remaining": "Days of Stock Remaining",
            "label": "Product",
            "urgency": "Urgency",
        },
    )
    return _apply_dark_theme(fig, f"Top {len(urgent)} Products Requiring Urgent Attention")
