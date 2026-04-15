"""
MILA AI Chatbot — FINAL STABLE (FAIL-SAFE VERSION)
"""

from core.judge_openai import judge
import pytest
import os
import pathlib
import sys
from datetime import datetime
from typing import List, Tuple

import pandas as pd
import requests

# ── path setup ─────────────────────────────────────────
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))

from core.config import (
    MOCK_TEST,
    MOCK_REPLY,
    RAG_ENDPOINT,
    RAG_TIMEOUT,
)

# ── dataset ────────────────────────────────────────────
MILA_DATASET = os.getenv(
    "MILA_DATASET",
    str(pathlib.Path(__file__).parent.parent / "data" / "MILA_Complete_Test_Dataset_1.xlsx"),
)

print(f"[DEBUG] Dataset path: {MILA_DATASET}")
print(f"[DEBUG] File exists: {pathlib.Path(MILA_DATASET).exists()}")


# ═══════════════════════════════════════════════════════
# HELPERS
# ═══════════════════════════════════════════════════════

def call_mila(question: str) -> str:
    if MOCK_TEST:
        return MOCK_REPLY

    try:
        resp = requests.post(
            RAG_ENDPOINT,
            json={"message": question},
            timeout=RAG_TIMEOUT
        )
        resp.raise_for_status()
        return resp.json().get("reply", "No response")
    except Exception as e:
        return f"[ERROR] {str(e)}"


def safe_judge(question, actual, expected):
    """
    Never crash — always return score
    """
    try:
        return judge(question, actual, expected)
    except Exception as e:
        return {
            "score": 0,
            "rationale": f"[JUDGE ERROR] {str(e)}"
        }


def _record(result):
    """
    Single source of truth → pytest.mila_results
    """
    if hasattr(pytest, "mila_results"):
        pytest.mila_results.append(result)


# ═══════════════════════════════════════════════════════
# LOADERS
# ═══════════════════════════════════════════════════════

def _load_sheet(sheet):
    try:
        return pd.read_excel(MILA_DATASET, sheet_name=sheet).fillna("")
    except Exception as e:
        pytest.skip(f"Cannot load sheet {sheet}: {e}")


def load_pain_points():
    df = _load_sheet("Part A - Pain Points")
    return [
        (
            str(r.get("Question ID", "")).strip(),
            str(r.get("Pain Point", "")).strip(),
            str(r.get("Question", "")).strip(),
            str(r.get("Expected Answer", "")).strip(),
            str(r.get("Risk", "High")).strip(),
        )
        for _, r in df.iterrows()
        if str(r.get("Question", "")).strip()
    ]


def load_chatbot():
    df = _load_sheet("Part B - AI Chatbot Testing")
    return [
        (
            str(r.get("Test #", "")).strip(),
            str(r.get("Category", "")).strip(),
            str(r.get("Exact Question / Action", "")).strip(),
            str(r.get("Expected Result", "")).strip(),
            str(r.get("Risk", "High")).strip(),
        )
        for _, r in df.iterrows()
        if str(r.get("Exact Question / Action", "")).strip()
    ]


def load_knowledge():
    df = _load_sheet("Part C - ML Knowledge")
    return [
        (
            str(r.get("#", "")).strip(),
            str(r.get("Category", "")).strip(),
            str(r.get("Sub-Category", "")).strip(),
            str(r.get("Question", "")).strip(),
            str(r.get("Expected Result", "")).strip(),
            str(r.get("Risk", "High")).strip(),
        )
        for _, r in df.iterrows()
        if str(r.get("Question", "")).strip()
    ]


def load_sql():
    df = _load_sheet("SQL Testing")
    return [
        (
            str(r.get("Test ID", "")).strip(),
            str(r.get("Section", "")).strip(),
            str(r.get("English Question", "")).strip(),
            str(r.get("Expected Result", "")).strip(),
            str(r.get("Risk", "High")).strip(),
        )
        for _, r in df.iterrows()
        if str(r.get("English Question", "")).strip()
    ]


# ═══════════════════════════════════════════════════════
# CORE TEST RUNNER
# ═══════════════════════════════════════════════════════

def run_test(sheet, test_id, category, question, expected, risk):

    actual = call_mila(question)
    judgment = safe_judge(question, actual, expected)

    score = judgment.get("score", 0)
    passed = score >= 7

    print(f"\n[{sheet}] {test_id}")
    print(f"Score: {score}")
    print(f"Reason: {judgment.get('rationale')}")

    result = {
        "Sheet": sheet,
        "Test ID": test_id,
        "Category": category,
        "Question": question,
        "Expected": expected,
        "Actual": actual,
        "Score": score,
        "Result": "PASS" if passed else "FAIL",
        "Rationale": judgment.get("rationale"),
        "Risk": risk,
        "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }

    _record(result)

    assert passed


# ═══════════════════════════════════════════════════════
# TESTS
# ═══════════════════════════════════════════════════════

@pytest.mark.pain_point
@pytest.mark.parametrize("qid,pain_point,q,exp,risk", load_pain_points())
def test_pain_point(qid, pain_point, q, exp, risk):
    run_test("Part A", qid, pain_point, q, exp, risk)


@pytest.mark.chatbot
@pytest.mark.parametrize("num,cat,q,exp,risk", load_chatbot())
def test_chatbot(num, cat, q, exp, risk):
    run_test("Part B", f"B-{num}", cat, q, exp, risk)


@pytest.mark.knowledge
@pytest.mark.parametrize("num,cat,sub,q,exp,risk", load_knowledge())
def test_knowledge(num, cat, sub, q, exp, risk):
    run_test("Part C", f"C-{num}", f"{cat}>{sub}", q, exp, risk)


@pytest.mark.sql
@pytest.mark.parametrize("tid,sec,q,exp,risk", load_sql())
def test_sql(tid, sec, q, exp, risk):
    run_test("SQL", tid, sec, q, exp, risk)