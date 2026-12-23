## ADDED Requirements

### Requirement: Consolidated child leisure story
The main workspace SHALL show one after-lessons movie following school, while retaining daycare, school and other infrastructure stories. Prior stills SHALL remain recoverable and SHALL NOT repeat on the active child itinerary.

#### Scenario: Two selected infrastructure stories
- **WHEN** the child and shopping stories are selected
- **THEN** the child itinerary includes daycare, school and the consolidated movie, followed by shopping and a single common merge
- **AND** explicit Back returns directly to the consolidated movie

### Requirement: Supplied movie integrity
The delivered movie SHALL preserve the full supplied frame and duration, without loop, with manager-only chapter controls.

#### Scenario: Movie becomes ready
- **WHEN** the consolidated movie becomes natively ready
- **THEN** both windows start without the retired two-second timer
- **AND** seven private chapters seek the existing movie node
