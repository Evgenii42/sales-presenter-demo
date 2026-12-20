## ADDED Requirements

### Requirement: Current master binding with preserved author data
The release SHALL bind eight changed masters in evgeniiz and reuse the two byte-identical published masters, while preserving all other author fields, objects, captions, coordinates, variants, interactive definitions, graph links and skip settings.

#### Scenario: An existing static record receives a movie
- **WHEN** the current film replaces a static hero
- **THEN** the hero becomes a contained video with manager-controlled playback
- **AND** the existing captions, positions, header icons and manager reference text remain exact

### Requirement: Complete viewing and honest configured-route scope
The release SHALL provide all ten films in the full public preview and preserve the existing configured T02.2 skip.

#### Scenario: Reviewer inspects the previously skipped film
- **WHEN** the reviewer opens T02.2 on the complete viewing page
- **THEN** the current master and its five accurate chapter jumps are available
- **AND** publication does not silently reinsert the screen into the configured presentation path

### Requirement: Accurate chapters, source links and ordinary labels
The release SHALL preserve 9765 source frames and 86 per-file chapters, provide clickable park attribution and license links, and add no visible status badges.

#### Scenario: Manager reviews a new park sequence
- **WHEN** the current film plays in both windows
- **THEN** the manager can seek its exact chapters while the client sees no player controls
- **AND** the public viewing and attribution pages retain the park primary-source link and author credit

### Requirement: Preserve need-selection behavior
The content release SHALL leave the common need-selection fix byte-identical and SHALL verify that selecting a need still leaves both windows on the current slide.

#### Scenario: A need is selected after the content update
- **WHEN** a manager chooses an answer on U05
- **THEN** both windows stay on U05 and the configured branch data remains unchanged


### Requirement: Readable preserved annotations
The three captioned movie records SHALL retain their saved captions and coordinates while displaying those captions below the film in ordinary viewing. Editor mode SHALL retain coordinate-based editing; a manual drag SHALL restore the user's overlay placement.

#### Scenario: A static captioned screen becomes video
- **WHEN** the current film is displayed without editing
- **THEN** every saved caption remains readable below the video without covering its subtitles or clipping at the frame edge
- **AND** entering editing restores the positioned annotation surface, while a deliberate drag takes precedence over the below-video default
