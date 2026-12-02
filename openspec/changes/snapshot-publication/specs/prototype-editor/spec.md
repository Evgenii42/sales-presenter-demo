## MODIFIED Requirements

### Requirement: Publish through GitHub
Shared edits SHALL use root presentation-edits.json and GitHub Contents API. A repository token SHALL be required and never stored or previewed. Publication SHALL replace the complete snapshot without merging remote records. A stale SHA SHALL be retried once. The latest API snapshot SHALL take precedence over stale Pages and drafts; superseded drafts SHALL remain as importable backups. Code releases SHALL preserve shared edits.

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
