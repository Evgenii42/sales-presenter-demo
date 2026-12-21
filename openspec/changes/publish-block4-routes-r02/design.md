# Design

Use fresh remote author state and explicit immutable media filenames with hash prefixes. Preserve supplied WebM bytes. Derive seconds from source frame indices at 25 fps. Each file starts its chapter clock at zero; there is no cumulative offset between films. Source shot counts must form contiguous coverage of every frame.

Keep existing slide names, manager speech, annotations, pins, header icons, objects, needs, graph data and layout. Update every existing saved variant for a targeted scene, rather than updating only its first record. Only hero source, stale chapter override and two-second autostart are changed except for narrowly corrected reference text. Two old 30-second chapter lists and shared-film replay instructions become per-film chapter pointers; the metro-extension reference retains the distinction between current and future service and loses an obsolete resolution/final-scene description.

No extra Draft labels or status badges are added, per the user's explicit preference. Distinct filenames prevent the once-per-meeting flag on one branch from suppressing the other film. Existing repeat behavior is preserved for each individual source.

The standalone package rewrites movie links to deployed repository-relative URLs. Reuse the exact previous city reference video instead of publishing a seventh new master. Preserve the attribution page and factual source inventory. No EmTalk private assets are copied.

Guard remote refs, stage only explicit owned paths through an isolated Git index, and push main plus evgeniiz atomically without force. Verify complete decodes, actual frame counts, all chapter defaults and synchronized manager/customer seeks; verify exact public file bytes after deployment. Local tests intercept unpublished sources; public tests use real URLs.
