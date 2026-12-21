# First Gemma review disposition

Actual local Gemma reply is retained in gemma-response.json. It raised four concerns; this is a text risk review, not a visual or functional acceptance.

1. History/fast-forward: the reported need to force/reset is incorrect for the proposed commit construction. Every refreshed commit has the existing editor head as a direct parent, with a second frozen-main parent where distinct. Its tree is constructed explicitly from immutable blobs. Candidate ancestry and exact-byte tests verify this before publication.
2. Catalog isolation: catalog entries are keyed by immutable movie paths and only consulted for the currently selected video. No chapter entries activate scenes or story content. The actual plan found zero missing archive chapter definitions and zero conflicting ones, so the current catalog is unchanged. The archive has an independent workspace and document.
3. Concurrent push: a rejection is the intended safe outcome, not a reason to bypass the guard. All refs are reread before the atomic normal push, which updates none if any ref cannot fast-forward. A changed head requires fresh reconciliation; no retry with force.
4. Browser drafts: browser-local storage and recovery are already isolated by workspace id and browser origin/profile. No browser storage is copied between computers or workspace ids. Unpublished drafts on other computers cannot be archived on the server by this operation. Existing recovery regression behavior is retained; no runtime changes are made.

No model statement is treated as proof of browser/media verification. Immutable data, ancestry, future merge behavior, both-window rendering, media and final Pages checks are separate gates.
