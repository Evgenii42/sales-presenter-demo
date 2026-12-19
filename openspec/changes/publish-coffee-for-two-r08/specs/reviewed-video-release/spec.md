## ADDED Requirements

### Requirement: Latest r08 is the active E03.1 film
The system SHALL bind Two Coffees r08 to E03.1 in the fresh Evgenii author document with thirteen exact source chapters.

#### Scenario: The manager opens E03.1
- **WHEN** the scene opens in workspace evgeniiz
- **THEN** both manager and client SHALL display the same 29.88-second r08 film
- **AND** playback and chapter controls SHALL remain private to the manager

### Requirement: Previous versions and authored work remain preserved
The release SHALL preserve r07, all other scene records, layout, accepted snapshots and other editor refs.

#### Scenario: The user compares the new version
- **WHEN** the comparison link on the r08 review card is selected
- **THEN** the unchanged r07 review card SHALL be reachable

### Requirement: Public file identity is verified
The public r08 WebM SHALL be accessible without authorization and match SHA-256 fba86e817be2358fc44be9adad20ebbc8c29a1f6fad009c3fe058a4795c31979 and 8425084 bytes.

#### Scenario: The target ref changes concurrently
- **WHEN** a target ref differs from preparation
- **THEN** publication SHALL stop for reconciliation instead of force-pushing
