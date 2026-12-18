"""High-level inventory analysis pipeline combining validation, calculation, and filtering."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, BinaryIO, Optional, Union

import pandas as pd

from config.settings import DEFAULT_SAFETY_STOCK_DAYS
from core.calculations import (
    InventoryKPIs,
    calculate_inventory_metrics,
    group_reorders_by_supplier,
    prepare_reorder_export_df,
    summarize_inventory_kpis,
)
from core.validation import ValidationResult, load_and_validate_csv


@dataclass
class InventoryAnalysis:
    """Complete result of validating and analyzing an inventory dataset."""

    validation: ValidationResult
    calculated_df: pd.DataFrame
    kpis: Optional[InventoryKPIs]
    supplier_groups: dict[str, dict[str, Any]]
    reorder_export_df: pd.DataFrame


def analyze_inventory_source(
    source: Union[bytes, BinaryIO, str],
    safety_stock_days: int = DEFAULT_SAFETY_STOCK_DAYS,
) -> InventoryAnalysis:
    """Run validation followed by deterministic Pandas inventory calculations."""
    validation = load_and_validate_csv(source)
    if validation.is_fatal:
        return InventoryAnalysis(
            validation=validation,
            calculated_df=pd.DataFrame(),
            kpis=None,
            supplier_groups={},
            reorder_export_df=pd.DataFrame(),
        )

    return recalculate_from_validated(validation, safety_stock_days=safety_stock_days)


def recalculate_from_validated(
    validation: ValidationResult,
    safety_stock_days: int = DEFAULT_SAFETY_STOCK_DAYS,
) -> InventoryAnalysis:
    """Recompute inventory metrics from already-validated data when buffer changes."""
    calculated_df = calculate_inventory_metrics(
        validation.dataframe,
        safety_stock_days=safety_stock_days,
    )
    kpis = summarize_inventory_kpis(
        calculated_df,
        safety_stock_days=safety_stock_days,
    )
    supplier_groups = group_reorders_by_supplier(calculated_df)
    reorder_export_df = prepare_reorder_export_df(calculated_df)

    return InventoryAnalysis(
        validation=validation,
        calculated_df=calculated_df,
        kpis=kpis,
        supplier_groups=supplier_groups,
        reorder_export_df=reorder_export_df,
    )


def filter_inventory_df(
    df: pd.DataFrame,
    search_query: str = "",
    suppliers: Optional[list[str]] = None,
    urgencies: Optional[list[str]] = None,
    stock_filter: str = "All",
) -> pd.DataFrame:
    """Apply search, supplier, urgency, and stock-level filters using Pandas."""
    if df.empty:
        return df

    filtered = df.copy()

    if search_query.strip():
        q = search_query.strip().lower()
        mask = filtered["sku"].str.lower().str.contains(q, na=False) | filtered[
            "product_name"
        ].str.lower().str.contains(q, na=False)
        filtered = filtered[mask]

    if suppliers:
        filtered = filtered[filtered["supplier"].isin(suppliers)]

    if urgencies:
        filtered = filtered[filtered["urgency"].isin(urgencies)]

    if stock_filter == "Out of Stock (<= 0)":
        filtered = filtered[filtered["stock_on_hand"] <= 0]
    elif stock_filter == "Reorder Required":
        filtered = filtered[filtered["needs_reorder"]]
    elif stock_filter == "Healthy Stock":
        filtered = filtered[filtered["urgency"] == "NORMAL"]
    elif stock_filter == "Zero Demand / Manual Review":
        filtered = filtered[filtered["urgency"] == "MANUAL REVIEW"]
    elif stock_filter == "Data Errors":
        filtered = filtered[~filtered["is_valid_record"]]

    return filtered
