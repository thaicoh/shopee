import os
import sys
import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# --- Kiểm tra tham số dòng lệnh ---
if len(sys.argv) < 2:
    print("❗ Vui lòng cung cấp đường dẫn đến file Excel chứa link.")
    sys.exit(1)

excel_path = sys.argv[1]

if not os.path.exists(excel_path):
    print(f"❌ File không tồn tại: {excel_path}")
    sys.exit(1)

# --- Cấu hình CocCoc ---
coccoc_path = r"C:\Program Files\CocCoc\Browser\Application\browser.exe"
chromedriver_path = r"C:\Users\84765\Downloads\139.0.7258.66 chromedriver-win32\chromedriver-win32\chromedriver.exe"

options = Options()
options.binary_location = coccoc_path
options.add_argument("--start-maximized")

service = Service(chromedriver_path)
driver = webdriver.Chrome(service=service, options=options)
wait = WebDriverWait(driver, 30)

# --- Đọc file Excel ---
df = pd.read_excel(excel_path, header=None)

# --- Mở trang chính ---
driver.get("https://musicaldown.net/")

# --- Lặp qua từng link ---
for index, row in df.iterrows():
    link = str(row[0]).strip()
    if not link or link.lower() == "nan":
        print("🛑 Hết danh sách link. Dừng lại.")
        break

    print(f"\n🎬 Đang xử lý link {index + 1}: {link}")

    try:
        input_box = wait.until(EC.presence_of_element_located((By.ID, "s_input")))
        input_box.clear()
        input_box.send_keys(link)

        download_button = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button.btn-red.flex-center")))
        download_button.click()
        print("✅ Đã click nút Download.")

        download_mp4_btn = wait.until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "a.tik-button-dl.button.dl-success.btn-render"))
        )
        print("✅ Nút Download MP4 đã sẵn sàng!")

        download_mp4_btn.click()
        print("⬇️ Đang tải video...")

        time.sleep(3)
        driver.refresh()
        print("🔄 Trang đã được refresh, sẵn sàng video tiếp theo!")
        time.sleep(5)

    except Exception as e:
        print(f"⚠️ Lỗi ở link thứ {index + 1}: {e}")
        driver.refresh()
        time.sleep(3)
        continue

print("\n✅ Hoàn tất toàn bộ danh sách link.")
input("Nhấn Enter để đóng trình duyệt...")
driver.quit()