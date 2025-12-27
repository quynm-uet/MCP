import pandas as pd
import os
import sys

def convert_excel_to_csv(excel_file, output_dir):
    """
    Convert each sheet in an Excel file to a separate CSV file.
    Removes duplicates, keeping the last occurrence of each duplicate row.
    """
    # Create output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)
    
    # Clear existing CSV files in the output directory
    for file in os.listdir(output_dir):
        if file.endswith('.csv') and not file.startswith('convert'):
            file_path = os.path.join(output_dir, file)
            os.remove(file_path)
            print(f"Removed existing file: {file}")
    
    # Read all sheets from Excel file
    excel_data = pd.ExcelFile(excel_file)
    
    print(f"Found {len(excel_data.sheet_names)} sheets in the Excel file")
    
    for sheet_name in excel_data.sheet_names:
        print(f"\nProcessing sheet: {sheet_name}")
        
        # Read the sheet
        df = pd.read_excel(excel_file, sheet_name=sheet_name)
        
        print(f"  Original rows: {len(df)}")
        
        # Remove duplicates, keeping the last occurrence
        # We'll check all columns for duplicates
        df_deduped = df.drop_duplicates(keep='last')
        
        duplicates_removed = len(df) - len(df_deduped)
        print(f"  Duplicates removed: {duplicates_removed}")
        print(f"  Final rows: {len(df_deduped)}")
        
        # Create CSV filename based on sheet name
        # Replace spaces and special characters with underscores
        csv_filename = sheet_name.replace(' ', '_').replace('/', '_').replace('\\', '_')
        csv_filename = f"{csv_filename}.csv"
        csv_path = os.path.join(output_dir, csv_filename)
        
        # Save to CSV
        df_deduped.to_csv(csv_path, index=False)
        print(f"  Saved to: {csv_filename}")

if __name__ == "__main__":
    excel_file = "Internal-Retail.xlsx"
    output_dir = "csv_exports"
    
    if not os.path.exists(excel_file):
        print(f"Error: Excel file '{excel_file}' not found!")
        sys.exit(1)
    
    convert_excel_to_csv(excel_file, output_dir)
    print("\nExcel to CSV conversion completed!")