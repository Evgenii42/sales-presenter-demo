# Initial client window at the bottom

Parent: published main `0b185994d71800337f9dd79808b1ef13bbee477b`. Manager runtime cache key: `0.50-bottom1`. Client HTML and its background-recovery runtime remain `0.49-background1`.

The owner's clarification was the lower screen edge, not window stacking order. The first explicit click requests an ordinary popup within the current screen work area. A new blank window is aligned using outer dimensions, including browser chrome, before the existing client URL loads. Existing handles return before any positioning; manually moved windows stay where the manager put them. A named window already displaying a document is not realigned. There are no background movements, new timers, focus loops or permissions.

The browser can correct or ignore requested bounds. This is not off-screen placement, always-on-top, or a fix for native Контур Толк capture freezing when a client window is completely covered. The owner separately reported that Telemost works and the Tolк Windows application resumes immediately when the client is brought forward; investigation of that capture/rendering issue is independent.

## Verification

One-off Chrome headless candidate probe used the actual public document with only manager.js replaced. Nine assertions passed: bottom alignment, horizontal/vertical work-area bounds, reuse, retained manual position, no movement on navigation/resume, role titles, blocked-popup fallback and no runtime exceptions. It ran at virtual 800x600 and 1920x1080. On 1920x1080 the measured outer window was x=538, y=239, width=1382, height=841; its right/bottom edges were exactly 1920/1080. After simulated manual movement to x=30/y=20, reopening and navigation retained that position. This is not a physical-display or real-call test.

Syntax and whitespace checks pass; strict OpenSpec validation reports 112 passed, 0 failed. No authored JSON, media, graphs, author refs or baselines change.

## First Gemma review and disposition

The existing local `gemma4-local-review` returned a nonempty response. It reviewed the small diff, not browser execution. Its concerns were checked against the full handler:

1. Alleged repeated navigation/recursion: there is no recursive call, event dispatch or timer. A retained handle returns at the beginning of the handler; normal first opening assigns the target URL once. The existing cross-origin/error fallback still navigates to the usable client URL.
2. Moving a reused target after navigation: the new alignment now additionally requires `about:blank`, so an existing named window showing a document is not repositioned. Retained handles already bypass positioning altogether.
3. Missing early outer dimensions: window.open already receives bottom-area coordinates. Outer-size alignment is an additional best-effort adjustment, not the only positioning request. Browser geometry limitations remain documented.
4. Default anchor action after popup blocking: intentional existing fallback, explicitly covered by the browser probe; popup-only behavior is not a requirement.

Raw review and probes are retained locally under this worktree's work directory. Final delivery must be checked on Pages after deployment.

## Actual delivery
Published main ac7ef794dda98f497340b9ca3c3f408db1542f7a; Pages run 51096774107 build/deploy success. Public manager v0.50-bottom1 verified with 10 headless functional checks and no response fixtures/errors. See outputs/client-window-bottom-2026-12-22/public.json. Owner confirmed web-Толк works and accepted that route for the pilot; desktop capture remains a compatibility finding, not a positioning fix. Follow-up evidence is branch-only so another documentation push does not restart Pages.
