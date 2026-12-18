"""CSV loading and Pandas-based inventory data validation."""

from __future__ import annotations

import io
from dataclasses import dataclass, field
from typing import BinaryIO, Union

import numpy as np
import pandas as pd

from config.settings import MANDATORY_COLUMNS

NUMERIC_COLUMNS: tuple[str, ...] = (
    "stock_on_hand",
    "avg_daily_sales",
    "lead_time_days",
    "unit_cost",
)
TEXT_COLUMNS: tuple[str, ...] = ("sku", "product_name", "supplier")


@dataclass
class ValidationResult:
    """Structured outcome of CSV parsing and inventory validation."""

    is_fatal: bool
    dataframe: pd.DataFrame = field(default_factory=pd.DataFrame)
    fatal_errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    row_issues: list[dict[str, str]] = field(default_factory=list)
    total_rows: int = 0
    valid_rows: int = 0
    invalid_rows: int = 0

    @property
    def has_row_issues(self) -> bool:
        return len(self.row_issues) > 0


def _decode_csv_bytes(raw_bytes: bytes) -> str:
    """Decode uploaded CSV bytes cleanly, rejecting binary or invalid encodings."""
    if not raw_bytes or not raw_bytes.strip():
        raise ValueError("The uploaded CSV file is empty.")

    # Reject obvious binary files containing null bytes
    if b"\x00" in raw_bytes[:4096]:
        raise UnicodeDecodeError("utf-8", raw_bytes[:10], 0, 1, "Binary null bytes detected")

    for encoding in ("utf-8-sig", "utf-8"):
        try:
            return raw_bytes.decode(encoding)
        except UnicodeDecodeError:
            continue

    raise ValueError(
        "Unable to decode file as UTF-8 CSV. Please save the file with UTF-8 encoding and try again."
    )


def load_and_validate_csv(
    source: Union[bytes, BinaryIO, str, io.BytesIO]
) -> ValidationResult:
    """
    Read and validate an inventory CSV against mandatory schema and business rules.

    Structural failures (empty file, invalid encoding/CSV syntax, missing/wrong columns)
    produce a fatal error. Row-level data errors (negative stock, negative sales, invalid
    lead times, negative unit costs, missing values, invalid numerics, duplicate SKUs) are
    flagged on each affected row without silently discarding records.
    """
    try:
        if isinstance(source, (bytes, bytearray)):
            raw_bytes = bytes(source)
        elif hasattr(source, "getvalue"):
            raw_bytes = source.getvalue()
        elif hasattr(source, "read"):
            if hasattr(source, "seek"):
                source.seek(0)
            raw_bytes = source.read()
        elif isinstance(source, str):
            with open(source, "rb") as fh:
                raw_bytes = fh.read()
        else:
            return ValidationResult(
                is_fatal=True,
                fatal_errors=["Unsupported CSV input source provided."],
            )

        text_content = _decode_csv_bytes(raw_bytes)
        df = pd.read_csv(io.StringIO(text_content), dtype=str, keep_default_na=True)
    except ValueError as exc:
        return ValidationResult(is_fatal=True, fatal_errors=[str(exc)])
    except pd.errors.EmptyDataError:
        return ValidationResult(
            is_fatal=True,
            fatal_errors=["The uploaded CSV file contains no data or headers."],
        )
    except pd.errors.ParserError as exc:
        return ValidationResult(
            is_fatal=True,
            fatal_errors=[f"Invalid CSV formatting/parsing error: {exc}"],
        )
    except Exception as exc:
        return ValidationResult(
            is_fatal=True,
            fatal_errors=[f"Failed to read CSV file: {exc}"],
        )

    # Normalize surrounding whitespace on column headers for inspection,
    # while still catching wrong column names.
    original_columns = list(df.columns)
    cleaned_columns = [str(col).strip() for col in original_columns]
    df.columns = cleaned_columns

    missing_cols = [col for col in MANDATORY_COLUMNS if col not in cleaned_columns]
    unexpected_cols = [col for col in cleaned_columns if col not in MANDATORY_COLUMNS]

    if missing_cols:
        err_msg = f"Missing mandatory column(s): {', '.join(missing_cols)}."
        if unexpected_cols:
            err_msg += f" Found unrecognized column(s): {', '.join(unexpected_cols)}."
        err_msg += f" Required columns are: {', '.join(MANDATORY_COLUMNS)}."
        return ValidationResult(is_fatal=True, fatal_errors=[err_msg])

    if df.empty:
        return ValidationResult(
            is_fatal=True,
            fatal_errors=["The CSV file has valid headers but contains zero inventory rows."],
        )

    # Keep mandatory columns in canonical order plus any extra columns untouched
    working_df = df.copy()
    for col in TEXT_COLUMNS:
        working_df[col] = working_df[col].apply(
            lambda v: "" if pd.isna(v) else str(v).strip()
        )

    # Parse numeric columns while preserving raw string values for diagnostics
    parsed_numeric: dict[str, pd.Series] = {}
    for col in NUMERIC_COLUMNS:
        raw_series = working_df[col].apply(
            lambda v: "" if pd.isna(v) else str(v).strip()
        )
        numeric_series = pd.to_numeric(raw_series, errors="coerce")
        # Treat inf / -inf as invalid numeric
        numeric_series = numeric_series.replace([np.inf, -np.inf], np.nan)
        parsed_numeric[col] = numeric_series
        working_df[f"_{col}_raw"] = raw_series
        working_df[col] = numeric_series

    # Detect duplicate SKUs (case-insensitive after stripping, ignoring blanks)
    sku_normalized = working_df["sku"].str.upper()
    non_empty_sku_mask = sku_normalized != ""
    dup_mask = non_empty_sku_mask & sku_normalized.duplicated(keep=False)

    row_issues: list[dict[str, str]] = []
    row_error_messages: list[str] = []
    row_valid_flags: list[bool] = []
    warning_buckets: dict[str, int] = {
        "missing_values": 0,
        "invalid_numeric": 0,
        "duplicate_sku": 0,
        "negative_stock": 0,
        "negative_sales": 0,
        "invalid_lead_time": 0,
        "negative_unit_cost": 0,
    }

    for idx, row in working_df.iterrows():
        issues_for_row: list[str] = []
        row_num = int(idx) + 2  # CSV 1-based line number including header

        # 1. Missing text values
        for col in TEXT_COLUMNS:
            if not row[col]:
                issues_for_row.append(f"Missing value in '{col}'")
                warning_buckets["missing_values"] += 1

        # 2. Duplicate SKU
        if bool(dup_mask.iloc[idx]):
            issues_for_row.append(f"Duplicate SKU '{row['sku']}'")
            warning_buckets["duplicate_sku"] += 1

        # 3. Numeric missing or unparseable
        for col in NUMERIC_COLUMNS:
            raw_val = row[f"_{col}_raw"]
            num_val = row[col]
            if raw_val == "":
                issues_for_row.append(f"Missing value in '{col}'")
                warning_buckets["missing_values"] += 1
            elif pd.isna(num_val):
                issues_for_row.append(f"Invalid numeric value '{raw_val}' in '{col}'")
                warning_buckets["invalid_numeric"] += 1

        # 4. Domain range checks (only when numeric parsed successfully)
        stock_val = row["stock_on_hand"]
        if pd.notna(stock_val) and stock_val < 0:
            issues_for_row.append(
                f"Negative stock ({stock_val:g}) — excluded from automated reorder until corrected"
            )
            warning_buckets["negative_stock"] += 1

        sales_val = row["avg_daily_sales"]
        if pd.notna(sales_val) and sales_val < 0:
            issues_for_row.append(f"Negative avg_daily_sales ({sales_val:g})")
            warning_buckets["negative_sales"] += 1

        lead_val = row["lead_time_days"]
        if pd.notna(lead_val) and lead_val <= 0:
            issues_for_row.append(
                f"Invalid or non-positive lead_time_days ({lead_val:g})"
            )
            warning_buckets["invalid_lead_time"] += 1

        cost_val = row["unit_cost"]
        if pd.notna(cost_val) and cost_val < 0:
            issues_for_row.append(f"Negative unit_cost ({cost_val:g})")
            warning_buckets["negative_unit_cost"] += 1

        is_valid = len(issues_for_row) == 0
        row_valid_flags.append(is_valid)
        joined_issues = "; ".join(issues_for_row)
        row_error_messages.append(joined_issues)

        if not is_valid:
            row_issues.append(
                {
                    "csv_row": str(row_num),
                    "sku": row["sku"] or "(missing SKU)",
                    "product_name": row["product_name"] or "(missing name)",
                    "issue": joined_issues,
                }
            )

    # Drop temporary raw columns
    helper_cols = [f"_{col}_raw" for col in NUMERIC_COLUMNS]
    working_df = working_df.drop(columns=helper_cols)

    working_df["is_valid_record"] = row_valid_flags
    working_df["validation_issue"] = row_error_messages

    warnings: list[str] = []
    if warning_buckets["negative_stock"] > 0:
        warnings.append(
            f"{warning_buckets['negative_stock']} record(s) have negative stock and are isolated as data errors."
        )
    if warning_buckets["duplicate_sku"] > 0:
        warnings.append(
            f"{warning_buckets['duplicate_sku']} record(s) share duplicate SKU values."
        )
    if warning_buckets["missing_values"] > 0:
        warnings.append(
            f"{warning_buckets['missing_values']} missing field value(s) detected."
        )
    if warning_buckets["invalid_numeric"] > 0:
        warnings.append(
            f"{warning_buckets['invalid_numeric']} invalid non-numeric value(s) detected."
        )
    if warning_buckets["negative_sales"] > 0:
        warnings.append(
            f"{warning_buckets['negative_sales']} record(s) have negative avg_daily_sales."
        )
    if warning_buckets["invalid_lead_time"] > 0:
        warnings.append(
            f"{warning_buckets['invalid_lead_time']} record(s) have invalid/non-positive lead_time_days."
        )
    if warning_buckets["negative_unit_cost"] > 0:
        warnings.append(
            f"{warning_buckets['negative_unit_cost']} record(s) have negative unit_cost."
        )
    if unexpected_cols:
        warnings.append(
            f"Extra non-standard column(s) ignored in calculations: {', '.join(unexpected_cols)}."
        )

    valid_count = int(sum(row_valid_flags))
    total_count = len(working_df)

    return ValidationResult(
        is_fatal=False,
        dataframe=working_df,
        fatal_errors=[],
        warnings=warnings,
        row_issues=row_issues,
        total_rows=total_count,
        valid_rows=valid_count,
        invalid_rows=total_count - valid_count,
    )
