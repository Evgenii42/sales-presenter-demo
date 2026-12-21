# Actual local Gemma and root disposition

Both raw responses and requests are retained. The model was run first; root does not replace its response with a fabricated pass.

## First UI review
1. Empty variant for unknown children in rooms2/3: rejected finding. The user expressly requires no guessing. Covered by focused browser checks.
2. Back allegedly implemented through inverse moveForward: false assumption. Actual Back is a separate handler. Browser checks cover welcome→film→Back for unknown/yes/no.
3. Quoted `group.activeAuthoringDoc` line does not exist. Nevertheless empty groups were defensively guarded by `base.groups?.length`.

## Targeted approved-film route review
1. Model misinterprets `familyFrom=2` as minimum allowed room count. It means family/solo scenarios START from two rooms. `variant=1` for one room is explicitly correct, children are preserved. Tested all six variants.
2. `role=apartment-film` intentionally excludes the detached movie from unconditional main sequence; a hypothetical film marked position:first must not make all other room variants watch it. Exact matching selected film is inserted into private navigation. Authored nine-stage graph takes precedence.
3. No room count and unknown children are distinct conditions with distinct focus guards. The first is evaluated before children. Both tested without navigation. This is the intended missing-input flow, not a dead end.

## Browser defect found by functional review
Original approved WebM fully decoded in ffmpeg but Chrome hardware VP9 failed with PIPELINE_ERROR_DECODE. The MP4 and original WebM remain archived. A compatibility encoding from the approved MP4 retains all900frames/36seconds and montage. TV-range yuv420p/BT709 +VP9tiles fixed ordinary Chrome playback with acceleration enabled; no browser flags are required. The presentation and public page use this separate immutable compatible file. No story or art changed.
