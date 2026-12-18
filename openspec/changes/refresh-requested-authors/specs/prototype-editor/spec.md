## ADDED Requirements

### Requirement: Explicit refresh of selected author workspaces
An explicitly requested full refresh SHALL initialize Zhanna and replace Nikita and Evgenii workspace content with the frozen final presentation, preserving prior Git history and aligning comparison baselines. The final content and Maria workspace SHALL remain unchanged.

#### Scenario: Publish the agreed starting point
- **WHEN** the owner refreshes the three requested copies
- **THEN** all three published documents, fallback snapshots and comparison bases match the frozen final content
- **AND** Zhanna has a registered independent workspace link and branch
- **AND** referenced media blobs match main and previous author commits remain reachable

#### Scenario: Another editor publishes during preparation
- **WHEN** a target ref or main differs from its frozen head before publication
- **THEN** the stale plan refuses to publish
- **AND** the multi-ref publication is atomic and never force-pushes
