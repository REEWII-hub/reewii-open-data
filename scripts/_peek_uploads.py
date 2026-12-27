# -*- coding: utf-8 -*-
"""Quick look inside the two uploaded files."""
import io, sys

DOCX = r"C:\Users\Administrator\Downloads\REEWII_GEO_Master_Plan_2027.docx"
XLSX = r"C:\Users\Administrator\Downloads\REEWII_GEO_Execution_Workbook_2027.xlsx"

try:
    import docx
    d = docx.Document(DOCX)
    print("docx paragraphs:", len(d.paragraphs), "tables:", len(d.tables))
    text = [p.text.strip() for p in d.paragraphs if p.text.strip()]
    print("headings:", [t for t in text if len(t) < 80][:40])
    print("---- first 1200 chars ----")
    print("\n".join(text)[:1200])
except Exception as e:
    print("docx error:", e)

print("\n===== xlsx =====")
try:
    import openpyxl
    wb = openpyxl.load_workbook(XLSX, data_only=True)
    print("sheets:", wb.sheetnames)
    for ws in wb.worksheets[:6]:
        print("\n--", ws.title, ws.max_row, "rows x", ws.max_column, "cols")
        for r in ws.iter_rows(min_row=1, max_row=min(6, ws.max_row), values_only=True):
            print("   ", [str(c)[:40] if c is not None else "" for c in r][:8])
except Exception as e:
    print("xlsx error:", e)
