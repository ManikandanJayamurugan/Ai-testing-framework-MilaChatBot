"""
Core module for AI Testing Framework

Contains configuration, utilities, and helper functions for RAG pipeline testing.
"""

from .config import (
    RAG_ENDPOINT,
    TEST_DATA_FILE,
    RAG_TIMEOUT,
    OUTPUT_RESULTS_TO_EXCEL,
)
from .source_routing import compute_source_of_truth, RoutedTruth

__all__ = [
    "RAG_ENDPOINT",
    "TEST_DATA_FILE",
    "RAG_TIMEOUT",
    "OUTPUT_RESULTS_TO_EXCEL",
    "compute_source_of_truth",
    "RoutedTruth",
]
