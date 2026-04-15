"""
Excel utilities for RAG testing framework

Handles reading and writing test results to Excel files.
"""

import pandas as pd
from pathlib import Path
from typing import List, Tuple
from datetime import datetime
from core.config import PROJECT_ROOT


def write_results_to_excel(file_path: str, results: List[Tuple[str, str, str, str, bool]]) -> None:
    """
    Write test results to a timestamped Excel file in workspace root (keeps data folder clean).
    
    Args:
        file_path: Path to the original Excel file in data/ (used as template, not modified)
        results: List of tuples (question_type, question, expected, actual, passed)
                 where passed is a boolean
    
    Result file location:
        - Original: data/Sriya_RAG.xlsx (preserved in data folder)
        - Results: Sriya_RAG_2026-03-23_14-30-45.xlsx (saved to workspace root)
    
    Example:
        results = [
            ("Direct", "What is the capital?", "Delhi", "New Delhi", False),
            ("Direct", "What year?", "2024", "2024", True),
        ]
        write_results_to_excel("data/Sriya_RAG.xlsx", results)
        # Original: data/Sriya_RAG.xlsx (unchanged)
        # Results:  Sriya_RAG_2026-03-23_14-30-45.xlsx (in workspace root)
    """
    try:
        # Read original Excel file
        df = pd.read_excel(file_path)
        
        # Add result column (PASS/FAIL)
        result_statuses = []
        for passed in results:
            # results tuples are: (question_type, question, expected, actual, passed_boolean)
            status = "PASS" if passed[4] else "FAIL"
            result_statuses.append(status)
        
        # Add/update columns
        df['Result'] = result_statuses
        df['Actual Response'] = [r[3] for r in results]
        test_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        df['Test Run Time'] = test_time
        
        # Generate timestamped filename in workspace root (not in data folder)
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        file_path_obj = Path(file_path)
        timestamped_file = PROJECT_ROOT / f"{file_path_obj.stem}_{timestamp}.xlsx"
        
        # Write to timestamped file in workspace root (original file in data/ remains untouched)
        df.to_excel(str(timestamped_file), index=False, engine='openpyxl')
        
        print(f"\n[OK] Results written to: {timestamped_file.name}")
        print(f"     Location: {PROJECT_ROOT}")
        print(f"     Passed: {sum(1 for r in results if r[4])}/{len(results)}")
        print(f"     Original file preserved: data/{file_path_obj.name}")
        
    except Exception as e:
        print(f"\n[ERROR] Error writing results to Excel: {e}")
        raise


def read_test_cases_from_excel(file_path: str) -> List[Tuple[str, str, str]]:
    """
    Read test cases from Excel file.
    
    Args:
        file_path: Path to the Excel file
    
    Returns:
        List of tuples (question_type, question, expected_answer)
    """
    try:
        df = pd.read_excel(file_path)
        test_cases = []
        
        for idx, row in df.iterrows():
            question_type = str(row.iloc[0]).strip() if len(row) > 0 else "Unknown"
            question = str(row.iloc[1]).strip() if len(row) > 1 else ""
            expected = str(row.iloc[2]).strip() if len(row) > 2 else ""
            
            if question and expected:  # Only add valid rows
                test_cases.append((question_type, question, expected))
        
        return test_cases
    except Exception as e:
        print(f"Error reading test cases from Excel: {e}")
        raise
