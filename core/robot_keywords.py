"""
Robot Framework keyword library that reuses the Python test framework.

This lets non-technical users run validations via Robot's HTML reports, while we keep
all the routing/provider logic in Python.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Mapping, Tuple

from core.config import (
    MOCK_REPLY,
    MOCK_TEST,
    RAG_ENDPOINT,
    RAG_TIMEOUT,
    TEST_DATA_FILE,
)
from core.source_routing import compute_source_of_truth


class AiTestingKeywords:
    """
    Public methods become Robot keywords.

    Main keyword:
      - Run Cases From Excel  [excel_file_path]
    """

    def run_cases_from_excel(self, excel_file_path: str = "") -> None:
        """
        Run all cases from an Excel file and fail the suite if any case fails.

        - If excel_file_path is empty, uses env var TEST_DATA_FILE (default data/Sriya_RAG.xlsx).
        - Writes a timestamped results Excel file (same behavior as pytest flow).
        """
        path = (excel_file_path or "").strip() or TEST_DATA_FILE
        try:
            import pandas as pd  # type: ignore
        except Exception as e:
            raise RuntimeError(
                "Excel-driven runs require pandas. Install it with `pip install -r requirements.txt`."
            ) from e

        rows = _load_excel_rows(path)

        results: List[Tuple[str, str, str, str, bool]] = []
        failures: List[str] = []

        for idx, (row, row_dict) in enumerate(rows):
            question_type = (
                _safe_str(row_dict, "Category")
                or _safe_str(row_dict, "Question Type")
                or _safe_str_by_index(row, 1)
                or _safe_str_by_index(row, 0)
                or "Unknown"
            )
            question = (
                _safe_str(row_dict, "Question")
                or _safe_str(row_dict, "Exact Question / Action")
                or _safe_str(row_dict, "English Question")
                or _safe_str_by_index(row, 3)
                or _safe_str_by_index(row, 1)
            )
            curated_expected = (
                _safe_str(row_dict, "Expected")
                or _safe_str(row_dict, "Expected Answer")
                or _safe_str(row_dict, "Expected Result")
                or _safe_str_by_index(row, 5)
                or _safe_str_by_index(row, 4)
                or _safe_str_by_index(row, 2)
            )

            if not question:
                # Skip empty rows
                continue

            actual = self._call_rag(question)

            # Determine expected truth:
            # - If Source is provided, route to provider (snowflake/excel/pdf)
            # - Else fall back to curated Expected column
            expected = curated_expected
            source = _safe_str(row_dict, "Source").lower()
            if source:
                try:
                    routed = compute_source_of_truth(row_dict, excel_file_path=path)
                    expected = routed.truth
                except Exception as e:
                    expected = curated_expected
                    actual = f"{actual}\n\n[ROUTING_ERROR] {e}"

            passed = _normalize(expected) == _normalize(actual)
            results.append((question_type, question, expected, actual, passed))
            if not passed:
                failures.append(f"Row {idx+1}: expected '{expected}' but got '{actual}'")

        if results:
            # Local import so the keyword library still imports even when deps
            # aren't installed/venv isn't activated.
            from core.excel_utils import write_results_to_excel

            write_results_to_excel(path, results)

        if failures:
            raise AssertionError("\n".join(failures))

    def _call_rag(self, input_q: str) -> str:
        if MOCK_TEST:
            return MOCK_REPLY

        if not RAG_ENDPOINT or RAG_ENDPOINT == "STAGING_RAG_ENDPOINT_NOT_SET":
            raise ValueError(
                "RAG_ENDPOINT is not set. Set env var RAG_ENDPOINT=<your url> or enable MOCK_TEST=true."
            )

        try:
            import requests  # type: ignore
        except Exception as e:
            raise RuntimeError("HTTP calls require requests. Install it with `pip install requests`.") from e

        resp = requests.post(RAG_ENDPOINT, json={"message": input_q}, timeout=RAG_TIMEOUT)
        resp.raise_for_status()
        data = resp.json()
        return str(data.get("reply", "No response"))


def _normalize(s: str) -> str:
    return (s or "").lower().strip()


def _safe_str(row_dict: Mapping[str, Any], key: str) -> str:
    v = row_dict.get(key, "")
    if v is None:
        return ""
    return str(v).strip()


def _safe_str_by_index(row: Any, idx: int) -> str:
    try:
        v = row.iloc[idx]
    except Exception:
        return ""
    if v is None:
        return ""
    return str(v).strip()


def _load_excel_rows(path: str) -> List[Tuple[Any, Dict[str, Any]]]:
    try:
        import pandas as pd  # type: ignore
    except Exception as e:
        raise RuntimeError(
            "Excel-driven runs require pandas. Install it with `pip install -r requirements.txt`."
        ) from e

    rows: List[Tuple[Any, Dict[str, Any]]] = []
    workbook = pd.ExcelFile(path)

    for sheet in workbook.sheet_names:
        if "summary" in sheet.lower():
            continue

        df = pd.read_excel(path, sheet_name=sheet, dtype=str)
        first_col = str(df.columns[0]).strip() if len(df.columns) > 0 else ""
        if re.match(r'^(RAG|DB|HAL)-\d+$', first_col, re.IGNORECASE):
            df = pd.read_excel(path, sheet_name=sheet, header=None, dtype=str).fillna("")
        else:
            df = df.fillna("")

        for _, row in df.iterrows():
            if _safe_str_by_index(row, 0).lower().startswith("unnamed"):
                continue
            rows.append((row, row.to_dict()))

    return rows

