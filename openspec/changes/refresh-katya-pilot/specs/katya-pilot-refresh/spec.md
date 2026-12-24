## ADDED Requirements

### Requirement: Katya receives the current pilot safely
The Katya workspace SHALL receive the frozen current main document when its published current, base and accepted payloads have no independent differences.

#### Scenario: Refresh the existing link
- **WHEN** the owner requests this pilot refresh
- **THEN** Katya current, base and accepted root/canonical snapshots equal the source exactly
- **AND** existing shared runtime, main content and other authors remain unchanged

#### Scenario: Preserve author history and concurrent work
- **WHEN** publishing the prepared refresh
- **THEN** both main and Katya advance atomically without force and retain old Katya ancestry
- **AND** a changed source or target stops publication for reconciliation

#### Scenario: Preserve saved local feedback
- **WHEN** a complete local draft exists against the older publication and the new base loads
- **THEN** existing recovery keeps a downloadable complete prior draft
- **AND** no automatic merging of local comments or new comment field is promised

#### Scenario: Verify real delivery
- **WHEN** the release is deployed
- **THEN** actual public Katya bytes and both-window media match the source pilot
- **AND** ordinary quoted manager notes remain private to Katya's disposable local test session
