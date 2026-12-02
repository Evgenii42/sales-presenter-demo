## MODIFIED Requirements

### Requirement: Publish through GitHub
Shared edits SHALL be stored in root presentation-edits.json using GitHub Contents API. A user-supplied repository write token SHALL be required and SHALL NOT enter localStorage, exported data or preview messages. Publication SHALL replace the previous remote document with the complete current snapshot, without merging earlier remote records. A stale SHA SHALL be retried once with the same snapshot and a fresh SHA. Existing shared edits SHALL survive code releases. The latest API snapshot SHALL take precedence over an older deployed file and obsolete local drafts; an obsolete draft SHALL be retained as an importable backup.

#### Scenario: Replace a prior publication
- **WHEN** the user publishes the current presentation
- **THEN** the complete current snapshot replaces the prior snapshot
- **AND** older unrelated records are not merged into it

#### Scenario: SHA changes during publication
- **WHEN** the first PUT returns 409
- **THEN** the editor reads a fresh SHA and retries the same snapshot once

#### Scenario: Invalid token
- **WHEN** GitHub rejects authentication with 401
- **THEN** the draft remains available and the UI explains that the editor code is not a GitHub token

#### Scenario: Read a new publication
- **WHEN** the API has a newer snapshot than Pages or a saved draft
- **THEN** the newer snapshot is displayed and an obsolete local draft remains available as a separate backup


### Requirement: Publish image files without another host
New picture bytes SHALL be validated, optimized and stored outside undo snapshots. Shared publication SHALL write separate media/editor assets to GitHub and only relative paths to the shared JSON. It SHALL preserve existing different files, keep JSON unchanged on failed asset upload and reuse an identical uploaded asset on retry.

#### Scenario: JSON conflict after asset upload
- **WHEN** the image file is uploaded but the JSON SHA becomes stale
- **THEN** the current snapshot is retried once with a fresh SHA
- **AND** a retry reuses the already uploaded identical image
