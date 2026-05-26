ARCHITECTURE NOTES — MILA AI Testing Framework

This document contains architecture diagrams (textual/mermaid), sequence descriptions, and dependency maps derived from repository analysis.

1) High-level component diagram (mermaid)

```mermaid
graph LR
  Excel[Excel Test File]
  TestRunner[Pytest Runner / run_comprehensive_tests.py]
  Runner[Test Loop]
  RAG[RAG Endpoint (RAG_ENDPOINT)]
  Judge[OpenAI Judge]
  Providers[Providers: Excel / PDF / Snowflake]
  Results[Excel Results]

  Excel --> Loader
  Loader --> Runner
  Runner --> RAG
  Runner --> Providers
  RAG --> Judge
  Judge --> Runner
  Runner --> Results
```

2) Sequence flow for a single test

```mermaid
sequenceDiagram
  participant Py as Pytest
  participant Loader as Excel Loader
  participant Runner as Test Loop
  participant RAG as RAG Endpoint
  participant Provider as Source Provider
  participant Judge as OpenAI Judge
  participant ExcelOut as Excel Writer

  Py->>Loader: read test rows
  Loader->>Runner: yield (test_id, question, expected, source)
  Runner->>RAG: POST message
  alt source specified
    Runner->>Provider: compute_source_of_truth
    Provider-->>Runner: truth
  end
  Runner->>Judge: evaluate(actual, expected)
  Judge-->>Runner: score + rationale
  Runner->>ExcelOut: append result
```

3) Module dependency flow

- `tests/test_mila.py` depends on `core.config`, `core.judge_openai`, and local loader functions.
- `core/robot_keywords.py` depends on `core.source_routing` and `core.excel_utils`.
- `core/source_routing` depends on provider modules.

4) Observations about coupling

- `tests/test_mila.py` duplicates functionality in `core/excel_utils` (tight coupling by duplication instead of reuse).
- `conftest.py` directly writes Excel results; same responsibility exists in `core.excel_utils`.

5) Recommendations (architecture-focused)

- Single Source of Truth: Consolidate Excel parsing/writing into `core/excel_utils` and have tests import that.
- Decouple judge implementation behind an interface (e.g., `JudgeClient`), with a default OpenAIHTTP implementation and a mock implementation.
- Replace `print` statements with `logging.getLogger("mila")` and structured logs.
- Add health-check and retry wrappers for external calls (RAG and MCP). Extract common HTTP client logic to a small utility.

6) Top-10 Lists (final review)

- Top 10 Strengths
  1. Focused, small codebase — easy to reason about.
  2. Clear separation of provider responsibilities (Excel/PDF/Snowflake).
  3. Built-in mock mode (`MOCK_TEST`) for safe offline development.
  4. Parametrized pytest tests driven by Excel — accessible for QA.
  5. Robot Framework integration for non-dev users.
  6. Environment-driven configuration for endpoints/timeouts.
  7. Results persisted to Excel for easy audit trail.
  8. Defensive imports for optional heavy deps (pandas, PyPDF2, openpyxl).
  9. Simple, extensible provider pattern (easy to add new sources).
 10. Programmatic runners (`run_comprehensive_tests.py`, `run_tests.py`) for CI automation.

- Top 10 Risks (production impact)
  1. Hard-coded `OPENAI_API_KEY` default in `core/config.py` — major security risk.
  2. Duplication in Excel parsing/writing — divergence risk and maintenance overhead.
  3. Lack of structured logging — poor observability in CI/production.
  4. Direct LLM REST calls with fragile JSON parsing — brittle judge behavior.
  5. Missing test coverage for provider edge-cases (requires integration tests).
  6. No centralized retry/circuit-breaker for external calls (RAG/MCP) — operational brittleness.
  7. Credentials and secrets handled via plain env vars without a vault integration.
  8. Potential API key leakage via repo history or default values.
  9. Duplicate responsibilities across modules (conftest vs core) — accidental inconsistencies.
 10. No telemetry/metrics — hard to track regressions over time.

- Top 10 Immediate Improvements (0-4 weeks)
  1. Remove embedded `OPENAI_API_KEY` default and require env var.
  2. Make tests use `core/excel_utils` loader; mark old loader deprecated.
  3. Consolidate Excel write logic and call it from `conftest.py`.
  4. Add `python -m pytest` guidance and replace direct `pytest.exe` use in docs.
  5. Add a `.env.example` and document required env vars in README.
  6. Replace `print` with `logging` for session start/finish messages.
  7. Add a simple `MockJudge` to avoid live OpenAI calls in CI by default.
  8. Validate `MILA_DATASET` path early and provide clear error messages.
  9. Add requirements markers for heavy deps (pandas/openpyxl/PyPDF2) in README.
 10. Add a developer checklist for running local tests.

- Top 10 Long-Term Improvements (3-12 months)
  1. Introduce Judge client abstraction and robust LLM parsing with schema validation.
  2. Add telemetry and metrics export (pass rates, latencies, judge calls).
  3. CI integration with artifact retention and trend dashboards.
  4. Implement retry/backoff and circuit-breaking for external HTTP services.
  5. Web UI for test management and historical reporting.
  6. Secret management integration (Vault/KeyVault) for API keys.
  7. Batch execution and caching for large suites to improve throughput.
  8. Per-tenant configuration for multi-project support.
  9. Comprehensive integration test harness for provider and judge flows.
 10. Improve modularization to support plugin architecture for providers and judges.

