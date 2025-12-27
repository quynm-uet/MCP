import json
import os
import re
import sys

def extract_test_case_number(test_case_id):
    """Extract the numeric part from test case ID (e.g., 'TC-001' -> 1)"""
    match = re.search(r'TC-(\d+)', test_case_id)
    if match:
        return int(match.group(1))
    return None

def split_test_cases(input_file='csv_exports/converted_original_test_cases.json', output_filename='testcase.json'):
    """Split test cases into individual files"""
    # Read the converted test cases
    with open(input_file, 'r') as f:
        test_cases = json.load(f)
    
    print(f"Found {len(test_cases)} test cases to process")
    print(f"Input file: {input_file}")
    print(f"Output filename: {output_filename}")
    
    # Process each test case
    created_count = 0
    for test_case in test_cases:
        test_case_id = test_case.get('test_case_id', test_case.get('id', ''))
        test_case_num = extract_test_case_number(test_case_id)
        
        if test_case_num is None:
            print(f"Warning: Could not extract number from {test_case_id}")
            continue
        
        # Create directory path
        dir_path = f'testcases/{test_case_num}'
        os.makedirs(dir_path, exist_ok=True)
        
        # Write individual test case file
        file_path = os.path.join(dir_path, output_filename)
        with open(file_path, 'w') as f:
            json.dump(test_case, f, indent=2)
        
        created_count += 1
        if created_count <= 5 or created_count % 20 == 0:  # Show first 5 and every 20th
            print(f"Created {file_path}")
    
    print(f"\nTest case splitting completed! Created {created_count} files as {output_filename}")

if __name__ == "__main__":
    # Check if command line argument provided
    if len(sys.argv) > 1:
        output_filename = sys.argv[1]
    else:
        output_filename = 'testcase.json'
    
    split_test_cases(output_filename=output_filename)