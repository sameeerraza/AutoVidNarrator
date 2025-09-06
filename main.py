#!/usr/bin/env python3
"""
Video Processing Automation
Generates voiceover, creates styled subtitles, and merges everything into a final video.
"""

from config import (
    VIDEO_PATH, SCRIPT_PATH, VOICEOVER_PATH, RAW_SRT_PATH,
    CHUNKED_SRT_PATH, ASS_PATH, FINAL_VIDEO_PATH, FINAL_BURNED_PATH,
    MAX_WORDS_PER_CHUNK, MIN_CHUNK_MS
)
from text_to_speech import generate_voiceover
from transcription import run_whisper
from subtitle_processor import chunk_srt, build_ass_from_srt
from video_processor import merge_video_and_audio, burn_subs_with_ffmpeg


def main():
    """Main processing pipeline."""
    # 0) Sanity checks
    if not VIDEO_PATH.exists():
        raise FileNotFoundError(f"Missing video: {VIDEO_PATH}")
    if not SCRIPT_PATH.exists():
        raise FileNotFoundError(f"Missing script: {SCRIPT_PATH}")

    # 1) TTS
    generate_voiceover(SCRIPT_PATH, VOICEOVER_PATH)

    # 2) Whisper (raw SRT)
    run_whisper(VOICEOVER_PATH, RAW_SRT_PATH)

    # 3) Chunk SRT (punctuation-aware + small phrases)
    chunk_srt(RAW_SRT_PATH, CHUNKED_SRT_PATH,
              max_words=MAX_WORDS_PER_CHUNK,
              min_chunk_ms=MIN_CHUNK_MS)

    # 4) Merge video + audio (get resolution for PlayRes)
    width, height = merge_video_and_audio(VIDEO_PATH, VOICEOVER_PATH, FINAL_VIDEO_PATH)

    # 5) Build ASS (using merged video resolution)
    build_ass_from_srt(CHUNKED_SRT_PATH, ASS_PATH, width, height)

    # 6) Burn subs
    burn_subs_with_ffmpeg(FINAL_VIDEO_PATH, ASS_PATH, FINAL_BURNED_PATH)

    print("\n🎉 Video processing pipeline completed successfully!")
    print(f"📁 Final output: {FINAL_BURNED_PATH}")


if __name__ == "__main__":
    main()