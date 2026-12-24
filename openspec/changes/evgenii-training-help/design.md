# Design

Exact workspace=evgeniiz manager-only gate after Workspace.ready. The question-mark button sits beside the existing client-window action. Native modal dialog provides focus containment, close button and Escape. The dialog owns its own native video outside #stage and does not send state, mutate author JSON, change needs or pause/seek the presentation movie.

The small catalogue is fetched only on first open. No movie URL is assigned until explicit Watch/chapter activation. Closing pauses and removes src, releasing the request; reopening does not autoplay. Catalogue loading, network/media failures, retry, empty catalogue and preparing entries have explicit states. Text is inserted through textContent; sources are restricted to the current origin or this repository's raw host. Requests aborted on close are discarded by a generation guard.

Catalogue workspaces/evgeniiz/training-videos.json supports ready/draft/preparing entries and multiple videos. The first is the existing243.125second narrated movie produced in the separate authorized chat. Ten chapters come from its actual scenario/timestamps. Audio is preserved exactly; no new speech/music is generated. Media is immutable and lazy, outside the selected-next presentation prefetch pool. The selected video is currently marked draft for manual acceptance.

Canonical static files are mirrored by the existing build. Other workspace UI and client.html do not receive a help button. Main and all published author documents remain exact. Public Pages serves main runtime, so the Evgenii branch is reviewed locally before a separate approved shared-runtime release.
