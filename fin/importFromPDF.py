import tkinter as tk
from tkinter import filedialog
import pdfplumber
import pandas as pd
from pathlib import Path
from datetime import datetime
import re
import sys

def select_pdf_files():
    """Open file dialog to select multiple PDF files."""
    root = tk.Tk()
    root.withdraw()  # Hide the main window
    root.attributes('-topmost', True)  # Bring dialog to front
    
    file_paths = filedialog.askopenfilenames(
        parent=root,
        title='Select Bank Statement PDF files',
        filetypes=[('PDF files', '*.pdf'), ('All files', '*.*')]
    )
    root.destroy()
    return list(file_paths) if file_paths else []

def parse_text_line(line):
    """
    Fallback logic: Parses a raw text line if table extraction fails.
    Looks for: Date -> Description -> Amount
    """
    line = line.strip()
    if not line or len(line) < 10:
        return None

    # 1. Detect Date
    # Matches: 12/31/2025, 2025-12-31, Jan 01 2025, 01 Jan 2025
    date_pattern = r'(\d{2}[/-]\d{2}[/-]\d{2,4}|\d{4}[/-]\d{2}[/-]\d{2}|\w{3}\s+\d{1,2},?\s+\d{4}|\d{1,2}\s+\w{3}\s+\d{4})'
    date_match = re.search(date_pattern, line)
    
    if not date_match:
        return None
    
    date_str = date_match.group(1)
    
    # 2. Detect Amount (End of line usually)
    # Matches: $1,200.50, 50.00, 50.00 CR, -50.00
    amount_pattern = r'(-?\$?[\d,]+\.\d{2}(?:\s*[CD]R)?)'
    amount_matches = list(re.finditer(amount_pattern, line))
    
    if not amount_matches:
        return None
        
    # Usually the last number in the line is the transaction amount (balance is often after, but let's grab the last money-looking item)
    amount_str = amount_matches[-1].group(1)
    
    # 3. Get Description (Everything in between)
    # Remove date
    temp_line = line.replace(date_str, '', 1)
    # Remove amount (using the exact string found)
    temp_line = temp_line.replace(amount_str, '', 1)
    
    description = temp_line.strip()
    # Clean up random punctuation at start/end of description
    description = description.strip(' -,.')

    return {
        'Date': date_str,
        'Description': description,
        'Amount': amount_str,
        'Extraction_Type': 'Text_Parse'
    }

def extract_data_from_pdf(pdf_path):
    """
    Smart Extractor: Tries Table extraction first. If empty, uses Text Parsing.
    """
    extracted_rows = []
    filename = Path(pdf_path).name
    
    try:
        with pdfplumber.open(pdf_path) as pdf:
            print(f"Processing: {filename} ({len(pdf.pages)} pages)")
            
            for page_num, page in enumerate(pdf.pages, 1):
                # --- STRATEGY 1: Table Extraction ---
                # We use 'vertical_strategy': 'text' because bank statements often don't have grid lines
                tables = page.extract_tables(table_settings={"vertical_strategy": "text", "horizontal_strategy": "text"})
                
                if tables:
                    for table in tables:
                        # minimal check to see if it looks like data
                        if len(table) < 2: continue 
                        
                        # Assume first row is headers, cleanup generic names
                        headers = table[0]
                        # Clean headers (remove None, replace newlines)
                        headers = [str(h).replace('\n', ' ').strip() if h else f'Col_{i}' for i, h in enumerate(headers)]
                        
                        for row in table[1:]:
                            # Map list to dict based on headers
                            row_data = {headers[i]: cell for i, cell in enumerate(row) if i < len(headers)}
                            row_data['Source_File'] = filename
                            row_data['Page'] = page_num
                            row_data['Extraction_Type'] = 'Table'
                            extracted_rows.append(row_data)
                
                # --- STRATEGY 2: Fallback to Text Parsing ---
                # If no tables found on this page, or we want to be thorough
                if not tables:
                    text = page.extract_text()
                    if text:
                        for line in text.split('\n'):
                            parsed_item = parse_text_line(line)
                            if parsed_item:
                                parsed_item['Source_File'] = filename
                                parsed_item['Page'] = page_num
                                extracted_rows.append(parsed_item)

    except Exception as e:
        print(f"Error reading {filename}: {e}")

    return pd.DataFrame(extracted_rows)

def main():
    print("=== Bank Statement PDF to CSV Converter ===")
    
    # 1. Select Files
    pdf_files = select_pdf_files()
    if not pdf_files:
        print("No files selected.")
        return

    print(f"Selected {len(pdf_files)} files.")
    all_data = []

    # 2. Process Files
    for pdf in pdf_files:
        df = extract_data_from_pdf(pdf)
        if not df.empty:
            all_data.append(df)
            print(f"  -> Extracted {len(df)} transactions.")
        else:
            print(f"  -> Warning: No data found in {Path(pdf).name}")

    # 3. Save to CSV
    if all_data:
        # Concatenate all dataframes (handles different column names gracefully)
        final_df = pd.concat(all_data, ignore_index=True)
        
        # Reorder columns to put Date/Description/Amount first if they exist
        cols = final_df.columns.tolist()
        priority_cols = ['Date', 'Description', 'Amount']
        for col in reversed(priority_cols):
            if col in cols:
                cols.insert(0, cols.pop(cols.index(col)))
        
        final_df = final_df[cols]
        
        output_file = 'combined_bank_statement.csv'
        final_df.to_csv(output_file, index=False)
        print(f"\nSUCCESS: Saved {len(final_df)} rows to '{output_file}'")
    else:
        print("\nNo transactions extracted from any file.")

if __name__ == "__main__":
    main()