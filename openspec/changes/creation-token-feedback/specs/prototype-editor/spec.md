## ADDED Requirements

### Requirement: Request credentials at the creation action
Author creation SHALL request an owner token in a dedicated dialog after valid name and ID input, and SHALL NOT read the merge token field.

#### Scenario: Confirm creation
- **WHEN** a user clicks New editor with valid fields
- **THEN** a token dialog opens without API writes
- **AND** creation starts only after a nonempty token is explicitly submitted

### Requirement: Show pending and completed creation truthfully
Creation SHALL show actual registration stages and elapsed time, prevent duplicate submissions, and expose its confirmed result.

#### Scenario: The API responds slowly
- **WHEN** registration is pending
- **THEN** the active stage and elapsed time remain visible
- **AND** repeated submission and misleading cancellation are blocked

#### Scenario: Registration succeeds
- **WHEN** GitHub confirms the registry commit
- **THEN** the dialog shows a ready link and the author card appears without reload
- **AND** the token is cleared

#### Scenario: Registration fails or times out
- **WHEN** the API rejects credentials or the request result is uncertain
- **THEN** the dialog explains the condition and enables retry with the same ID
- **AND** it does not claim successful creation or automatic cancellation
