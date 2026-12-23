"""Caption generation using OpenAI Whisper."""

from pathlib import Path
import whisper


def _format_timestamp(seconds: float) -> str:
    hrs = int(seconds // 3600)
    mins = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int(round((seconds - int(seconds)) * 1000))
    return f"{hrs:02d}:{mins:02d}:{secs:02d},{millis:03d}"


def generate_captions(
    audio_path: str | Path,
    output_srt: str | Path,
    model_name: str = "base",
    language: str | None = "en",
) -> Path:
    """Transcribe audio/video with Whisper and write an SRT subtitle file."""
    out = Path(output_srt)
    out.parent.mkdir(parents=True, exist_ok=True)

    model = whisper.load_model(model_name)
    result = model.transcribe(str(audio_path), language=language, temperature=0.0)

    lines: list[str] = []
    for idx, seg in enumerate(result.get("segments", []), start=1):
        start = _format_timestamp(float(seg["start"]))
        end = _format_timestamp(float(seg["end"]))
        text = seg["text"].strip()
        lines.append(f"{idx}\n{start} --> {end}\n{text}\n")

    out.write_text("\n".join(lines), encoding="utf-8")
    return out


def _format_ass_time(seconds: float) -> str:
    hrs = int(seconds // 3600)
    mins = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    centis = int(round((seconds - int(seconds)) * 100))
    if centis >= 100:
        secs += 1
        centis -= 100
    return f"{hrs}:{mins:02d}:{secs:02d}.{centis:02d}"


def generate_viral_ass_captions(
    audio_path: str | Path,
    output_ass: str | Path,
    model_name: str = "base",
    language: str | None = "en",
    words_per_chunk: int = 2,
    highlight_words: set[str] | None = None,
) -> Path:
    """Transcribe audio with word timestamps and write bold centered 9:16 ASS captions."""
    out = Path(output_ass)
    out.parent.mkdir(parents=True, exist_ok=True)

    model = whisper.load_model(model_name)
    result = model.transcribe(
        str(audio_path), language=language, word_timestamps=True, temperature=0.0
    )

    all_words: list[dict] = []
    for seg in result.get("segments", []):
        all_words.extend(seg.get("words", []))

    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Pop,Arial Black,86,&H00FFFFFF,&H0000FFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,8,2,2,60,60,480,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    hl = {w.lower().strip(".,!?\"'") for w in (highlight_words or set())}
    events: list[str] = []

    for i in range(0, len(all_words), words_per_chunk):
        chunk = all_words[i : i + words_per_chunk]
        if not chunk:
            continue
        start = _format_ass_time(float(chunk[0]["start"]))
        end = _format_ass_time(float(chunk[-1]["end"]))

        styled_tokens: list[str] = []
        for w in chunk:
            raw = w["word"].strip()
            clean = raw.lower().strip(".,!?\"'")
            if clean in hl:
                styled_tokens.append(r"{\c&H00FFFF&}" + raw.upper() + r"{\c&HFFFFFF&}")
            else:
                styled_tokens.append(raw.upper())

        text = " ".join(styled_tokens)
        events.append(f"Dialogue: 0,{start},{end},Pop,,0,0,0,,{text}")

    out.write_text(header + "\n".join(events) + "\n", encoding="utf-8")
    return out
