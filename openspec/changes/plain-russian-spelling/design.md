# Design

Normalize static HTML titles and add a shared display-only DOM policy to all three entry pages. Observe newly rendered text and descriptive attributes. Do not alter scripts, styles, code examples, URLs, IDs or stored author snapshots. Avoid changing an active contenteditable selection; normalize its display on focusout. Text embedded in image/video pixels is outside this text-only change.

Editor field reconciliation compares and assigns normalized display text as well. This prevents its cue observer from repeatedly restoring an authored yo after the display observer replaces it.
