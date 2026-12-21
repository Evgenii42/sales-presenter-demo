# Main ordinary films · brand r03

23 immutable 1080p25 films. No runtime, author JSON, branch or publishing changes are performed by this package.

`recipe.json` freezes all 194 chapters, exact 19599 frames and replacement compositions. `FACT_LEDGER.json` maps source chapter to final chapter, retains the earlier fact ledger, all source labels and registered Maria arrows. Sources are real project photos and preserved functional geographical/fact scenes. No character generation, TTS, blurfill, photo recoloring or GPU work.

After the final masters are integrated in `media/editor`, run from the repository root:

    python path/to/sourcepack/build.py --repo . --render --qa

Dependencies: Python 3, Pillow, FFmpeg with libvpx-vp9, FFprobe, repository CoFo Sans Regular/Medium OTF fonts. Resolve binaries through PATH or `FFMPEG_BIN` / `FFPROBE_BIN`. `--help` and calling without render flags never render. One film uses two encoder threads; at most two films run concurrently.

The recipe deliberately uses the integrated final master as the source for native functional intervals; its exact SHA is frozen. If the deployment chooses another alias prefix, the builder searches `media/editor/*<sha8>*.webm` and verifies the whole hash. This avoids copying duplicate intermediate videos to Git. All native scene timing and the earlier approved eight-frame clean holds remain inside those source intervals. Replacement stills are supplied as high-quality WebP; their text, source photo references and exact timings are in the recipe for further editing. The original clean source photographs and Maria registered source layers are already repository assets. This is a reconstruction recipe, not a byte-identical encoder claim.

Maps, metro data colors, actual photos, source school/garden facts and onward-transport tables are deliberately preserved natively. New composer layers use black CoFo text on white/light panels. Caption font 40px, headings 48px, source 24px at composition size; compact source-author labels use 32px before their registered photo/arrow layer is contained as a unit. Exact official corner-smoothing is not certified.

French Bakery archive photo: https://frenchbakery.ru/addresses/french-bakery-zk-eko-bunino — no claim of today's opening/promotion. Troitsk park photos remain only in T01.3. Medical institution photography and named addresses remain distinct. Historical journey figures retain their original scope; they are not a guarantee from every apartment.

Root owns integration, final alias mapping and public release. No raw transcripts, private source documents, executables or absolute personal paths are included.
