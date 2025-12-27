import argparse
import json
import sys
from pathlib import Path
import os
import time
import jwt

from thinkingbox.cli.agg_main import (
    aggregate_results_per_test,
    aggregate_results
)
from thinkingbox.common.utils import iter_validate_jsonl
from thinkingbox.common.chat_types import DecodeResult


def _generate_jwt_token(secret_key: str, scope=None, expires_in=3600) -> str:
    """
    Generate JWT token using PyJWT library.

    Args:
        secret_key (str): Secret key for signing
        scope (str): Optional scope claim
        expires_in (int): Expiration time in seconds

    Returns:
        str: JWT token
    """
    # Payload
    payload = {
        "exp": int(time.time()) + expires_in,
        "iat": int(time.time()),
        "sub": "test-user"
    }

    if scope:
        payload["scope"] = scope

    # Generate token using PyJWT
    token = jwt.encode(payload, secret_key, algorithm="HS256")

    # PyJWT returns bytes in older versions, string in newer versions
    if isinstance(token, bytes):
        token = token.decode('utf-8')

    return token


def generate_ms_llm_proxy_jwt_key_cli():
    """CLI command to generate JWT token for ms_llm_proxy."""
    parser = argparse.ArgumentParser(
        description="Generate JWT token for ms_llm_proxy",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
        """,
    )
    parser.add_argument("--expires-in", type=int, default=3600, help="Token expiration time in seconds (default: 3600)")
    parser.add_argument("--scope", help="Optional scope claim")
    args = parser.parse_args()

    # Get secret key from environment
    secret_key = os.getenv("MS_LLM_PROXY_JWT_SECRET_KEY")
    if not secret_key:
        print("Error: MS_LLM_PROXY_JWT_SECRET_KEY environment variable is required", file=sys.stderr)
        sys.exit(1)

    # Generate token
    token = _generate_jwt_token(secret_key, scope=args.scope, expires_in=args.expires_in)
    print(f"<LLM_API_KEY>{token}</LLM_API_KEY>")


def _calculate_stats_json(input_file: str) -> dict:
    """
    Calculate the same stats as agg_main.py but return as JSON data structure.

    Args:
        input_file: Path to JSONL file with test results, or '-' for stdin

    Returns:
        Dictionary containing all statistics in JSON-serializable format
    """
    if aggregate_results_per_test is None:
        raise ImportError("Thinkingbox modules not available")

    import contextlib

    with contextlib.ExitStack() as ctx_stack:
        # Read from stdin or file
        if input_file == "-":
            stream = sys.stdin
        else:
            input_path = Path(input_file)
            if not input_path.exists():
                raise FileNotFoundError(f"Input file not found: {input_file}")
            stream = ctx_stack.enter_context(open(input_path, "r", encoding="utf-8"))

        # Parse JSONL and aggregate results
        results = iter_validate_jsonl(stream, model=DecodeResult)
        per_test_aggregated_results = aggregate_results_per_test(results)
        metrics = aggregate_results(per_test_aggregated_results)

        # Convert to JSON-serializable format
        stats_json = {
            "summary": {
                "num_tests": metrics.num_tests,
                "runs_per_test": metrics.runs_per_test if metrics.runs_per_test >= 0 else None,
                "total_runs": metrics.total_runs,
                "mean_pass": metrics.mean_pass,
                "unbiased_pass_at_k": dict(metrics.unbiased_pass_at_k),
                "unbiased_pass_power_k": dict(metrics.unbiased_pass_power_k)
            },
            "per_test_results": {}
        }

        # Add per-test detailed results
        for uid, tr in per_test_aggregated_results.items():
            passed = sum(tr.test_returned_vals)
            failed = len(tr.failed_assertions)
            errors = len(tr.failed_decodings)

            # Calculate averages and ranges
            def safe_stats(arr):
                if not arr:
                    return {"min": None, "max": None, "avg": None}
                return {
                    "min": min(arr),
                    "max": max(arr),
                    "avg": sum(arr) / len(arr)
                }

            stats_json["per_test_results"][uid] = {
                "runs": tr.runs,
                "passed": passed,
                "failed": failed,
                "errors": errors,
                "success_rate": (passed / tr.runs * 100) if tr.runs > 0 else 0.0,
                # Goldilocks Zone metrics (from ASCII table columns GZ@95% and P(GZ|Data))
                "goldilocks_zone_at_95_percent": tr.in_goldilocks_zone,  # GZ@95% column
                "probability_in_goldilocks_zone": tr.likelihood_in_goldilocks_zone,  # P(GZ|Data) column
                # Legacy field names for backward compatibility
                "in_goldilocks_zone": tr.in_goldilocks_zone,
                "likelihood_in_goldilocks_zone": tr.likelihood_in_goldilocks_zone,
                # Turn statistics
                "assistant_turns": safe_stats(tr.assistant_turns),
                "user_turns": safe_stats(tr.user_turns),
                "tool_turns": safe_stats(tr.tool_turns),
                "total_turns": safe_stats(tr.turns),
                # Token and performance statistics
                "output_tokens": safe_stats(tr.output_tokens),
                "reasoning_tokens": safe_stats(tr.reasoning_tokens),
                "content_char_length": safe_stats(tr.content_char_length),
                "execution_time": safe_stats(tr.execution_time),
                # Error information
                "failed_decodings": tr.failed_decodings,
                "failed_assertions": tr.failed_assertions
            }

        return stats_json


def calculate_stats_json_cli():
    """CLI command to calculate stats and output as JSON."""
    parser = argparse.ArgumentParser(
        description="Calculate test case statistics and output as JSON",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Calculate stats from JSONL file
  calculate-stats-json results.jsonl

  # Calculate stats from stdin
  cat results.jsonl | calculate-stats-json -
        """,
    )
    parser.add_argument(
        "input",
        nargs="?",
        default="-",
        help="Input file in JSONL format (multiline) or '-' for stdin"
    )
    parser.add_argument(
        "--pretty",
        action="store_true",
        help="Pretty-print JSON output"
    )

    args = parser.parse_args()

    try:
        stats = _calculate_stats_json(args.input)

        if args.pretty:
            print(json.dumps(stats, indent=2))
        else:
            print(json.dumps(stats))

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


def _parse_results_block(prints_content: str) -> dict:
    """
    Parse RESULTS block from test prints output.

    Looks for patterns like:
    <RESULTS key="rubrics">{...json...}</RESULTS>

    Args:
        prints_content: The content of the prints field from test_result

    Returns:
        Dictionary with parsed results, keyed by the key attribute
    """
    import re

    results = {}

    if not prints_content:
        return results

    # Find all RESULTS blocks
    pattern = r'<RESULTS key="([^"]+)">(.+?)</RESULTS>'
    matches = re.findall(pattern, prints_content, re.DOTALL)

    for key, json_content in matches:
        try:
            results[key] = json.loads(json_content)
        except json.JSONDecodeError as e:
            print(f"Warning: Failed to parse JSON for key '{key}': {e}", file=sys.stderr)
            results[key] = {"error": f"Failed to parse JSON: {e}"}

    return results


def _generate_results_json(output_file: str, output_url: str = "") -> dict:
    """
    Generate results.json from output.json with rubric results.

    Args:
        output_file: Path to output.json file
        output_url: Optional URL to blob storage (empty string by default)

    Returns:
        Dictionary containing results structure
    """
    output_path = Path(output_file)

    if not output_path.exists():
        raise FileNotFoundError(f"Output file not found: {output_file}")

    # Read output.json
    print(f"Reading output file: {output_file}", file=sys.stderr)
    with open(output_path, 'r', encoding='utf-8') as f:
        output_data = json.load(f)

    if not isinstance(output_data, list):
        raise ValueError(f"Expected output.json to contain a list, got {type(output_data).__name__}")

    print(f"Processing {len(output_data)} run(s)...", file=sys.stderr)

    # Process each run
    runs = []
    for idx, run_data in enumerate(output_data):
        uid = run_data.get("uid", "")
        print(f"  [{idx+1}/{len(output_data)}] Processing run: {uid}", file=sys.stderr)

        # Handle metadata with null check
        metadata = run_data.get("metadata")
        if metadata is None:
            print(f"    Warning: metadata is null for run {uid}, using empty dict", file=sys.stderr)
            metadata = {}

        # Parse RESULTS block from test_result.prints
        test_result = run_data.get("test_result")
        if test_result is None:
            print(f"    Warning: test_result is null for run {uid}, no rubrics will be extracted", file=sys.stderr)
            test_result = {}

        prints_content = test_result.get("prints", "")
        if prints_content is None:
            print(f"    Warning: prints content is null for run {uid}", file=sys.stderr)
            prints_content = ""

        parsed_results = _parse_results_block(prints_content)
        rubric_results = parsed_results.get("rubrics", {})

        if rubric_results:
            print(f"    ✓ Found rubric results with {len(rubric_results)} key(s)", file=sys.stderr)
        else:
            print("    No rubric results found", file=sys.stderr)

        runs.append({
            "uid": uid,
            "metadata": metadata,
            "rubric_results": rubric_results
        })

    print(f"✓ Successfully processed {len(runs)} run(s)", file=sys.stderr)

    return {
        "runs": runs,
        "output_url": output_url
    }


def generate_results_json_cli():
    """CLI command to generate results.json from output.json."""
    parser = argparse.ArgumentParser(
        description="Generate results.json with rubric results from output.json",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Generate results.json from output.json
  generate-results-json output.json

  # Generate with output URL
  generate-results-json output.json --output-url "https://storage.example.com/results.json"

  # Write to custom file
  generate-results-json output.json -o my_results.json
        """,
    )
    parser.add_argument(
        "input",
        help="Input file (output.json)"
    )
    parser.add_argument(
        "-o", "--output",
        default="results.json",
        help="Output file path (default: results.json)"
    )
    parser.add_argument(
        "--output-url",
        default="",
        help="URL to blob storage (optional)"
    )
    parser.add_argument(
        "--pretty",
        action="store_true",
        help="Pretty-print JSON output"
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Show detailed error traceback on failure"
    )

    args = parser.parse_args()

    try:
        results = _generate_results_json(args.input, args.output_url)

        # Write to file
        output_path = Path(args.output)
        print(f"\nWriting results to: {args.output}", file=sys.stderr)
        with open(output_path, 'w', encoding='utf-8') as f:
            if args.pretty:
                json.dump(results, f, indent=2, ensure_ascii=False)
            else:
                json.dump(results, f, ensure_ascii=False)

        print(f"✓ Generated {args.output}")

        # Also print to stdout if requested
        if args.pretty:
            print("\nPreview:")
            print(json.dumps(results, indent=2, ensure_ascii=False))

    except FileNotFoundError as e:
        print(f"\n❌ Error: {e}", file=sys.stderr)
        print(f"Please check that the input file exists: {args.input}", file=sys.stderr)
        sys.exit(1)
    except json.JSONDecodeError as e:
        print("\n❌ Error: Invalid JSON in input file", file=sys.stderr)
        print(f"  Line {e.lineno}, Column {e.colno}: {e.msg}", file=sys.stderr)
        if args.debug:
            import traceback
            traceback.print_exc()
        sys.exit(1)
    except ValueError as e:
        print(f"\n❌ Error: {e}", file=sys.stderr)
        if args.debug:
            import traceback
            traceback.print_exc()
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}", file=sys.stderr)
        print(f"Error type: {type(e).__name__}", file=sys.stderr)
        if args.debug:
            import traceback
            print("\nFull traceback:", file=sys.stderr)
            traceback.print_exc()
        else:
            print("Run with --debug flag for detailed traceback", file=sys.stderr)
        sys.exit(1)
