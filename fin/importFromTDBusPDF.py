import os
import re
from datetime import datetime
from typing import Dict, List, Optional, Tuple

import pandas as pd
import fitz  # PyMuPDF

import tkinter as tk
from tkinter import filedialog, messagebox


# --- Patterns ---
PERIOD_RE = re.compile(r"([A-Z]{3})\s+(\d{1,2})/(\d{2})\s*-\s*([A-Z]{3})\s+(\d{1,2})/(\d{2})")
BRANCH_ACCT_RE = re.compile(r"\b(\d{4})\s+(\d{4})-(\d{7})\b")
DATE_RE = re.compile(r"^(JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC)\d{2}$")  # e.g., NOV03
AMT_RE = re.compile(r"^-?\d{1,3}(?:,\d{3})*\.\d{2}$")  # e.g., 1,519.32

MONTHS = {"JAN":1,"FEB":2,"MAR":3,"APR":4,"MAY":5,"JUN":6,"JUL":7,"AUG":8,"SEP":9,"OCT":10,"NOV":11,"DEC":12}

HEADER_KEYWORDS = {
    "description": ["DESCRIPTION"],
    "debit": ["CHEQUE/DEBIT", "DEBIT"],
    "credit": ["DEPOSIT/CREDIT", "CREDIT", "DEPOSIT"],
    "date": ["DATE"],
    "balance": ["BALANCE"],
}


# --- Dialogs ---
def pick_pdfs() -> Tuple[str, ...]:
    root = tk.Tk()
    root.withdraw()
    return filedialog.askopenfilenames(
        title="Select one or more TD chequing statement PDFs",
        filetypes=[("PDF files", "*.pdf")],
    )


def pick_output_csv(default_name="td_chequing_combined.csv") -> Optional[str]:
    root = tk.Tk()
    root.withdraw()
    out = filedialog.asksaveasfilename(
        title="Save combined CSV as...",
        defaultextension=".csv",
        initialfile=default_name,
        filetypes=[("CSV", "*.csv")],
    )
    return out or None


# --- Helpers ---
def parse_period_year(full_text: str) -> int:
    m = PERIOD_RE.search(full_text or "")
    if not m:
        return datetime.now().year
    yy = int(m.group(3))  # e.g., "25"
    return 2000 + yy


def parse_branch_account(full_text: str) -> Dict[str, Optional[str]]:
    m = BRANCH_ACCT_RE.search(full_text or "")
    if not m:
        return {"branch_no": None, "account_prefix": None, "account_no": None}
    return {"branch_no": m.group(1), "account_prefix": m.group(2), "account_no": m.group(3)}


def to_iso_date(mon3: str, dd2: str, year: int) -> str:
    return datetime(year, MONTHS[mon3], int(dd2)).strftime("%Y-%m-%d")


def clean_amount(s: str) -> Optional[float]:
    s = (s or "").strip()
    if not s:
        return None
    # keep only number-like token if cell has extra spaces
    # (e.g., some PDFs split commas)
    s = s.replace(" ", "")
    if not AMT_RE.match(s):
        return None
    return float(s.replace(",", ""))


def is_noise_description(desc: str) -> bool:
    u = (desc or "").strip().upper()
    if not u:
        return True
    # Minimal noise filter — don’t over-filter
    noise_starts = [
        "STATEMENT OF ACCOUNT",
        "ACCOUNT TYPE",
        "STATEMENT FROM - TO",
        "DESCRIPTION CHEQUE/DEBIT DEPOSIT/CREDIT DATE BALANCE",
        "ACCOUNTS ISSUED BY",
        "PLEASE ENSURE",
        "NEXT STATEMENT DATE",
        "PAGE",
        "BRANCH NO.",
        "ACCOUNT NO.",
    ]
    return any(u.startswith(p) for p in noise_starts)


def extract_spans(page: fitz.Page):
    d = page.get_text("dict")
    spans = []
    for block in d.get("blocks", []):
        for line in block.get("lines", []):
            for sp in line.get("spans", []):
                txt = (sp.get("text") or "").strip()
                if not txt:
                    continue
                x0, y0, x1, y1 = sp["bbox"]
                spans.append({"text": txt, "x0": x0, "y0": y0, "x1": x1, "y1": y1})
    spans.sort(key=lambda s: (s["y0"], s["x0"]))
    return spans


def group_spans_into_rows(spans, y_tol=2.5):
    rows = []
    cur = []
    last_y = None
    for sp in spans:
        y = sp["y0"]
        if last_y is None or abs(y - last_y) <= y_tol:
            cur.append(sp)
            last_y = y if last_y is None else (last_y + y) / 2.0
        else:
            rows.append(cur)
            cur = [sp]
            last_y = y
    if cur:
        rows.append(cur)
    return rows


def find_header_centers(rows) -> Optional[Dict[str, float]]:
    """
    Find x-centers of the column headers by scanning row text.
    Returns dict like {"description": 90.0, "debit": 290.0, ...}
    """
    # Build candidate lines: join row spans by x order
    for r in rows:
        text_line = " ".join(sp["text"] for sp in sorted(r, key=lambda s: s["x0"])).upper()
        # Heuristic: header row contains DESCRIPTION and BALANCE
        if "DESCRIPTION" in text_line and "BALANCE" in text_line and "DATE" in text_line:
            centers = {}
            for key, kws in HEADER_KEYWORDS.items():
                best = None
                for sp in r:
                    t = sp["text"].upper()
                    if any(k in t for k in kws):
                        cx = (sp["x0"] + sp["x1"]) / 2.0
                        # take leftmost match if multiple
                        if best is None or cx < best:
                            best = cx
                if best is not None:
                    centers[key] = best

            # Need at least these to proceed
            if {"description", "date", "balance"}.issubset(centers.keys()):
                # debit/credit might be missing on some variants, but usually present
                return centers
    return None


def make_column_boundaries(centers: Dict[str, float]) -> Dict[str, Tuple[float, float]]:
    """
    Convert header centers into boundaries (min_x, max_x) for each column using midpoints.
    """
    # Keep only found columns and sort by x
    ordered = sorted(centers.items(), key=lambda kv: kv[1])
    xs = [x for _, x in ordered]

    # Compute cut points halfway between adjacent centers
    cuts = [-1e9]
    for i in range(len(xs) - 1):
        cuts.append((xs[i] + xs[i + 1]) / 2.0)
    cuts.append(1e9)

    bounds = {}
    for i, (name, cx) in enumerate(ordered):
        bounds[name] = (cuts[i], cuts[i + 1])
    return bounds


def assign_row_to_cells(row_spans, bounds: Dict[str, Tuple[float, float]]) -> Dict[str, str]:
    cells = {k: [] for k in ["description", "debit", "credit", "date", "balance"]}
    for sp in sorted(row_spans, key=lambda s: s["x0"]):
        cx = (sp["x0"] + sp["x1"]) / 2.0
        placed = False
        for col, (lo, hi) in bounds.items():
            if lo <= cx < hi:
                if col in cells:
                    cells[col].append(sp["text"])
                placed = True
                break
        # If we couldn't place it, assume it's description (safe default)
        if not placed:
            cells["description"].append(sp["text"])

    return {k: " ".join(v).strip() for k, v in cells.items()}


def extract_transactions_from_pdf(pdf_path: str) -> pd.DataFrame:
    doc = fitz.open(pdf_path)

    page_texts = [(p.get_text("text") or "") for p in doc]
    full_text = "\n".join(page_texts)

    year = parse_period_year(full_text)
    acct = parse_branch_account(full_text)

    all_rows = []

    for page_num, page in enumerate(doc, start=1):
        spans = extract_spans(page)
        rows = group_spans_into_rows(spans, y_tol=2.5)

        centers = find_header_centers(rows)
        if centers is None:
            continue  # can't locate header on this page

        bounds = make_column_boundaries(centers)

        for r in rows:
            cells = assign_row_to_cells(r, bounds)
            desc = cells.get("description", "")

            if is_noise_description(desc):
                continue

            d = (cells.get("date", "") or "").strip().upper()
            mdate = DATE_RE.match(d)

            debit = clean_amount(cells.get("debit", ""))
            credit = clean_amount(cells.get("credit", ""))
            balance = clean_amount(cells.get("balance", ""))

            # Keep "BALANCE FORWARD" row even if date missing
            is_balance_forward = "BALANCE FORWARD" in (desc or "").upper()

            if not mdate and not is_balance_forward:
                # not a transaction row
                continue

            txn_date = None
            if mdate:
                txn_date = to_iso_date(mdate.group(1), d[-2:], year)

            amount = None
            if debit is not None and credit is None:
                amount = -debit
            elif credit is not None and debit is None:
                amount = credit
            elif debit is not None and credit is not None:
                amount = credit - debit

            all_rows.append({
                "branch_no": acct["branch_no"],
                "account_prefix": acct["account_prefix"],
                "account_no": acct["account_no"],
                "txn_date": txn_date,
                "description": desc.strip(),
                "debit": debit,
                "credit": credit,
                "amount": amount,
                "balance": balance,
                "currency": "CAD",
                "source_file": os.path.basename(pdf_path),
                "page": page_num,
            })

    doc.close()

    df = pd.DataFrame(all_rows, columns=[
        "branch_no","account_prefix","account_no",
        "txn_date","description","debit","credit","amount","balance",
        "currency","source_file","page"
    ])

    if not df.empty:
        df = df.drop_duplicates(subset=["account_no","txn_date","description","debit","credit","balance","source_file"])
        df = df.sort_values(["account_no","txn_date","source_file","page"], na_position="last")

    return df


def main():
    pdfs = pick_pdfs()
    if not pdfs:
        return

    out_csv = pick_output_csv()
    if not out_csv:
        return

#    combined = [extract_transactions_from_pdf(p) for p in pdfs]
#    final_df = pd.concat(combined, ignore_index=True)
 
    combined = []
    for p in pdfs:
        df = extract_transactions_from_pdf(p)
        if not df.empty:
            combined.append(df)

    if combined:
        final_df = pd.concat(combined, ignore_index=True)
    else:
        final_df = pd.DataFrame(columns=[
            "branch_no","account_prefix","account_no",
            "txn_date","description","debit","credit","amount","balance",
            "currency","source_file","page"
        ])


    final_df.to_csv(out_csv, index=False)

    if final_df.empty:
        messagebox.showwarning("No records extracted", "No transactions were extracted from the selected PDFs.")
    else:
        messagebox.showinfo("Done", f"Saved: {out_csv}\nRows: {len(final_df):,}")


if __name__ == "__main__":
    main()
