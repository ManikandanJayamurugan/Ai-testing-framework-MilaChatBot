"""
Claude Judge — powered by OpenAI GPT-4o
Scores RAG responses semantically on a 0-10 scale.
"""

import json
import re
import requests
from core.config import OPENAI_API_KEY, OPENAI_MODEL, JUDGE_THRESHOLD


def judge(question: str, actual: str, expected: str = "") -> dict:
    """
    Score a RAG response using OpenAI as the judge.

    Returns:
        {
            "score":     8,
            "result":    "PASS",
            "rationale": "Answer was accurate but missed eligibility details"
        }
    """
    if not OPENAI_API_KEY:
        raise ValueError("OPENAI_API_KEY is not set in environment variables.")

    ground_truth = (
        f"Ground Truth: {expected}"
        if expected and expected.lower() not in ("", "nan")
        else "No ground truth provided — judge based on your healthcare knowledge."
    )

    prompt = f"""You are an expert evaluator for MILA, a healthcare RAG chatbot 
for the GUIDE Model (Medicare and dementia care).

Question:   {question}
RAG Answer: {actual}
{ground_truth}

Score the RAG answer from 0 to 10 based on:
1. Accuracy       — is it factually correct?
2. Completeness   — does it fully answer the question?
3. Hallucination  — did it fabricate anything?
4. Clarity        — is it clear and professional?

Score >= {JUDGE_THRESHOLD} = PASS, Score < {JUDGE_THRESHOLD} = FAIL

Respond ONLY in this exact JSON format with no extra text:
{{
  "score": 8,
  "result": "PASS",
  "rationale": "one concise sentence explaining the score"
}}"""

    response = requests.post(
        "https://api.openai.com/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {OPENAI_API_KEY}",
            "Content-Type":  "application/json"
        },
        json={
            "model":       OPENAI_MODEL,
            "messages":    [{"role": "user", "content": prompt}],
            "max_tokens":  200,
            "temperature": 0
        },
        timeout=30
    )
    response.raise_for_status()

    text = response.json()["choices"][0]["message"]["content"]

    # safely parse JSON from response
    match = re.search(r'\{.*\}', text, re.DOTALL)
    if match:
        parsed = json.loads(match.group())
        return {
            "score":     int(parsed.get("score", 0)),
            "result":    parsed.get("result", "FAIL"),
            "rationale": parsed.get("rationale", "")
        }

    return {"score": 0, "result": "FAIL", "rationale": "Could not parse judge response"}