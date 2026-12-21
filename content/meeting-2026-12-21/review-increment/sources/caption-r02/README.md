# Main caption production recipe —21December2026

This small package is a continuation recipe for22 main films in blocks4–6. Encoded masters are copied separately into media/editor by root. The Evgenii films, S64.1, and stage7 are outside this package. T02.3 has its own city-drive recipe.

`recipe.json` freezes all185 chapter starts, half-open frame intervals, source hashes, eight clean-photo replacements,58 boundary holds, native U07R stripe coordinates, record keys and accepted output hashes. `delivery-release.json` is the integration map. Guard runtime edits against expectedOldAlias; sourceSha256 is the editing source, not a current-runtime assertion for four routes.

## Sources on another computer

All clean photos already exist in this Git repository: shopfront, ButovoMall and official clinic reception paths are in cleanPhotoMapping. Provenance is in photo-credits.json; the official reception is a low-resolution attributed prototype source, with no claimed open license. Preserve its bounded contextual use and the separate medical address chapters.

Ordinary editing bases are the immutable baselineAlias files in media/editor. For U05/T01.2/T02.6/T02.4 the intermediate route-neighbourhood files are generated artifacts, not assumed portable inputs. Reconstruct them from the verified baseline aliases using routeBootstrap: U05 keeps350frames then409 existing map-renderer frames; the otherthree omit exactly their specified old park-photo interval. The map renderer, cached basemap, geography and sources are in `content/meeting-2026-12-21/route-neighbourhood/`. Do not reintroduce the removed park photos; T01.3 still contains them.

## CPU assembly

Use Python+Pillow, FFmpeg and FFprobe. Resolve FFmpeg/FFprobe from FFMPEG_BIN / FFPROBE_BIN or PATH. Only the eight reconstructed clean-photo replacements use CoFoSans-Regular.otf from `content/meeting-2026-12-16/video-kit/kit/fonts/`; their regular captions were41px, reduced in2px steps only when needed, wrapped to1810px. Other pre-existing caption pixels remain in the baseline video; no font substitution is required. Plain white footer y900–1079; no left decorative line. Contain the complete original photo within1920×900, centered, then place the unchanged caption below it.

1. Reconstruct the verified active source timelines. Remove only known blue footer accent intervals, leaving technical map lines/markers unchanged. U05 map-tail footer begins at y933, not y900.
2. Replace the eight chopped flattened compositions using complete original clean photos and unchanged neutral captions from recipe.
3. For each boundaryHold: retain the original core scene, replacing only its eight boundaryframes with referenceFrame. Equivalent efficient implementation: trim head/tail by8 and tpad clone start/stop8frames. This changes neither chapterclock nor duration. Core in-chapter motion remains. Native U07R decorative bar uses the adjacent caption-background column, with no lettering removal.
4. Encode25fps1080p VP9 BT709 yuv420p WebM. Reattach exact chapter pairs with1/25timebase. Max2films,2encoderthreads each.
5. Full decode; compare frame count/chapter starts; test all chapterseeks and finalend in ordinary Chrome. Inspect source/final chapter heads, tails and neighbouring transitionframes, plus the corrected boundaryframes. Compute new SHA; do not promise byte identity on another codec/font version. No model/GPU/generation is needed for this technical rebuild.

Root reviews and publishes. No automatic author-JSON rewrite, merge, or branch synchronization belongs to this recipe. Existing manager notes, text objects, icons, positions and arrow objects stay intact. Historical numbers must not become a universal door-to-door guarantee.
