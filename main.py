from moviepy.editor import (
    VideoFileClip, AudioFileClip, concatenate_audioclips,
    CompositeVideoClip, ImageClip, TextClip
)
import cv2
import tempfile
import math
from pathlib import Path
from moviepy.video.fx.all import resize, speedx

from moviepy.editor import TextClip, ImageClip
import moviepy.config as mpy_config
import cv2
import numpy as np
import random
from moviepy.editor import (
    VideoFileClip,
    concatenate_videoclips,
    CompositeVideoClip,
)

from moviepy.video.fx.all import resize, speedx
import tempfile
import math

mpy_config.IMAGEMAGICK_BINARY = "magick"

# =========================
# 🔧 Làm mờ nền bằng OpenCV
# =========================
def apply_blur_with_opencv(clip):
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".mp4")
    temp_path = temp_file.name
    temp_file.close()

    w, h = clip.size
    fps = clip.fps
    out = cv2.VideoWriter(temp_path, cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))

    for frame in clip.iter_frames(fps=fps, dtype="uint8"):
        blurred = cv2.GaussianBlur(frame, (21, 21), 0)
        out.write(blurred)

    out.release()
    return VideoFileClip(temp_path)


# =========================
# 🌊 Hiệu ứng gợn sóng tốc độ
# =========================
def wave_speed(t, total_duration):
    base = 1.25
    amp = 0.75
    return base + amp * math.sin(2 * math.pi * t / total_duration)

def apply_wave_speed(clip, segment_duration=0.2):
    total_duration = clip.duration
    segments = []
    t = 0
    while t < total_duration:
        end_t = min(t + segment_duration, total_duration)
        subclip = clip.subclip(t, end_t)
        speed = wave_speed((t + end_t) / 2, total_duration)
        segments.append(subclip.fx(speedx, speed))
        t += segment_duration
    return concatenate_audioclips(segments)


# =========================
# 🎥 Xử lý từng video
# =========================
def process_video(input_path, output_path, logo_path, audio_clip, audio_cursor, video_index):
    video = VideoFileClip(input_path)
    w, h = video.size

    # 1. Làm mờ nền
    background = apply_blur_with_opencv(video)

    # 2. Foreground thu nhỏ
    foreground = video.fx(resize, 0.8).set_position("center")

    # 3. Logo
    logo_width = int(w * 0.25)
    logo = (
        ImageClip(logo_path)
        .resize(width=logo_width)
        .set_position((w * 0.95 - logo_width, h * 0.05))
        .set_duration(video.duration)
    )

    # 4. Tạo TextClip đánh số video (hiện ở 1s đầu tiên)
    number_text = (
        TextClip(
            txt=str(video_index),
            fontsize=int(w * 0.15),
            color="white",
            font="Arial-Bold",
            stroke_color="black",
            stroke_width=3
        )
        .set_position("center")
        .set_duration(1)  # chỉ hiện 1s đầu
    )

    # 5. Gộp các lớp video
    final = CompositeVideoClip(
        [background, foreground, logo, number_text],
        size=(w, h)
    )

    # 6. Chèn nhạc nền liên tục
    audio_duration = audio_clip.duration
    remaining = video.duration
    audio_clips = []

    while remaining > 0:
        if audio_cursor >= audio_duration:
            audio_cursor = 0
        available = audio_duration - audio_cursor
        take = min(remaining, available)
        audio_clips.append(audio_clip.subclip(audio_cursor, audio_cursor + take))
        audio_cursor += take
        remaining -= take

    full_audio = concatenate_audioclips(audio_clips)
    final = final.set_audio(full_audio)

    # 7. Xuất video
    final.write_videofile(output_path, codec="libx264", audio_codec="aac")

    # 8. Giải phóng bộ nhớ
    video.close()
    final.close()
    background.close()

    return audio_cursor


# =========================
# 🧠 Xử lý hàng loạt
# =========================
def process_all_videos_with_audio(root_folder: str, logo_path: str, mp3_path: str):
    folder = Path(root_folder)
    audio = AudioFileClip(mp3_path)
    audio_cursor = 0

    video_files = sorted(folder.glob("*.mp4"), key=lambda f: f.name.lower())

    for idx, video_path in enumerate(video_files, start=1):
        output_path = folder / f"daxuly_{idx}.mp4"
        print(f"🎬 Xử lý: {video_path.name} -> {output_path.name}")

        try:
            audio_cursor = process_video(
                str(video_path),
                str(output_path),
                logo_path,
                audio,
                audio_cursor,
                video_index=idx
            )
        except Exception as e:
            print(f"❌ Lỗi khi xử lý {video_path.name}: {e}")
            continue

    audio.close()


# =========================
# 🚀 Gọi hàm chính
# =========================
process_all_videos_with_audio(
    root_folder=r"C:\Users\84765\Desktop\MMO\Shopee\ShopeeVy\khautrang",
    logo_path=r"C:\Users\84765\Desktop\MMO\Shopee\shopee-logo-transparent-free-png.png",
    mp3_path=r"C:\Users\84765\Downloads\khautrang.wav"
)