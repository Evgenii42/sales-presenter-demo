# Sound-transmission technical graphic

CPU supersampling 2×, 1920×1080, 25 fps, 750 frames / 30 seconds and eight source chapter boundaries.

Requires Python 3, Pillow and ffmpeg with VP9. Set FFMPEG_BIN or install ffmpeg on PATH. Set REGULAR_FONT and BOLD_FONT if Windows Arial is unavailable.

- `python build.py --help` performs no rendering.
- `python build.py --preview 190 --output check.webm` writes one PNG.
- `python build.py --render --output sound.webm` generates video and muxes chapters.

Different encoder versions may change file hashes. Compare functional frames and chapter boundaries rather than byte identity. This is a silent qualitative schematic, not a native Unreal render or measured acoustic performance. The source packet and causal beats are retained.
