# Plain Russian display spelling

User requested e instead of yo everywhere, explicitly including the browser tab brand name. Static titles and HTML labels now use e. A shared display policy covers dynamic slide copy, captions, manager text and descriptive accessibility attributes in final and author workspaces. It does not change author refs, JSON source content, URLs, IDs or image/video pixels.

The editor uses the same normalized field comparison to avoid competing observer updates. The script loads before other runtime scripts. Its own URL and the editor script URL use the new spelling cache tag. The normal presentation URL stays unchanged.

## Validation

- 27 browser checks: all ten manager/client stage entry screens, three page titles, dynamic text/attributes, active contenteditable focus, source JSON preservation and cue observer settling.
- Eight layout regression checks passed.
- 23 editor regression checks passed against its intended empty-content fixture, including captions, drawing tools, manager-only text, client preview, undo, reorder and reload.
- The first editor regression against real authored final failed its hardcoded caption count (it assumes three initial captions, current final has four). The same existing test then passed on its base fixture. This failure is retained as a validation limitation, not treated as an application regression.
- Strict OpenSpec validation: 56 passed, zero failed.
- First Gemma review returned no blockers. Follow-up with the normalized editor comparison also returned no blockers. The first follow-up attempt exhausted its output allowance without a final answer; its raw result is preserved alongside the successful retry.

The build synchronizes the canonical presentation JSON with the current root publication. The root presentation JSON is unchanged. No story edits or restoration of the second slide are included in this spelling change.

Published as e3c91916f4aac3a739165456f5ff63755b224962. GitHub Pages run 49848360991 completed its build and deployment successfully. All 27 checks also passed on the clean public final URL without mocked responses; see live/checks.json. Source content remained unchanged by acceptance. No Together AI requests were made.
