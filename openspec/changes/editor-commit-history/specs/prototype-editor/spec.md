## ADDED Requirements

### Requirement: Browse immutable workspace content history
The editor SHALL show the registered workspace ref and paginated commits for its content file, frozen to a head SHA, and SHALL validate a selected snapshot without changing the presentation.

#### Scenario: Inspect an old save
- **WHEN** the editor selects a commit from an older page
- **THEN** its validated content metadata and commit link are shown
- **AND** the current presentation and draft remain unchanged

### Requirement: Restore content without rewriting Git history
A confirmed restore SHALL archive the local draft and append a content-only commit using a non-force ref update, retaining application code and referenced historical media.

#### Scenario: Continue after a restore
- **WHEN** an editor confirms a historical snapshot with a write token
- **THEN** the former head remains the parent of the restore commit
- **AND** normal editing and publication continue from the restored state

#### Scenario: Another commit appears
- **WHEN** the workspace head changes after history was loaded
- **THEN** a different remote payload is not overwritten
- **AND** the local draft remains recoverable

#### Scenario: The restore acknowledgment is lost
- **WHEN** explicit retry finds the selected payload already saved
- **THEN** the existing commit is acknowledged without a second restore commit


#### Scenario: A live client sees restored media
- **WHEN** a restore brings back uploaded media absent from the previously loaded head
- **THEN** the client preview resolves that media at the restored commit without a page reload

### Requirement: Start a separate workspace from a historical snapshot
An editor with owner access SHALL be able to create a named registered copy from a selected snapshot, using the current final content as its merge baseline and preserving the source workspace.

#### Scenario: Complete interrupted registration
- **WHEN** the author branch was initialized but registry CAS failed
- **THEN** retry with the same ID and source marker completes registration
- **AND** existing edits in that author branch are preserved

#### Scenario: Reuse historical media
- **WHEN** a selected snapshot references WebP or WebM missing from current main
- **THEN** the new branch includes those immutable Git blobs
- **AND** an existing UUID with different content blocks the operation

### Requirement: Explain history operations and protect credentials
History operations SHALL show real progress, bound API requests, block repeated submission while pending, and keep tokens out of persistent storage.

#### Scenario: A restore takes time
- **WHEN** GitHub has not completed a requested write
- **THEN** the stage and elapsed time remain visible and cancel is disabled
- **AND** the token is cleared after the attempt or leaving the dialog
