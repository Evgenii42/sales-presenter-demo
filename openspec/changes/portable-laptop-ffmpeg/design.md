# Repository-first continuation

Build the handoff branch from a frozen current remote main using an isolated Git index and an exact allowlist. Include only reviewed documentation, OpenSpec deltas, portable tool sources, catalog, timeline example and completed acceptance receipts. Preserve every author ref and main.

The media catalog covers the agreed current story, independently archived illustrated Evgenii story and previous cleaned main. Each input must exist in the frozen main tree and have the same immutable Git blob in its original story commit. Reuse those existing files rather than duplicating masters.

The portable renderer uses FFmpeg/ffprobe on PATH or explicit environment variables. Timeline sources are repository-relative and hash-checked. Output is a new version under outputs/. Video/still frames use full-image contain with a white background; no automatic cropping or added copy. Intermediate video is lossless FFV1, final output is VP9 WebM 1920×1080 at 25 fps. Audio policy is explicit; removing an existing audio track requires confirmation in the timeline. Preserved audio uses Opus with silence only for source clips without audio.

Chapters derive from exact output frame intervals. Verify full output decode, frame count, dimensions, audio policy and chapter boundaries; generate decoded head/mid/tail samples. These are engineering checks, not artistic approval. Rendering does not publish or rewrite author documents.

External studio raw layers, generation models and app credentials are not represented as imported. The package supports editing the existing Git movies/stills and adding future sources. Layer reconstruction or new actor generation requires a separate explicit task.
