#!/usr/bin/env python3

import json
import sys
from collections import defaultdict

def count_tool_failures():
    # Read the JSON file
    with open('test_results.json', 'r') as f:
        data = json.load(f)

    # Count failures per tool
    tool_failures = defaultdict(int)

    for test_case_id, test_data in data['test_cases'].items():
        for tool_name, tool_results in test_data['tool_results'].items():
            for result in tool_results:
                if isinstance(result, dict) and result.get('status') == 'FAIL':
                    tool_failures[tool_name] += 1

    # Sort by failure count (descending)
    sorted_failures = sorted(tool_failures.items(), key=lambda x: x[1], reverse=True)

    print('Tool Failure Count (sorted by highest failures):')
    print('=' * 50)
    for tool, count in sorted_failures:
        print(f'{tool}: {count} failures')

    if sorted_failures:
        print(f'\nWorst performing tool: {sorted_failures[0][0]} with {sorted_failures[0][1]} failures')
        return sorted_failures[0][0]
    else:
        print('\nNo failures found!')
        return None

if __name__ == "__main__":
    count_tool_failures() 