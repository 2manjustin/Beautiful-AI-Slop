# AI SLOP TIME — Video Engine

Modular video production pipeline combining:
- **Edge TTS** (`edge-tts`) for AI voiceovers
- **Whisper** (`openai-whisper`) for automatic `.srt` captions
- **HyperFrames** (`hyperframes`) for HTML/CSS/GSAP motion graphics
- **FFmpeg** (`ffmpeg`) for cuts, concatenation, audio mixing, and caption burning

## Structure

- `engine/voiceover.py` — `generate_voiceover(text, output_path, voice, rate)`
- `engine/captions.py` — `generate_captions(audio_path, output_srt, model_name, language)`
- `engine/animations.py` — `render_animation(project_dir, output_mp4)`
- `engine/assembler.py` — `cut_clip(...)`, `concat_clips(...)`, `assemble_video(...)`
- `run_pipeline.py` — CLI runner for the full pipeline

## Quick Start

1. Drop raw footage into `Raw videos/`.
2. Run the pipeline:
   ```powershell
   python run_pipeline.py --script "Welcome to the channel!" --video "Raw videos/clip.mp4" --output "export/final.mp4"
   ```
3. Or render a HyperFrames animation project as the video:
   ```powershell
   python run_pipeline.py --script "Welcome!" --hf-project "my-animation" --output "export/final.mp4"
   ```
