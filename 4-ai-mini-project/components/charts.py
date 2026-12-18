"""Interactive Plotly visualizations styled for dark rich iOS 26 Liquid Glass."""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go

from components.styling import IOS_COLORS, format_inr

FONT_STACK = 'Inter, -apple-system, BlinkMacSystemFont, "SF Pro Display", "Segoe UI", sans-serif'

URGENCY_DISPLAY_LABELS = {
    "CRITICAL": "Critical",
    "HIGH": "High",
    "WATCH": "Watch",
    "NORMAL": "Normal",
    "MANUAL REVIEW": "No Sales",
    "DATA ERROR": "Data Error",
}

URGENCY_COLORS = {
    "Critical": IOS_COLORS["critical"],
    "High": IOS_COLORS["high"],
    "Watch": IOS_COLORS["watch"],
    "Normal": IOS_COLORS["ok"],
    "No Sales": IOS_COLORS["nosales"],
    "Data Error": IOS_COLORS["error"],
}


def _format_inr_int(amount: float) -> str:
    """Format INR with Indian comma grouping and no decimal places."""
    return format_inr(round(float(amount))).split(".")[0]


def _truncate(text: str, max_len: int) -> str:
    """Truncate text cleanly with ellipsis when exceeding max_len."""
    clean = str(text).strip()
    if len(clean) <= max_len:
        return clean
    return clean[: max_len - 1].rstrip() + "…"


def _apply_dark_glass_layout(fig: go.Figure, title: str) -> go.Figure:
    """Apply transparent backgrounds, white text, light gridlines, and dark glass hover labels."""
    fig.update_layout(
        title=dict(
            text=title,
            font=dict(family=FONT_STACK, size=16, color="#FFFFFF"),
            x=0.0,
        ),
        height=340,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FONT_STACK, size=12, color="rgba(255,255,255,0.85)"),
        margin=dict(l=12, r=32, t=44, b=48),
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.18,
            xanchor="center",
            x=0.5,
            font=dict(family=FONT_STACK, size=12, color="rgba(255,255,255,0.85)"),
        ),
        hoverlabel=dict(
            bgcolor="rgba(30,27,75,0.92)",
            bordercolor="rgba(255,255,255,0.28)",
            font=dict(family=FONT_STACK, size=12, color="#FFFFFF"),
        ),
    )
    fig.update_xaxes(
        showline=False,
        zeroline=False,
        showgrid=False,
        tickfont=dict(family=FONT_STACK, size=12, color="rgba(255,255,255,0.85)"),
    )
    fig.update_yaxes(
        showline=False,
        zeroline=False,
        showgrid=True,
        gridcolor="rgba(255,255,255,0.1)",
        tickfont=dict(family=FONT_STACK, size=12, color="rgba(255,255,255,0.85)"),
    )
    return fig


def chart_urgency_donut(df: pd.DataFrame) -> go.Figure:
    """Donut chart of urgency distribution (hole 0.7, thin borders, center total SKUs)."""
    if df.empty:
        fig = go.Figure()
        fig.add_annotation(
            text="No inventory rows available",
            showarrow=False,
            font=dict(family=FONT_STACK, size=13, color="rgba(255,255,255,0.72)"),
        )
        return _apply_dark_glass_layout(fig, "Urgency Distribution")

    counts = df["urgency"].value_counts()
    ordered_keys = ["NORMAL", "WATCH", "HIGH", "CRITICAL", "MANUAL REVIEW", "DATA ERROR"]
    present_keys = [k for k in ordered_keys if k in counts.index] + [
        k for k in counts.index if k not in ordered_keys
    ]

    labels = [URGENCY_DISPLAY_LABELS.get(k, str(k).title()) for k in present_keys]
    values = [int(counts[k]) for k in present_keys]
    total_skus = int(len(df))
    colors = [URGENCY_COLORS.get(lbl, IOS_COLORS["nosales"]) for lbl in labels]
    slice_text = [
        f"{(v / total_skus) * 100:.0f}%" if total_skus > 0 and (v / total_skus) * 100 > 5.0 else ""
        for v in values
    ]

    fig = go.Figure(
        data=[
            go.Pie(
                labels=labels,
                values=values,
                hole=0.7,
                sort=False,
                marker=dict(
                    colors=colors,
                    line=dict(color="rgba(255,255,255,0.35)", width=1.5),
                ),
                text=slice_text,
                textinfo="text",
                textposition="inside",
                insidetextorientation="horizontal",
                textfont=dict(family=FONT_STACK, size=12, color="#FFFFFF"),
                hovertemplate="<b>%{label}</b><br>SKUs: %{value}<br>Share: %{percent}<extra></extra>",
            )
        ]
    )
    fig.add_annotation(
        text=f"<b>{total_skus}</b><br><span style='font-size:11px;color:rgba(255,255,255,0.68);'>Total SKUs</span>",
        x=0.5,
        y=0.5,
        showarrow=False,
        font=dict(family=FONT_STACK, size=22, color="#FFFFFF"),
    )
    return _apply_dark_glass_layout(fig, "Urgency Distribution")


def chart_supplier_reorder_cost(df: pd.DataFrame) -> go.Figure:
    """Horizontal bar chart of total reorder cost (INR) by supplier sorted descending."""
    flagged = df[df["needs_reorder"]].copy()
    if flagged.empty:
        fig = go.Figure()
        fig.add_annotation(
            text="No supplier reorder spend required",
            showarrow=False,
            font=dict(family=FONT_STACK, size=13, color=IOS_COLORS["ok"]),
        )
        return _apply_dark_glass_layout(fig, "Reorder Cost by Supplier")

    agg = (
        flagged.groupby("supplier", as_index=False)["estimated_reorder_cost"]
        .sum()
        .sort_values("estimated_reorder_cost", ascending=True)
    )
    short_names = [_truncate(s, 22) for s in agg["supplier"]]
    full_names = agg["supplier"].tolist()
    costs = [float(v) for v in agg["estimated_reorder_cost"]]
    inr_labels = [_format_inr_int(v) for v in costs]
    max_cost = max(costs) if costs else 0.0

    # Blue (#60A5FA) to Violet (#A78BFA) gradient interpolation across bars
    palette = ["#A78BFA", "#9692FA", "#8599FA", "#76A0FA", "#68A3FA", "#60A5FA"]
    bar_colors = [
        palette[int(idx * (len(palette) - 1) / max(1, len(costs) - 1))]
        for idx in range(len(costs))
    ]

    fig = go.Figure(
        data=[
            go.Bar(
                y=short_names,
                x=costs,
                orientation="h",
                marker=dict(color=bar_colors, cornerradius=8),
                text=inr_labels,
                textposition="outside",
                textfont=dict(family=FONT_STACK, size=12, color="rgba(255,255,255,0.88)"),
                customdata=list(zip(full_names, inr_labels)),
                hovertemplate="<b>%{customdata[0]}</b><br>Total Cost: %{customdata[1]}<extra></extra>",
                cliponaxis=False,
            )
        ]
    )
    _apply_dark_glass_layout(fig, "Reorder Cost by Supplier")
    fig.update_layout(showlegend=False)
    fig.update_yaxes(showgrid=False)
    fig.update_xaxes(
        showgrid=True,
        gridcolor="rgba(255,255,255,0.1)",
        range=[0, max_cost * 1.26 if max_cost > 0 else 1],
        title=dict(
            text="Estimated Cost (INR)",
            font=dict(family=FONT_STACK, size=12, color="rgba(255,255,255,0.68)"),
        ),
    )
    return fig


def chart_urgent_days_vs_lead(df: pd.DataFrame, top_n: int = 10) -> go.Figure:
    """Horizontal bars for top 10 urgent items: pale translucent lead time behind colored days left."""
    flagged = df[df["needs_reorder"]].copy()
    if flagged.empty:
        fig = go.Figure()
        fig.add_annotation(
            text="No urgent items flagged — all stock covers lead time",
            showarrow=False,
            font=dict(family=FONT_STACK, size=13, color=IOS_COLORS["ok"]),
        )
        return _apply_dark_glass_layout(fig, "Top 10 Urgent Items: Days Left vs Lead Time")

    top_items = (
        flagged.sort_values(
            by=["urgency_rank", "days_of_stock_remaining", "estimated_reorder_cost"],
            ascending=[True, True, False],
        )
        .head(top_n)
        .iloc[::-1]
    )

    labels = [
        _truncate(f"{row['sku']} · {row['product_name']}", 30)
        for _, row in top_items.iterrows()
    ]
    full_labels = [
        f"{row['sku']} · {row['product_name']}" for _, row in top_items.iterrows()
    ]
    days_left = [round(float(v), 1) for v in top_items["days_of_stock_remaining"]]
    lead_days = [int(round(float(v))) for v in top_items["lead_time_days"]]
    bar_colors = [
        IOS_COLORS["critical"] if str(u) == "CRITICAL" else IOS_COLORS["high"]
        for u in top_items["urgency"]
    ]

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            y=labels,
            x=lead_days,
            name="Lead Time",
            orientation="h",
            width=0.64,
            marker=dict(color="rgba(255,255,255,0.20)", cornerradius=6),
            customdata=full_labels,
            hovertemplate="<b>%{customdata}</b><br>Lead Time: %{x} days<extra></extra>",
        )
    )
    fig.add_trace(
        go.Bar(
            y=labels,
            x=days_left,
            name="Days Left",
            orientation="h",
            width=0.42,
            marker=dict(color=bar_colors, cornerradius=6),
            customdata=full_labels,
            hovertemplate="<b>%{customdata}</b><br>Days Left: %{x:.1f} days<extra></extra>",
        )
    )
    _apply_dark_glass_layout(fig, "Top 10 Urgent Items: Days Left vs Lead Time")
    fig.update_layout(barmode="overlay")
    fig.update_yaxes(showgrid=False)
    fig.update_xaxes(
        showgrid=True,
        gridcolor="rgba(255,255,255,0.1)",
        title=dict(
            text="Days",
            font=dict(family=FONT_STACK, size=12, color="rgba(255,255,255,0.68)"),
        ),
    )
    return fig
