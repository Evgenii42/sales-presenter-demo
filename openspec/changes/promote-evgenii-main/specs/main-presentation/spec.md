## ADDED Requirements

### Requirement: Exact promotion of the approved author snapshot
The main presentation SHALL use the frozen published Evgenii document without losing authored content or changing other authors' branches.

#### Scenario: Main receives the current approved narrative
- **WHEN** the owner requests promotion of Evgenii's version
- **THEN** the main document is byte-identical to the frozen author source
- **AND** all referenced local media remain available
- **AND** all other author refs, workspaces and baselines remain unchanged

#### Scenario: A concurrent publication occurs
- **WHEN** any remote ref changes after preparation
- **THEN** the promotion stops for reconciliation without force pushing

### Requirement: Production progress is reported accurately
The release report SHALL distinguish published narrative films from the unfinished one-room pilot.

#### Scenario: Room-tour preparation continues
- **WHEN** the one-room film has not passed native render and playback checks
- **THEN** it is described as in preparation and not as published
