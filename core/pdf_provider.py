"""
PDF source-of-truth provider.

First iteration: extract full text from a PDF and return it as the source-of-truth.
If a PDF parser dependency isn't installed, this raises a clear error.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Optional, Tuple


@dataclass(frozen=True)
class PdfExtractResult:
    text: str
    meta: Dict[str, Any]


class PdfProvider:
    def __init__(self, *, max_chars: int = 200_000):
        self.max_chars = max_chars

    def extract_text(self, pdf_path: str) -> Tuple[str, Dict[str, Any]]:
        p = Path(pdf_path)
        if not p.exists():
            raise FileNotFoundError(f"PdfPath not found: {pdf_path}")

        suffix = p.suffix.lower()
        if suffix == ".txt":
            text = p.read_text(encoding="utf-8", errors="ignore")
            text = text[: self.max_chars]
            return text, {"path": str(p), "type": "txt", "truncated": len(text) >= self.max_chars}

        if suffix != ".pdf":
            raise ValueError(f"Unsupported file type for PdfPath: '{suffix}'. Expected .pdf or .txt")

        text = _extract_with_pypdf2(p, max_chars=self.max_chars)
        return text, {"path": str(p), "type": "pdf", "truncated": len(text) >= self.max_chars}


def _extract_with_pypdf2(path: Path, *, max_chars: int) -> str:
    try:
        from PyPDF2 import PdfReader  # type: ignore
    except Exception as e:
        raise RuntimeError(
            "PDF extraction requires PyPDF2. Install it with `pip install PyPDF2` "
            "or switch PdfPath to a pre-extracted .txt file for now."
        ) from e

    reader = PdfReader(str(path))
    parts: list[str] = []
    total = 0
    for page in reader.pages:
        page_text = page.extract_text() or ""
        if page_text:
            remaining = max_chars - total
            if remaining <= 0:
                break
            parts.append(page_text[:remaining])
            total += len(parts[-1])
    return "\n".join(parts).strip()

