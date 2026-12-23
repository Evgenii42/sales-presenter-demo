**Review: Git-plan (Katya Branching Strategy)**

**Status: REJECTED (Pending Risk Mitigation)**

**Summary:**
Plan creates `katya/codex/edit/katya` from `frozenmain0a8d279` (JSON210records, 49 Zhanna edits). Strict constraints: no schema changes (comments in quotes only), no media/code/doc changes. Registry uses `current/base/accepted` logic. Atomic commit to `main` only after `source/base/accepted` equality. Katya uses `ownbranch/path` for future pubs.

**Critical Risks:**
1.  **Data Integrity/Collision Risk:** The requirement for an atomic common commit with `parentoldmain` while keeping `main` and `Nikita` at the "exact same SHA" is mathematically impossible in standard Git if any new commit is introduced. This creates a logical deadlock or a forced `force-push` scenario, violating the `noforce` rule.
2.  **Permission/Auth Failure:** The dependency on Katya’s personal `GitHub token` for JSON export creates a single point of failure. If the token lacks specific `contents:write` scopes or expires, the entire publication pipeline halts, and the "isolation from client/main" prevents automated recovery.

**Verification Required:**
*   [ ] Validate `source/base/accepted` equality via pre-push hook.
*   [ ] Verify `RealPages` post-deploy `nofixtures` status.