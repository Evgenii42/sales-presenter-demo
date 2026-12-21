## ADDED Requirements

### Requirement: Latest studio deliveries are available for review
The system SHALL publish the latest eight playable studio deliveries with their version, SHA, duration, chapters and explicit review or draft status in Evgenii's workspace delivery.

#### Scenario: A delivery has known visual defects
- **WHEN** the warmth film or a room-tour draft is displayed
- **THEN** the page SHALL list known defects and identify it as an internal review draft
- **AND** the delivery SHALL NOT replace an authored presentation scene automatically

### Requirement: Review notes are portable and honest
The review page SHALL save notes locally when browser storage permits and export timestamped remarks to a Markdown file.

#### Scenario: Browser storage is unavailable
- **WHEN** saving a note throws a storage error
- **THEN** the page SHALL keep the note in memory and explain that it must be downloaded before closing

### Requirement: Publication preserves all authored work
Publication SHALL preserve authored JSON, graphs, media, accepted snapshots and other editor refs while publishing review assets to main and the current Evgenii ref without force.

#### Scenario: Another author publishes concurrently
- **WHEN** either target ref changes before publication
- **THEN** publication SHALL stop for reconciliation rather than overwrite the fresh commit

### Requirement: Review playback is deliberate
The page SHALL load playable videos without autoplay, stop other videos when one starts, and allow chapter navigation after metadata becomes available.

#### Scenario: A user selects a chapter before loading
- **WHEN** a chapter is selected on an unloaded video
- **THEN** the page SHALL load that video and seek to the selected time after metadata arrives
