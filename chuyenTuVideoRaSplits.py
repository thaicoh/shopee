import os
import shutil
import sys

# Kiểm tra tham số dòng lệnh
if len(sys.argv) < 2:
    print("❗ Vui lòng cung cấp đường dẫn đến thư mục splits.")
    sys.exit(1)

# Đường dẫn đến thư mục splits từ dòng lệnh
splits_folder = sys.argv[1]

# Kiểm tra thư mục tồn tại
if not os.path.isdir(splits_folder):
    print(f"❌ Thư mục không tồn tại: {splits_folder}")
    sys.exit(1)

# Duyệt qua tất cả thư mục con trong splits/
for subfolder in os.listdir(splits_folder):
    subfolder_path = os.path.join(splits_folder, subfolder)

    if os.path.isdir(subfolder_path):
        for filename in os.listdir(subfolder_path):
            file_path = os.path.join(subfolder_path, filename)
            new_path = os.path.join(splits_folder, filename)

            try:
                shutil.move(file_path, new_path)
                print(f"📁 Đã chuyển: {file_path} → {new_path}")
            except Exception as e:
                print(f"❌ Lỗi khi chuyển {file_path}: {e}")

        # Xóa thư mục con rỗng sau khi di chuyển
        try:
            os.rmdir(subfolder_path)
            print(f"🧹 Đã xóa thư mục rỗng: {subfolder_path}")
        except Exception as e:
            print(f"⚠️ Không thể xóa thư mục {subfolder_path}: {e}")