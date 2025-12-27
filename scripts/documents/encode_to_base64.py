#!/usr/bin/env python3
"""
Encode File to Base64

Reads a text file, converts it to binary, encodes it as base64,
and writes the result to an output file.
"""

import sys
import base64
from pathlib import Path


def encode_file_to_base64(input_path: str, output_path: str) -> None:
    """
    Encode a file to base64 and save to output file.
    
    Args:
        input_path (str): Path to the input file
        output_path (str): Path to the output file
    """
    try:
        # Read the input file as binary
        input_file = Path(input_path)
        if not input_file.exists():
            print(f"Error: Input file '{input_path}' does not exist")
            sys.exit(1)
        
        with open(input_file, 'rb') as f:
            file_content = f.read()
        
        # Encode to base64
        encoded_content = base64.b64encode(file_content)
        
        # Write to output file
        output_file = Path(output_path)
        with open(output_file, 'wb') as f:
            f.write(encoded_content)
        
        print(f"Successfully encoded '{input_path}' to '{output_path}'")
        print(f"Original size: {len(file_content)} bytes")
        print(f"Encoded size: {len(encoded_content)} bytes")
        
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


def main():
    if len(sys.argv) != 3:
        print("Usage: python encode_to_base64.py <input_file> <output_file>")
        print("Example: python encode_to_base64.py document.txt document.b64")
        sys.exit(1)
    
    input_path = sys.argv[1]
    output_path = sys.argv[2]
    
    encode_file_to_base64(input_path, output_path)


if __name__ == "__main__":
    main()


