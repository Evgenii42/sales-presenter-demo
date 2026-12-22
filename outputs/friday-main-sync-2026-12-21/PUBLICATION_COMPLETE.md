# Friday is now main; editor synchronization and Evgenii archive verified

Main: `751be5358ee1debbb477d67e5ad54a6d6956ad90`.
Exact source: Friday author `791fac33a7e3fc2835cfda5a5f2739f40fd47390`, workspace document revision `3d25054a-3c4a-4d42-9215-430a6bed9dd3` (192 records).
Archive source: Evgenii author `46d0af5c3fe544c7cab91a1f6d0d89b470a8d351`, revision `d12e66cb-8fd1-4e54-a695-090440318aee` (194 records).

All seven existing content editor refs were refreshed atomically with main and the new archive. Active copies: Evgenii, Friday, Maria, Nikita, Zhanna; retired editor-1/editor-2 were refreshed without reactivation in the visible registry. No feature branches were synchronized. Previous editor heads remain ancestors. Exact new heads are recorded in publication.json and main team-state.json. No force/reset or worktree staging; original local HEAD and index retained.

The archive uses the old Evgenii tree and parent. Every preexisting file except the additive registry update is exact; previous baselines, original movie files and history remain. Its independent document/baseline/accepted snapshot are equal, so it introduces no historical differences into the next team comparison. All six apartment films and the welcome remain available there.

Evidence:

- 136 immutable data/path/ancestry/runtime/media checks passed.
- 19 existing merge unit checks and 109 OpenSpec validations passed.
- Initial local browser gate: 171 checks. Extended archive apartment coverage: 191 checks passed.
- 17 actual immutable remote snapshot/baseline hashes matched exactly.
- 27 actual Pages snapshot, baseline, accepted, registry and receipt checks passed.
- 205 public browser checks passed without fixtures: seven manager/client workspace pairs, actual received documents, representative stages, automatic playback, private manager controls, architecture navigation, archive apartment film loading and exact remote documents.
- Pages workflow 50820739788 completed successfully at 14:26:13 UTC. The final status was fetched with a cache-busting parameter; earlier identical API URLs returned a stale in-progress response despite the new site already serving successfully.

Shared UI/navigation, white labels, existing video controls and catalogs remain intact. No video rendering or GPU work. Browser-local unpublished drafts remain subject to the existing isolated recovery behavior; no private client/browser data was copied.

[Main story](https://evgenii42.github.io/sales-presenter-demo/?demo=1&workspace=final&v=0.47-friday-main1)

[Evgenii archive](https://evgenii42.github.io/sales-presenter-demo/?demo=1&workspace=evgeniiz-archive-2026-12-21&v=0.47-friday-main1)

[Current Evgenii workspace](https://evgenii42.github.io/sales-presenter-demo/?demo=1&workspace=evgeniiz&v=0.47-friday-main1)
