# Design

Use the existing manager-owned autoplay policy and native readyState >= HAVE_FUTURE_DATA, or HAVE_CURRENT_DATA for a complete Blob/data source. Do not fetch a duplicate ArrayBuffer. Readiness is an event-driven predicate, not a timer.

An automatic attempt is owned by video node, scene key and source. Mark it started before invoking play so synchronous play events cannot create another attempt. Manual Play/Pause/Replay/Seek cancels its eligibility; editor entry suppresses it for that visit. A rejected automatic play is retried only by an explicit manager action. The manager continues to send the existing playback state to the client.

The pool's full-media marker is set only when native buffering covers the entire finite duration or the source is already complete Blob/data. Merely having enough data to start must not release speculative downloads ahead of current-file loading.

The remaining backlog preserves main-only content scope and manual overrides for future linked needs. It is not a claim that those tasks are implemented.
