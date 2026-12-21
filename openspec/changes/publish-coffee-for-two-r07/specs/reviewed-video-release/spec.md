## ADDED Requirements

### Requirement: Final r07 is bound to the intended workspace scene
The system SHALL bind the immutable Two Coffees r07 WebM to E03.1 in the current Evgenii author document and provide ten valid source chapters.

#### Scenario: The new scene is opened
- **WHEN** the manager opens E03.1 in workspace evgeniiz
- **THEN** the manager and client SHALL display the same 28.32-second r07 film
- **AND** video and chapter controls SHALL remain private to the manager

### Requirement: Publication preserves authored work
The release SHALL preserve all other scene records, layout, existing source media, baseline files, accepted snapshots and other editor refs.

#### Scenario: Concurrent publication changes a target ref
- **WHEN** main or the Evgenii ref changes after preparation
- **THEN** the release SHALL stop for reconciliation without force-pushing

### Requirement: Published film identity is verified
The public film SHALL match the supplied SHA-256 and 7505632-byte file without requiring authentication.

#### Scenario: Public deployment completes
- **WHEN** the published media is downloaded
- **THEN** the verified SHA SHALL equal 8f14abedf5b10b3efb327ff43e0b5adb0c348f411e5e4fba84b51f146f8553aa
