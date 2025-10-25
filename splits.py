import os
import sys
from moviepy.editor import VideoFileClip

cut_videos_log = []

# Hàm xác định số phần cần cắt dựa trên độ dài video
def get_split_count(duration):
    split_count = int(duration // 25)
    return split_count if split_count >= 1 else 0

# Kiểm tra tham số dòng lệnh
if len(sys.argv) < 2:
    print("❗ Vui lòng cung cấp đường dẫn đến thư mục chứa video.")
    sys.exit(1)

# Đường dẫn đến thư mục chứa video từ dòng lệnh
input_folder = sys.argv[1]

# Kiểm tra thư mục tồn tại
if not os.path.isdir(input_folder):
    print(f"❌ Thư mục không tồn tại: {input_folder}")
    sys.exit(1)

# Duyệt qua tất cả các file trong thư mục
for filename in os.listdir(input_folder):
    if filename.lower().endswith(('.mp4', '.mov', '.avi', '.mkv')):
        video_path = os.path.join(input_folder, filename)
        print(f"\n🎬 Đang xử lý: {video_path}")

        try:
            clip = VideoFileClip(video_path)
            duration = clip.duration
            print(f"⏱️ Độ dài video: {duration:.2f} giây")

            split_count = get_split_count(duration)

            if split_count == 0:
                print("✅ Video ngắn, không cần cắt.")
                clip.close()
                continue

            # Tạo thư mục con để lưu video đã cắt
            output_folder = os.path.join(input_folder, "splits", os.path.splitext(filename)[0])
            os.makedirs(output_folder, exist_ok=True)

            # Tính thời gian mỗi đoạn
            segment_duration = duration / split_count

            for i in range(split_count):
                start = i * segment_duration
                end = min((i + 1) * segment_duration, duration)
                subclip = clip.subclip(start, end)

                output_path = os.path.join(output_folder, f"{os.path.splitext(filename)[0]}_part{i+1}.mp4")
                subclip.write_videofile(output_path, codec="libx264", audio_codec="aac", verbose=False, logger=None)
                print(f"📁 Đã lưu: {output_path}")

            cut_videos_log.append(f"{video_path} | {duration:.2f} giây | Đã cắt thành {split_count} phần")

            clip.close()

        except Exception as e:
            print(f"❌ Lỗi khi xử lý {filename}: {e}")

# Ghi log ra file
log_path = os.path.join(input_folder, "splits", "cut_videos_log.txt")
with open(log_path, "w", encoding="utf-8") as f:
    for line in cut_videos_log:
        f.write(line + "\n")

print(f"\n📝 Đã lưu danh sách video đã cắt tại: {log_path}")