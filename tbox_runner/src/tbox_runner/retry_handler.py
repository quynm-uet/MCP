#!/usr/bin/env python3
"""
Retry handler for TBox Runner to handle intermittent 400 errors from upstream LLM proxy.

This module provides functionality to:
1. Analyze output.jsonl for failed trajectories due to 400 errors
2. Calculate how many retries are needed
3. Merge successful results from multiple runs
"""

import json
import sys
from pathlib import Path
from typing import List, Dict, Any, Tuple
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def is_400_error(run: Dict[str, Any]) -> bool:
    """
    Check if a run failed due to 400 error from upstream.
    
    Args:
        run: Dictionary representing a single run from output.jsonl
        
    Returns:
        True if the run failed with a 400 error, False otherwise
    """
    metadata = run.get("metadata")
    if not metadata:
        return False
    
    error = metadata.get("error")
    if not error:
        return False
    
    # Check error type
    error_type = error.get("type", "")
    if error_type != "RequestError":
        return False
    
    # Check error message for 400 status
    error_message = error.get("message", "")
    
    # Match various 400 error patterns:
    # - "Upstream returned status 400"
    # - "Client error '400 Bad Request'"
    # - "status 400"
    if "400" in error_message and ("status" in error_message.lower() or "upstream" in error_message.lower()):
        return True
    
    return False


def analyze_jsonl(jsonl_path: Path) -> Tuple[int, int, List[int]]:
    """
    Analyze output.jsonl to count successful and failed runs.
    
    Args:
        jsonl_path: Path to output.jsonl file
        
    Returns:
        Tuple of (total_runs, successful_runs, failed_repetition_indices)
    """
    if not jsonl_path.exists():
        logger.error(f"JSONL file not found: {jsonl_path}")
        return 0, 0, []
    
    total_runs = 0
    successful_runs = 0
    failed_400_runs = []
    
    with open(jsonl_path, 'r', encoding='utf-8') as f:
        for line_num, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue
            
            try:
                run = json.loads(line)
                total_runs += 1
                
                # Extract repetition index
                metadata = run.get("metadata", {})
                repetition = metadata.get("repetition", line_num - 1)
                
                # Check if this is a 400 error
                if is_400_error(run):
                    failed_400_runs.append(repetition)
                    logger.debug(f"Found 400 error in repetition {repetition}")
                else:
                    # Check if there's any other error
                    error = metadata.get("error")
                    if error is None:
                        successful_runs += 1
                    else:
                        logger.debug(f"Found non-400 error in repetition {repetition}: {error.get('type', 'unknown')}")
                
            except json.JSONDecodeError as e:
                logger.warning(f"Failed to parse JSON on line {line_num}: {e}")
                continue
    
    logger.info(f"Analysis complete:")
    logger.info(f"  Total runs: {total_runs}")
    logger.info(f"  Successful runs: {successful_runs}")
    logger.info(f"  Failed with 400 error: {len(failed_400_runs)}")
    
    return total_runs, successful_runs, failed_400_runs


def calculate_retry_count(desired_count: int, current_successful: int, failed_400_count: int) -> int:
    """
    Calculate how many additional retry runs are needed.
    
    Args:
        desired_count: Target number of successful runs (e.g., 10)
        current_successful: Number of successful runs so far
        failed_400_count: Number of runs that failed with 400 error
        
    Returns:
        Number of additional runs to execute
    """
    if current_successful >= desired_count:
        logger.info(f"Already have {current_successful} successful runs (target: {desired_count})")
        return 0
    
    needed = desired_count - current_successful
    
    # Add some buffer (20%) to account for potential failures in retry
    # But don't retry more than the number of 400 failures we saw
    retry_count = min(needed + max(1, int(needed * 0.2)), failed_400_count + needed)
    
    logger.info(f"Need {needed} more successful runs, will retry {retry_count} times")
    return retry_count


def merge_jsonl_files(input_files: List[Path], output_file: Path, max_successful: int) -> int:
    """
    Merge multiple JSONL files, taking only successful runs up to max_successful.
    
    Args:
        input_files: List of JSONL files to merge (in order of priority)
        output_file: Output JSONL file path
        max_successful: Maximum number of successful runs to keep
        
    Returns:
        Number of successful runs in the merged output
    """
    successful_runs = []
    all_runs = []
    
    for input_file in input_files:
        if not input_file.exists():
            logger.warning(f"Input file not found: {input_file}")
            continue
        
        logger.info(f"Reading {input_file}...")
        
        with open(input_file, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                
                try:
                    run = json.loads(line)
                    all_runs.append(run)
                    
                    # Check if this is a successful run
                    metadata = run.get("metadata", {})
                    if metadata.get("error") is None:
                        successful_runs.append(run)
                        
                except json.JSONDecodeError as e:
                    logger.warning(f"Failed to parse JSON: {e}")
                    continue
    
    # Take only the first max_successful successful runs
    selected_runs = successful_runs[:max_successful]
    
    # If we don't have enough successful runs, add failed ones to preserve data
    if len(selected_runs) < max_successful and len(all_runs) > len(selected_runs):
        logger.warning(f"Only found {len(selected_runs)} successful runs (wanted {max_successful})")
        remaining_runs = [r for r in all_runs if r not in selected_runs]
        selected_runs.extend(remaining_runs[:max_successful - len(selected_runs)])
    
    # Update repetition indices to be sequential
    for idx, run in enumerate(selected_runs):
        if "metadata" not in run:
            run["metadata"] = {}
        run["metadata"]["repetition"] = idx
    
    # Write merged output
    logger.info(f"Writing {len(selected_runs)} runs to {output_file}...")
    with open(output_file, 'w', encoding='utf-8') as f:
        for run in selected_runs:
            f.write(json.dumps(run, ensure_ascii=False) + '\n')
    
    successful_count = sum(1 for r in selected_runs if r.get("metadata", {}).get("error") is None)
    logger.info(f"Merged output contains {successful_count} successful runs out of {len(selected_runs)} total")
    
    return successful_count


def cli_analyze():
    """CLI command to analyze output.jsonl and determine retry strategy."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Analyze TBox Runner output to determine retry strategy"
    )
    parser.add_argument(
        "jsonl_file",
        type=Path,
        help="Path to output.jsonl file"
    )
    parser.add_argument(
        "--desired-count",
        type=int,
        default=10,
        help="Target number of successful runs (default: 10)"
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Enable verbose logging"
    )
    
    args = parser.parse_args()
    
    if args.verbose:
        logger.setLevel(logging.DEBUG)
    
    # Analyze the JSONL file
    total_runs, successful_runs, failed_400_runs = analyze_jsonl(args.jsonl_file)
    
    if total_runs == 0:
        logger.error("No runs found in JSONL file")
        sys.exit(1)
    
    # Calculate retry count
    retry_count = calculate_retry_count(args.desired_count, successful_runs, len(failed_400_runs))
    
    # Output results in a format easy to parse from shell
    print(f"TOTAL_RUNS={total_runs}")
    print(f"SUCCESSFUL_RUNS={successful_runs}")
    print(f"FAILED_400_RUNS={len(failed_400_runs)}")
    print(f"RETRY_COUNT={retry_count}")
    print(f"NEEDS_RETRY={'true' if retry_count > 0 else 'false'}")
    
    # Exit with non-zero if retry is needed (for shell scripting)
    sys.exit(0 if retry_count == 0 else 2)


def cli_merge():
    """CLI command to merge multiple JSONL files."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Merge multiple TBox Runner output files, keeping best successful runs"
    )
    parser.add_argument(
        "input_files",
        type=Path,
        nargs='+',
        help="Input JSONL files to merge (in order of priority)"
    )
    parser.add_argument(
        "-o", "--output",
        type=Path,
        required=True,
        help="Output JSONL file path"
    )
    parser.add_argument(
        "--max-successful",
        type=int,
        default=10,
        help="Maximum number of successful runs to keep (default: 10)"
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Enable verbose logging"
    )
    
    args = parser.parse_args()
    
    if args.verbose:
        logger.setLevel(logging.DEBUG)
    
    # Merge files
    successful_count = merge_jsonl_files(args.input_files, args.output, args.max_successful)
    
    # Output result
    print(f"SUCCESSFUL_COUNT={successful_count}")
    
    sys.exit(0)


if __name__ == "__main__":
    # Determine which CLI to run based on argv[1]
    if len(sys.argv) < 2:
        print("Usage: retry_handler.py {analyze|merge} [options]", file=sys.stderr)
        sys.exit(1)
    
    command = sys.argv[1]
    sys.argv = [sys.argv[0]] + sys.argv[2:]  # Remove command from argv
    
    if command == "analyze":
        cli_analyze()
    elif command == "merge":
        cli_merge()
    else:
        print(f"Unknown command: {command}", file=sys.stderr)
        print("Valid commands: analyze, merge", file=sys.stderr)
        sys.exit(1)
