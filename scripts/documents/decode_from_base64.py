#!/usr/bin/env python3
"""
Decode File from Base64

Reads a base64-encoded file, decodes it back to binary,
and writes the result to an output file.
"""

import sys
import base64
from pathlib import Path


def decode_file_from_base64(input_path: str, output_path: str) -> None:
    """
    Decode a base64 file and save to output file.
    
    Args:
        input_path (str): Path to the base64-encoded input file
        output_path (str): Path to the output file
    """
    try:
        # Read the base64-encoded input file
        input_file = Path(input_path)
        if not input_file.exists():
            print(f"Error: Input file '{input_path}' does not exist")
            sys.exit(1)
        
        with open(input_file, 'rb') as f:
            encoded_content = f.read()
        
        # Decode from base64
        try:
            decoded_content = base64.b64decode(encoded_content)
        except Exception as e:
            print(f"Error: Failed to decode base64 content: {e}")
            sys.exit(1)
        
        # Write to output file
        output_file = Path(output_path)
        with open(output_file, 'wb') as f:
            f.write(decoded_content)
        
        print(f"Successfully decoded '{input_path}' to '{output_path}'")
        print(f"Encoded size: {len(encoded_content)} bytes")
        print(f"Decoded size: {len(decoded_content)} bytes")
        
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


def main():
    if len(sys.argv) != 3:
        print("Usage: python decode_from_base64.py <input_file> <output_file>")
        print("Example: python decode_from_base64.py document.b64 document.txt")
        sys.exit(1)
    
    input_path = sys.argv[1]
    output_path = sys.argv[2]
    
    decode_file_from_base64(input_path, output_path)


if __name__ == "__main__":
    main()


