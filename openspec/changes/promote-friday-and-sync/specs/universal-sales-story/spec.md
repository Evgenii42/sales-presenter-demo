## ADDED Requirements

### Requirement: Promote the selected Friday story with a preserved author archive

The system SHALL use the owner's selected immutable Friday workspace document as main and synchronized editor content while preserving the previous Evgenii story as an independently addressable archive.

#### Scenario: Main and editors use the agreed content

- **WHEN** the owner authorizes Friday promotion and synchronization
- **THEN** main and editor documents SHALL match the frozen Friday snapshot
- **AND** merge baselines and accepted snapshots SHALL match synchronized content
- **AND** the shared runtime and referenced media SHALL remain intact

#### Scenario: The previous Evgenii context remains accessible

- **WHEN** synchronization replaces the active Evgenii content
- **THEN** a separate archive workspace SHALL retain the complete previous authored snapshot
- **AND** its prior media, original files and commit history SHALL be preserved
- **AND** the archive SHALL NOT introduce pending old differences into the next team comparison

#### Scenario: Concurrent edits prevent accidental overwrites

- **WHEN** any remote editor or main head changes after preparation
- **THEN** publication SHALL stop for reconciliation
- **AND** the operation SHALL NOT force-push or partially update refs
