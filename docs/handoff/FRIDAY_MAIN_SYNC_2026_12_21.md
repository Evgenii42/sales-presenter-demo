# Friday becomes the agreed main story

Explicit owner request: make the latest “Friday + 7, 8, 9” main, synchronize editor branches, and preserve the previous Evgenii story as a separate archive.

The source is the immutable Friday author workspace path, not its root default document. Source/head hashes, byte digests, exact media blobs and final commit receipts are in `outputs/friday-main-sync-2026-12-21/`. Scripts: `tools/promote-friday-sync.py`, `tools/check-friday-main-sync.cjs`. Do not rerun this one-shot operation over later manual edits.

Active final/Friday/Evgenii/Maria/Nikita/Zhanna URLs retain their identities. Retired editor-1/editor-2 content refs are also refreshed but stay absent from the visible registry. No feature branches are reset.

Evgenii's prior experimental story, illustrated movies and apartment tours remain at the independent workspace `evgeniiz-archive-2026-12-21`. The archive commit is a child of the old Evgenii head and retains every original file, with additive archive paths and registry changes. Old source baselines/history remain in that archive. The archive's new comparison baseline/accepted snapshot equals its snapshot, so it contributes no historical edits unless edited later.

The existing shared UI, navigation, white labels, video controls and media catalogs are preserved. No new video rendering or GPU work. Editor snapshots, baselines, accepted documents and main receipts are refreshed together. Existing browser-local unpublished drafts are not server data; the existing changed-base recovery behavior preserves them locally. Open fresh links after the deployment.

Publication uses immutable Git blobs, temporary indexes, an exact allowlist, remote-head guards and atomic non-forced push. Local and public verification reports are separate. Do not equate a push with a deployed Pages release.
