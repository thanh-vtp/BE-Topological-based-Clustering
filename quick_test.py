#!/usr/bin/env python3
# quick_test.py
"""
Test nhanh: Hiển thị 10 records đầu tiên từ ArcGIS dưới dạng Markdown table
"""
from arcgis_service import fetch_data_from_arcgis
from tabulate import tabulate
import os

# Tạo thư mục output nếu chưa có
OUTPUT_DIR = "outputs"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Lấy dữ liệu từ ArcGIS
df = fetch_data_from_arcgis()

if df.empty:
    print("Không có dữ liệu từ ArcGIS")
    exit(1)

# Chọn các cột để hiển thị
display_cols = []
if 'OBJECTID' in df.columns:
    display_cols.append('OBJECTID')
if 'longitude' in df.columns:
    display_cols.append('longitude')
if 'latitude' in df.columns:
    display_cols.append('latitude')

# Thêm các cột khác (tối đa 5 cột)
for col in df.columns:
    if col not in display_cols and len(display_cols) < 5:
        display_cols.append(col)

# Hiển thị 30 records đầu tiên với Markdown format
df_display = df[display_cols].head(30)
table_output = tabulate(df_display, headers='keys', tablefmt='pipe', showindex=False)

# In ra console
print(table_output)

# Lưu vào file trong thư mục output
output_path = os.path.join(OUTPUT_DIR, 'quick_test_result.md')
with open(output_path, 'w', encoding='utf-8') as f:
    f.write("# Quick Test Result\n\n")
    f.write(f"Total records: {len(df)}\n\n")
    f.write(table_output)

print(f"\n✅ Đã lưu kết quả: {output_path}")
