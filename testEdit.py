import whisper, tempfile, cv2, numpy as np, time, os, gc
from pathlib import Path
from moviepy.editor import (
    VideoFileClip, AudioFileClip,
    CompositeVideoClip, ImageClip, TextClip, ColorClip
)
from moviepy.video.fx.all import resize
import moviepy.config as mpy_config
from tqdm import tqdm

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
# TEXT + NỀN MỜ
# =========================
def create_text_with_background(text, fontsize, font, txt_color, bg_color, size, opacity, duration, position):
    txt_clip = TextClip(
        text,
        fontsize=fontsize,
        font=font,
        color=txt_color,
        method="caption",
        size=size
    ).set_duration(duration)
    w, h = txt_clip.size
    bg_clip = ColorClip(size=(w, h), color=bg_color).set_opacity(opacity).set_duration(duration)
    return CompositeVideoClip([bg_clip, txt_clip.set_position("center")], size=(w, h)).set_duration(duration).set_position(position)



# =========================
# NỀN MỜ ĐỘNG 9:16
# =========================
def make_blur_background(video, target_size=(720, 1280), blur_strength=35, scale_foreground=0.85):
    """Tạo nền mờ động và video foreground ở giữa (chuẩn 9:16)"""
    target_w, target_h = target_size
    fps = video.fps

    tmp_blur_path = tempfile.NamedTemporaryFile(delete=False, suffix=".mp4").name
    out = cv2.VideoWriter(tmp_blur_path, cv2.VideoWriter_fourcc(*"mp4v"), fps, (target_w, target_h))

    print("🔄 Tạo nền mờ động...", end="", flush=True)
    total_frames = int(video.duration * fps)
    for i, frame in enumerate(video.iter_frames(fps=fps, dtype="uint8"), start=1):
        frame_bgr = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
        frame_resized = cv2.resize(frame_bgr, (target_w, target_h))
        blur = cv2.GaussianBlur(frame_resized, (45, 45), 0)
        out.write(blur)

        if i % max(1, total_frames // 50) == 0:
            print(f"\r🔄 Làm nền mờ: {int(i / total_frames * 100):3d}%", end="", flush=True)

    out.release()
    print("\r✅ Nền mờ hoàn tất!")

    background = VideoFileClip(tmp_blur_path)
    foreground = video.resize(scale_foreground).set_position(("center", "center"))
    final = CompositeVideoClip([background, foreground], size=(target_w, target_h))
    return final



# =========================
# NHẬN DIỆN PHỤ ĐỀ WHISPER
# =========================
def generate_subtitles(audio_path, model_name="medium"):
    model = whisper.load_model(model_name)
    result = model.transcribe(audio_path, language="vi", fp16=False)
    return [{"start": s["start"], "end": s["end"], "text": s["text"]} for s in result.get("segments", [])]


def safe_write_audiofile(audio_clip, output_path, retries=2):
    for attempt in range(retries):
        try:
            audio_clip.write_audiofile(
                output_path, fps=44100, codec='pcm_s16le',
                verbose=False, logger=None
            )
            if os.path.exists(output_path) and os.path.getsize(output_path) > 4096:
                return True
        except Exception as e:
            print(f"⚠️ Lỗi ghi audio (lần {attempt+1}): {e}")
            time.sleep(0.5)
    return False



# =========================
# XỬ LÝ VIDEO CÓ PHỤ ĐỀ
# =========================
def process_video_with_subs(input_path, output_path, logo_path, music_path, video_index, start_offset):
    original_video = VideoFileClip(input_path)
    duration = original_video.duration
    video = original_video.subclip(0, max(0, duration - 2)).resize((576, 1024))

    w, h, fps, duration = *video.size, video.fps, video.duration
    duration = video.duration


    # === Nhạc nền ===
    music_clip = AudioFileClip(music_path)
    total_music = music_clip.duration
    if start_offset + duration > total_music:
        start_offset = 0
    end_offset = min(start_offset + duration, total_music)
    segment = music_clip.subclip(start_offset, end_offset)
    full_audio = segment.set_duration(duration)
    new_offset = end_offset if end_offset < total_music else 0
    print(f"🎵 Video {video_index}: nhạc {start_offset:.2f}s → {end_offset:.2f}s")

    # === NỀN MỜ + Foreground ===
    base_clip = make_blur_background(video, target_size=(720, 1280), blur_strength=35, scale_foreground=0.98)

    # === Logo: cách 5% lề phải, 5% lề trên ===
    target_w, target_h = 720, 1280
    logo_width = int(target_w * 0.25)
    margin_x = int(target_w * 0.05)
    margin_y = int(target_h * 0.05)
    logo = (
        ImageClip(logo_path)
        .resize(width=logo_width)
        .set_position((target_w - logo_width - margin_x, margin_y))
        .set_duration(duration)
    )

    # === Text số thứ tự (ở giữa, giữ nguyên) ===
    font_path = r"C:/Windows/Fonts/arial.ttf"
    number_text = create_text_with_background(
        str(video_index), 120, font_path, "black", (255, 255, 255),
        (200, None), 0.7, 1, ("center", "center")
    )

    # === Ghi âm thanh tạm ===
    temp_audio = tempfile.NamedTemporaryFile(delete=False, suffix=".wav").name
    full_audio.write_audiofile(temp_audio, fps=44100, codec="pcm_s16le", verbose=False, logger=None)

    # === Phụ đề Whisper ===
    try:
        subs_data = generate_subtitles(temp_audio)
    except Exception as e:
        print(f"⚠️ Whisper lỗi: {e}")
        subs_data = []
    os.remove(temp_audio)

    # === Phụ đề: nhỏ hơn, cách đáy 10% ===
    subtitle_clips = []
    for sub in subs_data:
        sub_clip = create_text_with_background(
            sub["text"],
            32,  # nhỏ hơn chút (trước là 36)
            font_path,
            "black",
            (255, 255, 255),
            (600, None),
            0.7,
            sub["end"] - sub["start"],
            ("center", 960)  # cách đáy 10%
        ).set_start(sub["start"]).set_end(sub["end"])
        subtitle_clips.append(sub_clip)

    # === Xuất video cuối ===
    final = CompositeVideoClip(
        [base_clip, logo, number_text, *subtitle_clips],
        size=(720, 1280)
    ).set_audio(full_audio)

    print(f"💾 Xuất video: {output_path}")
    final.write_videofile(
        output_path,
        codec="h264_qsv",
        audio_codec="aac",
        fps=fps,
        preset="medium",
        threads=4,
        verbose=False,
        logger=None
    )

    # Dọn dẹp
    music_clip.close()
    video.close()
    base_clip.close()
    final.close()
    full_audio.close()
    gc.collect()

    return new_offset



# =========================
# XỬ LÝ TOÀN BỘ THƯ MỤC
# =========================
def process_all_videos(root_folder, logo_path, music_path):
    folder = Path(root_folder)
    video_files = sorted(folder.glob("*.mp4"), key=lambda f: f.name.lower())
    cursor = 0.0

    for idx, vpath in enumerate(video_files, start=1):
        print(f"\n🎬 Đang xử lý video {idx}/{len(video_files)}: {vpath.name}")
        out_path = folder / f"daxuly_{idx}.mp4"
        try:
            cursor = process_video_with_subs(str(vpath), str(out_path), logo_path, music_path, idx, cursor)
        except Exception as e:
            print(f"⚠️ Lỗi ở video {vpath.name}: {e}")

    print("\n✅ Hoàn tất toàn bộ video!")


import os

# =========================
# CHẠY CHÍNH
# =========================
root_folder = r"C:\Users\84765\Downloads\drive-download-20251017T101613Z-1-001"  # Thư mục chứa video cần xử lý
logo_path = r"C:\Users\84765\Desktop\MMO\Shopee\shopee-logo-transparent-free-png.png"  # Mặc định

# Tìm file .mp3 đầu tiên trong root_folder
music_path = None
for file in os.listdir(root_folder):
    if file.lower().endswith(".mp3"):
        music_path = os.path.join(root_folder, file)
        break

if music_path is None:
    raise FileNotFoundError("Không tìm thấy file .mp3 trong thư mục root_folder")

# Gọi hàm xử lý
process_all_videos(root_folder, logo_path, music_path)