## ADDED Requirements

### Requirement: Keep collaborative editing on the existing GitHub Pages stack
The team editing design SHALL use the existing Pages frontend, GitHub API and GitHub Actions without adding an external database or custom hosted backend.

#### Scenario: Save an author draft
- **WHEN** an author saves their selected workspace
- **THEN** its data ref is updated with version checks
- **AND** the Pages publishing source remains main and is not changed by selecting the workspace

### Requirement: Persist review requests independently of workflow runs
The system SHALL retain immutable identified requests and atomically commit acceptance receipts with the shared result.

#### Scenario: A workflow is canceled
- **WHEN** an Actions run is canceled, replaced or interrupted
- **THEN** unaccepted requests remain discoverable for a later scan
- **AND** accepted requests are not applied twice after a lost response

#### Scenario: Concurrent edits disagree
- **WHEN** two requests change the same logical element differently
- **THEN** three-way comparison retains both author changes for an explicit decision
- **AND** it does not overwrite the common document by last writer wins

### Requirement: Release reviewed immutable presentation packages
The system SHALL prepare a candidate tied to exact source revisions and media, require configured GitHub checks and review, verify Pages deployment and pin meetings to a release.

#### Scenario: Publish while authors continue editing
- **WHEN** an approved candidate is released while authors keep their drafts
- **THEN** candidate content stays fixed and unaccepted author changes remain available
- **AND** existing meetings keep their pinned release

### Requirement: Preserve existing prototype content during migration
Migration SHALL retain exports of current author documents and the final presentation, support schemaVersion 2 and identify the content source of each workspace.

#### Scenario: Pilot the new ref adapter
- **WHEN** the team tests arbitrary author refs
- **THEN** the current live JSON and publishing source remain available until acceptance
