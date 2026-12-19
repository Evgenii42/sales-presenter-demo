"""Reuse the checked delivery encoder with a new immutable destination."""
import pathlib
ROOT=pathlib.Path(__file__).resolve().parents[1]
source=(ROOT/'tools/convert-metro-paths-v2.py').read_text(encoding='utf-8')
source=source.replace('outputs/metro-paths-v2-2026-12-19','outputs/metro-label-spacing-2026-12-19').replace('content/meeting-2026-12-19/evgenii-routes/metro-paths-v2','content/meeting-2026-12-19/evgenii-routes/metro-label-spacing').replace("'metro-paths-v2:'","'metro-label-spacing:'")
exec(compile(source,__file__,'exec'))
