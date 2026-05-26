MILA AI Testing Framework — Non-Technical Overview

Audience: Managers, QA, Business, and Non-Developers

What the system does
- MILA is a validation framework that tests AI chatbot responses. It reads test cases from Excel, sends the question to a chatbot (or uses mock responses), and evaluates the chatbot answer using a scoring AI judge. Results are exported to Excel and used to measure accuracy and detect hallucinations.

Real-world usage
- QA teams populate Excel sheets with test cases (question, expected answer, optional data source).
- Run the tests locally or in CI to validate a RAG/chat system before deployment.
- Output is an Excel report with pass/fail results and an AI-generated rationale for each test.

Key features
- Excel-driven test case management — no coding required to add tests.
- Plug-in providers for truth sources: Excel cells, PDF documents, and Snowflake (via an HTTP gateway).
- Mock mode for safe offline testing.
- Automated scoring using an LLM (OpenAI) with a numeric 0–10 score and a PASS/FAIL threshold.

User journey (high-level)
1. QA creates/maintains test suites in an Excel file.
2. The test runner reads test cases and, for each case, calls the chatbot.
3. The system evaluates the chatbot reply against the expected truth and produces a score.
4. QA receives an Excel report summarizing all pass/fail statuses and rationales.

Benefits
- Rapid validation of chatbot correctness and reduced manual assessment effort.
- Consistent scoring across large sets of test cases.
- Supports testing with live RAG endpoints or offline mock runs.

Current limitations (non-technical)
- Requires some developer setup to install dependencies and run tests.
- Live scoring uses an external AI provider (OpenAI) — may incur cost and require API keys.
- Excel formatting must follow one of the supported layouts.

Future possibilities (business-facing)
- A web UI for test management and historical trend reporting.
- On-demand live dashboards showing pass rates and regression detection.
- Integration into CI/CD with automated gating for model deployments.
