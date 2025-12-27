#!/usr/bin/env python3
"""Script to fix Word tool tests to properly extract filled_document from results."""

import re
from pathlib import Path


def fix_form_fill_and_template_tests(filepath: Path) -> None:
    """Fix test files that need to extract filled_document from results."""
    print(f"Fixing {filepath.name}...")
    
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Split into lines for processing
    lines = content.split('\n')
    fixed_lines = []
    i = 0
    
    while i < len(lines):
        line = lines[i]
        fixed_lines.append(line)
        
        # Check if this is a tool.run line
        if 'result = await tool.run(test_db, request)' in line:
            # Get indentation
            indent = len(line) - len(line.lstrip())
            indent_str = ' ' * indent
            
            # Check if next lines already have doc extraction
            if i + 1 < len(lines) and 'filled_document' not in lines[i + 1]:
                # Add doc extraction
                fixed_lines.append('')
                fixed_lines.append(f'{indent_str}# Extract filled document')
                fixed_lines.append(f'{indent_str}assert hasattr(result, "filled_document")')
                fixed_lines.append(f'{indent_str}doc = result.filled_document')
                fixed_lines.append(f'{indent_str}assert isinstance(doc, WordDocument)')
        
        i += 1
    
    # Join back and replace result. with doc.
    content = '\n'.join(fixed_lines)
    
    # Replace result.content, result.status, etc with doc. equivalents
    # But only in test functions, not in comments or strings
    content = re.sub(r'\bresult\.(content|status|file_path|section)\b', r'doc.\1', content)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"  ✓ Fixed {filepath.name}")


def main():
    test_dir = Path(__file__).parent
    
    # Fix test_word_form_fill.py
    form_fill_file = test_dir / 'test_word_form_fill.py'
    if form_fill_file.exists():
        fix_form_fill_and_template_tests(form_fill_file)
    
    # Fix test_word_template_fill.py
    template_fill_file = test_dir / 'test_word_template_fill.py'
    if template_fill_file.exists():
        fix_form_fill_and_template_tests(template_fill_file)
    
    print("\n✅ All test files fixed!")
    print("\nRun tests with:")
    print("  cd mcp-tools-library")
    print("  uv run pytest tests/orch_corporate_bank/word/ -v")


if __name__ == '__main__':
    main()