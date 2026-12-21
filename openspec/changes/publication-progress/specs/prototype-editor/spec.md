## ADDED Requirements

### Requirement: Show publication work and completion
Publishing SHALL display real preflight, media, upload and confirmation stages with elapsed time, and SHALL retain a successful receipt until the user acknowledges it.

#### Scenario: An upload is slow
- **WHEN** a publication request remains pending
- **THEN** the active stage and elapsed time remain visible
- **AND** duplicate submission and misleading cancellation are prevented

#### Scenario: GitHub confirms the saved snapshot
- **WHEN** the successful response includes a commit receipt
- **THEN** the dialog shows confirmed publication and an acknowledgment action
- **AND** a valid commit SHA exposes a saved-version link

### Requirement: Preserve drafts across uncertain publication results
An uncertain result SHALL retain local edits and SHALL permit a safe explicit retry.

#### Scenario: The commit response is lost
- **WHEN** a retry finds the same payload already stored remotely
- **THEN** it acknowledges that snapshot without creating another commit

#### Scenario: The remote payload differs
- **WHEN** preflight detects another saved payload
- **THEN** it preserves the local draft and refuses to overwrite the remote change
