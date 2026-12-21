# Compact manager: shareable layout increment

User priority: first reduce spacing throughout the presentation, make manager controls convenient and all manager blocks collapsible, so the main link can be shared with colleagues. Movie recomposition and per-parameter closing popups remain separate pending work, not silently included here.

The UI reduces outer margins/card padding, compacts the top navigation and video controls, and places Back/Next outside the scrolling content so it cannot cover needs. A mouse disclosure row uses its content height; coarse-pointer targets remain44px. The authored1200x1000 canvas, photo coordinates, layers and all media bytes remain unchanged.

manager-panels.js applies only to the manager. Top-level cards get keyboard-operable chevrons; existing details remain native. A workspace-specific localStorage boolean remembers folded/open state. No customer values are removed. Editor mode exposes enhanced card bodies and hides their disclosure buttons. This state never enters the authored JSON, Git or client view.

Verification: tools/check-compact-layout.cjs covers42visible scenes across two laptop/desktop viewport sizes; tools/check-manager-panels.cjs checks keyboard collapse, client isolation, needs preservation, immediate reload, native details, editing and video controls. First local Gemma text review and actual browser checks are retained separately in outputs/compact-manager-2026-12-21. The first native toggle/reload race was fixed by recording the native summary activation synchronously, with its normal toggle listener retained.

Publisher uses a separate temporary Git index and a strict runtime allowlist. It requires the main authored document, all media, workspaces/team and all editor refs to remain unchanged. No force push.

[Main for colleagues](https://evgenii42.github.io/sales-presenter-demo/?demo=1&workspace=final&v=0.43-compact)
