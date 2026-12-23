"""HTML/CSS/GSAP animation rendering using HyperFrames."""

import shutil
import subprocess
from pathlib import Path


def _find_hyperframes() -> str:
    for candidate in ("hyperframes.cmd", "hyperframes"):
        found = shutil.which(candidate)
        if found:
            return found
    raise FileNotFoundError(
        "hyperframes CLI not found in PATH. Install with: npm install -g hyperframes"
    )


def render_animation(
    project_dir: str | Path,
    output_mp4: str | Path,
) -> Path:
    """Render a HyperFrames project directory to an MP4 file."""
    out = Path(output_mp4).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    hf_bin = _find_hyperframes()

    subprocess.run(
        [hf_bin, "render", "--output", str(out)],
        cwd=str(Path(project_dir).resolve()),
        check=True,
    )
    return out
