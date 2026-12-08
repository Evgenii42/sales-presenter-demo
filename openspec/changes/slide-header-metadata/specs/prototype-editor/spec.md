## ADDED Requirements

### Requirement: Author optional icon headers on every frame
Every original, added and answer-specific frame SHALL support an optional header above its heading with title, location and ordered icon captions. Its editor template SHALL be empty until manually filled.

#### Scenario: An empty header
- **WHEN** an editor opens any frame
- **THEN** the header can be filled from an empty template or toolbar action
- **AND** the client sees no placeholder or blank icon rows

#### Scenario: Change header items
- **WHEN** an editor adds, reorders or removes icon caption rows and saves
- **THEN** the frame shows the resulting content in the same scaled composition for the manager and client
- **AND** cancel preserves the previous content

#### Scenario: A different answer
- **WHEN** another answer-specific frame is selected
- **THEN** its header can be authored independently without overwriting the first answer header

#### Scenario: Choose ordinary importance markers
- **WHEN** an editor chooses an icon for a caption
- **THEN** common symbols for importance, information, questions, checks and flags are available before location-specific categories
- **AND** the selected symbol is previewed beside the selector

### Requirement: Persist icon header changes in existing workspace documents
Header changes SHALL use the existing validated edit document, undo, local storage, preview and publication flow without changing sibling content fields or introducing a separate service.

#### Scenario: Reload published metadata
- **WHEN** header edits are published and opened in a fresh browser
- **THEN** the same captions and icon choices are rendered for that frame
- **AND** the current author workspace publication scope is preserved

### Requirement: Preserve explicit caption line breaks
Image captions SHALL preserve explicit newline characters through editing, local persistence, publication and client rendering.

#### Scenario: Make a two-line caption
- **WHEN** an editor enters Shift+Enter while editing a caption on the slide or Enter in its text dialog
- **THEN** the saved caption contains a newline and appears on separate lines in both views
