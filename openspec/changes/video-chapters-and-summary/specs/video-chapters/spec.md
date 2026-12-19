## ADDED Requirements
### Requirement: Private editable video chapters
The manager SHALL see compact chapter labels and progress divisions and SHALL be able to edit them using the existing document publication flow.

#### Scenario: Jump to a point of interest
- **WHEN** the manager activates a chapter using pointer or keyboard
- **THEN** both windows seek to that time while preserving paused or playing state
- **AND** the client sees neither chapter UI nor playback controls

#### Scenario: Edit chapters
- **WHEN** an editor saves valid increasing timestamps starting at zero
- **THEN** the chapter override survives reload and is included in the ordinary publishable draft
- **AND** changing video targets does not reuse another video's labels

### Requirement: Courtyard conclusion
The Evgenii story SHALL show its stage-six conclusion once after all selected story lines, before stage seven.

#### Scenario: Multiple interests
- **WHEN** one or more courtyard interests are selected
- **THEN** the selected films play in order followed by B06R and B07
- **AND** the conclusion does not repeat the topic selection

### Requirement: Safe active-ref runtime sync
All active editor Git refs SHALL receive the compatible common runtime and linear stage seven without replacing their authored content.

#### Scenario: Concurrent editor publishes
- **WHEN** any active ref changes after the release snapshot
- **THEN** the multi-ref release stops before pushing
- **AND** no force update or silent overwrite occurs
