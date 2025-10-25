import csv
import os
from openpyxl import Workbook
import re

output_file = '1.xlsx'
collected_links = []

# Regex kiểm tra đúng định dạng link rút gọn Shopee
shopee_short_link_pattern = re.compile(r'^https://s\.shopee\.vn/\S+$')

# Lấy tất cả file .csv trong thư mục hiện tại
csv_files = sorted(
    [f for f in os.listdir('.') if f.endswith('.csv')],
    key=lambda x: int(x.split('.')[0]) if x.split('.')[0].isdigit() else x
)

print("📂 Danh sách file CSV:", csv_files)

# Đọc từng file
for input_file in csv_files:
    print(f"🔍 Đang xử lý: {input_file}")
    with open(input_file, newline='', encoding='utf-8') as csvfile:
        reader = csv.reader(csvfile)
        next(reader, None)  # Bỏ dòng tiêu đề

        for row in reader:
            if len(row) >= 9:
                short_link = row[8].strip()
                if shopee_short_link_pattern.match(short_link):
                    collected_links.append(short_link)
                    print("✅ Link:", short_link)
                else:
                    print("❌ Không phải link rút gọn:", short_link)
            else:
                print("⚠️ Dòng không đủ cột:", row)

# Tạo file Excel
wb = Workbook()
ws = wb.active
ws.title = "Link Shopee Rút Gọn"

# Thêm 2 dòng trống đầu tiên
ws.append([])

# Gộp mỗi 6 link vào 1 ô
for i in range(0, len(collected_links), 6):
    group = collected_links[i:i + 6]
    joined_links = "  ".join(group)
    ws.append([joined_links])

wb.save(output_file)
print(f"\n✅ Đã tạo file: {output_file} với {len(collected_links)} link rút gọn.")
