# Route videos and meeting-aligned fourth stage

Subsequent content audit: [meeting coverage review](../route-meeting-audit-2026-12-18/REPORT.md) found three remaining generic metro photographs where the meeting requested maps, plus partial speech integration and an explicitly disputed walking-time estimate. The technical checks in this report validate delivery, controls and navigation; they do not establish complete editorial coverage of the meeting.

## Result

Only final stage four content is edited. The later user-requested private playback panel applies to presentation videos throughout the prototype. Frozen final input: 02740eda42d736faadccf2d091d4549cd7da3da5. Maria e13d62a and Nikita c39313b remain unchanged; their registered paths and full SHAs are in change.json. The accepted first three stages and stages five to ten retain their exact scene records and graphs.

- U05: the original 11-second route overview, then a choice of public transport and car. Both may be selected.
- T01.1: the original 14-second public-transport clip; then the existing metro/ecotrail and future-metro slides.
- T02.1: the original 13-second car clip; the following road-development screen uses its exact frame at 12 seconds, showing existing and projected roads separately. Other car detail screens remain available.
- Both selected chains run sequentially, then one shared morning slide, one way-home slide and infrastructure. The two duplicate introductory slides and the compulsory personal-map screen are skipped, with their records preserved.
- The morning question is moved into the existing custom morning slide definition. Its private answer remains visible in the main needs window after continuing to infrastructure. Maps can still be opened and shown in context.
- Supplementary manager copy is collapsed outside editing. Video maps have no old photo-specific captions, arrows, positions or header timings over their embedded labels. Those original records are preserved in final-before.json. Empty annotation containers no longer add their decorative photo gradient over video maps or the road-plan still.

All three WebM files are byte-identical to the supplied sources, totaling 27,371,404 bytes and 38 seconds, with no audio. They use immutable media/editor paths, contain, muted playback and no automatic loop. Playback starts manually. The source OSM attribution is retained in the clips and derived still. No map geography or embedded times were redrawn.

## Manager-only playback controls

The user's follow-up explicitly removes every playback control and the progress bar from the client video. Native controls are now disabled in both presentation canvases. A separate manager panel below the speech card supplies play/pause, restart, timeline, current/total time and speed. It is absent from client HTML and disappears on still-image slides. Editor-dialog previews remain manager-only and retain their own preview controls. Multiple video targets have a selector, which preserves the selected target when its DOM node is replaced.

The main presentation now prefers the same-origin Pages URL for videos; immutable author refs retain raw source URLs and the existing delayed-publication fallback remains available. Before this change, two live runs on raw delivery raised a media error during a rapid seek in the car clip, and the fallback reset playback to zero. Their traces and failed checks remain under live-initial-* and live-failure-media.json. The updated panel waits for the seek to finish before further actions, and live acceptance of the updated delivery/control path is recorded separately.

## Published acceptance

Content implementation: 35ed38124a6318d67c7760c23bfad30e027ff027. Manager-only controls implementation: 9bf7e5942f4ae82679d67c9b26d665afb92b96b1. Clean URL: https://evgenii42.github.io/sales-presenter-demo/?demo=1&workspace=final.

All 55 live checks passed against the actual Pages URL without content or media fixtures. This includes all three clips, private panel and absent client/native controls, same-origin delivery, pause/seek/end/replay, both selected stories and Back/reload, moved morning needs, media editing and mobile layout. The earlier car seek error did not reproduce on this verified delivery/control path. Current live screenshots show the clean final maps with their attribution and no player UI. The 57 local checks additionally cover exact local byte-range delivery and 416 handling.

The jobs endpoint reported successful build, report-build-status and deploy jobs for Pages run 50140408062. The run-summary endpoint returned a stale in-progress response; a later uncached read hit the unauthenticated API rate limit. Public HTTP 200, the new private-controls script and the complete live acceptance verify the deployed result directly. No new credentials were requested or stored.

## Validation and review

All 57 updated focused candidate checks passed: private manager playback, pause/seek, ending on the last map, replay, manager/client synchronization, no client controls or progress bar, same-origin main media, no cropping or stale overlays, exact sources, two selected stories, Back, reload, retained private needs, editor media settings, source preservation and mobile overflow. Candidate and deployed results are recorded separately alongside this report.

Gemma was the first model reviewer; three actual responses are retained. The first review missed the invalid custom-question key, which browser validation caught. The second confirmed the corrected existing $slide definition. The third found no seek blockers in the local server's range handling. Gemma reviewed text/code, not the videos. Its first suggestion to autoplay was rejected: muted playback permits playback but does not require automatic start. Its concern about loading hundred-megabyte files is outside these 5.8–14.4 MB clips and the existing 20 MB editor limit; the dev server is still a local debugging tool. It supports single byte ranges, not multipart ranges. No Together AI requests were made.

Negative results are preserved:

1. Initial document validation rejected a $screen:C-UUID key. The question is now merged into the existing $slide:C-UUID fields, preserving stage/title. No validator restriction was weakened.
2. Before publication the client deliberately resolves immutable media through raw GitHub. New files are absent there until pushed. Candidate tests therefore proxy only these new raw paths through the local media server; live tests use real URLs without fixtures.
3. Real WebM seeking reset to zero on the old chunked local server. Local delivery now includes Content-Length, Accept-Ranges and exact 206/416 responses; real browser seeking then passes. The production player was not replaced.
4. The editor assertion initially ran before the asynchronous editor entry completed. The harness now waits for body.editor-on before checking editable supplementary copy.

All 45 scripts from the package test chain passed on the separate empty-document fixture, using two independent browser-test workers. Actual per-script results are under regression/; no timeouts occurred. Historical screenshot/report outputs regenerated by those tests were restored to preserve the earlier evidence. Strict OpenSpec validation passed all 61 items. Live publication results are recorded after deployment.

After the controls request, a fresh regression run completed under regression-private-controls/: 44 of 45 legacy scripts passed initially. The one old layout test expected exactly three left-column DOM children, including hidden cards. It has been updated to retain the same original cards and explicitly require the additional playback panel to be hidden on the non-video opening; its rerun passed 30 assertions. A new real-browser panel test passed nine assertions for unknown metadata, three targets, isolated play/rate changes, active-node replacement and removing targets. It is included in the package test command. All 46 current package scripts are covered by the completed run and these isolated checks, with the original negative result retained. No timeouts occurred. verification-summary.json records the actual counts and limits.

Gemma's controls review marked three concerns critical. Unknown duration is already guarded by Number.isFinite and the zero clock fallback. Disconnected nodes are already refreshed by the stage observer; target retention was additionally improved and tested explicitly. The nine panel tests cover those cases. The recommendation to suppress the browser's context menu was not adopted: ordinary presentation UI has no native controls; this is a display requirement, not an access-control mechanism.

## Source-fact limits

The supplied video timing differs from some dated PDF/text material: the car clip says approximately 10 minutes to MKAD, while the PDF says 15; the public clip says 16 minutes to Buninskaya Alleya while the PDF says 20–22. The old conflicting HTML header timings are removed from those video slides, and manager knowledge identifies the source differences and asks for a real route check. This increment connects the supplied material; it does not externally verify bus service, travel times, construction dates or road opening. Projected roads remain marked as projected.
