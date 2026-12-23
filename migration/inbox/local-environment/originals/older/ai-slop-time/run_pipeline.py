"""End-to-end video engine pipeline: Edge TTS -> Whisper -> HyperFrames -> FFmpeg."""

import argparse
from pathlib import Path

from engine import (
    assemble_video,
    generate_captions,
    generate_voiceover,
    render_animation,
)


def main() -> None:
    parser = argparse.ArgumentParser(description="AI SLOP TIME Video Engine")
    parser.add_argument("--script", required=True, help="Voiceover script text")
    parser.add_argument("--video", help="Input video path (e.g. from 'Raw videos/')")
    parser.add_argument(
        "--hf-project",
        help="Optional HyperFrames project directory to render as the video base",
    )
    parser.add_argument(
        "--output",
        default="export/final.mp4",
        help="Output MP4 path (default: export/final.mp4)",
    )
    parser.add_argument(
        "--voice",
        default="en-US-ChristopherNeural",
        help="Edge TTS voice name (default: en-US-ChristopherNeural)",
    )
    parser.add_argument(
        "--whisper-model",
        default="base",
        help="Whisper model size (tiny, base, small, medium, large)",
    )
    parser.add_argument(
        "--no-captions",
        action="store_true",
        help="Skip Whisper caption generation and burning",
    )
    args = parser.parse_args()

    work_dir = Path("export/_work")
    work_dir.mkdir(parents=True, exist_ok=True)

    # 1. Voiceover (Edge TTS)
    audio_path = work_dir / "voiceover.mp3"
    print(f"[1/4] Generating voiceover ({args.voice})...")
    generate_voiceover(args.script, audio_path, voice=args.voice)

    # 2. Captions (Whisper)
    srt_path = None
    if not args.no_captions:
        srt_path = work_dir / "captions.srt"
        print(f"[2/4] Generating captions (Whisper '{args.whisper_model}')...")
        generate_captions(audio_path, srt_path, model_name=args.whisper_model)
    else:
        print("[2/4] Skipping captions.")

    # 3. Video source (HyperFrames or raw video)
    if args.hf_project:
        video_path = work_dir / "animation.mp4"
        print(f"[3/4] Rendering HyperFrames project '{args.hf_project}'...")
        render_animation(args.hf_project, video_path)
    elif args.video:
        video_path = Path(args.video)
        print(f"[3/4] Using input video '{video_path}'...")
    else:
        raise ValueError("Provide either --video or --hf-project.")

    # 4. Assemble (FFmpeg)
    print(f"[4/4] Assembling final video -> {args.output}...")
    out = assemble_video(
        video_path=video_path,
        output_path=args.output,
        audio_path=audio_path,
        srt_path=srt_path,
    )
    print(f"Done! Exported to: {out}")


if __name__ == "__main__":
    main()
