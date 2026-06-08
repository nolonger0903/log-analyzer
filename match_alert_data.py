import openpyxl
from openpyxl.utils import get_column_letter

INPUT_FILE = r'c:\Users\DELL\PycharmProjects\PythonProject2\输入进去的告警—派单信息_已提取序列号.xlsx'
OUTPUT_FILE = r'c:\Users\DELL\PycharmProjects\PythonProject2\匹配结果.xlsx'

wb = openpyxl.load_workbook(INPUT_FILE)
sheet_names = wb.sheetnames
ws1 = wb[sheet_names[0]]   # 派单信息
ws2 = wb[sheet_names[1]]   # 告警流水

print(f"Sheet1 ({sheet_names[0]}): {ws1.max_row} rows, {ws1.max_column} cols")
print(f"Sheet2 ({sheet_names[1]}): {ws2.max_row} rows, {ws2.max_column} cols")

# Sheet1: Col16 (0-indexed: 16) = 告警序列号
# Sheet2: Col15 (0-indexed: 15) = 告警流水号
SEQ_COL_S1 = 16
SEQ_COL_S2 = 15

def normalize(val):
    """Normalize values for matching - both sides to string stripped."""
    if val is None:
        return None
    if isinstance(val, float):
        if val == int(val):
            return str(int(val))
        return str(val)
    return str(val).strip()

# Build set of 告警序列号 from Sheet1
print("\nReading Sheet1 告警序列号...")
s1_seqs = set()
for row_idx, row in enumerate(ws1.iter_rows(min_row=2, max_row=ws1.max_row, values_only=True), start=2):
    val = normalize(row[SEQ_COL_S1])
    if val:
        s1_seqs.add(val)

print(f"Sheet1 unique 告警序列号: {len(s1_seqs)}")

# Build set of 告警流水号 from Sheet2
print("Reading Sheet2 告警流水号...")
s2_seqs = set()
for row_idx, row in enumerate(ws2.iter_rows(min_row=2, max_row=ws2.max_row, values_only=True), start=2):
    val = normalize(row[SEQ_COL_S2])
    if val:
        s2_seqs.add(val)

print(f"Sheet2 unique 告警流水号: {len(s2_seqs)}")

# Find intersection
matched = s1_seqs & s2_seqs
print(f"\nMatched count: {len(matched)}")

# Create new workbook
out_wb = openpyxl.Workbook()

# --- Copy Sheet1 with only matched rows ---
print("\nFiltering Sheet1...")
ws1_out = out_wb.active
ws1_out.title = sheet_names[0]

# Copy headers
for col_idx, cell in enumerate(ws1[1], start=1):
    ws1_out.cell(row=1, column=col_idx, value=cell.value)

s1_matched = 0
for row in ws1.iter_rows(min_row=2, max_row=ws1.max_row):
    val = normalize(row[SEQ_COL_S1].value)
    if val in matched:
        s1_matched += 1
        for col_idx, cell in enumerate(row, start=1):
            ws1_out.cell(row=s1_matched + 1, column=col_idx, value=cell.value)

print(f"Sheet1 matched rows: {s1_matched}")

# --- Copy Sheet2 with only matched rows ---
print("Filtering Sheet2...")
ws2_out = out_wb.create_sheet(title=sheet_names[1])

# Copy headers
for col_idx, cell in enumerate(ws2[1], start=1):
    ws2_out.cell(row=1, column=col_idx, value=cell.value)

s2_matched = 0
for row in ws2.iter_rows(min_row=2, max_row=ws2.max_row):
    val = normalize(row[SEQ_COL_S2].value)
    if val in matched:
        s2_matched += 1
        for col_idx, cell in enumerate(row, start=1):
            ws2_out.cell(row=s2_matched + 1, column=col_idx, value=cell.value)

print(f"Sheet2 matched rows: {s2_matched}")

# Save
out_wb.save(OUTPUT_FILE)
print(f"\nDone! Output saved to: {OUTPUT_FILE}")
