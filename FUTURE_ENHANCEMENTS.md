FUTURE ENHANCEMENTS — MILA AI Testing Framework

This list focuses on architectural, operational, and feature improvements. Prioritize by impact and effort.

Short-term (0-3 months)
- Remove embedded `OPENAI_API_KEY` and require secure injection (env, vault). (High impact, low effort)
- Consolidate Excel parsing/writing into `core/excel_utils`. (High impact, medium effort)
- Replace `print` calls with `logging` and add a config-driven log level. (Medium impact, low effort)
- Add `python -m pytest` guidance in README and CI templates. (Low effort)

Medium-term (3-9 months)
- Introduce `JudgeClient` interface, implement `OpenAIJudge` and `MockJudge`. Move REST logic out of `judge_openai` into a client module.
- Add retry, timeout, and circuit-breaker wrappers around external HTTP calls (RAG endpoint and MCP).
- Add a test fixture to mock external HTTP calls and an integration test harness for end-to-end runs.
- Implement a single Excel format validation and provide a small helper to convert legacy spreadsheets.

Long-term (9-18 months)
- CI/CD integration: add `pytest` pipeline with artifact publishing of Excel results and historical trend dashboards.
- Observability: export metrics (pass rate, latency, judge API usage) to Prometheus/Grafana.
- Multi-tenant readiness: isolate dataset paths, add per-project configs, and pluggable storage backends (e.g., S3 for artifacts).
- Web-based UI: a lightweight dashboard to upload suites, run tests, and view historical trends.

Security & Compliance
- Rotate keys and never keep default keys in code.
- Add secrets management and environment validation checks in pre-run hooks.

Scalability & Performance
- Batch RAG calls for throughput when running large suites.
- Cache provider results (e.g., Snowflake and Excel reads) between test cases when safe.

Developer Experience
- Provide `make` or `invoke` targets for common flows: `make setup`, `make test-mock`, `make test-live`.
- Add `pre-commit` hooks and a formatting standard (black, isort).
