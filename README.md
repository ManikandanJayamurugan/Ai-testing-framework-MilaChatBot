# MILA AI Testing Framework — Technical README

This document is an authoritative, code-backed technical README generated from a full repository analysis. It explains what this framework does, how it runs, architecture and module responsibilities, execution flow, known mismatches vs. implementation, technical debt, cleanup recommendations, and next-step suggestions.

---

## 1) Project Overview

- Purpose: Automated validation framework for RAG/chatbot systems (healthcare-focused MILA). It runs Excel-driven test cases, calls a RAG/chat endpoint (or uses mocks), and evaluates responses using an LLM judge (OpenAI) producing scored PASS/FAIL results and Excel reports.
- Current capabilities:
    - Load header-based and headerless Excel test sheets and parse test rows.
    - Route expected answers to multiple source-of-truth backends: Excel cells/ranges, PDF text extraction, and Snowflake via an MCP gateway.
    - Run tests via `pytest` or Robot Framework keywords.
    - Score responses using `core.judge_openai` (OpenAI API) and save aggregated Excel results via `openpyxl`/pandas.
    - Mock mode for offline development (`MOCK_TEST=true`).

Major workflows:
- Local verification (`verify_framework.py`) — quick checks for Excel loaders.
- Test runs via `pytest` (tests/test_mila.py) — main automated test runner.
- Robot Framework integration (`core/robot_keywords.py`) — for non-dev runs.
- Programmatic runners: `run_tests.py`, `run_comprehensive_tests.py`.

---

## 2) High-level Architecture

- Lightweight Python package layout with `core/` for providers, routing, and utilities, `tests/` for the pytest-driven scenarios, and top-level scripts to run tests.
- Key subsystems:
    - Config (`core/config.py`) — env-driven settings with sane defaults.
    - Data Providers (`core/excel_provider.py`, `core/pdf_provider.py`, `core/snowflake_provider.py`) — source-of-truth accessors.
    - Routing (`core/source_routing.py`) — decides which provider to call for a row.
    - Excel helpers (`core/excel_utils.py`) — parsing, extraction, and writing results.
    - Judge (`core/judge_openai.py`) — calls OpenAI to evaluate responses.
    - Robot integration (`core/robot_keywords.py`) — exposes keywords to Robot Framework.

Request/response flow (simple):
1. Test loader reads Excel rows (tests/test_mila.py or core.excel_utils).
2. For each test, `call_mila` posts to `RAG_ENDPOINT` (unless mock).
3. If a row specifies a `Source`, `compute_source_of_truth` dispatches to provider.
4. `judge_openai.judge` is invoked to score actual vs expected.
5. Results are appended to `pytest.mila_results` and written to an Excel file at session end.

---

## 3) Complete Project Structure (code-backed)

Below are every package/file and their purpose observed in the codebase. For each I list purpose, responsibility, callers, dependencies, and an example execution scenario.

- `core/config.py`
    - Purpose: Centralized environment-driven configuration and defaults.
    - Responsibility: Provide `RAG_ENDPOINT`, timeouts, mock flags, dataset paths, OpenAI config.
    - Who calls it: Every module imports from `core.config` (tests, judge, robot keywords, utils).
    - Depends on: `os`, `pathlib`.
    - Real use case: `core.judge_openai` reads `OPENAI_API_KEY`; `tests/test_mila.py` reads `MOCK_TEST` and `RAG_ENDPOINT`.

- `core/excel_provider.py`
    - Purpose: Low-level A1/range parsing and Excel cell/range lookup using `openpyxl`.
    - Responsibility: Parse `ExcelRef` strings and return normalized values or tabular representation.
    - Who calls it: `core.source_routing` when `Source == 'excel'` and `core.robot_keywords` when loading sources.
    - Depends on: `openpyxl` at runtime.

- `core/excel_utils.py`
    - Purpose: High-level Excel test-case extraction and results writing (pandas + openpyxl).
    - Responsibility: Support headerless and named-sheet formats, output Excel results.
    - Who calls it: `core.robot_keywords`, `conftest.py` indirectly via save, and top-level scripts.
    - Depends on: `pandas`, `openpyxl`.

- `core/pdf_provider.py`
    - Purpose: Extract text from PDF (or .txt fallback) as truth.
    - Responsibility: Provide extraction using `PyPDF2` with truncation limit.
    - Who calls it: `core.source_routing` when `Source == 'pdf'`.
    - Depends on: `PyPDF2`.

- `core/snowflake_provider.py`
    - Purpose: Minimal HTTP client to query Snowflake via an MCP gateway.
    - Responsibility: Transform JSON response shapes into a canonical truth string.
    - Who calls it: `core.source_routing` when `Source == 'snowflake'`.
    - Depends on: `requests`.

- `core/source_routing.py`
    - Purpose: Interpret `Source` metadata in Excel rows and dispatch to the appropriate provider.
    - Responsibility: Validate required fields for each source type and return a `RoutedTruth` dataclass.
    - Who calls it: `core.robot_keywords`, `tests/test_mila.py` in some flows.
    - Depends on: `core.excel_provider`, `core.pdf_provider`, `core.snowflake_provider`.

- `core/judge_openai.py`
    - Purpose: Score RAG responses using OpenAI Chat Completions.
    - Responsibility: Build a prompt, call OpenAI REST endpoint, parse JSON result with a strict schema.
    - Who calls it: `tests/test_mila.py` via `safe_judge`, or any runner that needs semantic scoring.
    - Depends on: `requests`.
    - Notes: Raises if `OPENAI_API_KEY` is missing; directly POSTs to OpenAI API.

- `core/robot_keywords.py`
    - Purpose: Expose test runner functionality to Robot Framework.
    - Responsibility: Load Excel rows, route sources, call RAG, write results, and fail Robot suites when assertions fail.
    - Who calls it: Robot Framework when used.

- `tests/test_mila.py`
    - Purpose: Pytest-driven test definitions for RAG, Database, and Hallucination sections.
    - Responsibility: Load dataset (`MILA_DATASET`), parametrize tests from Excel, call RAG and judge, assert PASS/FAIL.
    - Who calls it: `pytest`.
    - Notes: Contains its own Excel sheet loader for the project’s “new Excel structure” — this duplicates parsing logic present in `core.excel_utils`.

- Top-level runners:
    - `run_tests.py` — small runner (forces `MOCK_TEST=true`) and calls pytest programmatically.
    - `run_comprehensive_tests.py` — CLI-oriented runner to run sections or all tests.
    - `verify_framework.py` — small diagnostics script to validate Excel loaders and print sample rows.

- `conftest.py`
    - Purpose: Pytest lifecycle hooks to initialize `pytest.mila_results` and flush results to Excel on session finish.
    - Responsibility: Print session mode and generate `MILA_Results_<ts>.xlsx` using `openpyxl`.

---

## 4) Execution Flow — Step-by-step

1. Environment and config
     - `core/config.py` is imported by modules and evaluates env vars: `MOCK_TEST` (default true), `RAG_ENDPOINT` (default `http://localhost:8002/chat`), `OPENAI_API_KEY` (present in file as default — see security note).
2. Test loading
     - `tests/test_mila.py` loads `MILA_DATASET` and prints debug info; it defines loader functions that parse Excel sheets (headerless or named).
3. Running tests
     - When tests run (pytest), `conftest.py:pytest_sessionstart` initializes `pytest.mila_results` and prints mode.
     - Parametrized test functions call `run_test`, which uses `call_mila` to request the RAG endpoint (or return `MOCK_REPLY`) and calls `judge_openai.judge` to score.
4. Source-of-truth routing (optional)
     - If a test row specifies `Source`, `compute_source_of_truth` consults `excel_provider`, `pdf_provider`, or `SnowflakeMcpClient`.
5. Reporting
     - Results appended to `pytest.mila_results`; `conftest.py:pytest_sessionfinish` writes an Excel workbook with all results using `openpyxl`.

Error handling flow:
- Network calls raise (and are caught in `tests/test_mila.py` call wrapper producing `[ERROR]` prefixed strings).
- `judge_openai` raises when `OPENAI_API_KEY` is missing and will throw on network/HTTP errors.

Logging flow:
- Most modules use `print` and occasional `raise` statements; no structured logging framework present. `core/config.DEBUG` prints config when enabled.

AI/LLM/RAG flow:
- `call_mila` posts to `RAG_ENDPOINT` expecting JSON with `reply` field.
- `judge_openai` posts the evaluation prompt to OpenAI Chat Completions and expects a JSON blob in the LLM output body — parses first JSON object found.

---

## 5) Design Decisions — Observations

- Strengths:
    - Small, focused codebase with clearly separated provider responsibilities.
    - Good defaults (mock mode true) reduce accidental outbound calls during dev.
    - Pluggable providers and environment-driven wiring make testing flexible.

- Weaknesses / anti-patterns:
    - Duplication: Excel parsing logic is implemented in multiple places (`tests/test_mila.py`, `core.excel_utils`, and `core.robot_keywords`), increasing maintenance risk. (High confidence)
    - Hard-coded default `OPENAI_API_KEY` value in `core/config.py` — security risk and possible accidental usage of a leaked key. (High severity)
    - Reliance on `print` for operational logging vs. structured logging (low observability, inconsistent logs).
    - Direct REST calls to OpenAI in `judge_openai` instead of using official SDK — less resilience and harder to mock for unit tests.
    - `conftest.py` writes Excel using `openpyxl` directly; `core.excel_utils` also supports writing — duplicated responsibilities.
    - Error handling sometimes converts exceptions to string payloads instead of raising, hindering proper failure semantics.

---

## 6) Knowledge Transfer (KT) Sections

- Beginner (what to run first):
    1. Create & activate venv
    2. `pip install -r requirements.txt`
    3. Start in mock mode: `python run_comprehensive_tests.py` (default uses `MOCK_TEST=true`) or `python verify_framework.py` to check Excel loaders.
    4. To run full tests: set env vars then `python -m pytest tests/test_mila.py -v`.

- Intermediate (how to debug):
    - Look at the parsed test rows using `verify_framework.py` to confirm loader behavior.
    - Use `MOCK_TEST=true` to avoid RAG/Network dependencies.
    - Enable `DEBUG=true` to print `core/config` values.

- Advanced (extending & architecture):
    - Add a provider following `PdfProvider`/`ExcelProvider` patterns; wire it into `compute_source_of_truth`.
    - Replace OpenAI HTTP call in `judge_openai` with an injectable client for testability.

- Recommended onboarding order for devs:
    1. `core/config.py`
    2. `tests/test_mila.py` loaders
    3. `core/excel_utils.py` and `core/excel_provider.py`
    4. `core/source_routing.py`
    5. `core/judge_openai.py`

Common debugging areas:
- Excel parsing mismatches due to header vs headerless formats.
- Missing env vars: `OPENAI_API_KEY`, `MCP_SNOWFLAKE_URL`.
- Local RAG endpoint availability: default `http://localhost:8002/chat`.

How to extend safely:
- Add provider classes with no side-effects; keep I/O local to provider implementations.
- Make `judge_openai` accept an injectable `client` or wrap calls behind an interface.

---

## 7) Mismatches & Important Observations (Implementation vs README)

- The existing README and code are broadly aligned, but notable mismatches:
    - README implies tests are run via `pytest` with configuration, which is true; however parsing logic appears duplicated (two independent loaders), increasing chance of divergence over time. (exact files: `tests/test_mila.py` vs `core.excel_utils.py`)
    - `core/config.py` contains a non-empty default for `OPENAI_API_KEY` which the README treats as user-provided — this is a security risk and likely not intended.

---

## 8) Quick Operational Checklist

- For local dev run (mock mode):
```powershell
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:MOCK_TEST="true"
python verify_framework.py
python -m pytest tests/test_mila.py -v
```

- For live RAG runs (ensure RAG service is available):
```powershell
$env:MOCK_TEST="false"
$env:RAG_ENDPOINT="http://localhost:8002/chat"
$env:INSIGHTONE_SESSION="<value>"
$env:INSIGHTONE_XSRF_TOKEN="<value>"
$env:OPENAI_API_KEY="<your-key>"
python -m pytest tests/test_mila.py -v
```

---

## 9) Top-level Recommendations (short)

- Remove hard-coded `OPENAI_API_KEY` default and require environment injection. (High urgency)
- Consolidate Excel parsing into a single canonical utility (`core.excel_utils`) and make tests use it. (Medium-High)
- Replace prints with structured logging (`logging` module) and add log levels. (Medium)
- Introduce an interface/abstraction for the judge client to allow mocking. (Medium)

---

This file is a generated technical README. For detailed cleanup items, future enhancements, and architecture diagrams see `ARCHITECTURE_NOTES.md`, `CLEANUP_RECOMMENDATIONS.md`, and `FUTURE_ENHANCEMENTS.md` in the repository root.


## ✅ Best Practices

*   Start with `MOCK_TEST=true`
*   Validate a subset before full run
*   Review failed cases manually
*   Tune evaluation prompt if needed

***

## ⚠️ Limitations

*   Requires OpenAI API key
*   AI scoring can vary slightly
*   Depends on external API in live mode

***

## ✅ Requirements

*   Python 3.10+
*   OpenAI API access

***

## 🏁 Summary

This framework enables:

*   Reliable AI validation
*   Scalable test execution
*   Flexible data-driven testing
*   Automated reporting

***

