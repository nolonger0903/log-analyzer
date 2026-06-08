"""
data_preprocess.py
功能：读取"2月份告警工单数据.xlsx"，
      从Sheet1的省份列（Col15）中提取告警序列号，新增为"告警序列号"列；
      与Sheet2的告警流水号（Col15）匹配；
      保留能匹配上的Sheet1和Sheet2数据；
      在Sheet2新增"工单号"列（来自Sheet1的工单号）；
      输出为"预处理2月份告警工单.xlsx"。

优化：使用read_only模式快速扫描，只在内存中保存匹配行。
"""

import re
import openpyxl

INPUT_FILE = r'c:\Users\DELL\PycharmProjects\PythonProject2\2月份告警工单数据.xlsx'
OUTPUT_FILE = r'c:\Users\DELL\PycharmProjects\PythonProject2\预处理2月份告警工单.xlsx'

ALERT_SN_PATTERN = re.compile(r'告警序列号[:：]\s*(\d+)')

def extract_alert_sn(text):
    if text is None:
        return None
    m = ALERT_SN_PATTERN.search(str(text))
    return m.group(1) if m else None

def normalize(val):
    if val is None:
        return None
    if isinstance(val, float):
        if val == int(val):
            return str(int(val))
        return str(val)
    return str(val).strip()

# ================================================================
# Step 1: read_only 快速扫描 Sheet1，提取告警序列号 & 存匹配行数据
# ================================================================
print("Step 1: Scanning Sheet1...")
wb = openpyxl.load_workbook(INPUT_FILE, read_only=True, data_only=True)
ws1 = wb['Sheet1']

# 保存表头
s1_headers = [c.value for c in next(ws1.iter_rows(min_row=1, max_row=1))]

s1_matched_rows = []          # [(row_values_tuple, sn), ...]
s1_sn_set = set()
s1_sn_to_gongdan = {}         # sn -> [工单号, ...]

for row in ws1.iter_rows(min_row=2, values_only=True):
    sn = extract_alert_sn(row[15])
    if sn:
        s1_sn_set.add(sn)
        gd = normalize(row[0])
        if sn not in s1_sn_to_gongdan:
            s1_sn_to_gongdan[sn] = []
        if gd and gd not in s1_sn_to_gongdan[sn]:
            s1_sn_to_gongdan[sn].append(gd)

wb.close()
print(f"  Sheet1 rows total with SN: {len(s1_sn_set)} unique SNs")

# ================================================================
# Step 2: read_only 快速扫描 Sheet2，收集告警流水号
# ================================================================
print("Step 2: Scanning Sheet2...")
wb = openpyxl.load_workbook(INPUT_FILE, read_only=True, data_only=True)
ws2 = wb['Sheet2']

s2_headers = [c.value for c in next(ws2.iter_rows(min_row=1, max_row=1))]
s2_sn_set = set()

for row in ws2.iter_rows(min_row=2, values_only=True):
    sn = normalize(row[15])
    if sn:
        s2_sn_set.add(sn)

wb.close()
print(f"  Sheet2 unique 告警流水号: {len(s2_sn_set)}")

# ================================================================
# Step 3: 计算匹配
# ================================================================
matched = s1_sn_set & s2_sn_set
print(f"\nStep 3: Matched keys = {len(matched)}")

# ================================================================
# Step 4: read_only 再扫描，只收集匹配行数据（值元组）
# ================================================================
print("Step 4: Collecting matched rows...")

# Sheet1 匹配行
wb = openpyxl.load_workbook(INPUT_FILE, read_only=True, data_only=True)
ws1 = wb['Sheet1']
next(ws1.iter_rows(min_row=1, max_row=1))  # skip header
for row in ws1.iter_rows(min_row=2, values_only=True):
    sn = extract_alert_sn(row[15])
    if sn and sn in matched:
        s1_matched_rows.append((row, sn))
wb.close()
print(f"  Sheet1 matched rows: {len(s1_matched_rows)}")

# Sheet2 匹配行
s2_matched_rows = []
wb = openpyxl.load_workbook(INPUT_FILE, read_only=True, data_only=True)
ws2 = wb['Sheet2']
next(ws2.iter_rows(min_row=1, max_row=1))  # skip header
for row in ws2.iter_rows(min_row=2, values_only=True):
    sn = normalize(row[15])
    if sn and sn in matched:
        s2_matched_rows.append((row, sn))
wb.close()
print(f"  Sheet2 matched rows: {len(s2_matched_rows)}")

# ================================================================
# Step 5: 写出结果
# ================================================================
print("Step 5: Writing output workbook...")
out_wb = openpyxl.Workbook()

# --- Sheet1 ---
ws1_out = out_wb.active
ws1_out.title = 'Sheet1'
for ci, h in enumerate(s1_headers, start=1):
    ws1_out.cell(row=1, column=ci, value=h)
ws1_out.cell(row=1, column=len(s1_headers) + 1, value='告警序列号')

for out_idx, (row_vals, sn) in enumerate(s1_matched_rows, start=2):
    for ci, val in enumerate(row_vals, start=1):
        ws1_out.cell(row=out_idx, column=ci, value=val)
    ws1_out.cell(row=out_idx, column=len(s1_headers) + 1, value=sn)

# --- Sheet2 ---
ws2_out = out_wb.create_sheet(title='Sheet2')
for ci, h in enumerate(s2_headers, start=1):
    ws2_out.cell(row=1, column=ci, value=h)
ws2_out.cell(row=1, column=len(s2_headers) + 1, value='工单号')

for out_idx, (row_vals, sn) in enumerate(s2_matched_rows, start=2):
    for ci, val in enumerate(row_vals, start=1):
        ws2_out.cell(row=out_idx, column=ci, value=val)
    gongdan_list = s1_sn_to_gongdan.get(sn, [])
    ws2_out.cell(row=out_idx, column=len(s2_headers) + 1, value=';'.join(gongdan_list))

out_wb.save(OUTPUT_FILE)
print(f"\nDone! 输出文件: {OUTPUT_FILE}")
print(f"  Sheet1: {len(s1_matched_rows)} rows + header")
print(f"  Sheet2: {len(s2_matched_rows)} rows + header")
