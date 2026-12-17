# Route videos and meeting-aligned fourth stage

## Result

Only final stage four is edited. Frozen final input: 02740eda42d736faadccf2d091d4549cd7da3da5. Maria e13d62a and Nikita c39313b remain unchanged; their registered paths and full SHAs are in change.json. The accepted first three stages and stages five to ten retain their exact scene records and graphs.

- U05: the original 11-second route overview, then a choice of public transport and car. Both may be selected.
- T01.1: the original 14-second public-transport clip; then the existing metro/ecotrail and future-metro slides.
- T02.1: the original 13-second car clip; the following road-development screen uses its exact frame at 12 seconds, showing existing and projected roads separately. Other car detail screens remain available.
- Both selected chains run sequentially, then one shared morning slide, one way-home slide and infrastructure. The two duplicate introductory slides and the compulsory personal-map screen are skipped, with their records preserved.
- The morning question is moved into the existing custom morning slide definition. Its private answer remains visible in the main needs window after continuing to infrastructure. Maps can still be opened and shown in context.
- Supplementary manager copy is collapsed outside editing. Video maps have no old photo-specific captions, arrows, positions or header timings over their embedded labels. Those original records are preserved in final-before.json. Empty annotation containers no longer add their decorative photo gradient over video maps or the road-plan still.

All three WebM files are byte-identical to the supplied sources, totaling 27,371,404 bytes and 38 seconds, with no audio. They use immutable media/editor paths, contain, muted playback and no automatic loop. Playback starts manually. The source OSM attribution is retained in the clips and derived still. No map geography or embedded times were redrawn.

## Validation and review

Focused acceptance checks cover actual native playback, pause/seek, ending on the last map, replay, manager/client synchronization, no cropping or stale overlays, exact sources, two selected stories, Back, reload, retained private needs, editor media settings, source preservation and mobile overflow. Candidate and deployed results are recorded separately alongside this report.

Gemma was the first model reviewer; three actual responses are retained. The first review missed the invalid custom-question key, which browser validation caught. The second confirmed the corrected existing $slide definition. The third found no seek blockers in the local server's range handling. Gemma reviewed text/code, not the videos. Its first suggestion to autoplay was rejected: muted playback permits playback but does not require automatic start. Its concern about loading hundred-megabyte files is outside these 5.8–14.4 MB clips and the existing 20 MB editor limit; the dev server is still a local debugging tool. It supports single byte ranges, not multipart ranges. No Together AI requests were made.

Negative results are preserved:

1. Initial document validation rejected a $screen:C-UUID key. The question is now merged into the existing $slide:C-UUID fields, preserving stage/title. No validator restriction was weakened.
2. Before publication the client deliberately resolves immutable media through raw GitHub. New files are absent there until pushed. Candidate tests therefore proxy only these new raw paths through the local media server; live tests use real URLs without fixtures.
3. Real WebM seeking reset to zero on the old chunked local server. Local delivery now includes Content-Length, Accept-Ranges and exact 206/416 responses; real browser seeking then passes. The production player was not replaced.
4. The editor assertion initially ran before the asynchronous editor entry completed. The harness now waits for body.editor-on before checking editable supplementary copy.

The full package regression chain runs separately on the empty-document fixture, with actual per-script results under regression/. Strict OpenSpec validation and live publication results are recorded after completion.

## Source-fact limits

The supplied video timing differs from some dated PDF/text material: the car clip says approximately 10 minutes to MKAD, while the PDF says 15; the public clip says 16 minutes to Buninskaya Alleya while the PDF says 20–22. The old conflicting HTML header timings are removed from those video slides, and manager knowledge identifies the source differences and asks for a real route check. This increment connects the supplied material; it does not externally verify bus service, travel times, construction dates or road opening. Projected roads remain marked as projected.
