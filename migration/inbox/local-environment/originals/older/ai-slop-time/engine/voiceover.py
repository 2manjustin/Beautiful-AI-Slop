"""Voiceover generation using edge-tts."""

import asyncio
from pathlib import Path
import edge_tts


async def _generate_async(text: str, output_path: Path, voice: str, rate: str) -> None:
    communicate = edge_tts.Communicate(text, voice=voice, rate=rate)
    await communicate.save(str(output_path))


def generate_voiceover(
    text: str,
    output_path: str | Path,
    voice: str = "en-US-ChristopherNeural",
    rate: str = "+0%",
) -> Path:
    """Generate an MP3 voiceover from text using Edge TTS."""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    asyncio.run(_generate_async(text, out, voice, rate))
    return out
