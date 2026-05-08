Here’s your **updated README** aligned with everything we changed (OpenAI judge, removed Bedrock dependency in tests, Excel fix, etc.). You can copy-paste directly 👇

---

# AI Testing Framework — RAG + MILA Validator

A pytest-based testing framework for validating **Retrieval-Augmented Generation (RAG)** responses and the **MILA AI Chatbot** for the Paramean platform.

Now enhanced with:

* ✅ **LLM-based evaluation (OpenAI judge)**
* ✅ **Score + rationale for every test**
* ✅ **Guaranteed Excel output (even on failures)**

---

## 📋 Overview

| Layer        | File                  | Dataset                             | Coverage             |
| ------------ | --------------------- | ----------------------------------- | -------------------- |
| MILA Chatbot | `tests/test_mila.py`  | `QA_Test_Suite_GUIDE_Chatbot.xlsx` | Full MILA validation |

---

## 🧠 What’s New (Important Changes)

### ✅ 1. OpenAI-based Evaluation (Judge)

* Replaced `_semantic_match` with `judge()`
* Each test now returns:

  * `score` (0–10)
  * `result` (PASS/FAIL)
  * `rationale` (why it passed/failed)

---

### ✅ 2. Excel Always Generated

* Uses `pytest_sessionfinish` hook
* Excel is written **even if tests fail**

---

### ✅ 3. Rich Test Output

Each test now logs:

* Expected vs Actual
* Score
* PASS/FAIL
* Rationale (in Excel)

---

## 🚀 Quick Start

### Prerequisites

* Python 3.12+
* Virtual environment

### Installation

```cmd
cd ai-testing-framework
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

---

## 🔑 Required Setup (IMPORTANT)

### Set your OpenAI key (for evaluation)

```powershell
$env:OPENAI_API_KEY="sk-xxxx"
```

⚠️ Without this, tests will fail:

```
ValueError: OPENAI_API_KEY is not set
```

---

## 🧪 Running Tests

### MILA — Mock Mode (no API calls)

```cmd
set MOCK_TEST=true
pytest tests/test_mila.py -v
```

---

### MILA — Staging Endpoint

```cmd
set MOCK_TEST=false
set RAG_ENDPOINT=http://localhost:8002/chat
pytest tests/test_mila.py -v -s
```

---

### Run Specific Parts

```cmd
pytest tests/test_mila.py -v -m "pain_point"
pytest tests/test_mila.py -v -m "chatbot"
pytest tests/test_mila.py -v -m "knowledge"
pytest tests/test_mila.py -v -m "sql"
```

---

### Run by Risk

```cmd
pytest tests/test_mila.py -v -m "high"
pytest tests/test_mila.py -v -m "medium"
pytest tests/test_mila.py -v -m "low"
```

---

## 📁 Project Structure

```
ai-testing-framework/
├── core/
│   ├── config.py
│   ├── judge_openai.py      # ⭐ LLM evaluation logic
│   ├── excel_provider.py
│   ├── excel_utils.py
│   ├── pdf_provider.py
│   ├── snowflake_provider.py
│   ├── source_routing.py
│   └── robot_keywords.py
├── data/
│   ├── Sriya_RAG.xlsx
│   └── MILA_Complete_Test_Dataset_1.xlsx
│   └── (optional desktop dataset auto-detected: QA_Test_Suite_GUIDE_Chatbot.xlsx)
├── tests/
│   ├── test_basic.py
│   └── test_mila.py         # ⭐ main test suite
├── pytest.ini
├── requirements.txt
└── README.md
```

---

## 📊 Test Results (Excel Output)

Generated automatically after every run:

```
MILA_Results_YYYY-MM-DD_HH-MM-SS.xlsx
```

📍 Location:

```
project root (same folder as README)
```

---

### 📄 Excel Columns

| Column    | Description            |
| --------- | ---------------------- |
| Sheet     | Part A / B / C / SQL   |
| Test ID   | Unique test identifier |
| Category  | Test category          |
| Question  | Input question         |
| Expected  | Expected answer        |
| Actual    | Model response         |
| Score     | ⭐ 0–10 (LLM judged)    |
| Result    | PASS / FAIL            |
| Rationale | Why it passed/failed   |
| Risk      | High / Medium / Low    |
| Timestamp | Execution time         |

---

## 🧪 Scoring Logic

| Score | Meaning           |
| ----- | ----------------- |
| 9–10  | Perfect match     |
| 7–8   | Acceptable (PASS) |
| <7    | Fail              |

👉 Pain point tests:

```python
passed = score >= 7
```

👉 Others:

```python
passed = result == "PASS"
```

---

## 🔌 RAG Endpoint Contract

### Request

```json
POST /chat
{
  "message": "string"
}
```

### Response

```json
{
  "reply": "string"
}
```

---

## ⚙️ Configuration

| Variable                  | Purpose                 |
| ------------------------- | ----------------------- |
| `OPENAI_API_KEY`          | Required for evaluation |
| `MOCK_TEST`               | Skip real API calls     |
| `MOCK_REPLY`              | Static response         |
| `RAG_ENDPOINT`            | MILA endpoint           |
| `RAG_TIMEOUT`             | Timeout                 |
| `MILA_DATASET`            | Excel dataset / custom file path |
| `OUTPUT_RESULTS_TO_EXCEL` | Enable Excel export     |

> If `QA_Test_Suite_GUIDE_Chatbot.xlsx` is present on your Desktop, it's auto-detected by default. Otherwise set `MILA_DATASET` to the full file path.

---

## 🚨 Troubleshooting

### ❌ Excel not generated

✔ Fixed — now always generated via pytest hook
If still missing:

* Check `OUTPUT_RESULTS_TO_EXCEL=True`
* Check project root folder

---

### ❌ All tests failing

Normal if:

* Model response ≠ expected
* Judge is stricter than string match

👉 Check Excel → **Rationale column**

---

### ❌ OPENAI_API_KEY error

```bash
ValueError: OPENAI_API_KEY is not set
```

✔ Fix:

```powershell
$env:OPENAI_API_KEY="sk-xxxx"
```

---

### ❌ Endpoint working but tests fail

Means:

* Your RAG works ✅
* But responses don’t match expected ❌

👉 This is **real signal**, not infra issue

---

## 🔥 Pro Tips

### 1. Debug a single test

```cmd
pytest tests/test_mila.py -k "downside risk" -v -s
```

---

### 2. Check actual responses

Already printed in logs:

```
Expected:
Actual:
```

---

### 3. Use Excel as truth source

👉 Excel = your debugging dashboard now

---

## 🔮 Roadmap

* [x] LLM-based evaluation
* [x] Score + rationale tracking
* [x] Guaranteed Excel output
* [ ] Section-wise scoring (Pain / Chatbot / SQL)
* [ ] HTML dashboard
* [ ] CI/CD integration
* [ ] Performance benchmarking
* [ ] Retry logic

---

## 📌 Summary

This is no longer just a test suite.

👉 It is now a **full AI evaluation framework**:

* Tests responses ✔
* Scores them ✔
* Explains failures ✔
* Exports insights ✔

---

If you want next upgrade, I’d strongly suggest:

👉 **Auto summary sheet (Pass %, Avg Score, Fail clusters)**
That’ll make this client-ready.

Just say 👍
