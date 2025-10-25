import os
import sys

# Kiểm tra xem có truyền đối số không
if len(sys.argv) < 2:
    print("❗ Vui lòng cung cấp đường dẫn đến file log.")
    sys.exit(1)

# Đường dẫn đến file log từ dòng lệnh
log_file_path = sys.argv[1]

# Kiểm tra file log có tồn tại không
if not os.path.exists(log_file_path):
    print(f"❌ File log không tồn tại: {log_file_path}")
    sys.exit(1)

# Đọc và xử lý từng dòng
with open(log_file_path, "r", encoding="utf-8") as f:
    lines = f.readlines()

for line in lines:
    # Tách phần đường dẫn video gốc trước dấu |
    video_path = line.split("|")[0].strip()

    if os.path.exists(video_path):
        try:
            os.remove(video_path)
            print(f"🗑️ Đã xóa: {video_path}")
        except Exception as e:
            print(f"❌ Lỗi khi xóa {video_path}: {e}")
    else:
        print(f"⚠️ Không tìm thấy file: {video_path}")