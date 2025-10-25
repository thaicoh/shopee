import google.generativeai as genai
import os # Thêm thư viện os để quản lý API key an toàn hơn

# --- CẤU HÌNH ---

# !!! QUAN TRỌNG: 
# 1. Thay "YOUR_API_KEY" bằng API Key của bạn.
# 2. KHÔNG chia sẻ file code này khi có chứa API Key.
API_KEY = "AIzaSyCVEjcYeetEAPYGDqh-lnOpO7rQnzjUjNE" # <--- THAY THẾ KEY CỦA BẠN VÀO ĐÂY

# Đường dẫn đến tệp tin chứa tên sản phẩm
FILE_PATH = r"C:\Users\84765\Downloads\tenCPU.txt" # Thay thế bằng đường dẫn thực tế

# <--- !!! THAY ĐỔI TÊN SẢN PHẨM CẦN KIỂM TRA TẠI ĐÂY ---
# Chỉ cần thay đổi chuỗi văn bản trong dấu ngoặc kép này.
PRODUCT_NAME_TO_CHECK = "CPU"
# Ví dụ khác:
# PRODUCT_NAME_TO_CHECK = "VGA"
# PRODUCT_NAME_TO_CHECK = "RAM"
# --------------------------------------------------------


# --- CÁC HÀM ---

def read_product_titles(file_path):
    """Đọc tệp tin và trả về danh sách các dòng (tên sản phẩm)"""
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            return file.readlines()
    except FileNotFoundError:
        print(f"Lỗi: Không tìm thấy tệp tin tại đường dẫn: {file_path}")
        return None
    except Exception as e:
        print(f"Lỗi khi đọc tệp tin: {e}")
        return None

def check_product_in_titles(titles, api_key, product_name):
    """
    Hàm gọi API Gemini kiểm tra xem tiêu đề có phải bán 'product_name' hay không.
    Trả về danh sách các chỉ số (1-based) không phải là 'product_name'.
    """
    if not api_key or api_key == "YOUR_API_KEY":
        print("Lỗi: API Key không hợp lệ. Vui lòng cập nhật biến API_KEY.")
        return list(range(1, len(titles) + 1)) # Trả về tất cả để kiểm tra thủ công

    try:
        # Cấu hình client
        genai.configure(api_key=api_key)
        # Sử dụng model 1.5-flash ổn định
        model = genai.GenerativeModel('gemini-2.5-flash') 
        
        # Tạo câu hỏi cho API với các tiêu đề
        prompt = ""
        for index, title in enumerate(titles, 1):
            prompt += f"{index}. \"{title.strip()}\"\n"
        
        # Thêm câu hỏi hướng dẫn ở cuối - sử dụng f-string
        # Tự động chèn 'product_name' vào câu hỏi
        prompt += f"""
phía trên là 100 câu tiêu đề của 100 sản phẩm. kiểm tra Câu tiêu đề sản phẩn trên có phải chủ thể cần bán là {product_name} không, chỉ quan sản phẩm chủ thể cần bán là {product_name} hay không thôi, không quan tâm hãng, ...

nếu tất cả đều là bán {product_name} thì trả về 0.
nếu có cái nào không phải bán {product_name} thì trả về số của câu đó, 
chỉ trả về kết quả số. ví dụ 1, 4, 6 , 55, 67"""
        
        # Gửi yêu cầu đến API Gemini
        response = model.generate_content(prompt)
        
        # Lấy kết quả văn bản và dọn dẹp khoảng trắng
        result_text = response.text.strip()
        
        # Phân tích kết quả trả về
        if result_text == "0":
            return []  # Tất cả đều là sản phẩm cần tìm
        else:
            # Tách chuỗi bằng dấu phẩy và chuyển thành số nguyên
            non_product_indices = []
            parts = result_text.split(',')
            for part in parts:
                try:
                    # Loại bỏ khoảng trắng thừa và chuyển đổi sang số
                    non_product_indices.append(int(part.strip()))
                except ValueError:
                    # Xử lý trường hợp Gemini trả về văn bản không mong muốn
                    print(f"\nCảnh báo: Gemini trả về định dạng không mong muốn: '{part.strip()}'")
            return non_product_indices

    except Exception as e:
        print(f"\nLỗi nghiêm trọng khi gọi API Gemini: {e}")
        print("Đang coi như tất cả sản phẩm trong batch này đều lỗi để kiểm tra thủ công.")
        # Trả về tất cả các chỉ mục trong batch này
        return list(range(1, len(titles) + 1))

def process_products(file_path, api_key, product_name):
    """
    Hàm xử lý toàn bộ tệp tin, chia batch và in kết quả cuối cùng.
    """
    # Xóa tham số 'sanpham' không cần thiết
    titles = read_product_titles(file_path)
    if titles is None:
        return # Dừng nếu không đọc được file

    total_titles = len(titles)
    all_non_product_results = [] # Lưu kết quả chỉ số global (1-based)

    print(f"Bắt đầu kiểm tra {total_titles} sản phẩm cho '{product_name}' từ tệp: {file_path}")

    # Chia thành từng nhóm 100 sản phẩm
    for i in range(0, total_titles, 100):
        titles_batch = titles[i:i + 100]
        batch_start_index = i + 1
        batch_end_index = min(i + 100, total_titles)
        print(f"\nĐang kiểm tra từ sản phẩm {batch_start_index} đến {batch_end_index}...")
        
        # Gọi hàm kiểm tra cho nhóm hiện tại và truyền 'product_name'
        non_product_local_indices = check_product_in_titles(titles_batch, api_key, product_name)
        
        # Nếu có sản phẩm không phải 'product_name'
        if non_product_local_indices:
            print(f"Phát hiện {len(non_product_local_indices)} sản phẩm không phải '{product_name}' trong batch này.")
            # Chuyển chỉ số local (1-based) sang chỉ số global (1-based)
            global_indices = [i + idx for idx in non_product_local_indices]
            all_non_product_results.extend(global_indices)
        else:
            print(f"Tất cả sản phẩm trong batch này đều là '{product_name}'.")
            
    # In kết quả cuối cùng
    print("\n--- HOÀN TẤT ---")
    if all_non_product_results:
        # Sắp xếp kết quả cho dễ đọc
        all_non_product_results.sort() 
        print(f"Các dòng (sản phẩm) KHÔNG phải '{product_name}' là (chỉ trả về số):")
        # In kết quả theo định dạng "1, 4, 6, 55, 22"
        print(", ".join(map(str, all_non_product_results)))
    else:
        print(f"Tất cả sản phẩm trong tệp đều là '{product_name}' (trả về 0).")
        print("0")


process_products(FILE_PATH, API_KEY, PRODUCT_NAME_TO_CHECK)