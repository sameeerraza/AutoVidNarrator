import re
from pathlib import Path
import pysrt
from config import MAX_WORDS_PER_CHUNK, MIN_CHUNK_MS


# ---------- Chunking helpers ----------
_punct_re = re.compile(r'([.,!?])')


def split_by_punctuation(text: str):
    """
    Split on . , ! ? while keeping punctuation attached to the preceding phrase.
    """
    parts = _punct_re.split(text)
    chunks = []
    for i in range(0, len(parts) - 1, 2):
        left = parts[i].strip()
        punct = parts[i + 1]
        if left:
            chunks.append((left + punct).strip())
    if len(parts) % 2 != 0:
        tail = parts[-1].strip()
        if tail:
            chunks.append(tail)
    return chunks or ([text.strip()] if text.strip() else [])


def split_long_by_words(text: str, max_words: int):
    """Split long text into chunks by maximum word count."""
    words = text.split()
    if len(words) <= max_words:
        return [text]
    return [" ".join(words[i:i+max_words]) for i in range(0, len(words), max_words)]


def ms_to_srt_time(ms: int) -> pysrt.SubRipTime:
    """Convert milliseconds to SubRipTime."""
    return pysrt.SubRipTime(milliseconds=max(ms, 0))


def chunk_srt(input_srt: Path, output_srt: Path,
              max_words: int = MAX_WORDS_PER_CHUNK,
              min_chunk_ms: int = MIN_CHUNK_MS):
    """Re-chunk SRT subtitles with punctuation awareness and small phrases."""
    print("⏱️  Re-chunking subtitles (punctuation-aware + small phrases)...")
    subs = pysrt.open(str(input_srt), encoding="utf-8")
    new_file = pysrt.SubRipFile()

    for sub in subs:
        start_ms = sub.start.ordinal
        end_ms   = sub.end.ordinal
        total_ms = max(0, end_ms - start_ms)
        if total_ms == 0:
            continue

        # 1) split by punctuation to respect script phrasing
        punct_chunks = split_by_punctuation(sub.text)

        # 2) further split any long phrase to small chunks (max N words)
        small_chunks = []
        for ch in punct_chunks:
            small_chunks.extend(split_long_by_words(ch, max_words=max_words))

        # Compute weights (word count) to distribute time proportionally
        weights = [max(1, len(c.split())) for c in small_chunks]
        weight_sum = sum(weights)

        # Allocate times ensuring a minimum duration per chunk
        allocated = []
        used = 0
        for idx, (chunk, w) in enumerate(zip(small_chunks, weights)):
            # Ideal proportional duration
            ideal = int(total_ms * (w / weight_sum))
            dur = max(min_chunk_ms, ideal)

            # Ensure we don't exceed total_ms; last chunk gets the remainder
            remaining_chunks = len(small_chunks) - idx - 1
            remaining_ms = total_ms - used
            if remaining_chunks == 0:
                dur = remaining_ms
            else:
                # Keep enough for the rest (at least min per chunk)
                max_for_this = remaining_ms - remaining_chunks * min_chunk_ms
                dur = max(min_chunk_ms, min(dur, max_for_this))

            start = start_ms + used
            end   = start + dur
            used += dur

            item = pysrt.SubRipItem(
                index=0,
                start=ms_to_srt_time(start),
                end=ms_to_srt_time(end),
                text=chunk
            )
            new_file.append(item)

    # Renumber & save
    new_file.clean_indexes()
    new_file.save(str(output_srt), encoding="utf-8")
    print(f"✅ Chunked subtitles saved: {output_srt}")


def build_ass_from_srt(srt_path: Path, ass_path: Path,
                       playres_x: int, playres_y: int):
    """
    Build a styled ASS file from (already chunked) SRT.
    Center-middle, Open Sans Bold 28px, white text, black outline + shadow.
    """
    print("🎨 Building styled ASS from chunked SRT...")
    subs = pysrt.open(str(srt_path), encoding="utf-8")

    # ASS requires times like H:MM:SS.cs (centiseconds)
    def srt_time_to_ass(t: pysrt.SubRipTime) -> str:
        h = t.hours
        m = t.minutes
        s = t.seconds
        cs = int(round(t.milliseconds / 10.0))  # centiseconds
        return f"{h:d}:{m:02d}:{s:02d}.{cs:02d}"

    with open(ass_path, "w", encoding="utf-8") as f:
        f.write("[Script Info]\n")
        f.write("Title: Styled Subtitles\n")
        f.write("ScriptType: v4.00+\n")
        f.write(f"PlayResX: {playres_x}\n")
        f.write(f"PlayResY: {playres_y}\n\n")

        f.write("[V4+ Styles]\n")
        f.write("Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, "
                "OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, "
                "ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
                "Alignment, MarginL, MarginR, MarginV, Encoding\n")

        # Notes:
        # - Fontname: use "Open Sans" (common family name on Windows). Bold = -1.
        # - Alignment=5 -> center-middle
        # - Outline=2, Shadow=1 for readability
        # - PrimaryColour &H00FFFFFF -> white
        # - OutlineColour &H00000000 -> black
        # - BackColour not used (no box), BorderStyle=1 (outline)
        f.write("Style: Default,Open Sans,100,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,"
                "-1,0,0,0,100,100,0,0,1,4,5,5,10,10,0,0\n\n")

        f.write("[Events]\n")
        f.write("Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")

        for it in subs:
            start = srt_time_to_ass(it.start)
            end   = srt_time_to_ass(it.end)
            text  = (it.text or "").replace("\n", r"\N").strip()
            f.write(f"Dialogue: 0,{start},{end},Default,,0,0,0,,{text}\n")

    print(f"✅ Styled ASS saved: {ass_path}")