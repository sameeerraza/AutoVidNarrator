from pathlib import Path

# ========= USER SETTINGS =========
VIDEO_PATH         = Path("input.mp4")        # your downloaded video file
SCRIPT_PATH        = Path("script.txt")       # your narration script
VOICEOVER_PATH     = Path("voiceover.mp3")    # generated TTS
RAW_SRT_PATH       = Path("voiceover.srt")    # whisper output (raw)
CHUNKED_SRT_PATH   = Path("voiceover_chunked.srt")
ASS_PATH           = Path("styled_subs.ass")
FINAL_VIDEO_PATH   = Path("final_output.mp4")         # merged video+audio
FINAL_BURNED_PATH  = Path("final_with_subs.mp4")      # burned hard subs

# Whisper / chunking controls
WHISPER_MODEL      = "small"   # tiny | base | small | medium | large
LANGUAGE           = "en"
MAX_WORDS_PER_CHUNK = 5        # tighter pacing like your Video 21
MIN_CHUNK_MS        = 450      # minimum duration per chunk (avoid "flashing")

# Audio/Video processing controls
VOICEOVER_SPEED    = 1.35      # Speed up voiceover (1.0 = normal, 1.35 = 35% faster)
AUTO_TRIM_VIDEO    = True      # Auto-trim video to match voiceover duration
# =================================