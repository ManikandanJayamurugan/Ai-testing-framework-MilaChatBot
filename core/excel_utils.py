"""
Excel utilities for RAG testing framework

Handles reading and writing test results to Excel files.
"""

import re
import pandas as pd
from pathlib import Path
from typing import Any, Dict, List, Tuple
from datetime import datetime
from core.config import PROJECT_ROOT


def _is_headerless_table(df: pd.DataFrame) -> bool:
    if df.empty:
        return False
    first_col = str(df.columns[0]).strip()
    return bool(re.match(r'^(RAG|DB|HAL)-\d+$', first_col, re.IGNORECASE))


def _safe_value(value: Any) -> str:
    if value is None:
        return ""
    return str(value).strip()


def _parse_headerless_sheet(df: pd.DataFrame, sheet_name: str) -> List[Dict[str, str]]:
    rows: List[Dict[str, str]] = []

    for _, row in df.iterrows():
        test_id = _safe_value(row.iloc[0])
        if not test_id or test_id.lower().startswith("unnamed"):
            continue

        question = _safe_value(row.iloc[3])
        expected = _safe_value(row.iloc[5]) or _safe_value(row.iloc[4])
        if not question or not expected:
            continue

        category = _safe_value(row.iloc[1])
        tag = _safe_value(row.iloc[6])
        if tag and tag.lower() != category.lower():
            category = f"{category} / {tag}" if category else tag

        risk = _safe_value(row.iloc[7])

        rows.append({
            "Sheet": sheet_name,
            "Test ID": test_id,
            "Category": category,
            "Question": question,
            "Expected": expected,
            "Risk": risk,
        })

    return rows


def _parse_named_sheet(df: pd.DataFrame, sheet_name: str) -> List[Dict[str, str]]:
    rows: List[Dict[str, str]] = []
    columns = {str(c).strip().lower(): c for c in df.columns}

    def _value(row: pd.Series, keys: List[str], fallback_idx: int = -1) -> str:
        for key in keys:
            if key in columns:
                value = row[columns[key]]
                if pd.notna(value):
                    return str(value).strip()
        if fallback_idx >= 0 and len(row) > fallback_idx:
            return _safe_value(row.iloc[fallback_idx])
        return ""

    for _, row in df.iterrows():
        question = _value(row, ["question", "exact question / action", "english question"], fallback_idx=1)
        expected = _value(row, ["expected", "expected answer", "expected result"], fallback_idx=2)

        if not question or not expected:
            continue

        test_id = _value(row, ["test id", "question id", "#", "rid"], fallback_idx=0)
        category = _value(row, ["category", "question type", "section"], fallback_idx=0)
        risk = _value(row, ["risk"], fallback_idx=4)

        rows.append({
            "Sheet": sheet_name,
            "Test ID": test_id,
            "Category": category,
            "Question": question,
            "Expected": expected,
            "Risk": risk,
        })

    return rows


def extract_test_cases(file_path: str) -> List[Dict[str, str]]:
    try:
        xls = pd.ExcelFile(file_path)
        cases: List[Dict[str, str]] = []

        for sheet in xls.sheet_names:
            if "summary" in sheet.lower():
                continue

            df = pd.read_excel(file_path, sheet_name=sheet, dtype=str)
            if _is_headerless_table(df):
                df = pd.read_excel(file_path, sheet_name=sheet, header=None, dtype=str).fillna("")
                cases.extend(_parse_headerless_sheet(df, sheet))
            else:
                df = df.fillna("")
                cases.extend(_parse_named_sheet(df, sheet))

        return cases
    except Exception as e:
        print(f"Error reading test cases from Excel: {e}")
        raise


def write_results_to_excel(file_path: str, results: List[Any]) -> None:
    """
    Write test results to a timestamped Excel file in workspace root.

    Args:
        file_path: Path to the original Excel file (used only for naming the output file)
        results: List of result dictionaries or tuples.
    """
    try:
        if not results:
            print("\n[INFO] No results to write to Excel.")
            return

        if isinstance(results[0], dict):
            df = pd.DataFrame(results)
        else:
            df = pd.DataFrame(
                [
                    {
                        "Category": result[0],
                        "Question": result[1],
                        "Expected": result[2],
                        "Actual": result[3],
                        "Result": "PASS" if result[4] else "FAIL",
                    }
                    for result in results
                ]
            )

        if "Score" not in df.columns:
            df["Score"] = ""
        if "Rationale" not in df.columns:
            df["Rationale"] = ""
        if "Timestamp" not in df.columns:
            df["Timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        file_path_obj = Path(file_path)
        timestamped_file = PROJECT_ROOT / f"{file_path_obj.stem}_results_{timestamp}.xlsx"

        df.to_excel(str(timestamped_file), index=False, engine='openpyxl')

        print(f"\n[OK] Results written to: {timestamped_file.name}")
        print(f"     Location: {PROJECT_ROOT}")
        print(f"     Total cases: {len(df)}")
        print(f"     Original file preserved: {file_path_obj.name}")

    except Exception as e:
        print(f"\n[ERROR] Error writing results to Excel: {e}")
        raise


def read_test_cases_from_excel(file_path: str) -> List[Tuple[str, str, str]]:
    """
    Read test cases from Excel file.

    Args:
        file_path: Path to the Excel file

    Returns:
        List of tuples (question_type, question, expected_answer)
    """
    cases = extract_test_cases(file_path)
    return [(case.get("Category", ""), case.get("Question", ""), case.get("Expected", "")) for case in cases]
