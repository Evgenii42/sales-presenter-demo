# Design

Add ten records to a fresh Evgenii snapshot; preserve all 184 existing records, layout and earlier media. Use immutable SHA-prefixed WebM aliases and exact fractional chapter defaults. Keep the clean client and private manager controls already implemented.

GitHub Pages is hosted by main. Main receives the shared asset files, additive chapter data, the deployed Evgenii cache and a standalone review gallery; its presentation-edits.json stays byte-identical in this increment. An atomic, fast-forward-only push updates main hosting and Evgenii together after fresh-ref checks. Other authors and baselines are protected. New main-story changes requested later are a separate increment.

The gallery publishes only review videos, cast/room boards and a relative media manifest. Internal production paths, raw transcripts, private candidate snapshots and model settings are excluded. The initial local model reviewer is Gemma; browser checks independently exercise actual media bytes, both windows, chapters and navigation.
