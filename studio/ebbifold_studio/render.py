"""Render wrapper: applies the ffmpeg shim, renders, writes a manifest.

Usage (from studio/):
    .venv/Scripts/python -m ebbifold_studio.render ebbifold_studio/scenes/casino_house_edge.py CasinoHouseEdge -ql

The manim CLI does not write render manifests; this wrapper does, under
renders/manifests/. Exports require them.
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

STUDIO = Path(__file__).resolve().parents[1]


def ensure_ffmpeg_shim():
    """Manim shells out to `ffmpeg`; imageio-ffmpeg ships the binary under a
    versioned name. Copy it once into .venv/ffmpeg-bin/ffmpeg.exe."""
    bin_dir = STUDIO / ".venv" / "ffmpeg-bin"
    binary = "ffmpeg.exe" if sys.platform == "win32" else "ffmpeg"
    target = bin_dir / binary
    if target.exists():
        return bin_dir
    import imageio_ffmpeg

    bin_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy(imageio_ffmpeg.get_ffmpeg_exe(), target)
    return bin_dir


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    scene_file, scene_class = argv[1], argv[2]
    quality = argv[3] if len(argv) > 3 else "-ql"

    from ebbifold_studio import manifest as mf

    bin_dir = ensure_ffmpeg_shim()
    env = dict(os.environ)
    env["PATH"] = str(bin_dir) + os.pathsep + env.get("PATH", "")
    entry = mf.new_manifest(
        scene_module=str(scene_file), scene_class=scene_class,
        quality=quality, inputs=[], output=f"renders/videos/**/{scene_class}.mp4",
    )
    result = subprocess.run(
        [sys.executable, "-m", "manim", "render", quality, "--media_dir", "renders", scene_file, scene_class],
        cwd=STUDIO, env=env,
    )
    if result.returncode != 0:
        return result.returncode
    import manim

    mf.finalize(entry, manim.__version__)
    path = mf.write_manifest(entry, STUDIO / "renders" / "manifests")
    print(f"manifest: {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
