# Background client recovery

## Why
Native Chrome may pause a hidden video while manager state messages keep its clock near the meeting position. Visibility alone does not describe capture or playback. Returning clients need a fresh scene, editor document and playback state.

## What Changes
- Reuse existing scene/editor readiness messages on visibility restoration, pageshow and resume, without new polling.
- Keep hidden scene and media updates active.
- Report real client visibility and observed playback mismatch privately to the manager.
- Open/reuse a distinct ordinary client window only on explicit click, preserving usable anchor fallback and distinct role titles.

## Impact
Runtime protocol and compact manager status only. No authored content, refs or media changes. Browser rendering and Kontur Talk capture behavior remain browser/application dependent.
