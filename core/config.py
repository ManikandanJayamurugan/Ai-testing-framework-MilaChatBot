"""
Configuration management for AI Testing Framework

Centralized configuration for RAG endpoint, timeouts, and test settings.
Can be overridden by environment variables.
"""

import os
from pathlib import Path

# Base paths - use absolute path from project root
PROJECT_ROOT = Path(__file__).parent.parent  # Go up from core/ to project root
DATA_DIR = PROJECT_ROOT / "data"
TESTS_DIR = PROJECT_ROOT / "tests"

# RAG Endpoint Configuration
RAG_ENDPOINT = os.getenv("RAG_ENDPOINT", "http://localhost:8002/chat")  # Used only when MOCK_TEST=false
RAG_TIMEOUT = int(os.getenv("RAG_TIMEOUT", "10"))  # seconds
RAG_RETRIES = int(os.getenv("RAG_RETRIES", "0"))

# Mock mode (so the test suite can run without a live RAG service)
MOCK_TEST = os.getenv("MOCK_TEST", "false").lower() == "true"
MOCK_REPLY = os.getenv("MOCK_REPLY", "MOCK_RESPONSE")

# Test Data — original RAG test file
TEST_DATA_FILE = os.getenv("TEST_DATA_FILE", str(DATA_DIR / "MILA_Complete_Test_Dataset_1.xlsx"))

# MILA Test Dataset
MILA_DATASET = os.getenv("MILA_DATASET", str(DATA_DIR / "MILA_Complete_Test_Dataset_1.xlsx"))

# Open AI Configuration (for MILA tests)
OPENAI_API_KEY   = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL     = os.getenv("OPENAI_MODEL", "gpt-4o")
JUDGE_THRESHOLD  = int(os.getenv("JUDGE_THRESHOLD", "7"))  # score >= 7 = PASS

# Logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE = os.getenv("LOG_FILE", str(TESTS_DIR / "pytest.log"))

# Excel Output Settings
OUTPUT_RESULTS_TO_EXCEL = os.getenv("OUTPUT_RESULTS_TO_EXCEL", "true").lower() == "true"
RESULTS_COLUMN = os.getenv("RESULTS_COLUMN", "E")

# Display configuration on load
DEBUG = os.getenv("DEBUG", "false").lower() == "true"

if DEBUG:
    print("\n" + "="*60)
    print("CONFIG LOADED:")
    print(f"PROJECT_ROOT:    {PROJECT_ROOT}")
    print(f"TEST_DATA_FILE:  {TEST_DATA_FILE}")
    print(f"MILA_DATASET:    {MILA_DATASET}")
    print(f"RAG_ENDPOINT:    {RAG_ENDPOINT}")
    print(f"RAG_TIMEOUT:     {RAG_TIMEOUT}")
    print(f"MOCK_TEST:       {MOCK_TEST}")
    print(f"MOCK_REPLY:      {MOCK_REPLY}")
    print(f"OUTPUT_TO_EXCEL: {OUTPUT_RESULTS_TO_EXCEL}")
    print("="*60 + "\n")