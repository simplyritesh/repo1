import tkinter as tk
from tkinter import filedialog
import pdfplumber
import pandas as pd
from pathlib import Path
from datetime import datetime
import re

def select_pdf_files():
    """Open file dialog to select multiple PDF files."""
    root = tk.Tk()
    root.withdraw()
    root.attributes('-topmost', True)
    
    file_paths = filedialog.askopenfilenames(
        parent=root,
        title='Select TD Bank Statement PDF files',
        filetypes=[('PDF files', '*.pdf'), ('All files', '*.*')]
    )
    root.destroy()
    return list(file_paths) if file_paths else []

def find_statement_date(page_text):
    """
    Scans the page text to find the Statement Date/Year.
    Looks for: "STATEMENT DATE: December 05, 2025" or similar.
    """
    # Pattern for TD Statement Date
    # Matches: STATEMENT DATE: December 05, 2025
    date_pattern = r'STATEMENT\s+DATE:?\s+([A-Za-z]+)\s+(\d{1,2}),?\s+(\d{4})'
    match = re.search(date_pattern, page_text, re.IGNORECASE)
    
    if match:
        month_str, day_str, year_str = match.groups()
        try:
            # Parse to a datetime object
            date_obj = datetime.strptime(f"{month_str} {day_str} {year_str}", "%B %d %Y")
            return date_obj
        except ValueError:
            pass
    return None

def parse_date_with_year_logic(date_str, statement_date):
    """
    Converts "NOV 4" to "2025-11-04" using the Statement Date context.
    Handles year rollover (e.g., Dec transaction on a Jan statement).
    """
    if not statement_date:
        # Fallback if no statement date found: use current year
        statement_date = datetime.now()

    try:
        # Parse the transaction date (e.g., "NOV 4")
        # We assume 1900 initially
        txn_date = datetime.strptime(date_str, "%b %d")
        
        # Assign the statement year initially
        final_year = statement_date.year
        
        # LOGIC: If the txn month is greater than statement month (e.g., Txn=Dec, Stmt=Jan),
        # it belongs to the previous year.
        if txn_date.month > statement_date.month and (statement_date.month < 3):
            final_year -= 1
            
        # Reconstruct date
        final_date = txn_date.replace(year=final_year)
        return final_date.strftime("%Y-%m-%d")
        
    except ValueError:
        return date_str # Return original if parse fails

def extract_td_data(pdf_path):
    extracted_rows = []
    filename = Path(pdf_path).name
    statement_date = None
    
    try:
        with pdfplumber.open(pdf_path) as pdf:
            print(f"Processing: {filename}")
            
            # Pass 1: Find the Statement Date (usually on Page 1)
            for page in pdf.pages:
                text = page.extract_text()
                found_date = find_statement_date(text)
                if found_date:
                    statement_date = found_date
                    print(f"  -> Detected Statement Date: {statement_date.strftime('%Y-%m-%d')}")
                    break
            
            # Pass 2: Extract Transactions
            for page_num, page in enumerate(pdf.pages, 1):
                # TD Statements usually have clear tables. 
                # We use strict table settings to avoid merging columns incorrectly.
                tables = page.extract_tables(table_settings={
                    "vertical_strategy": "text", 
                    "horizontal_strategy": "text",
                    "snap_tolerance": 3,
                })
                
                if not tables:
                    continue

                for table in tables:
                    # Check headers to ensure this is the Transaction table
                    # TD Header: TRANSACTION DATE | POSTING DATE | ACTIVITY DESCRIPTION | AMOUNT
                    if len(table) < 2: continue
                    
                    headers = [str(h).upper() for h in table[0] if h]
                    
                    # Verify it's a transaction table
                    if "TRANSACTION" in str(headers) and "AMOUNT" in str(headers):
                        
                        for row in table[1:]:
                            # Skip empty rows or rows that are just subheaders
                            if len(row) < 3 or not row[0]: continue
                            
                            # TD Structure: 
                            # Col 0: Trans Date (NOV 4)
                            # Col 1: Post Date (NOV 6)
                            # Col 2: Description
                            # Col 3: Amount
                            
                            # Extract raw data
                            raw_date = row[0]
                            description = row[2] if len(row) > 2 else ""
                            raw_amount = row[-1] # Amount is usually last
                            
                            # Skip "Opening Balance" or "Payment" lines if desired
                            # (Here we keep them but you can filter them out)
                            if "PREVIOUS STATEMENT BALANCE" in str(description).upper():
                                continue

                            # Cleaning
                            clean_date = parse_date_with_year_logic(raw_date, statement_date)
                            
                            # Clean Amount: Remove '$', ',', replace 'CR' or brackets for negatives
                            clean_amount = str(raw_amount).replace('$', '').replace(',', '').replace(' ', '')
                            if clean_amount.endswith('CR') or clean_amount.startswith('-'):
                                clean_amount = '-' + clean_amount.replace('CR', '').replace('-', '')
                            
                            # Store
                            extracted_rows.append({
                                'Date': clean_date,
                                'Description': description.replace('\n', ' '),
                                'Amount': clean_amount,
                                'Source_File': filename,
                                'Original_Date': raw_date # Keep original just in case
                            })

    except Exception as e:
        print(f"Error reading {filename}: {e}")

    return pd.DataFrame(extracted_rows)

def main():
    print("=== TD Visa Statement Converter ===")
    
    pdf_files = select_pdf_files()
    if not pdf_files:
        print("No files selected.")
        return

    all_data = []

    for pdf in pdf_files:
        df = extract_td_data(pdf)
        if not df.empty:
            all_data.append(df)
            print(f"  -> Extracted {len(df)} transactions.")
        else:
            print(f"  -> Warning: No data found in {Path(pdf).name}")

    if all_data:
        final_df = pd.concat(all_data, ignore_index=True)
        output_file = 'td_visa_transactions.csv'
        final_df.to_csv(output_file, index=False)
        print(f"\nSUCCESS: Saved {len(final_df)} rows to '{output_file}'")
        print("\nFirst 5 rows preview:")
        print(final_df.head())
    else:
        print("\nNo transactions extracted.")

if __name__ == "__main__":
    main()