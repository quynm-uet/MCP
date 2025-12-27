import re

# Read the test results file
with open('/Users/renauddelagueronniere/Documents/code/Microsoft/internalretail/test_results.json', 'r') as f:
    content = f.read()

# Find all timestamp errors
timestamp_errors = re.findall(r'"error": "Response mismatch: String mismatch at ([^:]+): expected \'([^\']+)\', got \'([^\']+)\'"', content)

print("TIMESTAMP FAILURE ANALYSIS")
print("=" * 50)
print()

# Track the two main patterns
returns_actual_should_be_current = []  # Tool returns actual timestamp, should return CURRENT_TIMESTAMP
returns_current_should_be_actual = []  # Tool returns CURRENT_TIMESTAMP, should return actual timestamp

for field_path, expected, actual in timestamp_errors:
    if expected == "CURRENT_TIMESTAMP" and actual != "CURRENT_TIMESTAMP":
        returns_actual_should_be_current.append((field_path, expected, actual))
    elif actual == "CURRENT_TIMESTAMP" and expected != "CURRENT_TIMESTAMP":
        returns_current_should_be_actual.append((field_path, expected, actual))

print(f"Pattern 1: Tool returns actual timestamp when should return CURRENT_TIMESTAMP")
print(f"Count: {len(returns_actual_should_be_current)}")
print("Fields affected:")
field_counts_1 = {}
for field_path, expected, actual in returns_actual_should_be_current:
    if field_path not in field_counts_1:
        field_counts_1[field_path] = []
    field_counts_1[field_path].append(actual)

for field, actuals in field_counts_1.items():
    print(f"  - {field}: {len(actuals)} cases (examples: {', '.join(set(actuals[:3]))})")

print()
print(f"Pattern 2: Tool returns CURRENT_TIMESTAMP when should return actual timestamp")
print(f"Count: {len(returns_current_should_be_actual)}")
print("Fields affected:")
field_counts_2 = {}
for field_path, expected, actual in returns_current_should_be_actual:
    if field_path not in field_counts_2:
        field_counts_2[field_path] = []
    field_counts_2[field_path].append(expected)

for field, expecteds in field_counts_2.items():
    print(f"  - {field}: {len(expecteds)} cases (examples: {', '.join(set(expecteds[:3]))})")

print()
print("TOOLS THAT NEED FIXING:")
print("-" * 30)

# Extract tool names from context - more robust pattern
lines = content.split('\n')
current_tool = None
for i, line in enumerate(lines):
    # Look for tool name patterns
    tool_match = re.search(r'"([A-Za-z_]+)": \[', line)
    if tool_match:
        current_tool = tool_match.group(1)
    
    # Look for timestamp errors
    error_match = re.search(r'"error": "Response mismatch: String mismatch at ([^:]+): expected \'([^\']+)\', got \'([^\']+)\'"', line)
    if error_match and current_tool:
        field_path, expected, actual = error_match.groups()
        if "CURRENT_TIMESTAMP" in expected or "CURRENT_TIMESTAMP" in actual:
            print(f"{current_tool}: {field_path} - expected '{expected}', got '{actual}'")