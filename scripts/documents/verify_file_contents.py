#!/usr/bin/env python3
"""
Verify SharePoint File Contents Decoding

This script verifies that all files stored in file_contents.py can be successfully
decoded from base64 to readable text. It provides a comprehensive report of the
decoding status for each file.
"""

import sys
import base64
from pathlib import Path
from typing import Dict, List, Tuple

# Add the mcp-tools-library to the path
repo_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(repo_root / "mcp-tools-library" / "src"))

from mcp_tools_library.internal_retail.sharepoint.file_contents import FILE_CONTENTS


class Colors:
    """ANSI color codes for terminal output."""
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BLUE = '\033[94m'
    BOLD = '\033[1m'
    END = '\033[0m'


def verify_file_decoding(file_id: str, base64_content: str) -> Tuple[bool, str, Dict]:
    """
    Verify that a file's base64 content can be decoded to readable text.
    
    Args:
        file_id: The file identifier
        base64_content: The base64-encoded content
    
    Returns:
        Tuple of (success, error_message, stats_dict)
    """
    stats = {
        "encoded_size": len(base64_content),
        "decoded_size": 0,
        "encoding": None,
        "preview": ""
    }
    
    try:
        # Check if content is empty
        if not base64_content:
            return False, "Empty content", stats
        
        # Try to decode from base64
        try:
            decoded_bytes = base64.b64decode(base64_content)
            stats["decoded_size"] = len(decoded_bytes)
        except Exception as e:
            return False, f"Base64 decode error: {str(e)}", stats
        
        # Try to decode as UTF-8 text
        try:
            decoded_text = decoded_bytes.decode('utf-8')
            stats["encoding"] = "UTF-8"
        except UnicodeDecodeError:
            # Try latin-1 as fallback
            try:
                decoded_text = decoded_bytes.decode('latin-1')
                stats["encoding"] = "latin-1 (fallback)"
            except Exception as e:
                return False, f"Text decode error: {str(e)}", stats
        
        # Generate preview (first 100 chars)
        preview = decoded_text[:100].replace('\n', ' ').replace('\r', '')
        if len(decoded_text) > 100:
            preview += "..."
        stats["preview"] = preview
        
        # Check if the text contains mostly printable characters
        printable_count = sum(1 for c in decoded_text[:1000] if c.isprintable() or c in '\n\r\t')
        total_count = min(len(decoded_text), 1000)
        printable_ratio = printable_count / total_count if total_count > 0 else 0
        
        if printable_ratio < 0.7:
            return False, f"Low printable ratio: {printable_ratio:.2%}", stats
        
        return True, "", stats
        
    except Exception as e:
        return False, f"Unexpected error: {str(e)}", stats


def format_size(size_bytes: int) -> str:
    """Format byte size in human-readable format."""
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    else:
        return f"{size_bytes / (1024 * 1024):.1f} MB"


def main():
    """Main verification function."""
    print(f"\n{Colors.BOLD}SharePoint File Contents Verification{Colors.END}")
    print("=" * 70)
    print(f"\nVerifying {len(FILE_CONTENTS)} files...\n")
    
    successes: List[Tuple[str, Dict]] = []
    failures: List[Tuple[str, str, Dict]] = []
    
    # Verify each file
    for file_id, content in FILE_CONTENTS.items():
        success, error, stats = verify_file_decoding(file_id, content)
        
        if success:
            successes.append((file_id, stats))
            status = f"{Colors.GREEN}✓{Colors.END}"
        else:
            failures.append((file_id, error, stats))
            status = f"{Colors.RED}✗{Colors.END}"
        
        # Print progress
        print(f"{status} {file_id[:20]:20} | "
              f"Encoded: {format_size(stats['encoded_size']):8} | "
              f"Decoded: {format_size(stats['decoded_size']):8}")
    
    # Print summary
    print("\n" + "=" * 70)
    print(f"\n{Colors.BOLD}Summary:{Colors.END}")
    print(f"  Total files:     {len(FILE_CONTENTS)}")
    print(f"  {Colors.GREEN}Successful:{Colors.END}      {len(successes)}")
    print(f"  {Colors.RED}Failed:{Colors.END}          {len(failures)}")
    
    if successes:
        total_encoded = sum(s[1]["encoded_size"] for s in successes)
        total_decoded = sum(s[1]["decoded_size"] for s in successes)
        print(f"\n{Colors.BOLD}Size Statistics (successful files):{Colors.END}")
        print(f"  Total encoded:   {format_size(total_encoded)}")
        print(f"  Total decoded:   {format_size(total_decoded)}")
        print(f"  Compression:     {(1 - total_decoded / total_encoded) * 100:.1f}% "
              f"(base64 overhead: ~{(total_encoded / total_decoded - 1) * 100:.1f}%)")
    
    # Print encoding distribution
    if successes:
        encodings = {}
        for _, stats in successes:
            enc = stats["encoding"]
            encodings[enc] = encodings.get(enc, 0) + 1
        
        print(f"\n{Colors.BOLD}Encoding Distribution:{Colors.END}")
        for enc, count in sorted(encodings.items(), key=lambda x: -x[1]):
            print(f"  {enc:20} {count:3} files")
    
    # Print failures details
    if failures:
        print(f"\n{Colors.BOLD}{Colors.RED}Failed Files Details:{Colors.END}")
        for file_id, error, stats in failures:
            print(f"\n  {Colors.BOLD}File ID:{Colors.END} {file_id}")
            print(f"    {Colors.RED}Error:{Colors.END} {error}")
            print(f"    Encoded size: {format_size(stats['encoded_size'])}")
            if stats['decoded_size'] > 0:
                print(f"    Decoded size: {format_size(stats['decoded_size'])}")
    
    # Print sample previews
    if successes and len(successes) <= 10:
        print(f"\n{Colors.BOLD}File Content Previews:{Colors.END}")
        for file_id, stats in successes[:5]:
            print(f"\n  {Colors.BLUE}{file_id}{Colors.END}")
            print(f"    Encoding: {stats['encoding']}")
            print(f"    Preview: {stats['preview'][:80]}")
    
    # Exit with appropriate code
    if failures:
        print(f"\n{Colors.RED}Verification completed with errors.{Colors.END}\n")
        sys.exit(1)
    else:
        print(f"\n{Colors.GREEN}All files verified successfully!{Colors.END}\n")
        sys.exit(0)


if __name__ == "__main__":
    main()

