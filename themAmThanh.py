from moviepy.editor import VideoFileClip, AudioFileClip, concatenate_audioclips
from pathlib import Path

def replace_audio_sequentially(folder_path: str, mp3_path: str):
    folder = Path(folder_path)

    try:
        audio = AudioFileClip(mp3_path)
    except Exception as e:
        print(f"❌ Không thể mở file âm thanh: {e}")
        return

    audio_duration = audio.duration
    audio_cursor = 0

    video_files = sorted(folder.glob("*.mp4"), key=lambda f: f.name.lower())

    for idx, video_path in enumerate(video_files, start=1):
        print(f"🎬 Đang xử lý: {video_path.name}")

        try:
            video = VideoFileClip(str(video_path))

            if video.duration == 0 or video.reader.nframes == 0:
                raise ValueError("Video không có nội dung hợp lệ.")

            video_duration = video.duration
            audio_clips = []

            remaining = video_duration

            while remaining > 0:
                if audio_cursor >= audio_duration:
                    audio_cursor = 0  # quay lại đầu file mp3

                available = audio_duration - audio_cursor
                take = min(remaining, available)

                audio_clips.append(audio.subclip(audio_cursor, audio_cursor + take))
                audio_cursor += take
                remaining -= take

            audio_segment = concatenate_audioclips(audio_clips)
            video = video.set_audio(audio_segment)

            output_path = folder / f"daxuly_{idx}.mp4"
            video.write_videofile(str(output_path), codec="libx264", audio_codec="aac")

            video.close()

        except Exception as e:
            print(f"❌ Bỏ qua {video_path.name}: {e}")
            continue

    audio.close()

# 🔧 Gọi hàm xử lý
replace_audio_sequentially(
    folder_path=r"C:\Users\84765\Desktop\MMO\Shopee\ShopeeVy\CanXuLy\giaybongda",
    mp3_path=r"C:\Users\84765\Downloads\download (5).wav"
)