#!/usr/bin/env python3
"""
Script to combine TC-*.json test case files from a directory into a single JSON array.

Supports range filtering (e.g., TC-001 to TC-050), random sampling, and exclusion of already combined files.

Usage:
    python combine_test_cases.py <test_case_dir>
    python combine_test_cases.py <test_case_dir> --max-tc 050
    python combine_test_cases.py <test_case_dir> --sample 10
    python combine_test_cases.py <test_case_dir> --max-tc 050 --sample 10
    python combine_test_cases.py <test_case_dir> --exclude @external_teleco_10_random.json

Examples:
    python combine_test_cases.py external_teleco_agent/test_cases/
    python combine_test_cases.py external_teleco_agent/test_cases/ --max-tc 050
    python combine_test_cases.py external_teleco_agent/test_cases/ --sample 10 --output combined_sample.json
    python combine_test_cases.py external_teleco_agent/test_cases/ --exclude @external_teleco_10_random.json
"""

import json
import sys
import argparse
import random
import re
from pathlib import Path
from typing import List, Dict, Any, Optional, Set


def extract_tc_number(filename: str) -> Optional[int]:
    """Extract the numeric part from a TC-*.json filename."""
    match = re.match(r'TC-(\d+)\.json$', filename)
    if match:
        return int(match.group(1))
    return None


def load_test_case(file_path: Path) -> Optional[Dict[str, Any]]:
    """Load a test case JSON file with error handling."""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON in {file_path}: {e}")
        return None
    except FileNotFoundError:
        print(f"Error: File not found: {file_path}")
        return None
    except PermissionError:
        print(f"Error: Permission denied reading {file_path}")
        return None
    except Exception as e:
        print(f"Error loading {file_path}: {e}")
        return None


def load_excluded_tc_ids(exclude_files: List[str], test_case_dir: Path) -> Set[str]:
    """Load test case IDs from excluded combined files."""
    excluded_tc_ids = set()
    
    for exclude_file in exclude_files:
        # Remove @ prefix if present
        if exclude_file.startswith('@'):
            exclude_file = exclude_file[1:]
        
        # Try to find the file in various locations
        exclude_path = None
        
        # First, try as relative to test_case_dir
        potential_path = test_case_dir / exclude_file
        if potential_path.exists():
            exclude_path = potential_path
        else:
            # Try as relative to project root (parent of test_case_dir)
            potential_path = test_case_dir.parent / exclude_file
            if potential_path.exists():
                exclude_path = potential_path
            else:
                # Try in releases directory
                potential_path = Path("releases") / exclude_file
                if potential_path.exists():
                    exclude_path = potential_path
                else:
                    # Try as absolute path
                    potential_path = Path(exclude_file)
                    if potential_path.exists():
                        exclude_path = potential_path
        
        if exclude_path is None:
            print(f"Warning: Exclude file not found: {exclude_file}")
            continue
        
        print(f"Loading exclusions from: {exclude_path}")
        
        try:
            with open(exclude_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                
                # Handle both array format and single object format
                if isinstance(data, list):
                    for item in data:
                        if isinstance(item, dict) and "test_case_id" in item:
                            excluded_tc_ids.add(item["test_case_id"])
                elif isinstance(data, dict) and "test_case_id" in data:
                    excluded_tc_ids.add(data["test_case_id"])
                
        except Exception as e:
            print(f"Error loading exclude file {exclude_path}: {e}")
            continue
    
    return excluded_tc_ids


def filter_files_by_range(files: List[Path], max_tc: Optional[int]) -> List[Path]:
    """Filter TC files by range (TC-001 to TC-{max_tc})."""
    if max_tc is None:
        return files
    
    filtered_files = []
    for file_path in files:
        tc_number = extract_tc_number(file_path.name)
        if tc_number is not None and tc_number <= max_tc:
            filtered_files.append(file_path)
    
    return filtered_files


def filter_files_by_exclusions(files: List[Path], excluded_tc_ids: Set[str]) -> List[Path]:
    """Filter out files whose test case IDs are in the exclusion set."""
    if not excluded_tc_ids:
        return files
    
    filtered_files = []
    excluded_count = 0
    
    for file_path in files:
        # Load the test case to check its ID
        test_case = load_test_case(file_path)
        if test_case is not None and "test_case_id" in test_case:
            if test_case["test_case_id"] in excluded_tc_ids:
                excluded_count += 1
                continue
        
        filtered_files.append(file_path)
    
    if excluded_count > 0:
        print(f"Excluded {excluded_count} files based on test case IDs from combined files")
    
    return filtered_files


def sample_files(files: List[Path], sample_size: Optional[int]) -> List[Path]:
    """Randomly sample files if sample_size is specified."""
    if sample_size is None or sample_size >= len(files):
        return files
    
    return random.sample(files, sample_size)


def generate_output_filename(directory: Path, max_tc: Optional[int], sample_size: Optional[int], custom_output: Optional[str]) -> str:
    """Generate a descriptive output filename."""
    if custom_output:
        return custom_output
    
    base_name = "combined_test_cases"
    parts = []
    
    if max_tc is not None:
        parts.append(f"tc001-{max_tc:03d}")
    
    if sample_size is not None:
        parts.append(f"sample{sample_size}")
    
    if parts:
        base_name += "_" + "_".join(parts)
    
    return f"{base_name}.json"


def combine_test_cases(
    test_case_dir: Path,
    max_tc: Optional[int] = None,
    sample_size: Optional[int] = None,
    output_file: Optional[str] = None,
    exclude_files: Optional[List[str]] = None
) -> bool:
    """
    Combine TC-*.json files from a directory into a single JSON array.
    
    Args:
        test_case_dir: Directory containing TC-*.json files
        max_tc: Maximum TC number to include (e.g., 50 for TC-001 to TC-050)
        sample_size: Number of random files to sample
        output_file: Custom output filename
        exclude_files: List of combined files to exclude (with @ prefix)
    
    Returns:
        True if successful, False otherwise
    """
    
    if not test_case_dir.exists():
        print(f"Error: Directory '{test_case_dir}' does not exist")
        return False
    
    if not test_case_dir.is_dir():
        print(f"Error: '{test_case_dir}' is not a directory")
        return False
    
    # Load excluded test case IDs from combined files
    excluded_tc_ids = set()
    if exclude_files:
        excluded_tc_ids = load_excluded_tc_ids(exclude_files, test_case_dir)
        if excluded_tc_ids:
            print(f"Loaded {len(excluded_tc_ids)} test case IDs to exclude: {sorted(excluded_tc_ids)}")
    
    # Find all TC-*.json files (only pure TC-xxx.json format, no suffixes)
    tc_files = []
    for file_path in test_case_dir.glob("TC-*.json"):
        # Only include files that match the exact TC-xxx.json pattern (no additional suffixes)
        if re.match(r'^TC-\d+\.json$', file_path.name):
            tc_files.append(file_path)
    
    if not tc_files:
        print(f"No TC-*.json files found in '{test_case_dir}'")
        return False
    
    print(f"Found {len(tc_files)} TC-*.json files")
    
    # Apply exclusion filtering first
    tc_files = filter_files_by_exclusions(tc_files, excluded_tc_ids)
    print(f"After exclusion filtering: {len(tc_files)} files")
    
    # Apply range filtering
    if max_tc is not None:
        tc_files = filter_files_by_range(tc_files, max_tc)
        print(f"After range filtering (TC-001 to TC-{max_tc:03d}): {len(tc_files)} files")
    
    # Sort files by TC number for consistent ordering
    tc_files.sort(key=lambda f: extract_tc_number(f.name) or 0)
    
    # Apply sampling
    if sample_size is not None:
        if sample_size > len(tc_files):
            print(f"Warning: Sample size ({sample_size}) is larger than available files ({len(tc_files)}). Using all files.")
        else:
            tc_files = sample_files(tc_files, sample_size)
            print(f"After sampling: {len(tc_files)} files selected")
    
    # Load and combine test cases
    combined_data = []
    successful_loads = 0
    failed_loads = 0
    
    for file_path in tc_files:
        print(f"Processing: {file_path.name}")
        test_case = load_test_case(file_path)
        
        if test_case is not None:
            combined_data.append(test_case)
            successful_loads += 1
        else:
            failed_loads += 1
    
    if not combined_data:
        print("Error: No test cases could be loaded successfully")
        return False
    
    # Generate output filename and path
    if output_file:
        # If user provided custom output, treat it as relative to current working directory
        output_path = Path(output_file)
        # Create parent directories if they don't exist
        output_path.parent.mkdir(parents=True, exist_ok=True)
    else:
        # Generate auto filename relative to test case directory
        output_filename = generate_output_filename(test_case_dir, max_tc, sample_size, None)
        output_path = test_case_dir / output_filename
    
    # Write combined JSON file
    try:
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(combined_data, f, indent=2, ensure_ascii=False)
        
        print(f"\nSuccess! Combined {successful_loads} test cases")
        print(f"Output file: {output_path}")
        print(f"File size: {output_path.stat().st_size:,} bytes")
        
        if failed_loads > 0:
            print(f"Warning: {failed_loads} files failed to load")
        
        return True
        
    except PermissionError:
        print(f"Error: Permission denied writing to {output_path}")
        return False
    except Exception as e:
        print(f"Error writing output file: {e}")
        return False


def main():
    parser = argparse.ArgumentParser(
        description="Combine TC-*.json test case files into a single JSON array",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s external_teleco_agent/test_cases/
  %(prog)s external_teleco_agent/test_cases/ --max-tc 50
  %(prog)s external_teleco_agent/test_cases/ --sample 10
  %(prog)s external_teleco_agent/test_cases/ --max-tc 50 --sample 10 --output my_combined.json
  %(prog)s external_teleco_agent/test_cases/ --exclude @external_teleco_10_random.json
  %(prog)s external_teleco_agent/test_cases/ --exclude @file1.json @file2.json

Range filtering:
  --max-tc 50    Include only TC-001 through TC-050

Sampling:
  --sample 10    Randomly select 10 files from the filtered set

Exclusions:
  --exclude @external_teleco_10_random.json    Exclude test cases found in combined file
  The @ prefix is optional. Files are searched in multiple locations:
  - Relative to the test case directory
  - Relative to the project root
  - In the releases/ directory
  - As absolute paths
        """
    )
    
    parser.add_argument(
        "test_case_dir",
        help="Directory containing TC-*.json files"
    )
    
    parser.add_argument(
        "--max-tc",
        type=int,
        help="Maximum TC number to include (e.g., 50 for TC-001 to TC-050)"
    )
    
    parser.add_argument(
        "--sample",
        type=int,
        help="Number of files to randomly sample from the filtered set"
    )
    
    parser.add_argument(
        "--output",
        help="Custom output filename (default: auto-generated descriptive name)"
    )
    
    parser.add_argument(
        "--exclude",
        nargs="*",
        help="Combined files to exclude (use @filename.json syntax). Multiple files can be specified."
    )
    
    args = parser.parse_args()
    
    # Validate arguments
    if args.max_tc is not None and args.max_tc <= 0:
        print("Error: --max-tc must be a positive integer")
        sys.exit(1)
    
    if args.sample is not None and args.sample <= 0:
        print("Error: --sample must be a positive integer") 
        sys.exit(1)
    
    # Convert directory path
    test_case_dir = Path(args.test_case_dir)
    
    # Run the combination process
    success = combine_test_cases(
        test_case_dir=test_case_dir,
        max_tc=args.max_tc,
        sample_size=args.sample,
        output_file=args.output,
        exclude_files=args.exclude
    )
    
    if not success:
        sys.exit(1)
    
    print("\nCombination completed successfully!")


if __name__ == "__main__":
    main() 