# Current block-4 release

Ten current films: eight new immutable media files and two existing exact masters. Total 9765 decoded frames, 86 chapters. Thirteen authored records receive media-only metadata changes. Manager references, all other author fields, objects, captions, positions, header icons, independent variants, interactive definitions and graph/skip settings remain exact.

The deliberately skipped T02.2 receives its video binding but remains skipped in the configured presentation, as requested by the preservation constraint. All ten films are available on the complete viewing page and in the review gallery. Nine active films and eighty-one chapters are checked in both windows; the remaining film's five chapters are checked in the complete preview. Three original static records retain their editable overlays. No extra visible status labels are added.

First local Gemma review is text-only. Complete decoding and exact hashes/frames passed for all ten masters. The primary park link, author credit and supplied license link are preserved. Future service forecasts and current station-to-station times remain separate. Existing manager-reference chapter pointers are intentionally preserved under the user's instruction; actual player chapter controls use the current timings.

Local/browser scope checks and public publication are pending. The common needs-stay runtime and every other editor ref must remain unchanged.

Visual QA found an actual conflict: preserved captions covered film subtitles. The captions remain exact but opt into a below-video viewing row on three records. Saved positions remain available in editor mode, and a manual drag atomically clears that opt-in so the user-selected overlay placement works after leaving editing. All 16 targeted layout/editing checks passed. The full film/gallery/preview test passed 242 checks; its public counterpart additionally verifies the final clipping bounds. The diagnostic runs retained first exposed the old default-target assumption and folded preview chapter panel.

Relevant regressions: shared-slide passed 9 checks and the icon suite passed 8 checks across 56 icons. Existing header and layer suites passed their relevant content/geometry/layer checks, then timed out in the legacy mocked publication helper; no full end-to-end pass is claimed for those two suites.

Final pre-publication checks: 242 full film/gallery/preview checks and 16 scoped notes-layout/editing checks passed. The manual drag test confirms that saved placement takes precedence over the viewing default. The media source files remain exact. Shared compatible UI changes are restricted to the opt-in flag and will be synced without author content changes.

Public acceptance completed: all 10 downloaded files match source sizes/SHA-256 and exact author JSON; 242 real-browser film/gallery/preview checks passed without source mocks. All 41 public need-selection checks across five workspaces passed again. Compatible opt-in editor/CSS/header modules were synced into the three other author refs with exact content/media/graph preservation; no author copy was reset. The final evidence-only commit preserves runtime and author JSON.
