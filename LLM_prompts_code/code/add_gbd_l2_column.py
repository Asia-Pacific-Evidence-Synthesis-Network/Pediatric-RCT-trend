
import openpyxl
import pandas as pd
import os

TRIAL_BANK = '/Users/leayu/Documents/trend_rct/Trial bank_13269.xlsx'
CLASSIFICATION = '/Users/leayu/Documents/trend_rct/burden_of_disease_results/gbd_l2_trial_classification.csv'

cls = pd.read_csv(CLASSIFICATION)
assert cls['Disease_clean'].duplicated().sum() == 0, "duplicate Disease_clean in classification file"
cls_map = cls.set_index('Disease_clean')[['gbd_l2_cause', 'confidence', 'note']].to_dict('index')

wb = openpyxl.load_workbook(TRIAL_BANK)
assert wb.sheetnames == ['all', 'fig S1', 'Sheet2'], f"unexpected sheets: {wb.sheetnames}"
ws = wb['all']

headers = [c.value for c in ws[1]]
assert len(headers) == 48, f"expected 48 existing columns, found {len(headers)}"
assert len(headers) == len(set(headers)), "duplicate headers found before edit"
disease_clean_col = headers.index('Disease_clean') + 1  # 1-indexed
n_rows_before = ws.max_row

new_col_start = len(headers) + 1
new_headers = ['GBD_Level2_Cause', 'GBD_Level2_Cause_confidence', 'GBD_Level2_Cause_note']
for offset, h in enumerate(new_headers):
    ws.cell(row=1, column=new_col_start + offset, value=h)

n_matched, n_nan = 0, 0
for row in range(2, ws.max_row + 1):
    disease_clean = ws.cell(row=row, column=disease_clean_col).value
    key = disease_clean if pd.notna(disease_clean) else float('nan')
    # NaN Disease_clean values were included in the classification file under Python's NaN key
    # (pandas groupby dropna=False keeps a NaN bucket) -- match on the same float('nan') sentinel
    # used when the unique-value list was built, rather than treating missing Disease_clean rows
    # as unmatched.
    rec = None
    if pd.notna(disease_clean):
        rec = cls_map.get(disease_clean)
    if rec is None:
        n_nan += 1
        ws.cell(row=row, column=new_col_start, value='Not applicable')
        ws.cell(row=row, column=new_col_start + 1, value='high')
        ws.cell(row=row, column=new_col_start + 2, value='Disease_clean missing/blank')
    else:
        n_matched += 1
        ws.cell(row=row, column=new_col_start, value=rec['gbd_l2_cause'])
        ws.cell(row=row, column=new_col_start + 1, value=rec['confidence'])
        note = rec['note']
        ws.cell(row=row, column=new_col_start + 2, value=note if pd.notna(note) else None)

print(f"Matched: {n_matched}, unmatched (blank Disease_clean, set to Not applicable): {n_nan}")
assert n_matched + n_nan == n_rows_before - 1

# ---- verify before writing ----
new_headers_check = [c.value for c in ws[1]]
assert len(new_headers_check) == 51, f"expected 51 headers after edit, got {len(new_headers_check)}"
assert len(new_headers_check) == len(set(new_headers_check)), "duplicate headers after edit"
assert ws.max_row == n_rows_before, "row count changed unexpectedly"

wb.save(TRIAL_BANK)
print(f"Saved. 'all' sheet now has {ws.max_column} columns, {ws.max_row} rows.")

# ---- post-write verification ----
wb2 = openpyxl.load_workbook(TRIAL_BANK)
assert wb2.sheetnames == ['all', 'fig S1', 'Sheet2'], f"sheets changed: {wb2.sheetnames}"
ws2 = wb2['all']
h2 = [c.value for c in ws2[1]]
assert len(h2) == 51 and len(h2) == len(set(h2))
assert ws2.max_row == n_rows_before
for sheet, expect_rows, expect_cols in [('fig S1', 13541, 17), ('Sheet2', 154, 45)]:
    s = wb2[sheet]
    assert s.max_row == expect_rows and s.max_column == expect_cols, f"{sheet} dims changed: {s.max_row}x{s.max_column}"
print("Post-write verification passed: all 3 sheets present, dims correct, no duplicate headers.")
