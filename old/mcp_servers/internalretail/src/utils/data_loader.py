"""Data loader utility for accessing mock manufacturing data."""

import json
import logging
from pathlib import Path
from typing import Dict, Any, List, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

class DataLoader:
    """Utility class for loading mock data from JSON files."""
    
    def __init__(self, base_path: Path):
        """Initialize data loader with base path to data files."""
        self.base_path = Path(base_path)
        self._cache: Dict[str, Any] = {}
        
    def load_json_file(self, filename: str) -> Dict[str, Any]:
        """Load a JSON file from the data directory."""
        if filename in self._cache:
            return self._cache[filename]
            
        file_path = self.base_path / filename
        try:
            with open(file_path, 'r') as f:
                data = json.load(f)
                self._cache[filename] = data
                return data
        except FileNotFoundError:
            logger.error(f"Data file not found: {file_path}")
            return {}
        except json.JSONDecodeError as e:
            logger.error(f"Error parsing JSON file {file_path}: {e}")
            return {}
    
    