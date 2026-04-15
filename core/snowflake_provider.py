"""
Snowflake source-of-truth provider via an MCP HTTP service.

Assumption (per plan): Snowflake access is through an MCP gateway, not a direct DB driver.
This module keeps the protocol flexible by allowing env-driven endpoint + headers and
returning both a best-effort string truth plus raw JSON for auditing.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from typing import Any, Dict, Mapping, Optional, Tuple


@dataclass(frozen=True)
class SnowflakeQuery:
    sql: str
    # Optional: if your MCP expects additional fields, you can pass them via extras
    extras: Optional[Mapping[str, Any]] = None


class SnowflakeMcpClient:
    """
    Minimal HTTP client to execute Snowflake SQL through an MCP gateway.

    Env vars:
      - MCP_SNOWFLAKE_URL: endpoint URL (required)
      - MCP_SNOWFLAKE_TOKEN: optional bearer token
      - MCP_SNOWFLAKE_TIMEOUT: seconds, default 30
    """

    def __init__(self, *, url: str, token: Optional[str] = None, timeout_s: int = 30):
        self.url = url
        self.token = token
        self.timeout_s = timeout_s

    @staticmethod
    def from_env() -> "SnowflakeMcpClient":
        url = os.getenv("MCP_SNOWFLAKE_URL", "").strip()
        if not url:
            raise ValueError("Missing env var MCP_SNOWFLAKE_URL for Snowflake MCP client.")
        token = os.getenv("MCP_SNOWFLAKE_TOKEN", "").strip() or None
        timeout_s = int(os.getenv("MCP_SNOWFLAKE_TIMEOUT", "30"))
        return SnowflakeMcpClient(url=url, token=token, timeout_s=timeout_s)

    def _headers(self) -> Dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        return headers

    def execute(self, query: SnowflakeQuery) -> Tuple[str, Mapping[str, Any]]:
        """
        Execute SQL via MCP and return (truth_string, raw_json).

        truth_string is a best-effort extraction:
          - if response has {"rows": [[...]]} then truth_string is first cell
          - else if response has {"result": ...} or {"data": ...} uses that
          - else JSON string of response
        """
        payload: Dict[str, Any] = {"sql": query.sql}
        if query.extras:
            payload.update(dict(query.extras))

        try:
            import requests  # type: ignore
        except Exception as e:
            raise RuntimeError(
                "Snowflake MCP provider requires requests. Install it with `pip install requests`."
            ) from e

        resp = requests.post(self.url, headers=self._headers(), json=payload, timeout=self.timeout_s)
        resp.raise_for_status()

        try:
            raw = resp.json()
        except Exception:
            raw = {"text": resp.text}

        truth = _extract_truth(raw)
        return truth, raw


def _extract_truth(raw: Mapping[str, Any]) -> str:
    if not isinstance(raw, dict):
        return str(raw)

    # Common shapes
    rows = raw.get("rows")
    if isinstance(rows, list) and rows:
        first_row = rows[0]
        if isinstance(first_row, (list, tuple)) and first_row:
            return "" if first_row[0] is None else str(first_row[0])
        if isinstance(first_row, dict):
            # deterministic: pick first key by insertion order
            for _, v in first_row.items():
                return "" if v is None else str(v)

    for key in ("result", "data", "value"):
        if key in raw:
            v = raw.get(key)
            if isinstance(v, (dict, list)):
                return json.dumps(v, ensure_ascii=False)
            return "" if v is None else str(v)

    return json.dumps(raw, ensure_ascii=False)

