#!/usr/bin/env python3
"""
Script to extract full_test_case from enhanced_tools files and write them back to TC-*.json files.
"""

import json
import os
import glob
import argparse


def extract_and_write_test_cases(single_enhanced_file=None):
    """Extract full_test_case from enhanced files and write to TC files.

    Args:
        single_enhanced_file (str, optional): Path to a single enhanced file to process.
                                            If None, processes all enhanced files.
    """

    # Define paths
    enhanced_tools_dir = "internal_healthcare_agent/test_cases/enhanced_tools"
    test_cases_dir = "internal_healthcare_agent/test_cases"

    # Check if test cases directory exists
    if not os.path.exists(test_cases_dir):
        print(f"Error: Test cases directory not found: {test_cases_dir}")
        return

    # Determine which files to process
    if single_enhanced_file:
        # Process single file
        if not os.path.exists(single_enhanced_file):
            print(f"Error: Specified enhanced file not found: {single_enhanced_file}")
            return
        enhanced_files = [single_enhanced_file]
        print(f"Processing single enhanced file: {single_enhanced_file}")
    else:
        # Process all enhanced files
        if not os.path.exists(enhanced_tools_dir):
            print(f"Error: Enhanced tools directory not found: {enhanced_tools_dir}")
            return

        enhanced_files = glob.glob(os.path.join(enhanced_tools_dir, "enhanced_*.json"))

        if not enhanced_files:
            print(f"No enhanced files found in {enhanced_tools_dir}")
            return

        print(f"Found {len(enhanced_files)} enhanced files to process")

    # Track statistics
    processed_count = 0
    written_count = 0
    errors = []

    # Process each enhanced file
    for enhanced_file in enhanced_files:
        print(f"\nProcessing: {os.path.basename(enhanced_file)}")

        try:
            # Read the enhanced file
            with open(enhanced_file, "r", encoding="utf-8") as f:
                enhanced_data = json.load(f)

            # Process each test case in the enhanced file
            for item in enhanced_data:
                processed_count += 1

                if "full_test_case" not in item:
                    print(
                        f"  Warning: No full_test_case found for item {processed_count}"
                    )
                    continue

                test_case_id = item.get("test_case_id")
                if not test_case_id:
                    print(
                        f"  Warning: No test_case_id found for item {processed_count}"
                    )
                    continue

                # Construct target file path
                target_file = os.path.join(test_cases_dir, f"{test_case_id}.json")

                # Extract the full_test_case
                full_test_case = item["full_test_case"]

                # Write to target file
                try:
                    with open(target_file, "w", encoding="utf-8") as f:
                        json.dump(full_test_case, f, indent=2, ensure_ascii=False)

                    written_count += 1
                    print(f"  ✓ Written {test_case_id} to {target_file}")

                except Exception as e:
                    error_msg = f"Failed to write {test_case_id}: {str(e)}"
                    errors.append(error_msg)
                    print(f"  ✗ {error_msg}")

        except Exception as e:
            error_msg = f"Failed to process {enhanced_file}: {str(e)}"
            errors.append(error_msg)
            print(f"  ✗ {error_msg}")

    # Print summary
    print(f"\n{'=' * 50}")
    print("SUMMARY")
    print(f"{'=' * 50}")
    print(f"Total items processed: {processed_count}")
    print(f"Test cases written: {written_count}")
    print(f"Errors: {len(errors)}")

    if errors:
        print("\nErrors encountered:")
        for error in errors:
            print(f"  - {error}")

    print("\nScript completed successfully!")


def main():
    """Main function to handle command line arguments."""
    parser = argparse.ArgumentParser(
        description="Extract full_test_case from enhanced_tools files and write them back to TC-*.json files."
    )
    parser.add_argument(
        "--file",
        "-f",
        type=str,
        help="Path to a single enhanced file to process. If not specified, processes all enhanced files.",
    )

    args = parser.parse_args()
    extract_and_write_test_cases(single_enhanced_file=args.file)


if __name__ == "__main__":
    main()
