"""Tests for Pandas inventory calculations, urgency, supplier grouping, and CSV export."""

from __future__ import annotations

import pandas as pd

from core.inventory import analyze_inventory_source, filter_inventory_df


def test_tc04_zero_average_daily_sales() -> None:
    """TC-04: Zero avg_daily_sales avoids division by zero, shows 'No current demand', and skips auto-reorder."""
    csv_bytes = (
        b"sku,product_name,supplier,stock_on_hand,avg_daily_sales,lead_time_days,unit_cost\n"
        b"SKU-ZERO,Slow Item,Bharat Supplies,12,0,5,250\n"
    )
    analysis = analyze_inventory_source(csv_bytes, safety_stock_days=3)
    assert not analysis.validation.is_fatal
    row = analysis.calculated_df.iloc[0]
    assert pd.isna(row["days_of_stock_remaining"])
    assert row["days_remaining_display"] == "No current demand"
    assert bool(row["needs_reorder"]) is False
    assert int(row["reorder_quantity"]) == 0
    assert row["urgency"] == "MANUAL REVIEW"


def test_tc05b_negative_stock_excluded_from_reorders() -> None:
    """TC-05B: Negative stock record is never included in automated reorder quantities or supplier groups."""
    csv_bytes = (
        b"sku,product_name,supplier,stock_on_hand,avg_daily_sales,lead_time_days,unit_cost\n"
        b"SKU-NEG,Negative Stock Item,Apex, -4, 5.0, 4, 100\n"
        b"SKU-POS,Valid Low Item,Apex, 4, 5.0, 4, 100\n"
    )
    analysis = analyze_inventory_source(csv_bytes, safety_stock_days=3)
    neg = analysis.calculated_df[analysis.calculated_df["sku"] == "SKU-NEG"].iloc[0]
    assert bool(neg["needs_reorder"]) is False
    assert int(neg["reorder_quantity"]) == 0
    assert neg["urgency"] == "DATA ERROR"
    assert analysis.kpis is not None
    assert analysis.kpis.products_requiring_reorder == 1
    assert "SKU-NEG" not in [i["sku"] for i in analysis.supplier_groups["Apex"]["items"]]


def test_tc07_insufficient_stock_reorder_calculation_and_urgency() -> None:
    """TC-07: Insufficient stock triggers CRITICAL/HIGH flag and exact ceil reorder quantity & cost."""
    # Case A: stock=5, sales=2.5 -> 2.0 days left <= 0.5*6 (3.0) -> CRITICAL
    # Reorder qty = ceil((6 + 3) * 2.5 - 5) = ceil(22.5 - 5) = ceil(17.5) = 18
    # Case B: stock=12, sales=3.0 -> 4.0 days left < 6 lead time (and > 3.0) -> HIGH
    # Reorder qty = ceil((6 + 3) * 3.0 - 12) = ceil(27 - 12) = 15
    csv_bytes = (
        b"sku,product_name,supplier,stock_on_hand,avg_daily_sales,lead_time_days,unit_cost\n"
        b"SKU-CRIT,Critical Widget,Apex,5,2.5,6,100.50\n"
        b"SKU-HIGH,High Widget,Apex,12,3.0,6,200.00\n"
    )
    analysis = analyze_inventory_source(csv_bytes, safety_stock_days=3)
    df = analysis.calculated_df.set_index("sku")

    assert df.loc["SKU-CRIT", "urgency"] == "CRITICAL"
    assert bool(df.loc["SKU-CRIT", "needs_reorder"]) is True
    assert int(df.loc["SKU-CRIT", "reorder_quantity"]) == 18
    assert float(df.loc["SKU-CRIT", "estimated_reorder_cost"]) == 1809.0

    assert df.loc["SKU-HIGH", "urgency"] == "HIGH"
    assert bool(df.loc["SKU-HIGH", "needs_reorder"]) is True
    assert int(df.loc["SKU-HIGH", "reorder_quantity"]) == 15
    assert float(df.loc["SKU-HIGH", "estimated_reorder_cost"]) == 3000.0

    assert analysis.kpis is not None
    assert analysis.kpis.total_reorder_units == 33
    assert analysis.kpis.total_estimated_reorder_cost == 4809.0


def test_tc08_sufficient_stock_normal_no_reorder() -> None:
    """TC-08: Sufficient stock (days_remaining >= lead_time_days) is NORMAL with 0 reorder quantity."""
    csv_bytes = (
        b"sku,product_name,supplier,stock_on_hand,avg_daily_sales,lead_time_days,unit_cost\n"
        b"SKU-NORM,Healthy Item,Apex,40,4.0,5,150\n"
        b"SKU-EDGE,Exact Lead Item,Apex,20,4.0,5,150\n"
    )
    analysis = analyze_inventory_source(csv_bytes, safety_stock_days=3)
    df = analysis.calculated_df.set_index("sku")
    assert df.loc["SKU-NORM", "urgency"] == "NORMAL"
    assert bool(df.loc["SKU-NORM", "needs_reorder"]) is False
    assert int(df.loc["SKU-NORM", "reorder_quantity"]) == 0
    assert df.loc["SKU-EDGE", "urgency"] == "NORMAL"
    assert bool(df.loc["SKU-EDGE", "needs_reorder"]) is False
    assert analysis.supplier_groups == {}


def test_tc09_multiple_products_same_supplier_grouped() -> None:
    """TC-09: Multiple flagged SKUs from one supplier aggregate accurately into a single supplier group."""
    csv_bytes = (
        b"sku,product_name,supplier,stock_on_hand,avg_daily_sales,lead_time_days,unit_cost\n"
        b"SKU-A1,Item 1,Kaveri Co,2,2.0,4,50\n"
        b"SKU-A2,Item 2,Kaveri Co,4,2.0,4,100\n"
        b"SKU-A3,Item 3 Healthy,Kaveri Co,50,2.0,4,100\n"
    )
    analysis = analyze_inventory_source(csv_bytes, safety_stock_days=3)
    assert list(analysis.supplier_groups.keys()) == ["Kaveri Co"]
    grp = analysis.supplier_groups["Kaveri Co"]
    # SKU-A1: (4+3)*2 - 2 = 12 units -> 600
    # SKU-A2: (4+3)*2 - 4 = 10 units -> 1000
    assert grp["item_count"] == 2
    assert grp["total_reorder_units"] == 22
    assert grp["total_estimated_cost"] == 1600.0
    assert {it["sku"] for it in grp["items"]} == {"SKU-A1", "SKU-A2"}


def test_tc10_multiple_suppliers_and_csv_export() -> None:
    """TC-10: Multiple suppliers receive isolated groups and CSV export matches flagged rows."""
    csv_bytes = (
        b"sku,product_name,supplier,stock_on_hand,avg_daily_sales,lead_time_days,unit_cost\n"
        b"SKU-S1,Prod 1,Supplier Alpha,0,2.0,5,100\n"
        b"SKU-S2,Prod 2,Supplier Beta,6,2.0,5,250\n"
        b"SKU-S3,Prod 3,Supplier Gamma,100,2.0,5,300\n"
    )
    analysis = analyze_inventory_source(csv_bytes, safety_stock_days=3)
    assert set(analysis.supplier_groups.keys()) == {"Supplier Alpha", "Supplier Beta"}
    assert "Supplier Gamma" not in analysis.supplier_groups

    export_df = analysis.reorder_export_df
    assert len(export_df) == 2
    assert set(export_df["sku"]) == {"SKU-S1", "SKU-S2"}

    # Changing safety buffer updates quantities dynamically
    analysis_buf5 = analyze_inventory_source(csv_bytes, safety_stock_days=5)
    assert analysis_buf5.kpis is not None
    assert analysis.kpis is not None
    assert analysis_buf5.kpis.total_reorder_units > analysis.kpis.total_reorder_units


def test_tc13_filtering_helpers() -> None:
    """TC-13: Search, supplier, urgency, and stock-level filters behave consistently."""
    csv_bytes = (
        b"sku,product_name,supplier,stock_on_hand,avg_daily_sales,lead_time_days,unit_cost\n"
        b"SKU-101,Wireless Mouse,Apex,0,2.0,4,500\n"
        b"SKU-102,Office Paper,Bharat,50,2.0,4,200\n"
    )
    analysis = analyze_inventory_source(csv_bytes, safety_stock_days=3)
    filtered = filter_inventory_df(
        analysis.calculated_df,
        search_query="mouse",
        suppliers=["Apex"],
        urgencies=["CRITICAL"],
        stock_filter="Out of Stock (<= 0)",
    )
    assert len(filtered) == 1
    assert filtered.iloc[0]["sku"] == "SKU-101"
