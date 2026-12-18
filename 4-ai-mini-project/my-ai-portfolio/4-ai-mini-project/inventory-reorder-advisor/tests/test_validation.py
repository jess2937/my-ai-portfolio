"""Tests for CSV loading and Pandas-based inventory validation."""

from __future__ import annotations

from config.settings import SAMPLE_CSV_PATH
from core.validation import load_and_validate_csv


def test_tc01_valid_sample_inventory_csv() -> None:
    """TC-01: Valid sample inventory.csv loads with >= 70 unique SKUs and zero errors."""
    result = load_and_validate_csv(str(SAMPLE_CSV_PATH))
    assert not result.is_fatal
    assert result.total_rows >= 70
    assert result.valid_rows == result.total_rows
    assert result.invalid_rows == 0
    assert result.dataframe["sku"].nunique() == result.total_rows


def test_tc02_missing_mandatory_columns() -> None:
    """TC-02: CSV missing mandatory columns produces a fatal validation error."""
    csv_bytes = b"sku,product_name,supplier,stock_on_hand\nSKU-1,Mouse,Apex,10\n"
    result = load_and_validate_csv(csv_bytes)
    assert result.is_fatal
    assert any("Missing mandatory column" in msg for msg in result.fatal_errors)


def test_tc02b_incorrect_column_names() -> None:
    """TC-02B: CSV with renamed/incorrect headers rejects cleanly with details."""
    csv_bytes = (
        b"item_code,product_name,supplier,stock_on_hand,avg_daily_sales,lead_time_days,unit_cost\n"
        b"SKU-1,Mouse,Apex,10,2,3,500\n"
    )
    result = load_and_validate_csv(csv_bytes)
    assert result.is_fatal
    assert any("sku" in msg and "item_code" in msg for msg in result.fatal_errors)


def test_tc03_empty_csv() -> None:
    """TC-03: Completely empty CSV fails with a clear empty-file error."""
    result = load_and_validate_csv(b"")
    assert result.is_fatal
    assert any("empty" in msg.lower() for msg in result.fatal_errors)


def test_tc03b_header_only_csv() -> None:
    """TC-03B: Header-only CSV with zero rows fails cleanly."""
    csv_bytes = b"sku,product_name,supplier,stock_on_hand,avg_daily_sales,lead_time_days,unit_cost\n"
    result = load_and_validate_csv(csv_bytes)
    assert result.is_fatal
    assert any("zero inventory rows" in msg.lower() for msg in result.fatal_errors)


def test_tc05_negative_stock_flagged_not_discarded() -> None:
    """TC-05: Negative stock is flagged as a data error and preserved (not silently dropped)."""
    csv_bytes = (
        b"sku,product_name,supplier,stock_on_hand,avg_daily_sales,lead_time_days,unit_cost\n"
        b"SKU-NEG,Broken Record,Apex,-5,2.0,4,500\n"
        b"SKU-OK,Good Record,Apex,20,2.0,4,500\n"
    )
    result = load_and_validate_csv(csv_bytes)
    assert not result.is_fatal
    assert result.total_rows == 2
    assert result.valid_rows == 1
    assert result.invalid_rows == 1
    neg_row = result.dataframe[result.dataframe["sku"] == "SKU-NEG"].iloc[0]
    assert bool(neg_row["is_valid_record"]) is False
    assert "Negative stock" in str(neg_row["validation_issue"])


def test_tc06_duplicate_sku_detected() -> None:
    """TC-06: Duplicate SKUs are detected and flagged without silent deletion."""
    csv_bytes = (
        b"sku,product_name,supplier,stock_on_hand,avg_daily_sales,lead_time_days,unit_cost\n"
        b"SKU-DUP,Item A,Apex,10,2,4,100\n"
        b"SKU-DUP,Item B,Apex,15,3,4,200\n"
    )
    result = load_and_validate_csv(csv_bytes)
    assert not result.is_fatal
    assert result.total_rows == 2
    assert result.invalid_rows == 2
    assert any("duplicate sku" in w.lower() for w in result.warnings)


def test_tc11_invalid_numeric_and_missing_values() -> None:
    """TC-11: Non-numeric values, negative sales, invalid lead time, and missing cells are caught."""
    csv_bytes = (
        b"sku,product_name,supplier,stock_on_hand,avg_daily_sales,lead_time_days,unit_cost\n"
        b"SKU-BAD1,Bad Num,Apex,abc,2,4,100\n"
        b"SKU-BAD2,,Apex,10,-1,0,-50\n"
    )
    result = load_and_validate_csv(csv_bytes)
    assert not result.is_fatal
    assert result.invalid_rows == 2
    issues_joined = " | ".join(r["issue"] for r in result.row_issues)
    assert "Invalid numeric value" in issues_joined
    assert "Missing value" in issues_joined
    assert "Negative avg_daily_sales" in issues_joined
    assert "lead_time_days" in issues_joined
    assert "Negative unit_cost" in issues_joined


def test_tc12_invalid_binary_encoding() -> None:
    """TC-12: Binary or non-UTF8 content fails gracefully with encoding error."""
    result = load_and_validate_csv(b"\xff\xfe\x00\x00invalid_binary")
    assert result.is_fatal
    assert len(result.fatal_errors) == 1
