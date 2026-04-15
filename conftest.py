"""
conftest.py — FINAL (Excel ALWAYS works)
"""

import os
import pathlib
import pytest
from datetime import datetime


# ═══════════════════════════════════════════════════════
# INIT SESSION
# ═══════════════════════════════════════════════════════

def pytest_sessionstart(session):
    pytest.mila_results = []

    mock = os.getenv("MOCK_TEST", "true").lower() == "true"
    endpoint = os.getenv("RAG_ENDPOINT", "NOT_SET")

    print("\n" + "=" * 60)
    print("AI TESTING FRAMEWORK — SESSION START")
    print("=" * 60)

    if mock:
        print("Mode: MOCK")
    else:
        print(f"Mode: RAG → {endpoint}")

    print("=" * 60)


# ═══════════════════════════════════════════════════════
# SESSION END → ALWAYS SAVE EXCEL
# ═══════════════════════════════════════════════════════

def pytest_sessionfinish(session, exitstatus):

    results = getattr(pytest, "mila_results", [])

    if not results:
        print("\n⚠️ No results recorded → Excel not generated")
        return

    passed = sum(1 for r in results if r["Result"] == "PASS")
    total = len(results)

    print("\n" + "=" * 60)
    print("MILA SUMMARY")
    print("=" * 60)
    print(f"Passed: {passed}/{total}")
    print(f"Success: {(passed/total*100):.2f}%")
    print("=" * 60)

    save_excel(results)


# ═══════════════════════════════════════════════════════
# EXCEL WRITER
# ═══════════════════════════════════════════════════════

def save_excel(results):
    from openpyxl import Workbook

    ts = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    path = pathlib.Path(f"MILA_Results_{ts}.xlsx")

    wb = Workbook()
    ws = wb.active

    headers = list(results[0].keys())

    for col, h in enumerate(headers, 1):
        ws.cell(row=1, column=col, value=h)

    for row_idx, row in enumerate(results, 2):
        for col_idx, key in enumerate(headers, 1):
            ws.cell(row=row_idx, column=col_idx, value=row[key])

    wb.save(path)

    print(f"\n✅ Excel saved → {path.resolve()}")