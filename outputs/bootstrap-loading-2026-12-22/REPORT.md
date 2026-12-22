# Bootstrap verification — 22 December 2026

Base: origin/main 48915f9b39cd813439be606f92f048765f6dd4f9. Isolated branch codex/bootstrap-loading-2026-12-22. No content JSON, author refs, media, graphs, accepted snapshots or baselines changed.

Cause: manager startup and editor publication loading independently run after Workspace.ready. The manager exposes built-in content while the document is still loading. Client public state and author preview travel on separate BroadcastChannels; the original renderer applies public state before the authored document and schedules a second reconcile for the same frame.

Fix: keep the stage measured but invisible behind the existing loading notice until publication hydrate/reconcile completes. Queue the latest client state until publication readiness. Active manager preview can satisfy client readiness without waiting for GitHub. Equal previews are ignored; overlapping publication reads share their promise; client frame reconciliation runs once synchronously. Invalid workspace and missing publication fail visibly. Site fallback remains scoped to the requested workspace. Script cache keys changed in both entry pages.

Evidence: bootstrap-loading.cjs drives real Chrome with controlled provider responses and actual saved workspace documents. Baseline routes only startup/editor/show JS back to the exact original commit; all other assets and documents match. Four workspaces × cold, same-tab reload, slow API (700 ms per API request), API403/raw success, API403/raw failure/site snapshot. No live writes. baseline.json: 0/20 pass; after.json: 20/20 pass. Each after case exposes one final title in manager and active client. This measures title paints, not decoded image/video first pixels. It does not prove FPS improvement.

Example slow API: final original showed built-in title at314 ms then authored title at1380 ms; fixed first authored title1210 ms. Nikita original264→1994 ms; fixed2047 ms. Cross-run variance is material; no loading speed improvement claimed. API request counts stay1 for final,2 for author ref+document; API failure uses1 then raw. Reload repeats the expected request sequence. No broad library prefetch added.

publication-read-fallback.cjs: 37 passed,0 errors, including stale snapshot write protection and missing snapshot refusal. fallback/checks.json. bootstrap-needs.cjs checks same media DOM and title in both windows at U05/U07/B06/U15, with fifteen available real choices across four workspaces; archive U15 has no visible choice. This complements the coordinator's independent live Nikita autoplay/dialog/graph audit; it is not a replacement for that audit.

OpenSpec:107 passed,0 failed. Historical npm test entry brand-data still fails ReferenceError activeAuthoringDoc is not defined, matching the base handoff. Gemma disabled by owner; Together disabled; no model/GPU processes launched. Fullscreen/layout changes are owned by the neighboring thread and excluded.

Limitations: controlled API latency and failure fixtures are reproducible, not a benchmark of current GitHub latency. Reopening an active session is covered by opening the client after manager navigation. Full historical npm test suite is blocked by its first known failure. Existing already-open tabs need a refresh to receive new script versions.
