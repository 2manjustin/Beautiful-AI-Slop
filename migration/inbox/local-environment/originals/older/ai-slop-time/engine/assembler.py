"""Video cutting, audio mixing, caption burning, and assembly using FFmpeg."""

import subprocess
from pathlib import Path


def cut_clip(
    input_video: str | Path,
    output_video: str | Path,
    start: str,
    duration: str | None = None,
    end: str | None = None,
) -> Path:
    """Cut a segment from a video file using FFmpeg."""
    out = Path(output_video)
    out.parent.mkdir(parents=True, exist_ok=True)

    cmd = ["ffmpeg", "-y", "-ss", start, "-i", str(input_video)]
    if duration:
        cmd.extend(["-t", duration])
    elif end:
        cmd.extend(["-to", end])
    cmd.extend(["-c:v", "libx264", "-c:a", "aac", str(out)])

    subprocess.run(cmd, check=True)
    return out


def concat_clips(clips: list[str | Path], output_video: str | Path) -> Path:
    """Concatenate multiple MP4 clips into a single video."""
    out = Path(output_video)
    out.parent.mkdir(parents=True, exist_ok=True)

    list_file = out.with_suffix(".concat.txt")
    list_file.write_text(
        "\n".join(f"file '{Path(c).resolve().as_posix()}'" for c in clips),
        encoding="utf-8",
    )
    try:
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-f",
                "concat",
                "-safe",
                "0",
                "-i",
                str(list_file),
                "-c",
                "copy",
                str(out),
            ],
            check=True,
        )
    finally:
        list_file.unlink(missing_ok=True)

    return out


def assemble_video(
    video_path: str | Path,
    output_path: str | Path,
    audio_path: str | Path | None = None,
    srt_path: str | Path | None = None,
) -> Path:
    """Combine video, optional voiceover audio, and optional burned-in SRT captions."""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    cmd = ["ffmpeg", "-y", "-i", str(video_path)]
    if audio_path:
        cmd.extend(["-i", str(audio_path)])

    if srt_path:
        # FFmpeg subtitles filter on Windows needs forward slashes and escaped colons
        srt_escaped = Path(srt_path).resolve().as_posix().replace(":", "\\:")
        cmd.extend(["-vf", f"subtitles='{srt_escaped}'"])

    if audio_path:
        cmd.extend(["-map", "0:v:0", "-map", "1:a:0", "-shortest"])

    cmd.extend(["-c:v", "libx264", "-c:a", "aac", str(out)])
    subprocess.run(cmd, check=True)
    return out
