"""
Excel source-of-truth provider.

Supports a simple ExcelRef syntax:
  - "Sheet1!A1"            -> single cell
  - "Sheet1!A1:B3"         -> rectangular range (returned as a normalized string)
  - "A1" / "A1:B3"         -> uses active/default sheet unless default_sheet is configured
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Optional


@dataclass(frozen=True)
class ExcelRef:
    sheet: Optional[str]
    range_a1: str

    @staticmethod
    def parse(raw: str) -> "ExcelRef":
        s = (raw or "").strip()
        if not s:
            raise ValueError("ExcelRef is empty.")
        if "!" in s:
            sheet, rng = s.split("!", 1)
            sheet = sheet.strip() or None
            rng = rng.strip()
        else:
            sheet, rng = None, s

        if not rng:
            raise ValueError(f"Invalid ExcelRef '{raw}': missing A1/range portion.")
        return ExcelRef(sheet=sheet, range_a1=rng)


class ExcelProvider:
    def __init__(self, excel_file_path: Optional[str], *, default_sheet: Optional[str] = None):
        if not excel_file_path:
            raise ValueError(
                "excel_file_path is required for ExcelProvider. "
                "Pass the test case Excel file path."
            )
        self.excel_file_path = excel_file_path
        self.default_sheet = default_sheet

    def lookup(self, ref: ExcelRef) -> str:
        try:
            from openpyxl import load_workbook  # type: ignore
        except Exception as e:
            raise RuntimeError(
                "Excel source-of-truth requires openpyxl. Install it with `pip install openpyxl`."
            ) from e

        wb = load_workbook(self.excel_file_path, data_only=True, read_only=True)
        try:
            sheet_name = ref.sheet or self.default_sheet or wb.sheetnames[0]
            if sheet_name not in wb.sheetnames:
                raise ValueError(
                    f"Sheet '{sheet_name}' not found in workbook. "
                    f"Available: {', '.join(wb.sheetnames)}"
                )
            ws = wb[sheet_name]
            cells = ws[ref.range_a1]

            # openpyxl returns a cell for single-cell refs, or a tuple-of-tuples for ranges
            if hasattr(cells, "value"):
                return _normalize_cell_value(cells.value)

            # Range: tuple[tuple[Cell]]
            rows = []
            for row in cells:
                rows.append([_normalize_cell_value(c.value) for c in row])
            return _format_table(rows)
        finally:
            wb.close()


def _normalize_cell_value(v: Any) -> str:
    if v is None:
        return ""
    return str(v).strip()


def _format_table(rows: list[list[str]]) -> str:
    # Stable, strict-friendly representation
    return "\n".join(["\t".join(r) for r in rows]).strip()

