CLEANUP RECOMMENDATIONS — MILA AI Testing Framework

This file lists suspected unused or duplicated code, reasons, and confidence levels. DO NOT DELETE OR MODIFY THESE ITEMS — these are recommendations.

1) Duplicate Excel parsing logic
- Files: `tests/test_mila.py` (functions `_load_sheet_data`, `load_rag_test_cases`, etc.) and `core/excel_utils.py` (`extract_test_cases`, `_parse_headerless_sheet`, `_parse_named_sheet`).
- Why appears unused/duplicated: Both implement headerless and named sheet parsing with overlapping logic.
- Confidence: High Confidence Unused (duplication) — consolidation recommended.

2) Duplicate Excel writing logic
- Files: `conftest.py:save_excel` and `core/excel_utils.py:write_results_to_excel`.
- Why: Both write results to Excel with similar headers and timestamping.
- Confidence: High Confidence Unused/Duplicate — consolidate into `core.excel_utils.write_results_to_excel` and have `conftest.py` call that function.

3) Hard-coded OPENAI_API_KEY default in `core/config.py`
- File: `core/config.py`
- Why: Storing default keys in code is a security risk and likely unintended. Should be removed and require env var.
- Confidence: High (security risk)

4) Repeated dependency checks and local imports
- Files: `core/excel_provider.py`, `core/pdf_provider.py`, `core/snowflake_provider.py`, `core/robot_keywords.py` import heavy deps (`openpyxl`, `PyPDF2`, `requests`, `pandas`) only at runtime in functions — this is defensive but creates scattered import patterns.
- Why: Acceptable defensive pattern, but consider centralizing and documenting runtime dependency requirements.
- Confidence: Possibly Unsued (but functional)

5) Overlapping responsibilities for routing vs robot keywords vs tests
- Files: `core/source_routing.py`, `core/robot_keywords.py`, `tests/test_mila.py`.
- Why: Some routing and expected-truth computation happens in both `robot_keywords` and test flows; centralize routing to avoid divergence.
- Confidence: High (duplication risk).

6) No explicit LLM parsing helpers
- Files: `core/judge_openai.py` uses ad-hoc regex to parse JSON returned by LLM. Create a dedicated robust parser for LLM responses to avoid brittle failures.
- Confidence: Future Use Candidate (improvement)

7) Inconclusive / manual-review items
- Potentially unused helper functions or small utilities may exist but require runtime coverage to be confident. Suggested approach: run coverage with typical test files and inspect uncovered code.
- Confidence: Possibly Unused — requires dynamic analysis.

Actionable cleanup plan (recommended, non-automatic):
1. Remove hard-coded `OPENAI_API_KEY` in `core/config.py` (urgent).
2. Consolidate Excel parsing into `core/excel_utils` and update `tests/test_mila.py` to reuse it. Mark old loader as deprecated and keep for 1 release cycle.
3. Consolidate Excel write logic into `core/excel_utils.write_results_to_excel` and call it from `conftest.py`.
4. Add a `JudgeClient` abstraction and implement `OpenAIJudge` + `MockJudge`.
5. Add test coverage and run coverage report to confirm dead code before deletion.
