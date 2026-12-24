# Hidden legacy exit in final navigation

Owner requested fixing NAV-01 from the public final browser audit. Base main131a0486d123b3f2cb629f960567e6d92444f80c.

The saved stage9 graph still has an exit to U12 in hidden stage10. Actual navigation already guarded it, but the manager graph and slide strip displayed the dead destination; private needs groups also retained stage10. The fix changes only navigation projections: a dynamic availability predicate filters hidden graph endpoints/choices, the strip and graph use the existing catalogue completion label, and manager needs groups skip hidden stages. Original graph links/validation remain exact. Editing mode retains the original boundary for inspection, and enabling stage10 restores its manager exit/group.

Canonical manager.js/route-graph.js/block-navigation.js and index.html are mirrored by build. Script query versions0.55-hidden-nav1 invalidate old runtime. No presentation JSON, media or author refs are updated.

Verification:11 regression checks pass for hidden/enabled stage, closing label, normal selected finish, client sync, unchanged graph and editor boundary. The same test with runtime pinned to131a048 fails on the original hidden-exit assertion.28 linked-needs checks pass, including live video nodes/clocks, manual exceptions, reload and client privacy. Strict OpenSpec/build/diff checks pass. Earlier test harness failures used an obsolete position:first record and left the scene-menu overlay open; they were corrected in the harness, not disguised as application bugs.

First Gemma review was attempted only at the existing localhost8094 endpoint; health timed out. The failure is retained, no model/process was started or replaced. Engineering checks continued under the owner's standing instruction to proceed when unavailable.

Evidence: content/review-2026-12-24/hidden-stage-navigation/. Actual public delivery after the normal main fast-forward is recorded in the local workspace outputs/hidden-stage-navigation/; no delivery is claimed before observing the new script versions and live UI.
