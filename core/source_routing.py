"""
Source-of-truth routing for validation cases.

This module interprets a test-case row (usually from a pandas DataFrame read
from Excel) and dispatches to a provider based on the explicit `Source` field.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping, Optional, Tuple

from core.excel_provider import ExcelProvider, ExcelRef
from core.pdf_provider import PdfProvider
from core.snowflake_provider import SnowflakeMcpClient, SnowflakeQuery


@dataclass(frozen=True)
class RoutedTruth:
    source: str
    truth: str
    details: Mapping[str, Any]


def _get_str(row: Mapping[str, Any], key: str) -> str:
    v = row.get(key, "")
    if v is None:
        return ""
    return str(v).strip()


def compute_source_of_truth(
    row: Mapping[str, Any],
    *,
    excel_file_path: Optional[str] = None,
    snowflake_client: Optional[SnowflakeMcpClient] = None,
    pdf_provider: Optional[PdfProvider] = None,
    excel_provider: Optional[ExcelProvider] = None,
) -> RoutedTruth:
    """
    Compute source-of-truth based on explicit routing metadata.

    Expected row keys (case-sensitive, per plan):
      - Source: "snowflake" | "excel" | "pdf"
      - Expected: optional curated expected answer (may be used by callers)
      - GoldenSQL: optional, for Snowflake deterministic truth
      - PdfPath: optional, for PDF extraction
      - ExcelRef: optional, for Excel cell/range reference

    Args:
        row: A dict-like view of a row (e.g., pandas Series converted via to_dict()).
        excel_file_path: Path to the input Excel test case file; required for excel source
            unless an ExcelProvider is passed that already knows the file.
        snowflake_client: Optional configured client; if not supplied one will be created
            from environment variables.
        pdf_provider: Optional configured provider; defaults to PdfProvider().
        excel_provider: Optional configured provider; defaults to ExcelProvider(excel_file_path).
    """
    source = _get_str(row, "Source").lower()
    if not source:
        raise ValueError("Missing required column 'Source' in test case row.")

    if source == "snowflake":
        golden_sql = _get_str(row, "GoldenSQL")
        if not golden_sql:
            raise ValueError("Source is 'snowflake' but 'GoldenSQL' is empty.")
        client = snowflake_client or SnowflakeMcpClient.from_env()
        query = SnowflakeQuery(sql=golden_sql)
        truth, raw = client.execute(query)
        return RoutedTruth(source="snowflake", truth=truth, details={"raw": raw, "sql": golden_sql})

    if source == "excel":
        excel_ref_raw = _get_str(row, "ExcelRef")
        if not excel_ref_raw:
            raise ValueError("Source is 'excel' but 'ExcelRef' is empty.")
        provider = excel_provider or ExcelProvider(excel_file_path)
        excel_ref = ExcelRef.parse(excel_ref_raw)
        truth = provider.lookup(excel_ref)
        return RoutedTruth(source="excel", truth=truth, details={"excel_ref": excel_ref_raw})

    if source == "pdf":
        pdf_path = _get_str(row, "PdfPath")
        if not pdf_path:
            raise ValueError("Source is 'pdf' but 'PdfPath' is empty.")
        provider = pdf_provider or PdfProvider()
        truth, meta = provider.extract_text(pdf_path)
        return RoutedTruth(source="pdf", truth=truth, details=meta)

    raise ValueError(f"Unsupported Source '{source}'. Expected one of: snowflake, excel, pdf.")

