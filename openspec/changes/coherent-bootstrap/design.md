# Design

startup.js owns the publication latch and hides only the stage with visibility, retaining layout measurement. Existing loading/error notice remains readable. editor.js settles the latch after hydrate/reconcile; a validated preview from the session channel may settle the client earlier. show.js queues the latest public state until this latch settles. The client frame event reconciles once synchronously, avoiding a paint of native content before authored fields.

Published reads retain ref resolution, API, raw and THIS workspace deployed fallback. Missing/invalid workspaces fail visibly. Concurrent loadPublished callers share the in-flight promise; identical previews do not hydrate/reconcile twice. Explicit editor entry still refreshes the publication. No prefetch or artificial delay is added. No selection/navigation behavior is changed.

Browser timing evidence uses real rendering with controlled API responses and saved author documents; it measures title paints, not decoded pixel readiness or FPS. Full live provider latency is not inferred from fixtures.
