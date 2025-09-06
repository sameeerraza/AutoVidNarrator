import subprocess
from pathlib import Path
from utils import ensure_tool_in_path
from config import LANGUAGE, WHISPER_MODEL


def run_whisper(audio_path: Path, out_srt_path: Path):
    """
    Use Whisper CLI to create SRT next to the audio file.
    """
    print("📝 Generating subtitles with Whisper...")
    ensure_tool_in_path("ffmpeg")
    # Whisper CLI is installed by `pip install openai-whisper`
    ensure_tool_in_path("whisper")

    # Write SRT in current folder with same basename as audio
    subprocess.run([
        "whisper",
        str(audio_path),
        "--language", LANGUAGE,
        "--task", "transcribe",
        "--model", WHISPER_MODEL,
        "--output_format", "srt",
        "--output_dir", "."
    ], check=True)

    if not out_srt_path.exists():
        # Whisper writes <basename>.srt by default
        guess = audio_path.with_suffix(".srt")
        if guess.exists():
            guess.rename(out_srt_path)

    if not out_srt_path.exists():
        raise FileNotFoundError("Whisper did not produce the expected SRT.")
    print(f"✅ Raw subtitles saved: {out_srt_path}")