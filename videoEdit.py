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


def create_number_overlay(video_width, video_height):
    number = str(random.randint(1, 99))
    box_width = int(video_width * 0.1)

    text = TextClip(
        txt=number,
        fontsize=int(box_width * 0.6),
        color="black",
        size=(box_width, box_width),
        bg_color="white",
    ).set_duration(0.2)

    text = text.set_position(("center", "center"))
    return text


def wave_speed(t, total_duration):
    base = 1.25  # Trung bình giữa 0.5 và 2
    amp = 0.75
    return base + amp * math.sin(2 * math.pi * t / total_duration)


def apply_wave_speed(clip, segment_duration=0.2):
    total_duration = clip.duration
    segments = []
    t = 0
    acc_duration = 0

    while t < total_duration:
        end_t = min(t + segment_duration, total_duration)
        subclip = clip.subclip(t, end_t)

        center_t = (t + end_t) / 2
        speed = wave_speed(center_t, total_duration)

        sped = subclip.fx(speedx, speed)
        segments.append(sped)

        acc_duration += sped.duration
        t += segment_duration

    final = concatenate_videoclips(segments)

    if final.duration > clip.duration:
        final = final.subclip(0, clip.duration)
    else:
        final = final.set_duration(clip.duration)

    return final


def trim_and_layer_video(input_path: str, output_path: str):
    video = VideoFileClip(input_path)
    duration = video.duration
    w, h = video.size

    # 1. Cắt 10% đầu, giữa, cuối
    # start_keep = duration * 0.10
    # mid_start = duration * 0.45
    # mid_end = duration * 0.55
    # end_keep = duration * 0.90

    # part1 = video.subclip(start_keep, mid_start)
    # part2 = video.subclip(mid_end, end_keep)
    
    trimmed = video

    # 2. Tua dạng gợn sóng
    #waved = apply_wave_speed(trimmed)  /////////////////////////////////////////////////////////////
    waved = trimmed


    # 3. Nền mờ bằng OpenCV
    background = apply_blur_with_opencv(waved)

    # 4. Foreground thu nhỏ
    foreground = waved.fx(resize, 0.8).set_position("center")

    

    # 6. Logo PNG ở góc phải trên
    logo_path = r"C:\Users\84765\Desktop\MMO\Shopee\shopee-logo-transparent-free-png.png"
    logo_width = int(w * 0.25)
    logo = (
        ImageClip(logo_path)
        .resize(width=logo_width)
        .set_position((w * 0.95 - logo_width, h * 0.05))  # cách phải và trên 5%
        .set_duration(waved.duration)
    )

    # 7. Kết hợp các lớp video
    final = CompositeVideoClip(
        [background, foreground, logo],
        size=(w, h)
    ).set_duration(waved.duration)

    # 8. Xuất video
    final.write_videofile(output_path, codec="libx264", audio_codec="aac")

    # 9. Giải phóng bộ nhớ
    video.close()
    trimmed.close()
    waved.close()
    final.close()
    background.close()

import os
from pathlib import Path

# ✅ Duyệt qua tất cả thư mục con trong thư mục gốc
def process_all_videos_in_folder(root_folder: str):
    root_path = Path(root_folder)

    # Lặp từng thư mục con (tên sản phẩm)
    for product_folder in root_path.iterdir():
        if product_folder.is_dir():
            print(f"📁 Đang xử lý thư mục: {product_folder.name}")
            video_files = sorted([f for f in product_folder.glob("*.mp4")])
            for idx, video_path in enumerate(video_files, start=1):
                output_path = product_folder / f"{idx}.mp4"
                print(f"🛠️  Xử lý: {video_path.name} -> {output_path.name}")
                try:
                    trim_and_layer_video(str(video_path), str(output_path))
                except Exception as e:
                    print(f"❌ Lỗi khi xử lý {video_path.name}: {e}")


# ✅ Gọi hàm chính
process_all_videos_in_folder(r"C:\Users\84765\Desktop\MMO\Shopee\ShopeeVy\CanXuLy")
