from moviepy.editor import VideoFileClip
import math
import os

# Đường dẫn video gốc
input_video_path = r"C:\Users\84765\Downloads\1015(1).mp4"  # Đổi tên file nếu cần

# Thư mục lưu video con
output_dir = "clips"
os.makedirs(output_dir, exist_ok=True)

# Thời lượng mỗi đoạn (giây)
clip_duration = 20

# Load video
video = VideoFileClip(input_video_path)
total_duration = video.duration
num_clips = math.ceil(total_duration / clip_duration)

# Tính toán thời điểm cắt
timestamps = []
for i in range(num_clips):
    start = i * clip_duration
    end = min((i + 1) * clip_duration, total_duration)
    timestamps.append((start, end))

# Nếu đoạn cuối ngắn hơn 20s, gộp vào đoạn kế cuối
if timestamps and (timestamps[-1][1] - timestamps[-1][0]) < clip_duration:
    if len(timestamps) >= 2:
        # Gộp phần dư vào đoạn kế cuối
        timestamps[-2] = (timestamps[-2][0], timestamps[-1][1])
        timestamps.pop()

# Cắt và lưu các đoạn video
for i, (start, end) in enumerate(timestamps):
    subclip = video.subclip(start, end)
    output_path = os.path.join(output_dir, f"clip_{i+1}.mp4")
    subclip.write_videofile(output_path, codec="libx264", audio_codec="aac")
    print(f"✅ Đã lưu: {output_path}")

print("\n🎬 Hoàn tất cắt video!")