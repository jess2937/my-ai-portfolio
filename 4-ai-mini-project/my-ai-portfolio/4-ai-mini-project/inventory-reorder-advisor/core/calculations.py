"""Deterministic Pandas-based inventory calculation engine."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd

from config.settings import DEFAULT_SAFETY_STOCK_DAYS

URGENCY_ORDER = {
    "CRITICAL": 0,
    "HIGH": 1,
    "NORMAL": 2,
    "MANUAL REVIEW": 3,
    "DATA ERROR": 4,
}


@dataclass
class InventoryKPIs:
    """Aggregate inventory and reorder KPIs computed deterministically via Pandas."""

    total_skus: int
    valid_skus: int
    data_error_count: int
    manual_review_count: int
    products_requiring_reorder: int
    critical_count: int
    high_count: int
    normal_count: int
    total_suppliers: int
    suppliers_requiring_requests: int
    total_reorder_units: int
    total_estimated_reorder_cost: float
    avg_days_remaining_positive_demand: float | None
    safety_stock_days: int


def calculate_inventory_metrics(
    validated_df: pd.DataFrame,
    safety_stock_days: int = DEFAULT_SAFETY_STOCK_DAYS,
) -> pd.DataFrame:
    """
    Compute days of stock remaining, reorder flags, reorder quantities,
    estimated costs, and urgency levels using Pandas.

    Note:
        The default 3-day safety stock buffer is a configurable application
        assumption (not explicitly prescribed in the AI-13 brief).
        Records marked `is_valid_record == False` (such as negative stock)
        are preserved with `urgency = "DATA ERROR"` and excluded from
        automated reorder calculations.
    """
    if safety_stock_days < 0:
        raise ValueError("safety_stock_days cannot be negative.")

    df = validated_df.copy()

    if "is_valid_record" not in df.columns:
        df["is_valid_record"] = True
    if "validation_issue" not in df.columns:
        df["validation_issue"] = ""

    valid_mask = df["is_valid_record"].astype(bool)
    pos_sales_mask = valid_mask & (df["avg_daily_sales"] > 0)
    zero_sales_mask = valid_mask & (df["avg_daily_sales"] == 0)

    # A. Days of Stock Remaining (safe division without divide-by-zero)
    df["days_of_stock_remaining"] = np.nan
    df.loc[pos_sales_mask, "days_of_stock_remaining"] = (
        df.loc[pos_sales_mask, "stock_on_hand"]
        / df.loc[pos_sales_mask, "avg_daily_sales"]
    )

    # Human-readable duration column
    df["days_remaining_display"] = "Data Error"
    df.loc[zero_sales_mask, "days_remaining_display"] = "No current demand"
    df.loc[pos_sales_mask, "days_remaining_display"] = df.loc[
        pos_sales_mask, "days_of_stock_remaining"
    ].map(lambda val: f"{val:.1f} days")

    # B. Reorder Identification: Days of Stock Remaining < Lead Time Days
    df["needs_reorder"] = False
    df.loc[pos_sales_mask, "needs_reorder"] = (
        df.loc[pos_sales_mask, "days_of_stock_remaining"]
        < df.loc[pos_sales_mask, "lead_time_days"]
    )

    # C. Reorder Quantity (only for flagged positive-demand valid items)
    # Formula: max(0, ((Lead Time Days + Safety Stock Days) * Avg Daily Sales) - Stock on Hand)
    # Rounded up to the next whole unit.
    df["reorder_quantity"] = 0
    reorder_mask = df["needs_reorder"]
    if reorder_mask.any():
        raw_qty = (
            (df.loc[reorder_mask, "lead_time_days"] + float(safety_stock_days))
            * df.loc[reorder_mask, "avg_daily_sales"]
        ) - df.loc[reorder_mask, "stock_on_hand"]
        clipped_qty = np.maximum(0.0, raw_qty)
        df.loc[reorder_mask, "reorder_quantity"] = np.ceil(clipped_qty).astype(int)

    # D. Financial Calculations
    df["estimated_reorder_cost"] = 0.0
    if reorder_mask.any():
        df.loc[reorder_mask, "estimated_reorder_cost"] = (
            df.loc[reorder_mask, "reorder_quantity"]
            * df.loc[reorder_mask, "unit_cost"]
        ).round(2)

    # E. Urgency Classification
    df["urgency"] = "DATA ERROR"
    df.loc[zero_sales_mask, "urgency"] = "MANUAL REVIEW"

    if pos_sales_mask.any():
        days_rem = df.loc[pos_sales_mask, "days_of_stock_remaining"]
        lead_time = df.loc[pos_sales_mask, "lead_time_days"]
        stock = df.loc[pos_sales_mask, "stock_on_hand"]

        critical_cond = (stock <= 0) | (days_rem <= (lead_time / 2.0))
        high_cond = (~critical_cond) & (days_rem < lead_time)

        urgency_values = np.where(
            critical_cond,
            "CRITICAL",
            np.where(high_cond, "HIGH", "NORMAL"),
        )
        df.loc[pos_sales_mask, "urgency"] = urgency_values

    df["urgency_rank"] = df["urgency"].map(URGENCY_ORDER).fillna(99).astype(int)
    df["manual_review_required"] = zero_sales_mask | (~valid_mask)

    return df


def summarize_inventory_kpis(
    calculated_df: pd.DataFrame,
    safety_stock_days: int = DEFAULT_SAFETY_STOCK_DAYS,
) -> InventoryKPIs:
    """Calculate summary KPI metrics strictly from the calculated DataFrame."""
    total_skus = int(len(calculated_df))
    valid_mask = calculated_df["is_valid_record"].astype(bool)
    valid_skus = int(valid_mask.sum())
    data_error_count = int((~valid_mask).sum())

    urgency_counts = calculated_df["urgency"].value_counts().to_dict()
    critical_count = int(urgency_counts.get("CRITICAL", 0))
    high_count = int(urgency_counts.get("HIGH", 0))
    normal_count = int(urgency_counts.get("NORMAL", 0))
    manual_review_count = int(urgency_counts.get("MANUAL REVIEW", 0))

    reorder_df = calculated_df[calculated_df["needs_reorder"]]
    products_requiring_reorder = int(len(reorder_df))
    suppliers_requiring_requests = int(reorder_df["supplier"].nunique())
    total_suppliers = int(calculated_df.loc[valid_mask, "supplier"].nunique())
    total_reorder_units = int(reorder_df["reorder_quantity"].sum())
    total_estimated_reorder_cost = round(
        float(reorder_df["estimated_reorder_cost"].sum()), 2
    )

    pos_days = calculated_df.loc[
        valid_mask & (calculated_df["avg_daily_sales"] > 0),
        "days_of_stock_remaining",
    ].dropna()
    avg_days = round(float(pos_days.mean()), 2) if not pos_days.empty else None

    return InventoryKPIs(
        total_skus=total_skus,
        valid_skus=valid_skus,
        data_error_count=data_error_count,
        manual_review_count=manual_review_count,
        products_requiring_reorder=products_requiring_reorder,
        critical_count=critical_count,
        high_count=high_count,
        normal_count=normal_count,
        total_suppliers=total_suppliers,
        suppliers_requiring_requests=suppliers_requiring_requests,
        total_reorder_units=total_reorder_units,
        total_estimated_reorder_cost=total_estimated_reorder_cost,
        avg_days_remaining_positive_demand=avg_days,
        safety_stock_days=safety_stock_days,
    )


def group_reorders_by_supplier(
    calculated_df: pd.DataFrame,
) -> dict[str, dict[str, Any]]:
    """
    Group flagged reorder items by supplier with exact Pandas-calculated totals.

    Ensures strict supplier isolation: each supplier dictionary contains only
    items belonging to that supplier.
    """
    reorder_df = calculated_df[calculated_df["needs_reorder"]].copy()
    if reorder_df.empty:
        return {}

    reorder_df = reorder_df.sort_values(
        by=["supplier", "urgency_rank", "days_of_stock_remaining", "sku"],
        ascending=[True, True, True, True],
    )

    grouped: dict[str, dict[str, Any]] = {}
    for supplier_name, group_df in reorder_df.groupby("supplier", sort=True):
        items: list[dict[str, Any]] = []
        for _, row in group_df.iterrows():
            items.append(
                {
                    "sku": str(row["sku"]),
                    "product_name": str(row["product_name"]),
                    "stock_on_hand": float(row["stock_on_hand"]),
                    "avg_daily_sales": float(row["avg_daily_sales"]),
                    "days_of_stock_remaining": round(
                        float(row["days_of_stock_remaining"]), 1
                    ),
                    "lead_time_days": int(round(float(row["lead_time_days"]))),
                    "reorder_quantity": int(row["reorder_quantity"]),
                    "unit_cost": round(float(row["unit_cost"]), 2),
                    "estimated_reorder_cost": round(
                        float(row["estimated_reorder_cost"]), 2
                    ),
                    "urgency": str(row["urgency"]),
                }
            )

        total_units = int(group_df["reorder_quantity"].sum())
        total_cost = round(float(group_df["estimated_reorder_cost"].sum()), 2)
        max_lead_time = int(round(float(group_df["lead_time_days"].max())))
        critical_items = int((group_df["urgency"] == "CRITICAL").sum())

        grouped[str(supplier_name)] = {
            "supplier": str(supplier_name),
            "item_count": len(items),
            "critical_count": critical_items,
            "total_reorder_units": total_units,
            "total_estimated_cost": total_cost,
            "max_lead_time_days": max_lead_time,
            "items": items,
        }

    return grouped


def prepare_reorder_export_df(calculated_df: pd.DataFrame) -> pd.DataFrame:
    """Create a clean export DataFrame for flagged reorder items sorted by urgency."""
    reorder_df = calculated_df[calculated_df["needs_reorder"]].copy()
    reorder_df = reorder_df.sort_values(
        by=["urgency_rank", "supplier", "days_of_stock_remaining", "sku"],
        ascending=[True, True, True, True],
    )
    export_cols = [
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
    available_cols = [col for col in export_cols if col in reorder_df.columns]
    return reorder_df[available_cols].reset_index(drop=True)
