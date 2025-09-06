import subprocess
import moviepy as mp
from pathlib import Path
from gtts import gTTS
from utils import read_text_file, ensure_tool_in_path
from config import VOICEOVER_SPEED


def generate_voiceover(script_path: Path, out_audio: Path):
    """Generate voiceover from text script using gTTS and speed it up."""
    print("🎤 Generating voiceover (gTTS)...")
    text = read_text_file(script_path)
    tts = gTTS(text, lang="en")

    # Speed up the audio if speed != 1.0
    if VOICEOVER_SPEED != 1.0:
        # Save original TTS to temp file
        temp_audio = out_audio.with_name(f"temp_{out_audio.name}")
        tts.save(str(temp_audio))

        print(f"⚡ Speeding up voiceover by {VOICEOVER_SPEED}x...")
        ensure_tool_in_path("ffmpeg")

        # Use FFmpeg for reliable audio speed adjustment
        subprocess.run([
            "ffmpeg", "-y", "-i", str(temp_audio),
            "-filter:a", f"atempo={VOICEOVER_SPEED}",
            str(out_audio)
        ], check=True)

        # Clean up temp file
        temp_audio.unlink()
    else:
        # Save directly if no speed change needed
        tts.save(str(out_audio))

    print(f"✅ Voiceover saved: {out_audio}")