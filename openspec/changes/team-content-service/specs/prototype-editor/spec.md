## ADDED Requirements

### Requirement: Accept team edits with object-level concurrency control
The team content service SHALL authenticate authors and persist each operation with an entity version precondition, immutable operation ID and atomic audit record.

#### Scenario: Edit independent objects
- **WHEN** multiple authorized authors edit different objects
- **THEN** their changes save independently without replacing a full author document or creating a Git commit per save

#### Scenario: Retry after a lost response
- **WHEN** an accepted operation is resent with the same author, operation ID and payload
- **THEN** the service returns its original result without applying the operation twice
- **AND** a different payload with the same identity is rejected

#### Scenario: Resume an expired editing lease
- **WHEN** a stale tab writes with an expired lease or obsolete fencing token
- **THEN** the write is rejected and the user's local draft is retained for comparison

### Requirement: Publish immutable reviewed releases separately from drafts
The service SHALL build a consistent immutable candidate, validate its graph and ready media, bind approval to its checksum and atomically activate a ready release under an authorized publisher.

#### Scenario: Edit during release preparation
- **WHEN** authors continue editing after the candidate snapshot is fixed
- **THEN** the candidate retains its original content and dependencies
- **AND** activation cannot expose an incomplete candidate or silently overwrite a concurrent publication

#### Scenario: Keep a meeting stable
- **WHEN** a new release is published during an existing meeting
- **THEN** that meeting continues its pinned release until the manager explicitly changes it

### Requirement: Recover offline edits without silent overwrites
The editor SHALL durably queue unsent operations per account and workspace and distinguish local persistence from team acknowledgement.

#### Scenario: Reconnect after concurrent edits
- **WHEN** an author reconnects with queued changes to an object changed by someone else
- **THEN** the editor preserves both versions for a deliberate resolution
- **AND** it does not treat offline last-write-wins synchronization as conflict resolution

### Requirement: Preserve existing prototype data during migration
Migration SHALL retain exports of current author documents and the published presentation, support schemaVersion 2 import/export and identify the authoritative content source for each session.

#### Scenario: Finish a migration pilot
- **WHEN** the team switches to the accepted content service
- **THEN** legacy Git workspaces remain available for read/export while team edits use one explicit authoritative source
