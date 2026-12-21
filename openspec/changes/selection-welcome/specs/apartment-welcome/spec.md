## ADDED Requirements

### Requirement: A welcome screen starts selection
The main presentation SHALL open stage nine on a dedicated welcome before the existing genplan.

#### Scenario: Manager enters selection
- **WHEN** selection is opened from its chapter or the preceding stage
- **THEN** the welcome appears in both windows
- **AND** the existing genplan and following screens are retained

#### Scenario: Welcome is removed or hidden
- **WHEN** its authored definition is deleted or hidden
- **THEN** the chapter falls back to the original B09 entry without a broken route

### Requirement: Family scenarios start at two rooms
The main selection SHALL derive the scenario from the shared private meeting needs without guessing unknown answers.

#### Scenario: Studio or one room is selected
- **WHEN** rooms is studio or one
- **THEN** its scenario does not depend on the children answer
- **AND** the existing children answer remains saved

#### Scenario: Two or three rooms are selected
- **WHEN** the children answer is known
- **THEN** the family or solo scenario matches that answer
- **AND** changing the answer leaves the current slide unchanged

#### Scenario: Children were answered earlier
- **WHEN** welcome opens
- **THEN** it uses the saved answer without another mandatory question

#### Scenario: Required choice is unknown
- **WHEN** Next is pressed without rooms or with unknown children for two or three rooms
- **THEN** focus moves to the missing field while the welcome remains visible

### Requirement: Release preserves existing authored work
The release SHALL retain all original scene records, graphs, author refs and baselines.

#### Scenario: A full room film is not ready
- **WHEN** the welcome is published before its film
- **THEN** it continues the existing plan-selection story without claiming an unavailable film is ready

### Requirement: Only the selected approved movie is shown
The welcome SHALL select an available movie by exact room/children variant without adding detached movies to every linear sequence.

#### Scenario: Universal one-room movie is available
- **WHEN** Next is pressed for one room with any children answer
- **THEN** the approved movie appears in both windows
- **AND** its Next returns to the preserved B09 plan story
- **AND** Back preserves the private answers

#### Scenario: Movie playback and chapters
- **WHEN** the approved movie finishes downloading
- **THEN** it starts after two seconds with clean customer video
- **AND** only the manager sees playback controls and source-aligned chapters

#### Scenario: Another room movie is not approved
- **WHEN** its complete selection is confirmed
- **THEN** the original B09 is shown with no placeholder movie
