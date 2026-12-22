# Selected next media — review branch

Base: origin/main `67e939601919fa967fcf92f16f64d363031d5354`.
Branch: `codex/selected-next-prefetch`.
Worktree: `C:/Users/ZEA/Documents/ChatGPT/sales-presenter-prefetch`.

## Bottleneck and increment

Real final/nikitas/evgeniiz/archive transitions show native video requests in each window plus a manager fetch for full-file autoplay confirmation. Its arrayBuffer is discarded. The real final U05 fetch alone was approximately 14.4 MB. This increment leaves cold current-file behavior intact and warms only the uniquely resolved published common hero of the actual selected successor. On an explicit transition a completed Blob is reused by the new player and satisfies existing full-load confirmation without another fetch. There is no library sweep or speculative unselected branch traversal.

Limits per window: one speculative request, 250 ms debounce, 8 MiB/file, two retained files and 16 MiB including leased current blobs. Peak measured retained bytes: 13,040,890 (12.44 MiB). Browser decoders and HTTP caches are outside this bound; chunk-to-Blob construction has additional transient memory. There is no promise of a bound on total process memory.

Current media has priority. Editing, Save-Data and slow-2g/2g/3g suspend speculation. Mutable author refs from raw fallback are deliberately ineligible; when existing loading supplies a commit SHA it is used. Cache identity includes workspace/ref/revision/path. Static main fetch URLs include workspace/publication identity. Local draft images are excluded. Frame choice and explicit navigation contracts, manual Play, loaded+2000ms autoplay, no-loop and private manager controls remain.

## Verification

`node tests/selected-next-media.cjs` passes: count/byte caps, last selection debounce, abort, connected leases, scoped misses, saver/3g, oversized streams, offline errors and cleanup. Build and diff whitespace checks pass. Strict OpenSpec validation: 110 passed, 0 failed, with historical archive notices retained.

`tests/selected-next-browser.cjs` uses actual HEAD documents/media with controlled response latency; fixtures use committed Git blobs, never dirty-tree media. Six modes pass: baseline/candidate at 400ms, baseline/candidate at 1500ms, zero-latency Blob-cached candidate, Save-Data candidate. No runtime page errors. Both windows reach the requested scene and decode video; client has no controls/loop. Additional warm run passes continuous current playback during choice changes, unchanged DOM/title, explicit selected path, late client, Back, editing suspension and cleanup. A first version of that added test mistakenly toggled already-playing video into pause; the test was corrected to click Play only when paused.

Controlled readiness in both windows, T01.1 / T01.2:

| Response latency | Before | Candidate |
| --- | --- | --- |
| 400ms | 1652 / 1636ms | 1745 / 1532ms |
| 1500ms | 2389 / 3516ms | 2104 / 2017ms |

These single observations are not a general speed guarantee. On the ordinary channel one transition is slower. Requests observed during each transition fell from 5 to 4, while total scenario requests rose 34→36 and bytes 86,520,485→91,147,246 because the candidate additionally warms the next unopened successor. The 16 MiB retained limit is not a lifetime network-traffic budget.

A final-code repeat at 1500ms latency instrumented `requestVideoFrameCallback` on each new video. Both-window readiness: baseline 2573/2509ms, candidate 2248/1937ms. First presented video frame in the slower of the two windows: baseline 2566/2504ms, candidate 2248/1937ms (T01.1/T01.2). This confirms a roughly 0.3–0.6 second reduction for this controlled sample. It measures the video frame callback and expected scene/source, not a pixel-comparison audit of every intermediate compositor frame. The 2000ms autoplay policy was not shortened.

Public-network profile covers final, nikitas, evgeniiz and the archive. API throttling caused mutable raw fallback in author copies, so the hardened candidate correctly skips speculation there. The earliest before/after profile used different dwell periods and is unsuitable for a performance comparison. One first sparse-worktree run timed out because media were missing; later network tests resolved public media explicitly. The zero-latency controlled run measures Blob reuse, not a real browser HTTP-cache benchmark.

Full historical `npm test` cannot be called green: its first brand-data test fails on the existing `ReferenceError: activeAuthoringDoc is not defined`, as already documented in the Nikita handoff. No change was made to that unrelated test/runtime extraction.

## First local model review and disposition

Local `gemma4-local-review` at existing localhost:8094 returned a nonempty HTTP 200 response to a short design review. No model/server was launched or stopped; Together was not used. Earlier health/slot reads timed out and were not model review successes. The later idle slot and health checks succeeded. Review is advisory, not a browser test or approval.

1. Suggested double decrement/in-flight purge: no partially loaded entry is stored or leased; only a completed Blob enters the Map after exact job/desired identity checks. JS lease/sweep operations are synchronous. Cancellation deliberately falls back to normal loading. Existing cancellation and lease tests cover this.
2. Suggested retained cap bypass from connected nodes: warm refuses admission if retained bytes plus maximum incoming file exceed the cap, independent of whether existing nodes detach. An explicit two-entry admission guard was added; both tiny-file count and full-size byte limits are tested. Garbage collection is not used to determine `isConnected`.
3. Suggested predictable workspace timing leak: this is public presentation content on an already-public static host. Descriptors contain no answers, destinations, credentials or user identifiers. Hashing/salting cache keys would not isolate malicious same-origin JS. No cryptographic analysis or new mechanism is needed.
4. Suggested stale error fallback: error listeners verify the exact current node lease before touching its source; immutable author refs and exact path remain. Failed entries are blocked from reacquisition, and ordinary loading remains available.

## Release status and boundaries

Review branch only. Main/Pages and all author refs, JSON, media, graphs, accepted snapshots and baselines are untouched. Do not copy this sparse worktree over the dirty root checkout. Coordinator should review/cherry-pick the commit with fresh main guards and explicit path allowlist. No general performance claim, total-memory guarantee, image-decode speedup or exhaustive user-device coverage is made.

Later coordinated release: coordinator published main639693d and confirmed 19 real Pages checks for final/nikitas with zero errors (`work/prefetch-public-coordinator.json` in its workspace). EffectiveType=3g in a targeted live diagnostic correctly disabled speculation; the public smoke does not establish a cache-hit speedup. Current follow-up is [background client recovery](BACKGROUND_CLIENT_RECOVERY_2026_12_22.md), with corrected persisted/non-persisted pagehide specification.
