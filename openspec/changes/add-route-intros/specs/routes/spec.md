## ADDED Requirements

### Requirement: Explicit introductions before route stories
The final route block SHALL include both Nikita introductions before the matching detailed stories.

#### Scenario: Choose a travel story
- **WHEN** the manager selects public transport or automobile
- **THEN** the corresponding copied introduction appears before T01.1 or T02.1
- **AND** both introductions appear when both stories are selected
- **AND** the stories merge at U06 once and then reach infrastructure
- **AND** walking and existing saved needs keep their previous behavior
- **AND** the user's latest published edits and author branches remain preserved
