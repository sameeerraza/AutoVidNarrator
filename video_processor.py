import subprocess
from pathlib import Path
import moviepy as mp
from utils import ensure_tool_in_path

import subprocess
from pathlib import Path
import moviepy as mp
from utils import ensure_tool_in_path
from config import AUTO_TRIM_VIDEO


def merge_video_and_audio(video_path: Path, audio_path: Path, out_path: Path):
    """Merge video and audio using MoviePy, with optional auto-trimming."""
    print("🎬 Merging video + voiceover (MoviePy)...")

    video = mp.VideoFileClip(str(video_path))
    audio = mp.AudioFileClip(str(audio_path))

    w, h = video.w, video.h  # keep for ASS PlayRes

    # Auto-trim video to match audio duration if enabled
    if AUTO_TRIM_VIDEO:
        video_duration = video.duration
        audio_duration = audio.duration

        if video_duration > audio_duration:
            print(f"✂️  Auto-trimming video: {video_duration:.1f}s → {audio_duration:.1f}s")
            # Use subclipped for newer MoviePy versions, fallback to subclip
            try:
                video = video.subclipped(0, audio_duration)
            except AttributeError:
                # Fallback for older MoviePy versions
                video = video.subclip(0, audio_duration)
        elif audio_duration > video_duration:
            print(f"⚠️  Warning: Audio ({audio_duration:.1f}s) is longer than video ({video_duration:.1f}s)")

    # Merge video and audio
    final = video.with_audio(audio)
    final.write_videofile(str(out_path), codec="libx264", audio_codec="aac")

    # Clean up clips
    video.close()
    audio.close()
    final.close()

    print(f"✅ Merged video saved: {out_path}")
    return w, h


def burn_subs_with_ffmpeg(input_video: Path, ass_path: Path, out_path: Path):
    """Burn styled subtitles into video using FFmpeg."""
    print("🔥 Burning styled subtitles (FFmpeg)...")
    ensure_tool_in_path("ffmpeg")

    # ffmpeg needs the ASS path quoted in the filter if it has spaces
    ass_filter = ass_path.as_posix()  # forward slashes are safer
    vf_arg = f"ass='{ass_filter}'"

    subprocess.run([
        "ffmpeg", "-y",
        "-i", str(input_video),
        "-vf", vf_arg,
        str(out_path)
    ], check=True)

    print(f"✅ Final video with hardcoded subs saved: {out_path}")