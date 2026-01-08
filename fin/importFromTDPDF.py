# this is for TD business visa
import os
import re
from datetime import datetime
from typing import List, Dict, Optional, Tuple

import pandas as pd
import fitz  # PyMuPDF

import tkinter as tk
from tkinter import filedialog, messagebox


# Matches: "NOV 4"
MONTH_DAY_RE = re.compile(r"^(JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC)\s+(\d{1,2})$")
# Matches: "$51.67" or "-$1,519.32"
AMOUNT_RE = re.compile(r"^-?\$[\d,]+\.\d{2}$")

# Optional: read statement date/year if present (best effort)
STATEMENT_DATE_RE = re.compile(r"STATEMENT DATE:\s*([A-Za-z]+\s+\d{1,2},\s+\d{4})", re.IGNORECASE)


def pick_pdfs() -> Tuple[str, ...]:
    root = tk.Tk()
    root.withdraw()
    return filedialog.askopenfilenames(
        title="Select one or more PDF bank statements",
        filetypes=[("PDF files", "*.pdf")],
    )


def pick_output_csv(default_name="combined_statements.csv") -> Optional[str]:
    root = tk.Tk()
    root.withdraw()
    out = filedialog.asksaveasfilename(
        title="Save combined CSV as...",
        defaultextension=".csv",
        initialfile=default_name,
        filetypes=[("CSV", "*.csv")],
    )
    return out or None


def parse_amount(s: str) -> float:
    s = s.strip()
    neg = s.startswith("-")
    s2 = s.replace("-", "").replace("$", "").replace(",", "")
    val = float(s2)
    return -val if neg else val


def month_day_to_date(mon: str, day: str, year: int) -> str:
    # mon like "NOV"
    dt = datetime.strptime(f"{mon.title()} {int(day):02d} {year}", "%b %d %Y")
    return dt.strftime("%Y-%m-%d")


def extract_year_from_statement(full_text: str) -> int:
    """
    Best effort: Use 'STATEMENT DATE: December 05, 2025' -> 2025.
    Fallback to current year.
    """
    m = STATEMENT_DATE_RE.search(full_text or "")
    if m:
        raw = m.group(1).strip()
        try:
            return datetime.strptime(raw, "%B %d, %Y").year
        except ValueError:
            pass
    return datetime.now().year


def extract_transactions_from_page_lines(lines: List[str], year: int, source_file: str, page_num: int) -> List[Dict]:
    """
    TD layout (like your PDF):
      MON DD
      MON DD
      $amount
      Description line(s)...
      (next MON DD starts next txn)
    """
    rows: List[Dict] = []
    i = 0
    n = len(lines)

    def is_md(idx: int) -> bool:
        return idx < n and MONTH_DAY_RE.match(lines[idx].strip()) is not None

    def is_amt(idx: int) -> bool:
        return idx < n and AMOUNT_RE.match(lines[idx].strip()) is not None

    while i < n - 2:
        l1 = lines[i].strip()
        l2 = lines[i + 1].strip()
        l3 = lines[i + 2].strip()

        m1 = MONTH_DAY_RE.match(l1)
        m2 = MONTH_DAY_RE.match(l2)

        if m1 and m2 and is_amt(i + 2):
            txn_mon, txn_day = m1.group(1), m1.group(2)
            post_mon, post_day = m2.group(1), m2.group(2)
            amount = parse_amount(l3)

            # Description starts after amount line
            desc_parts: List[str] = []
            j = i + 3
            while j < n:
                cur = lines[j].strip()
                if not cur:
                    j += 1
                    continue

                # Stop if next transaction begins
                if is_md(j) and is_md(j + 1) and is_amt(j + 2):
                    break

                # Skip obvious non-transaction noise (tune as needed)
                if cur.upper() in {"STATEMENT", "BALANCE"}:
                    j += 1
                    continue

                desc_parts.append(cur)
                j += 1

            description = " ".join(desc_parts).strip()
            description = re.sub(r"\s{2,}", " ", description)

            rows.append({
                "txn_date": month_day_to_date(txn_mon, txn_day, year),
                "posted_date": month_day_to_date(post_mon, post_day, year),
                "description": description,
                "amount": amount,
                "currency": "CAD",
                "source_file": os.path.basename(source_file),
                "page": page_num,
            })

            i = j  # jump to next block
        else:
            i += 1

    return rows


def extract_from_pdf(pdf_path: str) -> pd.DataFrame:
    doc = fitz.open(pdf_path)
    page_texts = []
    for p in doc:
        page_texts.append(p.get_text("text") or "")
    full_text = "\n".join(page_texts)
    year = extract_year_from_statement(full_text)

    all_rows: List[Dict] = []
    for page_num, text in enumerate(page_texts, start=1):
        lines = [ln for ln in (text or "").splitlines()]
        all_rows.extend(extract_transactions_from_page_lines(lines, year, pdf_path, page_num))

    doc.close()

    df = pd.DataFrame(all_rows, columns=["txn_date", "posted_date", "description", "amount", "currency", "source_file", "page"])

    # De-dupe common duplicates
    if not df.empty:
        df = df.drop_duplicates(subset=["txn_date", "posted_date", "description", "amount", "source_file"])

    return df


def main():
    pdfs = pick_pdfs()
    if not pdfs:
        return

    out_csv = pick_output_csv("td_statements_combined.csv")
    if not out_csv:
        return

    combined = []
    for p in pdfs:
        df = extract_from_pdf(p)
        combined.append(df)

    final_df = pd.concat(combined, ignore_index=True)

    if final_df.empty:
        messagebox.showwarning(
            "No records extracted",
            "No transactions were extracted.\n\n"
            "Tip: In the PDF, try selecting transaction text with your mouse.\n"
            "If you can't select text (scanned image), you'll need OCR first."
        )
    else:
        final_df = final_df.sort_values(["txn_date", "posted_date", "source_file", "page"], na_position="last")

    final_df.to_csv(out_csv, index=False)
    messagebox.showinfo("Done", f"Saved: {out_csv}\nRows: {len(final_df):,}")


if __name__ == "__main__":
    main()
