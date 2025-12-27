"""Test case loader for CLI MCP Client."""

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class TestCase(BaseModel):
    """Represents a test case."""
    
    test_case_id: str = Field(..., description="Unique test case identifier")
    user_prompt: str = Field(..., description="The user prompt to send to the LLM")
    expected_high_level_answer: Optional[str] = Field(None, description="Expected high-level answer")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Test case metadata")
    tool_interactions: Optional[List[Dict[str, Any]]] = Field(None, description="Expected tool interactions")
    
    class Config:
        """Pydantic config."""
        extra = "allow"


class TestCaseLoader:
    """Loads test cases from JSON files."""
    
    @staticmethod
    def load_test_case(file_path: Path) -> TestCase:
        """Load a single test case from a JSON file."""
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            
            # Validate required fields
            if "test_case_id" not in data:
                raise ValueError(f"Missing required field 'test_case_id' in {file_path}")
            
            if "user_prompt" not in data:
                raise ValueError(f"Missing required field 'user_prompt' in {file_path}")
            
            return TestCase(**data)
            
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in file {file_path}: {e}")
        except Exception as e:
            raise ValueError(f"Error loading test case from {file_path}: {e}")
    
    @staticmethod
    def load_test_cases_from_directory(directory: Path) -> List[TestCase]:
        """Load all test cases from TC-*.json files in a directory."""
        test_cases = []
        test_case_files = sorted(directory.glob("TC-*.json"))
        
        if not test_case_files:
            raise ValueError(f"No TC-*.json files found in {directory}")
        
        for file_path in test_case_files:
            try:
                test_case = TestCaseLoader.load_test_case(file_path)
                test_cases.append(test_case)
            except Exception as e:
                # Re-raise with file context
                raise ValueError(f"Failed to load {file_path.name}: {e}")
        
        return test_cases 