## ADDED Requirements

### Requirement: Prevent writable tab collisions and late publication loss
The editor SHALL prevent two tabs of the same workspace and profile from overwriting drafts and SHALL preserve edits newer than an in-flight publication.

#### Scenario: Another tab holds the editing lock
- **WHEN** a second tab requests write access to the same workspace
- **THEN** it explains the lock without mutating the shared draft
- **AND** after handover it rereads the latest draft

#### Scenario: A delayed publication response arrives
- **WHEN** local changes occurred after the sent snapshot
- **THEN** completion only acknowledges the sent snapshot and retains newer changes

### Requirement: Recover complete previous local presentations
Recovery SHALL retain the metadata base and pending media and SHALL restore a snapshot explicitly without silently keeping an edited screen hidden.

#### Scenario: A colleague deletes a locally edited slide
- **WHEN** the local user exports and imports the prior recovery snapshot
- **THEN** confirmed recovery restores its definition, structure and available pending media

### Requirement: Compare actual remote content before publishing
Publication SHALL reject a changed remote payload even when its revision label is unchanged.

#### Scenario: An external Git edit retains the old revision
- **WHEN** a stale editor attempts to publish
- **THEN** the external change is not silently overwritten

### Requirement: Isolate author saves and retain accepted baselines
Team workspaces SHALL support registered author refs and SHALL preserve author drafts when the owner publishes an accepted result.

#### Scenario: Authors save concurrently
- **WHEN** independent authors save to their refs
- **THEN** they do not contend on the Pages publishing ref

#### Scenario: Publish an accepted author snapshot
- **WHEN** an owner publishes the merged result
- **THEN** its author receipts and accepted comparison bases are committed with the result
- **AND** later author edits remain available for the next comparison
