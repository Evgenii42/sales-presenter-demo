# Client window and background recovery

Parent/release boundary: main `639693d977c3b727ddb12ff8fb0233e950b86bd9` (published bounded prefetch). This increment remains a separate review candidate. No authored JSON, media, author refs, graphs, accepted snapshots or baselines change.

## Behavior

The existing client button opens a normal separate window in the same browser/profile on a plain explicit click. It uses a stable workspace/session target and a retained handle, so another explicit click reuses that window. Modified clicks retain browser behavior. Popup blocking retains the usable anchor fallback and adds a quiet private hint in the existing navigation footer. Client HTML has an explicit `v=0.49-background1` cache parameter; startup.js's older `showRelease` value is not used for this link.

Role titles are exact and survive renderScene/navigation:
- Самолет — Управление презентацией
- Самолет — Экран для показа клиенту

Background recovery never opens, moves, focuses, resizes or maximizes a window. Only the button's explicit click opens/focuses the client. The owner can move the ordinary client window to a monitor/TV or another position manually. No new fullscreen, positioning or browser-profile flow is introduced.

Hidden clients continue handling scene/editor/media messages. Becoming visible, pageshow and document resume reuse existing viewer-ready and unconditional editor-ready requests. The manager replies with its current scene, document and playback state. New video binding continues requesting key-matched media state; paused and ended authority is retained. No new polling is introduced.

A small manager-only media-panel status reports actual client visibility and a same-source paused mismatch while the manager plays. Mismatch needs 1500 ms before display. Statuses are scoped to workspace/session, bounded to eight clients, stale after 15 seconds and cleared on session change. Existing connection checks refresh stale display. Identical status text does not mutate the live region repeatedly. There are no toasts, alerts, modals or capture-state claims based on hidden visibility.

## Verification

`tests/background-recovery.cjs`: 13 protocol assertions using committed documents/media and explicitly simulated visibility. It covers hidden navigation, pause/seek/speed, private status, resume requests for both layers, stale scene repair, editor response arriving before scene response, unchanged live-region text, BFCache/document resume, authoritative play, playing-manager DOM/clock preservation when opening the popup, reuse and blocked-popup anchor fallback. This is not a native background-policy test.

`tests/background-client.cjs` uses independently launched native Chrome/Edge with isolated temporary profiles and CDP `noDefaults:true`; no throttling-disabling flags. It checks actual visibility/focus, side-by-side windows, hidden tab, minimize, hidden navigation/pause/seek/speed, paused restoration and playing restoration/rVFC. Native observations are bounded and do not establish universal acceptance:

| Observation | Result |
| --- | --- |
| Chrome visible, unfocused sample | +7.0115 s over 7 s; 44.7 ms skew; native paused=false |
| Chrome hidden tab | native paused=true while clock tracks manager messages; this is not continuous playback |
| Chrome minimized | behavior varied across runs; clock tracking alone is not rendering evidence |
| Native hidden navigation/pause/seek/speed | observed in Chrome and Edge |
| Edge restored while manager paused | remained paused at requested time |
| Edge restored while manager played | paused=false; first rVFC 28.5 ms after restore, 32 ms observation latency, 19.8 ms skew |
| Chrome playing restore | negative timeout; later state was hidden with hasFocus=true, consistent with environmental occlusion; no speculative runtime fix applied |

One Edge visible sample became hidden by its end as the desktop chat occluded the browser; it is not accepted as a continuous visible-window sample. The test now explicitly requires before/after visibility to match. Initial Playwright-launched runs emulated focus and falsely reported visible for hidden windows; these were rejected and retained. Earlier seek12 against an 11-second film correctly clamped/ended, so subsequent tests use valid seek values/longer films. No repeated focus loops are added to production to make tests pass.

`tests/client-window.cjs` isolates native window identity/title/reuse from decoding: one native Chrome run completed six functional assertions (distinct window IDs in the same profile, retained manager element/time, reuse, titles through three navigations, current href, no recovery popup). Its subsequent in-flight request teardown threw a disposed-context error; cleanup now removes routes before closing. A later retry failed waiting for the page event while the desktop environment was active. Native manager playback continuity is not claimed from this static/DOM window test; actual playing preservation is covered separately in the protocol test. The native test now activates the manager once immediately before the explicit click and jointly awaits click/page creation; no unbounded retry is added.

Build, syntax and whitespace checks pass. Strict OpenSpec validation: 111 passed, 0 failed. The bounded prefetch unit checks still pass. The historical full npm test remains blocked by pre-existing brand-data `activeAuthoringDoc` ReferenceError; no full-suite green claim.

## Gemma review

The existing local endpoint initially refused connection; independent engineering continued. The coordinator restored the same service. First short background design review then returned nonempty HTTP 200, with `finish_reason:length` at 600 tokens; the truncation and initial refusal are retained. This is advisory design review, not test evidence or approval. No server/model was started by this flow and Together remained off.

1. Cross-channel reconciliation race: now explicitly tested by delaying public scene replies until after editor replies. Fresh scene plus new binding's key-matched playback request recovered current paused/seek/rate state.
2. Hidden versus paused confusion: implementation never infers pause from hidden; only matching observed native paused state while manager plays creates a debounced mismatch label.
3. Suggested telemetry/log side channel: no external telemetry, validation-failure log or persistent status history exists. Status is an ephemeral existing workspace/session BroadcastChannel message containing public scene/media state and visibility. No private manager answers are added.

The later explicit-window addition is covered by targeted functional/native identity tests, not claimed as part of the earlier design-only Gemma response.

## Publication and capture limits

Coordinator separately verified published prefetch main639 with 19 real Pages checks and zero errors in its `work/prefetch-public-coordinator.json` (coordinator-owned evidence; no fixtures). Its live prefetch diagnostic found effectiveType=3g and the expected skip, not a live cache-hit performance claim. The BFCache pagehide wording in the prefetch design/spec is corrected in this follow-up.

This uncaptured local test does not verify a real Контур Толк meeting, capture FPS or a physical TV. A visible unfocused ordinary window, a hidden tab, a minimized window and an actively captured window are distinct browser/application states. The owner’s proposed ordinary window moved out of the working area is supported as a manual arrangement, with actual visibility shown by the private status; it is not guaranteed to evade browser occlusion policies. Current scene and media delivery plus authoritative recovery are the application contract. Rendering/capture behavior remains a separate, version-dependent acceptance check.
